"""Predictable, explicitly configured English text normalization.

Steps run in this fixed order (each is an independent option):

1. ``lowercase``                -- ``str.lower()``
2. ``remove_special_characters``-- delete Unicode symbols (category ``S*``)
3. ``punctuation``              -- keep / remove / replace with a space
                                   (Unicode category ``P*``)
4. ``remove_stopwords``         -- drop whole words found in the stopword set
5. ``normalize_whitespace``     -- collapse every run of whitespace (including
                                   newlines) to one space and strip the ends

Non-Latin text is passed through untouched except where an option targets a
Unicode category (``P*``/``S*`` are script-independent, so for example the
Arabic comma is removed by ``punctuation="remove"``).  Use
:func:`aztext.clean_text` when line breaks must be preserved.
"""

from __future__ import annotations

import re
from collections.abc import Iterable
from typing import Literal

from aztext.stopwords import ENGLISH_STOPWORDS
from aztext.utils.unicode import is_punctuation, is_symbol, replace_where
from aztext.utils.validation import (
    ensure_bool,
    ensure_choice,
    ensure_str,
    ensure_str_collection,
)

PunctuationMode = Literal["keep", "remove", "space"]

# A "word" for stopword matching: letters/digits with optional inner apostrophes.
_WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*")
_WHITESPACE = re.compile(r"\s+")


def normalize_english(
    text: str,
    *,
    lowercase: bool = True,
    normalize_whitespace: bool = True,
    punctuation: PunctuationMode = "keep",
    remove_special_characters: bool = False,
    remove_stopwords: bool = False,
    stopwords: Iterable[str] | None = None,
) -> str:
    """Normalize English (or any Latin-script) text.

    Args:
        text: Input string.
        lowercase: Convert to lowercase with ``str.lower()``.  Pass ``False`` to
            preserve case.
        normalize_whitespace: Collapse all whitespace runs (spaces, tabs,
            newlines, NBSP, ...) to a single space and strip both ends.
        punctuation: ``"keep"`` (default), ``"remove"`` (delete each punctuation
            character, so ``"don't"`` -> ``"dont"`` and ``"a,b"`` -> ``"ab"``) or
            ``"space"`` (replace each with a space, so ``"don't"`` -> ``"don t"``).
        remove_special_characters: Delete Unicode symbols such as emoji,
            currency signs and math symbols (category ``S*``).
        remove_stopwords: Remove whole words that appear in ``stopwords``
            (compared case-insensitively).  Punctuation attached to a removed
            word is left in place; combine with ``punctuation="remove"`` for
            clean output.
        stopwords: Words to remove when ``remove_stopwords`` is true.  ``None``
            selects :data:`aztext.stopwords.ENGLISH_STOPWORDS`; an empty
            iterable removes nothing.  A bare string is rejected.

    Returns:
        The normalized string (``""`` for empty input).

    Raises:
        AzTextTypeError: For non-``str`` text, non-``bool`` flags or invalid
            ``stopwords`` containers.
        AzTextValueError: If ``punctuation`` is not a valid choice.

    Example:
        >>> normalize_english("  Hello,   WORLD!  ")
        'hello, world!'
        >>> normalize_english("Hello, World!", punctuation="remove")
        'hello world'
    """
    ensure_str(text)
    ensure_bool(lowercase, "lowercase")
    ensure_bool(normalize_whitespace, "normalize_whitespace")
    ensure_choice(punctuation, "punctuation", ("keep", "remove", "space"))
    ensure_bool(remove_special_characters, "remove_special_characters")
    ensure_bool(remove_stopwords, "remove_stopwords")
    if stopwords is None:
        stop_set = ENGLISH_STOPWORDS
    else:
        stop_set = frozenset(
            w.lower() for w in ensure_str_collection(stopwords, "stopwords")
        )

    result = text.lower() if lowercase else text
    if remove_special_characters:
        result = replace_where(result, is_symbol)
    if punctuation == "remove":
        result = replace_where(result, is_punctuation)
    elif punctuation == "space":
        result = replace_where(result, is_punctuation, " ")
    if remove_stopwords and stop_set:
        result = _WORD.sub(
            lambda m: "" if m.group().lower() in stop_set else m.group(), result
        )
    if normalize_whitespace:
        result = _WHITESPACE.sub(" ", result).strip()
    return result
