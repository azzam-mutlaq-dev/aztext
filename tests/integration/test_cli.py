"""CLI tests: real subprocesses (behavior) plus in-process calls (coverage)."""

from __future__ import annotations

import io
import json
import os
import runpy
import subprocess
import sys
import sysconfig
from pathlib import Path

import pytest

from aztext import __version__
from aztext.cli import MAX_STDIN_BYTES, main

AR = "السَّلَامُ"


def run(*args, stdin: bytes | None = None, env_extra: dict[str, str] | None = None):
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"PYTHONIOENCODING", "PYTHONUTF8"}
    }
    env.update(env_extra or {})
    return subprocess.run(
        [sys.executable, "-m", "aztext", *args],
        input=stdin,
        capture_output=True,
        env=env,
        check=False,
        timeout=60,
    )


def out(p: subprocess.CompletedProcess) -> str:
    return p.stdout.decode("utf-8")


def test_help_and_version():
    p = run("--help")
    assert p.returncode == 0
    text = out(p)
    for cmd in (
        "clean",
        "normalize-arabic",
        "normalize-english",
        "tokenize",
        "analyze",
        "keywords",
        "compare",
    ):
        assert cmd in text
    p = run("--version")
    assert (p.returncode, out(p)) == (0, f"aztext {__version__}\n")


def test_each_subcommand_has_help():
    for cmd in (
        "clean",
        "normalize-arabic",
        "normalize-english",
        "tokenize",
        "analyze",
        "keywords",
        "compare",
    ):
        p = run(cmd, "--help")
        assert p.returncode == 0 and "usage: aztext" in out(p)


def test_console_script_entry_point_is_installed():
    executable = "aztext.exe" if os.name == "nt" else "aztext"
    script = Path(sysconfig.get_path("scripts")) / executable
    assert script.exists(), "console script 'aztext' missing from the environment"
    p = subprocess.run([str(script), "--version"], capture_output=True, check=False)
    assert p.returncode == 0 and p.stdout.decode() == f"aztext {__version__}\n"


OUTPUT_CASES = [
    (("clean", "Hello   World"), "Hello World\n"),
    (("clean", "a<b>x</b> http://u.v", "--remove-html-tags", "--remove-urls"), "a x\n"),
    (("clean", "a, b 12", "--remove-punctuation", "--remove-numbers"), "a b\n"),
    (("clean", "a  b", "--no-collapse-whitespace"), "a  b\n"),
    (("normalize-arabic", AR), "السلام\n"),
    (("normalize-arabic", AR, "--keep-diacritics"), AR + "\n"),
    (("normalize-arabic", "مــرحبا", "--keep-tatweel"), "مــرحبا\n"),
    (("normalize-arabic", "أحمد", "--alef"), "احمد\n"),
    (("normalize-arabic", "على", "--alef-maksura"), "علي\n"),
    (("normalize-arabic", "فارسی", "--yeh"), "فارسي\n"),
    (("normalize-arabic", "مدرسة", "--teh-marbuta"), "مدرسه\n"),
    (("normalize-arabic", "نعم،", "--punctuation", "latin"), "نعم,\n"),
    (("normalize-arabic", "٣", "--digits", "western"), "3\n"),
    (("normalize-english", "  Hello,  WORLD "), "hello, world\n"),
    (("normalize-english", "Hello", "--keep-case"), "Hello\n"),
    (("normalize-english", "a  b", "--keep-whitespace"), "a  b\n"),
    (("normalize-english", "a, b", "--punctuation", "remove"), "a b\n"),
    (("normalize-english", "a 😀", "--remove-special-characters"), "a\n"),
    (("normalize-english", "the cat", "--remove-stopwords"), "cat\n"),
    (("tokenize", "Hello World"), "Hello\nWorld\n"),
    (("tokenize", "Hi, you", "--keep-punctuation"), "Hi\n,\nyou\n"),
    (("tokenize", "Hi, you", "--method", "whitespace"), "Hi,\nyou\n"),
    (("tokenize", "Ab Cde", "--lowercase", "--min-length", "3"), "cde\n"),
    (("tokenize", "Ab Cde", "--max-length", "2"), "Ab\n"),
    (("tokenize", "a b", "--json"), '["a", "b"]\n'),
    (("keywords", "x y x z", "--min-length", "1"), "x\t2\ny\t1\nz\t1\n"),
    (("keywords", "x y x z", "--min-length", "1", "--max-results", "1"), "x\t2\n"),
    (("keywords", "the cat", "--no-stopwords"), "the\t1\ncat\t1\n"),
    (
        ("keywords", "7 7 cat", "--include-numbers", "--min-length", "1"),
        "7\t2\ncat\t1\n",
    ),
    (("keywords", "ab ab", "--max-length", "1"), "\n"),
    (("compare", "kitten", "sitting"), "0.5714\n"),
    (("compare", "a b", "b c", "--method", "jaccard"), "0.3333\n"),
    (("compare", "Hello", "hello", "--lowercase"), "1.0000\n"),
    (("compare", "مَرْحَبًا", "مرحبا", "--normalize-arabic"), "1.0000\n"),
    (
        ("compare", "a b", "a b", "--method", "all"),
        "levenshtein: 1.0000\njaccard: 1.0000\ncosine: 1.0000\n"
        "sequence: 1.0000\noverlap: 1.0000\n",
    ),
]


@pytest.mark.parametrize(("args", "expected"), OUTPUT_CASES)
def test_subcommand_output_exact(args, expected):
    p = run(*args)
    assert p.returncode == 0, p.stderr.decode()
    assert p.stderr == b""
    assert out(p) == expected


def test_analyze_text_output():
    p = run("analyze", "One two. Two three!")
    assert p.returncode == 0
    assert out(p) == (
        "char_count: 19\nnon_whitespace_char_count: 16\nword_count: 4\n"
        "sentence_count: 2\nparagraph_count: 1\naverage_token_length: 3.5\n"
        "unique_word_count: 3\nvocabulary_diversity: 0.75\n"
        "frequency_distribution:\n  two\t2\n  one\t1\n  three\t1\n"
    )


def test_analyze_json_and_case_sensitive():
    data = json.loads(out(run("analyze", "One two. Two three!", "--json")))
    assert data["word_count"] == 4 and data["frequency_distribution"]["two"] == 2
    data = json.loads(out(run("analyze", "A a", "--json", "--case-sensitive")))
    assert data["unique_word_count"] == 2


def test_json_outputs_keep_unicode_unescaped():
    p = run("tokenize", "مرحبا بك", "--json")
    assert out(p) == '["مرحبا", "بك"]\n'
    assert json.loads(out(run("keywords", "apple apple", "--json"))) == [
        {"word": "apple", "count": 2}
    ]
    assert json.loads(out(run("compare", "a", "a", "--json"))) == {"levenshtein": 1.0}
    assert set(
        json.loads(out(run("compare", "a", "a", "--method", "all", "--json")))
    ) == {"levenshtein", "jaccard", "cosine", "sequence", "overlap"}


def test_utf8_output_independent_of_locale_and_io_encoding():
    p = run(
        "normalize-arabic", AR, env_extra={"LC_ALL": "C", "PYTHONIOENCODING": "ascii"}
    )
    assert p.returncode == 0
    assert p.stdout == "السلام\n".encode()


def test_stdin_dash():
    p = run("clean", "-", stdin="  مرحبا   بك \n".encode())
    assert (p.returncode, out(p)) == (0, "مرحبا بك\n")
    p = run("compare", "-", "abc", stdin=b"abc")
    assert out(p) == "1.0000\n"


@pytest.mark.parametrize(
    ("args", "stdin", "message"),
    [
        (("compare", "-", "-"), b"x", "at most one"),
        (("clean", "-"), b"\xff\xfe", "not valid UTF-8"),
        (("clean", "-"), b"a" * (MAX_STDIN_BYTES + 1), "exceeds"),
        (("compare", "a" * 10, "b", "--max-length", "5"), None, "exceeds max_length"),
        (("tokenize", "a", "--min-length", "-1"), None, "min_length must be >= 0"),
        (
            ("tokenize", "a", "--method", "whitespace", "--keep-punctuation"),
            None,
            "only supported",
        ),
        (("keywords", "a", "--max-results", "-3"), None, "max_results"),
    ],
)
def test_input_errors_exit_2_with_message_on_stderr(args, stdin, message):
    p = run(*args, stdin=stdin)
    assert p.returncode == 2
    assert p.stdout == b""
    assert message in p.stderr.decode()
    assert p.stderr.decode().startswith("aztext: error:")
    assert b"Traceback" not in p.stderr


@pytest.mark.skipif(os.name == "nt", reason="Windows process arguments are Unicode")
def test_invalid_utf8_argument_bytes():
    p = subprocess.run(
        [sys.executable, "-m", "aztext", "clean", b"\xff\xfe"],
        capture_output=True,
        check=False,
    )
    assert p.returncode == 2
    assert "not valid UTF-8" in p.stderr.decode()


@pytest.mark.parametrize(
    "args",
    [
        (),
        ("bogus",),
        ("clean",),
        ("compare", "only-one"),
        ("normalize-arabic", "x", "--digits", "bad"),
        ("compare", "a", "b", "--method", "semantic"),
        ("tokenize", "x", "--min-length", "abc"),
    ],
)
def test_usage_errors_exit_2(args):
    p = run(*args)
    assert p.returncode == 2
    assert p.stdout == b""
    assert "usage:" in p.stderr.decode()


def test_compare_max_length_zero_means_unlimited():
    big = "a" * 100_001
    stdin = big.encode("utf-8")
    p = run("compare", "-", "b", "--method", "jaccard", stdin=stdin)
    assert p.returncode == 2
    p = run(
        "compare", "-", "b", "--method", "jaccard", "--max-length", "0", stdin=stdin
    )
    assert (p.returncode, out(p)) == (0, "0.0000\n")


@pytest.mark.parametrize("method", ["levenshtein", "sequence", "all"])
def test_character_comparison_has_safe_default_and_explicit_override(method):
    long_text = "a" * 1_025
    p = run("compare", long_text, "b", "--method", method)
    assert p.returncode == 2
    assert "exceeds max_length=1024" in p.stderr.decode()

    p = run("compare", long_text, "b", "--method", method, "--max-length", "0")
    assert p.returncode == 0
    if method == "all":
        assert out(p) == (
            "levenshtein: 0.0000\njaccard: 0.0000\ncosine: 0.0000\n"
            "sequence: 0.0000\noverlap: 0.0000\n"
        )
    else:
        assert out(p) == "0.0000\n"


def test_word_comparison_keeps_larger_default_limit():
    text = "a" * 1_025
    p = run("compare", text, "b", "--method", "jaccard")
    assert p.returncode == 0
    assert out(p) == "0.0000\n"


# ---- in-process (so coverage sees cli.py) ---------------------------------


def test_main_in_process(capsys):
    assert main(["clean", "a   b"]) == 0
    assert capsys.readouterr().out == "a b\n"
    assert main(["compare", "a", "a", "--method", "all"]) == 0
    assert "overlap: 1.0000" in capsys.readouterr().out


def test_main_reads_injected_stdin(capsys):
    stream = io.TextIOWrapper(io.BytesIO("خ  ي".encode()), encoding="utf-8")
    assert main(["clean", "-"], stdin=stream) == 0
    assert capsys.readouterr().out == "خ ي\n"


def test_main_reads_text_only_stream(capsys):
    assert main(["clean", "-"], stdin=io.StringIO("a   b")) == 0
    assert capsys.readouterr().out == "a b\n"


def test_text_only_stdin_respects_utf8_byte_limit(monkeypatch, capsys):
    import aztext.cli as cli

    monkeypatch.setattr(cli, "MAX_STDIN_BYTES", 4)
    assert main(["clean", "-"], stdin=io.StringIO("abcd")) == 0
    assert capsys.readouterr().out == "abcd\n"

    assert main(["clean", "-"], stdin=io.StringIO("abcde")) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "stdin input exceeds 4 bytes" in captured.err


def test_text_only_stdin_counts_multibyte_utf8_bytes(monkeypatch, capsys):
    import aztext.cli as cli

    monkeypatch.setattr(cli, "MAX_STDIN_BYTES", 4)
    assert main(["clean", "-"], stdin=io.StringIO("éé")) == 0
    assert capsys.readouterr().out == "éé\n"

    assert main(["clean", "-"], stdin=io.StringIO("ééa")) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "stdin input exceeds 4 bytes" in captured.err


def test_text_only_stdin_rejects_surrogates_as_cli_error(capsys):
    assert main(["clean", "-"], stdin=io.StringIO("\ud800")) == 2
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "stdin is not valid UTF-8" in captured.err


def test_main_errors_in_process(capsys):
    assert main(["clean", "-"], stdin=io.TextIOWrapper(io.BytesIO(b"\xff"))) == 2
    assert "not valid UTF-8" in capsys.readouterr().err
    assert main(["tokenize", "x", "--max-length", "-1"]) == 2
    with pytest.raises(SystemExit) as exc:
        main(["nope"])
    assert exc.value.code == 2


def test_module_entry_point(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["aztext", "tokenize", "a b"])
    with pytest.raises(SystemExit) as exc:
        runpy.run_module("aztext", run_name="__main__")
    assert exc.value.code == 0
    assert capsys.readouterr().out == "a\nb\n"


@pytest.mark.parametrize(("args", "expected"), OUTPUT_CASES)
def test_subcommand_output_exact_in_process(args, expected, capsys):
    assert main(list(args)) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    assert captured.out == expected


def test_analyze_in_process(capsys):
    assert main(["analyze", "One two. Two three!"]) == 0
    assert "word_count: 4" in capsys.readouterr().out
    assert main(["analyze", "A a", "--json", "--case-sensitive"]) == 0
    assert json.loads(capsys.readouterr().out)["unique_word_count"] == 2


def test_json_variants_in_process(capsys):
    assert main(["tokenize", "a b", "--json"]) == 0
    assert capsys.readouterr().out == '["a", "b"]\n'
    assert main(["keywords", "apple apple", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == [{"word": "apple", "count": 2}]
    assert main(["compare", "a", "a", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == {"levenshtein": 1.0}


def test_more_error_paths_in_process(capsys):
    assert main(["compare", "-", "-"], stdin=io.StringIO("x")) == 2
    assert "at most one" in capsys.readouterr().err
    big = io.TextIOWrapper(io.BytesIO(b"a" * (MAX_STDIN_BYTES + 1)), encoding="utf-8")
    assert main(["clean", "-"], stdin=big) == 2
    assert "exceeds" in capsys.readouterr().err
    assert main(["clean", "\udc80"]) == 2
    assert "not valid UTF-8" in capsys.readouterr().err
    assert main(["compare", "aaaa", "b", "--max-length", "2"]) == 2
    assert "exceeds max_length" in capsys.readouterr().err


def test_main_tolerates_streams_without_reconfigure(monkeypatch):
    out_stream, err_stream = io.StringIO(), io.StringIO()
    monkeypatch.setattr(sys, "stdout", out_stream)
    monkeypatch.setattr(sys, "stderr", err_stream)
    assert main(["clean", "a   b"]) == 0
    assert out_stream.getvalue() == "a b\n"


def test_importing_main_module_does_not_run_the_cli():
    import importlib

    module = importlib.import_module("aztext.__main__")
    assert module.main is main
