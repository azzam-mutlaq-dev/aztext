"""Command-line interface (``aztext`` / ``python -m aztext``).

Exit codes: ``0`` success, ``2`` invalid usage or invalid input (argparse errors,
non-UTF-8 input, oversized stdin, invalid option values).  Text arguments may be
``-`` to read UTF-8 text from standard input (at most 10 MiB).  Output is always
UTF-8.  No files are read or written and no network access is performed.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable, Sequence
from typing import Any, TextIO

from aztext._version import __version__
from aztext.analysis import analyze_text, extract_keywords
from aztext.cleaning import clean_text
from aztext.exceptions import AzTextError
from aztext.normalization import normalize_arabic, normalize_english
from aztext.similarity import SIMILARITY_METHODS, similarity
from aztext.tokenization import tokenize

MAX_STDIN_BYTES = 10 * 1024 * 1024
DEFAULT_CHARACTER_COMPARE_MAX_LENGTH = 1_024
DEFAULT_LEXICAL_COMPARE_MAX_LENGTH = 100_000
EXIT_OK = 0
EXIT_USAGE = 2


class _CliError(Exception):
    """Invalid input detected by the CLI itself (reported with exit code 2)."""


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aztext",
        description=(
            "AzText: lightweight Arabic/English text preprocessing. "
            "Pass '-' as a text argument to read UTF-8 text from stdin."
        ),
    )
    parser.add_argument("--version", action="version", version=f"aztext {__version__}")
    sub = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
    _add_text_commands(sub)
    _add_analysis_commands(sub)
    return parser


def _add_text_commands(sub: Any) -> None:

    p = sub.add_parser("clean", help="clean whitespace, line breaks and optional noise")
    p.add_argument("text")
    p.add_argument("--remove-urls", action="store_true")
    p.add_argument("--remove-emails", action="store_true")
    p.add_argument(
        "--remove-html-tags",
        action="store_true",
        help="strip HTML-like tags (NOT a sanitizer)",
    )
    p.add_argument("--remove-punctuation", action="store_true")
    p.add_argument("--remove-numbers", action="store_true")
    p.add_argument("--no-normalize-newlines", action="store_true")
    p.add_argument("--no-collapse-whitespace", action="store_true")

    p = sub.add_parser("normalize-arabic", help="Arabic orthographic normalization")
    p.add_argument("text")
    p.add_argument(
        "--keep-diacritics",
        action="store_true",
        help="do not remove harakat/shadda/sukun/dagger alef",
    )
    p.add_argument("--keep-tatweel", action="store_true")
    p.add_argument(
        "--alef", action="store_true", help="map alef variants (آ أ إ ٱ) to ا (lossy)"
    )
    p.add_argument("--alef-maksura", action="store_true", help="map ى to ي (lossy)")
    p.add_argument("--yeh", action="store_true", help="map Farsi yeh ی to ي (lossy)")
    p.add_argument("--teh-marbuta", action="store_true", help="map ة to ه (lossy)")
    p.add_argument("--punctuation", choices=("keep", "remove", "latin"), default="keep")
    p.add_argument("--digits", choices=("keep", "western"), default="keep")

    p = sub.add_parser("normalize-english", help="English text normalization")
    p.add_argument("text")
    p.add_argument("--keep-case", action="store_true")
    p.add_argument("--keep-whitespace", action="store_true")
    p.add_argument("--punctuation", choices=("keep", "remove", "space"), default="keep")
    p.add_argument("--remove-special-characters", action="store_true")
    p.add_argument("--remove-stopwords", action="store_true")


def _add_analysis_commands(sub: Any) -> None:
    p = sub.add_parser("tokenize", help="split text into tokens (one per line)")
    p.add_argument("text")
    p.add_argument("--method", choices=("word", "whitespace"), default="word")
    p.add_argument("--keep-punctuation", action="store_true")
    p.add_argument("--lowercase", action="store_true")
    p.add_argument("--min-length", type=int, default=1)
    p.add_argument("--max-length", type=int, default=None)
    p.add_argument("--json", action="store_true", help="print a JSON array")

    p = sub.add_parser("analyze", help="text statistics")
    p.add_argument("text")
    p.add_argument(
        "--case-sensitive",
        action="store_true",
        help="do not lowercase tokens when counting unique words",
    )
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("keywords", help="frequency-based keywords (word<TAB>count)")
    p.add_argument("text")
    p.add_argument("--max-results", type=int, default=10)
    p.add_argument("--min-length", type=int, default=2)
    p.add_argument("--max-length", type=int, default=None)
    p.add_argument("--no-stopwords", action="store_true")
    p.add_argument("--include-numbers", action="store_true")
    p.add_argument("--json", action="store_true")

    p = sub.add_parser("compare", help="lexical similarity of two texts (0..1)")
    p.add_argument("first")
    p.add_argument("second")
    p.add_argument(
        "--method", choices=(*SIMILARITY_METHODS, "all"), default="levenshtein"
    )
    p.add_argument("--lowercase", action="store_true", help="lowercase both inputs")
    p.add_argument(
        "--normalize-arabic",
        action="store_true",
        help="apply default Arabic normalization to both inputs",
    )
    p.add_argument(
        "--max-length",
        type=int,
        default=None,
        help="reject inputs longer than this many characters "
        "(default: 1024 for levenshtein/sequence/all, 100000 for "
        "word-based methods; 0 = no limit)",
    )
    p.add_argument("--json", action="store_true")


def _read_stdin(stdin: Any) -> str:
    buffer = getattr(stdin, "buffer", None)
    if buffer is None:
        chunks: list[str] = []
        byte_count = 0
        while True:
            chunk = stdin.read(min(8192, MAX_STDIN_BYTES - byte_count + 1))
            if not chunk:
                return "".join(chunks)
            try:
                chunk_bytes = len(chunk.encode("utf-8"))
            except UnicodeEncodeError as exc:
                raise _CliError(f"stdin is not valid UTF-8: {exc}") from exc
            byte_count += chunk_bytes
            if byte_count > MAX_STDIN_BYTES:
                raise _CliError(f"stdin input exceeds {MAX_STDIN_BYTES} bytes")
            chunks.append(chunk)

    data = buffer.read(MAX_STDIN_BYTES + 1)
    if isinstance(data, str):
        return data
    if len(data) > MAX_STDIN_BYTES:
        raise _CliError(f"stdin input exceeds {MAX_STDIN_BYTES} bytes")
    try:
        decoded: str = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise _CliError(f"stdin is not valid UTF-8: {exc}") from exc
    return decoded


def _resolve_texts(values: list[str], stdin: Any) -> list[str]:
    if values.count("-") > 1:
        raise _CliError("'-' (stdin) may be used for at most one argument")
    resolved = []
    for raw in values:
        value = _read_stdin(stdin) if raw == "-" else raw
        try:
            value.encode("utf-8")
        except UnicodeEncodeError as exc:
            raise _CliError("argument is not valid UTF-8 text") from exc
        resolved.append(value)
    return resolved


def _dump(obj: object) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=False)


def _cmd_clean(a: argparse.Namespace, texts: list[str]) -> str:
    return clean_text(
        texts[0],
        remove_urls=a.remove_urls,
        remove_emails=a.remove_emails,
        remove_html_tags=a.remove_html_tags,
        remove_punctuation=a.remove_punctuation,
        remove_numbers=a.remove_numbers,
        normalize_newlines=not a.no_normalize_newlines,
        collapse_whitespace=not a.no_collapse_whitespace,
    )


def _cmd_normalize_arabic(a: argparse.Namespace, texts: list[str]) -> str:
    return normalize_arabic(
        texts[0],
        remove_diacritics=not a.keep_diacritics,
        remove_tatweel=not a.keep_tatweel,
        normalize_alef=a.alef,
        normalize_alef_maksura=a.alef_maksura,
        normalize_yeh=a.yeh,
        normalize_teh_marbuta=a.teh_marbuta,
        punctuation=a.punctuation,
        digits=a.digits,
    )


def _cmd_normalize_english(a: argparse.Namespace, texts: list[str]) -> str:
    return normalize_english(
        texts[0],
        lowercase=not a.keep_case,
        normalize_whitespace=not a.keep_whitespace,
        punctuation=a.punctuation,
        remove_special_characters=a.remove_special_characters,
        remove_stopwords=a.remove_stopwords,
    )


def _cmd_tokenize(a: argparse.Namespace, texts: list[str]) -> str:
    tokens = tokenize(
        texts[0],
        method=a.method,
        keep_punctuation=a.keep_punctuation,
        lowercase=a.lowercase,
        min_length=a.min_length,
        max_length=a.max_length,
    )
    return _dump(tokens) if a.json else "\n".join(tokens)


def _cmd_analyze(a: argparse.Namespace, texts: list[str]) -> str:
    stats = analyze_text(texts[0], lowercase=not a.case_sensitive)
    data = stats.to_dict()
    if a.json:
        return _dump(data)
    data.pop("frequency_distribution")
    frequencies = stats.frequency_distribution
    lines = [f"{key}: {value}" for key, value in data.items()]
    lines.append("frequency_distribution:")
    lines.extend(f"  {word}\t{count}" for word, count in frequencies.items())
    return "\n".join(lines)


def _cmd_keywords(a: argparse.Namespace, texts: list[str]) -> str:
    result = extract_keywords(
        texts[0],
        max_results=a.max_results,
        min_length=a.min_length,
        max_length=a.max_length,
        stopwords=() if a.no_stopwords else None,
        include_numbers=a.include_numbers,
    )
    if a.json:
        return _dump([{"word": k.word, "count": k.frequency} for k in result])
    return "\n".join(f"{k.word}\t{k.frequency}" for k in result)


def _cmd_compare(a: argparse.Namespace, texts: list[str]) -> str:
    def preprocess(value: str) -> str:
        if a.lowercase:
            value = value.lower()
        if a.normalize_arabic:
            value = normalize_arabic(value)
        return value

    methods = SIMILARITY_METHODS if a.method == "all" else (a.method,)
    max_length = a.max_length
    if max_length is None:
        max_length = (
            DEFAULT_CHARACTER_COMPARE_MAX_LENGTH
            if any(method in {"levenshtein", "sequence"} for method in methods)
            else DEFAULT_LEXICAL_COMPARE_MAX_LENGTH
        )
    scores = {
        m: similarity(
            texts[0],
            texts[1],
            method=m,  # type: ignore[arg-type]
            preprocess=preprocess if (a.lowercase or a.normalize_arabic) else None,
            max_length=max_length or None,
        )
        for m in methods
    }
    if a.json:
        return _dump(scores)
    if a.method == "all":
        return "\n".join(f"{m}: {s:.4f}" for m, s in scores.items())
    return f"{scores[a.method]:.4f}"


_HANDLERS: dict[str, Callable[[argparse.Namespace, list[str]], str]] = {
    "clean": _cmd_clean,
    "normalize-arabic": _cmd_normalize_arabic,
    "normalize-english": _cmd_normalize_english,
    "tokenize": _cmd_tokenize,
    "analyze": _cmd_analyze,
    "keywords": _cmd_keywords,
    "compare": _cmd_compare,
}


def _configure_streams() -> None:
    for stream, errors in ((sys.stdout, "strict"), (sys.stderr, "backslashreplace")):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors=errors, newline="\n")


def main(
    argv: Sequence[str] | None = None,
    *,
    stdin: TextIO | None = None,
) -> int:
    """Run the CLI and return the process exit code.

    Args:
        argv: Arguments excluding the program name (default ``sys.argv[1:]``).
        stdin: Stream used for ``-`` arguments (default ``sys.stdin``).
    """
    _configure_streams()
    args = _build_parser().parse_args(argv)
    text_args = [args.first, args.second] if args.command == "compare" else [args.text]
    try:
        texts = _resolve_texts(text_args, stdin if stdin is not None else sys.stdin)
        output = _HANDLERS[args.command](args, texts)
    except (_CliError, AzTextError) as exc:
        print(f"aztext: error: {exc}", file=sys.stderr)
        return EXIT_USAGE
    print(output)
    return EXIT_OK
