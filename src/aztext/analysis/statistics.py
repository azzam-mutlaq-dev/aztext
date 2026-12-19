"""Text statistics with precisely defined metrics.

Definitions (``text`` is the input; "token" means a token produced by
:func:`aztext.word_tokenize` with ``keep_punctuation=False``):

``char_count``
    ``len(text)`` -- the number of Unicode **code points**.  This is *not* a
    count of user-perceived characters (grapheme clusters): ``"é"`` written as
    ``e`` + U+0301 counts as 2, and ``"👨‍👩‍👧"`` counts as 5 code points.
``non_whitespace_char_count``
    Code points for which ``str.isspace()`` is false.
``word_count``
    Number of tokens (numbers count as words).
``sentence_count``
    Heuristic.  Each paragraph is split after a run of ``. ! ? … ؟ ۔`` (plus
    optional closing quotes/brackets) that is followed by whitespace or the end
    of the paragraph.  Pieces containing at least one letter, digit or
    underscore (i.e. able to hold a word token) count.
    Abbreviations such as ``Dr.`` are therefore over-counted; decimals such as
    ``3.14`` are not split.
``paragraph_count``
    Line breaks are normalized, then blocks of one or more non-blank lines
    separated by one or more blank (empty or whitespace-only) lines are counted.
``average_token_length``
    ``sum(len(token) for token in tokens) / word_count`` in code points,
    ``0.0`` when there are no tokens.
``unique_word_count``
    Number of distinct tokens (lowercased first when ``lowercase=True``).
``vocabulary_diversity``
    Type-token ratio ``unique_word_count / word_count``, in ``(0, 1]``;
    ``0.0`` when there are no tokens.
``frequency_distribution``
    Mapping token -> occurrences (lowercased when ``lowercase=True``), ordered by
    count descending, ties by first occurrence.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass, fields
from types import MappingProxyType
from typing import NoReturn

from aztext.exceptions import AzTextTypeError
from aztext.tokenization.tokenizer import word_tokenize
from aztext.utils.unicode import normalize_line_breaks
from aztext.utils.validation import ensure_bool, ensure_str

# The lookbehind lets a match start only at the first terminator of a run, which
# keeps splitting linear on inputs such as ``"a" + "." * n + "b"``.
_SENTENCE_END = re.compile(r"(?<![.!?…؟۔])[.!?…؟۔]+[\"'’”»)\]]*(?=\s|\Z)")


class _FrozenDict(Mapping[str, int]):
    """A read-only mapping backed by an independent mapping proxy."""

    __slots__ = ("_data",)
    _data: Mapping[str, int]

    def __init__(self, values: Mapping[str, int]) -> None:
        if hasattr(self, "_data"):
            raise TypeError("frequency_distribution is already initialized")
        object.__setattr__(self, "_data", MappingProxyType(dict(values)))

    def __setattr__(self, name: str, value: object) -> NoReturn:
        raise TypeError("frequency_distribution is read-only")

    def __delattr__(self, name: str) -> NoReturn:
        raise TypeError("frequency_distribution is read-only")

    @staticmethod
    def _immutable(*args: object, **kwargs: object) -> NoReturn:
        raise TypeError("frequency_distribution is read-only")

    clear = _immutable
    pop = _immutable
    popitem = _immutable
    setdefault = _immutable
    update = _immutable
    __ior__ = _immutable

    def __getitem__(self, key: str) -> int:
        return self._data[key]

    def __iter__(self) -> Iterator[str]:
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __repr__(self) -> str:
        return repr(dict(self._data))

    def __copy__(self) -> _FrozenDict:
        return self

    def __deepcopy__(self, memo: dict[int, object]) -> _FrozenDict:
        return _FrozenDict(dict(self._data))

    def __reduce__(self) -> tuple[type[_FrozenDict], tuple[dict[str, int]]]:
        return type(self), (dict(self._data),)


@dataclass(frozen=True)
class TextStatistics:
    """Immutable result of :func:`analyze_text`.  See the module docstring."""

    char_count: int
    non_whitespace_char_count: int
    word_count: int
    sentence_count: int
    paragraph_count: int
    average_token_length: float
    unique_word_count: int
    vocabulary_diversity: float
    frequency_distribution: Mapping[str, int]

    def __post_init__(self) -> None:
        """Store an independent, read-only copy of the frequency mapping."""
        object.__setattr__(
            self,
            "frequency_distribution",
            _FrozenDict(self.frequency_distribution),
        )

    def to_dict(self) -> dict[str, object]:
        """Return a plain ``dict`` copy suitable for JSON serialization."""
        return {
            field.name: (
                dict(self.frequency_distribution)
                if field.name == "frequency_distribution"
                else getattr(self, field.name)
            )
            for field in fields(self)
        }


def split_paragraphs(text: str) -> list[str]:
    """Return the non-blank paragraphs of ``text`` (see ``paragraph_count``)."""
    paragraphs: list[str] = []
    current: list[str] = []
    for line in normalize_line_breaks(text).split("\n"):
        if line.strip():
            current.append(line)
        elif current:
            paragraphs.append("\n".join(current))
            current = []
    if current:
        paragraphs.append("\n".join(current))
    return paragraphs


def count_sentences(text: str) -> int:
    """Heuristically count sentences (see the module docstring)."""
    total = 0
    for paragraph in split_paragraphs(text):
        for piece in _SENTENCE_END.split(paragraph):
            if any(ch.isalnum() or ch == "_" for ch in piece):
                total += 1
    return total


def word_frequencies(
    tokens: Iterable[str], *, lowercase: bool = False
) -> dict[str, int]:
    """Count tokens; order by count descending, ties by first occurrence.

    Args:
        tokens: Iterable of strings, not a bare ``str`` or ``bytes`` value.
        lowercase: Lowercase each token before counting.
    """
    ensure_bool(lowercase, "lowercase")
    if isinstance(tokens, (str, bytes)) or not isinstance(tokens, Iterable):
        raise AzTextTypeError(
            "tokens must be an iterable of str, not a bare string or non-iterable"
        )

    def checked_tokens() -> Iterable[str]:
        for token in tokens:
            yield ensure_str(token, "tokens item")

    counter: Counter[str] = Counter(
        token.lower() if lowercase else token for token in checked_tokens()
    )
    # ``sorted`` is stable and ``Counter`` preserves first-insertion order.
    return dict(sorted(counter.items(), key=lambda item: -item[1]))


def analyze_text(text: str, *, lowercase: bool = True) -> TextStatistics:
    """Compute :class:`TextStatistics` for ``text``.

    Args:
        text: Input string (any script; empty is allowed).
        lowercase: Lowercase tokens before computing ``unique_word_count``,
            ``vocabulary_diversity`` and ``frequency_distribution``.

    Raises:
        AzTextTypeError: If ``text`` is not a ``str`` or ``lowercase`` is not
            a ``bool``.

    Example:
        >>> stats = analyze_text("the cat. The dog!")
        >>> (stats.word_count, stats.sentence_count, stats.unique_word_count)
        (4, 2, 3)
    """
    ensure_str(text)
    ensure_bool(lowercase, "lowercase")
    tokens = word_tokenize(text)
    frequencies = word_frequencies(tokens, lowercase=lowercase)
    word_count = len(tokens)
    unique = len(frequencies)
    return TextStatistics(
        char_count=len(text),
        non_whitespace_char_count=sum(1 for ch in text if not ch.isspace()),
        word_count=word_count,
        sentence_count=count_sentences(text),
        paragraph_count=len(split_paragraphs(text)),
        average_token_length=(
            sum(len(t) for t in tokens) / word_count if word_count else 0.0
        ),
        unique_word_count=unique,
        vocabulary_diversity=unique / word_count if word_count else 0.0,
        frequency_distribution=frequencies,
    )
