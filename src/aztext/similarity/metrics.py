"""String-level similarity API built on :mod:`aztext.similarity.algorithms`.

Normalization behavior is **explicit**: by default the inputs are compared
exactly as given (case-sensitive, diacritics and punctuation included).  Pass
``preprocess`` (any ``str -> str`` callable, e.g. ``normalize_arabic`` or
``str.lower``) to normalize *both* inputs first.

Character-based metrics (``levenshtein``, ``sequence``) compare Unicode code
points.  Token-based metrics (``jaccard``, ``cosine``, ``overlap``) tokenize with
:func:`aztext.word_tokenize` (punctuation dropped).  All scores are floats in
``[0.0, 1.0]``; ``1.0`` means identical under the chosen representation and two
empty inputs are identical.  These are **lexical** similarities, not semantic
ones.

The string-level functions default ``max_length`` to ``None``, which disables
the input-length guard.  Levenshtein and sequence similarity have quadratic
worst-case time; callers processing untrusted input should pass an explicit
``max_length``.  The CLI applies separate finite defaults.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Literal

from aztext.exceptions import AzTextTypeError, AzTextValueError
from aztext.similarity import algorithms
from aztext.tokenization.tokenizer import word_tokenize
from aztext.utils.validation import (
    ensure_choice,
    ensure_optional_int,
    ensure_str,
)

SimilarityMethod = Literal["levenshtein", "jaccard", "cosine", "sequence", "overlap"]
SIMILARITY_METHODS: tuple[str, ...] = (
    "levenshtein",
    "jaccard",
    "cosine",
    "sequence",
    "overlap",
)

Preprocessor = Callable[[str], str]


def _prepare(
    a: str, b: str, preprocess: Preprocessor | None, max_length: int | None
) -> tuple[str, str]:
    ensure_str(a, "a")
    ensure_str(b, "b")
    if preprocess is not None:
        if not callable(preprocess):
            raise AzTextTypeError(
                f"preprocess must be callable or None, not {type(preprocess).__name__}"
            )
        a, b = preprocess(a), preprocess(b)
        ensure_str(a, "preprocess(a)")
        ensure_str(b, "preprocess(b)")
    limit = ensure_optional_int(max_length, "max_length", minimum=0)
    if limit is not None and (len(a) > limit or len(b) > limit):
        raise AzTextValueError(
            f"input length {max(len(a), len(b))} exceeds max_length={limit}"
        )
    return a, b


def levenshtein_similarity(
    a: str,
    b: str,
    *,
    preprocess: Preprocessor | None = None,
    max_length: int | None = None,
) -> float:
    """``1 - edit_distance / max(len(a), len(b))`` over code points.

    Args:
        a: First string.
        b: Second string.
        preprocess: Optional ``str -> str`` applied to both inputs first.
        max_length: Raise :class:`~aztext.AzTextValueError` if either (preprocessed)
            input is longer; guards the O(len(a)·len(b)) cost.  Defaults to
            ``None`` (no limit).

    Example:
        >>> levenshtein_similarity("kitten", "sitting")
        0.5714285714285714
    """
    a, b = _prepare(a, b, preprocess, max_length)
    return algorithms.levenshtein_similarity(a, b)


def sequence_similarity(
    a: str,
    b: str,
    *,
    preprocess: Preprocessor | None = None,
    max_length: int | None = None,
) -> float:
    """``difflib`` matching-block ratio over code points (may be asymmetric).

    See :func:`aztext.similarity.algorithms.sequence_similarity`.  Arguments as
    in :func:`levenshtein_similarity`.

    Example:
        >>> sequence_similarity("abcd", "bcde")
        0.75
    """
    a, b = _prepare(a, b, preprocess, max_length)
    return algorithms.sequence_similarity(a, b)


def jaccard_similarity(
    a: str,
    b: str,
    *,
    preprocess: Preprocessor | None = None,
    max_length: int | None = None,
) -> float:
    """Jaccard index of the **sets** of word tokens.

    Example:
        >>> round(jaccard_similarity("the cat sat", "the cat ran"), 4)
        0.5
    """
    a, b = _prepare(a, b, preprocess, max_length)
    return algorithms.jaccard_similarity(word_tokenize(a), word_tokenize(b))


def cosine_similarity(
    a: str,
    b: str,
    *,
    preprocess: Preprocessor | None = None,
    max_length: int | None = None,
) -> float:
    """Cosine similarity of word-token **term-frequency** vectors.

    Example:
        >>> cosine_similarity("a a b", "a a b")
        1.0
    """
    a, b = _prepare(a, b, preprocess, max_length)
    return algorithms.cosine_similarity(word_tokenize(a), word_tokenize(b))


def word_overlap(
    a: str,
    b: str,
    *,
    preprocess: Preprocessor | None = None,
    max_length: int | None = None,
) -> float:
    """Overlap coefficient ``|A intersect B| / min(|A|, |B|)`` of word-token **sets**.

    Denominator is the smaller vocabulary, so a text fully contained in the
    other scores ``1.0``.

    Example:
        >>> word_overlap("الذكاء الاصطناعي", "الذكاء الاصطناعي الحديث")
        1.0
    """
    a, b = _prepare(a, b, preprocess, max_length)
    return algorithms.overlap_coefficient(word_tokenize(a), word_tokenize(b))


_DISPATCH: dict[str, Callable[..., float]] = {
    "levenshtein": levenshtein_similarity,
    "jaccard": jaccard_similarity,
    "cosine": cosine_similarity,
    "sequence": sequence_similarity,
    "overlap": word_overlap,
}


def similarity(
    a: str,
    b: str,
    *,
    method: SimilarityMethod = "levenshtein",
    preprocess: Preprocessor | None = None,
    max_length: int | None = None,
) -> float:
    """Return the lexical similarity of ``a`` and ``b`` in ``[0.0, 1.0]``.

    Args:
        a: First string.
        b: Second string.
        method: ``"levenshtein"`` (default), ``"jaccard"``, ``"cosine"``,
            ``"sequence"`` or ``"overlap"``.
        preprocess: Optional ``str -> str`` applied to both inputs first.
        max_length: Optional input-length guard (see
            :func:`levenshtein_similarity`). Defaults to ``None`` (no limit);
            pass an explicit limit for untrusted inputs.

    Raises:
        AzTextTypeError: For non-``str`` inputs or a non-callable ``preprocess``.
        AzTextValueError: For an unknown ``method`` or an exceeded ``max_length``.

    Example:
        >>> similarity("الذكاء الاصطناعي", "الذكاء الاصطناعي", method="jaccard")
        1.0
    """
    ensure_choice(method, "method", SIMILARITY_METHODS)
    return _DISPATCH[method](a, b, preprocess=preprocess, max_length=max_length)
