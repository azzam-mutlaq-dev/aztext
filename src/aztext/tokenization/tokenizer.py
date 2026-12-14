r"""Simple, deterministic tokenizers for Arabic, English and mixed text.

These are **not** linguistic tokenizers.  They split text using fixed,
documented rules and know nothing about morphology, clitics (Arabic ``وال``,
``بال`` ...), contractions beyond keeping them whole, or sentence context.

Word tokenizer rules
--------------------
A *word token* is a maximal run of:

* letters, digits and underscore (Python's ``\w``) from any script,
* Arabic combining marks (U+0610-061A, U+064B-065F, U+0670, U+06D6-06ED subset)
  and Latin combining diacritics (U+0300-036F), so diacritized Arabic words stay
  whole,

optionally joined by an inner apostrophe (``'`` or U+2019) or hyphen
(``-``, U+2010, U+2011), e.g. ``don't``, ``state-of-the-art``.  Numbers may
contain ``.`` or U+066B between digit groups (``3.14``, ``٣٫١٤``).  Thousands
separators are *not* joined (``1,000`` -> ``1``, ``000``).

A word must start with a letter, digit or underscore; combining marks only
attach to the preceding character.  Anything else that is not whitespace
(including a stray combining mark) is punctuation/symbol: dropped by default or,
with ``keep_punctuation=True``, emitted as one single-code-point token per
character (a trailing variation selector or combining mark stays attached).
Emoji sequences joined with ZWJ are therefore split into their parts.

Token order is the order of appearance in the input.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import Literal

from aztext.exceptions import AzTextTypeError, AzTextValueError
from aztext.utils.validation import (
    ensure_bool,
    ensure_choice,
    ensure_int,
    ensure_optional_int,
    ensure_str,
)

TokenizeMethod = Literal["word", "whitespace"]

_MARKS = (
    "̀-ͯ"  # Combining Diacritical Marks
    "ؐ-ًؚ-ٰٟ"  # Arabic marks incl. harakat
    "ۖ-ۜ۟-۪ۤۧۨ-ۭ"  # Quranic annotation marks
)
_WORD_UNIT = rf"[\w{_MARKS}]"
_NUMBER = r"\d+(?:[.٫]\d+)+"
_WORD = rf"\w{_WORD_UNIT}*(?:['’\-‐‑]\w{_WORD_UNIT}*)*"
_SYMBOL = rf"[^\w\s][︀-️{_MARKS}]*"

_WORDS_ONLY = re.compile(rf"{_NUMBER}|{_WORD}")
_WORDS_AND_SYMBOLS = re.compile(rf"{_NUMBER}|{_WORD}|{_SYMBOL}")


def whitespace_tokenize(text: str) -> list[str]:
    """Split ``text`` on Unicode whitespace (``str.split()``).

    Punctuation stays attached to tokens.  Empty or whitespace-only input yields
    ``[]``.

    Raises:
        AzTextTypeError: If ``text`` is not a ``str``.

    Example:
        >>> whitespace_tokenize("Hello,  world!")
        ['Hello,', 'world!']
    """
    return ensure_str(text).split()


def word_tokenize(text: str, *, keep_punctuation: bool = False) -> list[str]:
    """Split ``text`` into word tokens following the module's documented rules.

    Args:
        text: Input string.
        keep_punctuation: Also return punctuation/symbol characters as separate
            single-character tokens.

    Returns:
        Tokens in order of appearance (``[]`` for empty input).

    Raises:
        AzTextTypeError: If ``text`` is not a ``str`` or the flag is not a ``bool``.

    Example:
        >>> word_tokenize("Hello, world! الذكاء الاصطناعي.")
        ['Hello', 'world', 'الذكاء', 'الاصطناعي']
        >>> word_tokenize("Hi!", keep_punctuation=True)
        ['Hi', '!']
    """
    ensure_str(text)
    ensure_bool(keep_punctuation, "keep_punctuation")
    pattern = _WORDS_AND_SYMBOLS if keep_punctuation else _WORDS_ONLY
    return pattern.findall(text)


def tokenize(
    text: str,
    *,
    method: TokenizeMethod = "word",
    keep_punctuation: bool = False,
    lowercase: bool = False,
    min_length: int = 1,
    max_length: int | None = None,
    predicate: Callable[[str], bool] | None = None,
) -> list[str]:
    """Tokenize ``text`` and optionally filter the tokens.

    Filters run in this order: ``lowercase`` (``str.lower()``), then
    ``min_length``/``max_length`` (measured in code points on the possibly
    lowercased token), then ``predicate`` (keep tokens for which it returns a
    truthy value).

    Args:
        text: Input string.
        method: ``"word"`` (default, see :func:`word_tokenize`) or
            ``"whitespace"`` (see :func:`whitespace_tokenize`).
        keep_punctuation: Only valid with ``method="word"``.
        lowercase: Lowercase each token.
        min_length: Minimum token length (>= 0).
        max_length: Maximum token length, or ``None`` for no limit (>= 0).
        predicate: Optional callable ``str -> bool``.

    Returns:
        The kept tokens in input order.

    Raises:
        AzTextTypeError: For wrongly typed arguments (including a non-callable
            ``predicate``).
        AzTextValueError: For an unknown ``method``, a negative length, or
            ``keep_punctuation=True`` combined with ``method="whitespace"``.

    Example:
        >>> tokenize("The quick brown fox", min_length=4)
        ['quick', 'brown']
    """
    ensure_str(text)
    ensure_choice(method, "method", ("word", "whitespace"))
    ensure_bool(keep_punctuation, "keep_punctuation")
    ensure_bool(lowercase, "lowercase")
    min_len = ensure_int(min_length, "min_length", minimum=0)
    max_len = ensure_optional_int(max_length, "max_length", minimum=0)
    if predicate is not None and not callable(predicate):
        raise AzTextTypeError(
            f"predicate must be callable or None, not {type(predicate).__name__}"
        )
    if method == "whitespace":
        if keep_punctuation:
            raise AzTextValueError(
                "keep_punctuation=True is only supported with method='word'"
            )
        tokens = whitespace_tokenize(text)
    else:
        tokens = word_tokenize(text, keep_punctuation=keep_punctuation)

    if lowercase:
        tokens = [t.lower() for t in tokens]
    if min_len:
        tokens = [t for t in tokens if len(t) >= min_len]
    if max_len is not None:
        tokens = [t for t in tokens if len(t) <= max_len]
    if predicate is not None:
        tokens = [t for t in tokens if predicate(t)]
    return tokens
