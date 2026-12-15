"""Pure similarity algorithms on sequences, sets and count vectors.

All functions here are deterministic and side-effect free.  They return values
in the closed interval ``[0.0, 1.0]`` (distances excepted) and define the
degenerate cases explicitly:

* both inputs empty  -> ``1.0`` (two empty inputs are identical)
* exactly one empty  -> ``0.0``

**Lexical, not semantic.**  These measure overlap of characters or tokens.
``"car"`` and ``"automobile"`` score ``0`` although they mean the same thing, and
``"bank"`` (river) and ``"bank"`` (money) score ``1``.  Do not use these scores as
evidence of equal meaning.

Complexity (``m``, ``n`` are input lengths):

========================  ==================  ==========
Function                  Time                Extra space
========================  ==================  ==========
``levenshtein_distance``  O(m n)              O(min(m, n))
``levenshtein_similarity`` O(m n)             O(min(m, n))
``jaccard_similarity``    O(m + n)            O(m + n)
``cosine_similarity``     O(m + n)            O(m + n)
``overlap_coefficient``   O(m + n)            O(m + n)
``sequence_similarity``   O(m n) worst case   O(m + n)
========================  ==================  ==========
"""

from __future__ import annotations

import math
from collections import Counter
from collections.abc import Hashable, Iterable, Mapping, Sequence
from difflib import SequenceMatcher
from typing import TypeVar

from aztext.exceptions import AzTextTypeError, AzTextValueError

_H = TypeVar("_H", bound=Hashable)


def levenshtein_distance(a: Sequence[_H], b: Sequence[_H]) -> int:
    """Return the Levenshtein edit distance between two sequences.

    The minimum number of single-element insertions, deletions and substitutions
    (each cost 1) turning ``a`` into ``b``.  Strings are compared by code point.
    Uses a rolling-row dynamic program (O(min(m, n)) memory) after trimming the
    common prefix and suffix.

    Example:
        >>> levenshtein_distance("kitten", "sitting")
        3
    """
    # Trim common prefix/suffix by index; slicing can copy the longer input.
    start_a = start_b = 0
    end_a, end_b = len(a), len(b)
    while start_a < end_a and start_b < end_b and a[start_a] == b[start_b]:
        start_a += 1
        start_b += 1
    while end_a > start_a and end_b > start_b and a[end_a - 1] == b[end_b - 1]:
        end_a -= 1
        end_b -= 1
    len_a, len_b = end_a - start_a, end_b - start_b
    if len_a < len_b:  # keep the shorter sequence as the row
        a, b = b, a
        start_a, start_b = start_b, start_a
        end_a, end_b = end_b, end_a
        len_a, len_b = len_b, len_a
    if len_b == 0:
        return len_a

    previous = list(range(len_b + 1))
    for i in range(len_a):
        item_a = a[start_a + i]
        current = [i]
        current[0] = i + 1
        for j in range(len_b):
            item_b = b[start_b + j]
            cost = 0 if item_a == item_b else 1
            current.append(
                min(
                    previous[j + 1] + 1,
                    current[j] + 1,
                    previous[j] + cost,
                )
            )
        previous = current
    return previous[-1]


def levenshtein_similarity(a: Sequence[_H], b: Sequence[_H]) -> float:
    """Return ``1 - distance / max(len(a), len(b))`` (``1.0`` for two empties).

    Example:
        >>> levenshtein_similarity("kitten", "sitting")
        0.5714285714285714
    """
    longest = max(len(a), len(b))
    if longest == 0:
        return 1.0
    return 1.0 - levenshtein_distance(a, b) / longest


def jaccard_similarity(a: Iterable[_H], b: Iterable[_H]) -> float:
    """Return ``|A intersect B| / |A union B|`` over the **sets** of items.

    Duplicates are ignored.

    Example:
        >>> jaccard_similarity(["a", "b"], ["b", "c"])
        0.3333333333333333
    """
    set_a, set_b = set(a), set(b)
    union = len(set_a | set_b)
    if union == 0:
        return 1.0
    return len(set_a & set_b) / union


def overlap_coefficient(a: Iterable[_H], b: Iterable[_H]) -> float:
    """Return ``|A intersect B| / min(|A|, |B|)`` over the **sets** of items.

    Equals ``1.0`` whenever one set is a subset of the other (so it rewards
    containment, unlike Jaccard).  Exactly one empty set gives ``0.0``.

    Example:
        >>> overlap_coefficient(["a", "b"], ["a", "b", "c"])
        1.0
    """
    set_a, set_b = set(a), set(b)
    if not set_a and not set_b:
        return 1.0
    if not set_a or not set_b:
        return 0.0
    return len(set_a & set_b) / min(len(set_a), len(set_b))


def cosine_similarity(a: Iterable[_H], b: Iterable[_H]) -> float:
    """Return the cosine of the angle between term-frequency vectors.

    Items are counted (duplicates matter).  With ``dot = Σ a_t·b_t``,
    ``cos = dot / sqrt(Σ a_t² · Σ b_t²)``; the result is clamped to ``[0, 1]`` to
    absorb floating-point rounding.

    Example:
        >>> round(cosine_similarity(["a", "b"], ["a", "b", "c"]), 4)
        0.8165
    """
    return cosine_from_counts(Counter(a), Counter(b))


def cosine_from_counts(a: Mapping[_H, int], b: Mapping[_H, int]) -> float:
    """Cosine similarity of mappings whose values are non-negative integers."""
    for counts in (a, b):
        for count in counts.values():
            if not isinstance(count, int) or isinstance(count, bool):
                raise AzTextTypeError("count values must be integers")
            if count < 0:
                raise AzTextValueError("count values must be non-negative")
    norm_a = sum(v * v for v in a.values())
    norm_b = sum(v * v for v in b.values())
    if norm_a == 0 and norm_b == 0:
        return 1.0
    if norm_a == 0 or norm_b == 0:
        return 0.0
    small, large = (a, b) if len(a) <= len(b) else (b, a)
    dot = sum(count * large.get(item, 0) for item, count in small.items())
    return min(1.0, dot / math.sqrt(norm_a * norm_b))


def sequence_similarity(a: Sequence[_H], b: Sequence[_H]) -> float:
    """Return ``2·M / (len(a) + len(b))`` using :class:`difflib.SequenceMatcher`.

    ``M`` is the number of elements in the matching blocks found by the
    Ratcliff/Obershelp-style "longest contiguous matching block, then recurse"
    strategy of ``difflib`` (with ``autojunk`` disabled so results do not depend
    on a length heuristic).  Unlike Levenshtein it is **not guaranteed to be
    symmetric**: ``f(a, b)`` may differ slightly from ``f(b, a)``.

    Example:
        >>> sequence_similarity("abcd", "bcde")
        0.75
    """
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b, autojunk=False).ratio()
