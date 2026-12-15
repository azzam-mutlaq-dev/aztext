"""Frequency-based keyword extraction.

This is plain term-frequency counting after tokenization and stopword removal.
It does **not** understand meaning, topic or importance: frequent words are
returned, nothing more.  No stemming or lemmatization is performed, so
``book`` and ``books`` are distinct keywords.

Algorithm
---------
1. Tokenize with :func:`aztext.word_tokenize`.
2. Fold each token: ``str.lower()`` (``lowercase=True``) and Arabic diacritic +
   tatweel removal (``fold_arabic=True``).  Hamza/alef/teh-marbuta variants are
   *not* folded.
3. Drop tokens whose length (code points, after folding) is outside
   ``[min_length, max_length]``, numeric tokens (digits, optionally with ``.``
   or U+066B; unless ``include_numbers``) and tokens in the folded stopword set.
4. Count; sort by count descending, ties by first occurrence (earliest first);
   return the first ``max_results``.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from typing import NamedTuple

from aztext.normalization.arabic import normalize_arabic
from aztext.stopwords import DEFAULT_STOPWORDS
from aztext.tokenization.tokenizer import word_tokenize
from aztext.utils.validation import (
    ensure_bool,
    ensure_int,
    ensure_optional_int,
    ensure_str,
    ensure_str_collection,
)


def _is_numeric(word: str) -> bool:
    """True for tokens made only of digits and the decimal separators ``.``/U+066B."""
    return word.replace(".", "").replace("\u066b", "").isdigit()


class Keyword(NamedTuple):
    """A keyword and the number of times it occurred (``frequency``)."""

    word: str
    frequency: int


def extract_keywords(
    text: str,
    *,
    max_results: int | None = 10,
    min_length: int = 2,
    max_length: int | None = None,
    stopwords: Iterable[str] | None = None,
    lowercase: bool = True,
    fold_arabic: bool = True,
    include_numbers: bool = False,
) -> list[Keyword]:
    """Return the most frequent non-stopword tokens of ``text``.

    Args:
        text: Input string.
        max_results: Maximum number of keywords (>= 0); ``None`` returns all.
        min_length: Minimum keyword length in code points (>= 0).
        max_length: Maximum keyword length in code points, or ``None``.
        stopwords: Words to exclude.  ``None`` uses
            :data:`aztext.stopwords.DEFAULT_STOPWORDS` (short English + Arabic
            lists); pass ``()`` to exclude nothing.  Entries are folded with
            the same rules as tokens.  A bare string is rejected.
        lowercase: Lowercase tokens (and stopwords) before counting.
        fold_arabic: Remove Arabic diacritics and tatweel from tokens (and
            stopwords) before counting, so ``السَّلَامُ`` counts as ``السلام``.
        include_numbers: Keep tokens consisting only of digits, optionally
            containing ``.`` or U+066B as a decimal separator.

    Returns:
        A list of :class:`Keyword` ``(word, frequency)`` named tuples, most frequent
        first, ties broken by first occurrence.  Empty input gives ``[]``.

    Raises:
        AzTextTypeError: For wrongly typed arguments.
        AzTextValueError: For negative numeric limits.

    Example:
        >>> extract_keywords("apple banana apple cherry apple banana", max_results=2)
        [Keyword(word='apple', frequency=3), Keyword(word='banana', frequency=2)]
    """
    ensure_str(text)
    limit = ensure_optional_int(max_results, "max_results", minimum=0)
    min_len = ensure_int(min_length, "min_length", minimum=0)
    max_len = ensure_optional_int(max_length, "max_length", minimum=0)
    ensure_bool(lowercase, "lowercase")
    ensure_bool(fold_arabic, "fold_arabic")
    ensure_bool(include_numbers, "include_numbers")
    raw_stop = (
        DEFAULT_STOPWORDS
        if stopwords is None
        else ensure_str_collection(stopwords, "stopwords")
    )

    def fold(token: str) -> str:
        if lowercase:
            token = token.lower()
        if fold_arabic:
            token = normalize_arabic(token)
        return token

    stop_set = frozenset(fold(w) for w in raw_stop)
    counter: Counter[str] = Counter()
    for token in word_tokenize(text):
        word = fold(token)
        if len(word) < min_len or (max_len is not None and len(word) > max_len):
            continue
        if word in stop_set or (not include_numbers and _is_numeric(word)):
            continue
        counter[word] += 1

    ranked = sorted(counter.items(), key=lambda item: -item[1])
    if limit is not None:
        ranked = ranked[:limit]
    return [Keyword(word, frequency) for word, frequency in ranked]
