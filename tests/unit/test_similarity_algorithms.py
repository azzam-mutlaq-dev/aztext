import math

import pytest

from aztext.similarity import algorithms as alg


@pytest.mark.parametrize(
    ("a", "b", "dist"),
    [
        ("kitten", "sitting", 3),
        ("flaw", "lawn", 2),
        ("", "abc", 3),
        ("abc", "", 3),
        ("", "", 0),
        ("same", "same", 0),
        ("a", "b", 1),
        ("abcdef", "abcxef", 1),
        ("abc", "xabcx", 2),
        ("مرحبا", "مرحبًا", 1),
        ("ab", "ba", 2),
        ("😀a", "a😀", 2),
    ],
)
def test_levenshtein_distance_known_values(a, b, dist):
    assert alg.levenshtein_distance(a, b) == dist
    assert alg.levenshtein_distance(b, a) == dist


def test_levenshtein_on_lists():
    assert alg.levenshtein_distance(["a", "b"], ["a", "c"]) == 1
    assert alg.levenshtein_distance([], ["a"]) == 1
    assert alg.levenshtein_distance(("x", "y"), ("x", "y")) == 0


def test_levenshtein_does_not_slice_input_sequences():
    class NoSliceSequence:
        def __init__(self, value):
            self.value = value

        def __len__(self):
            return len(self.value)

        def __getitem__(self, index):
            if isinstance(index, slice):
                raise AssertionError("Levenshtein must not copy input slices")
            return self.value[index]

    assert (
        alg.levenshtein_distance(
            NoSliceSequence("prefix-a"), NoSliceSequence("prefix-b")
        )
        == 1
    )


def test_levenshtein_similarity_values():
    assert alg.levenshtein_similarity("kitten", "sitting") == pytest.approx(1 - 3 / 7)
    assert alg.levenshtein_similarity("", "") == 1.0
    assert alg.levenshtein_similarity("", "a") == 0.0
    assert alg.levenshtein_similarity("a", "") == 0.0
    assert alg.levenshtein_similarity("abc", "xyz") == 0.0
    assert alg.levenshtein_similarity("abc", "abc") == 1.0
    assert alg.levenshtein_similarity("ab", "abcd") == 0.5


def test_jaccard():
    assert alg.jaccard_similarity(["a", "b"], ["b", "c"]) == pytest.approx(1 / 3)
    assert alg.jaccard_similarity([], []) == 1.0
    assert alg.jaccard_similarity([], ["a"]) == 0.0
    assert alg.jaccard_similarity(["a", "a", "b"], ["a", "b"]) == 1.0
    assert alg.jaccard_similarity(["a"], ["b"]) == 0.0
    assert alg.jaccard_similarity(iter(["a"]), iter(["a"])) == 1.0


def test_overlap_coefficient():
    assert alg.overlap_coefficient(["a", "b"], ["a", "b", "c"]) == 1.0
    assert alg.overlap_coefficient(["a", "b"], ["b", "c"]) == 0.5
    assert alg.overlap_coefficient([], []) == 1.0
    assert alg.overlap_coefficient([], ["a"]) == 0.0
    assert alg.overlap_coefficient(["a"], []) == 0.0
    assert alg.overlap_coefficient(["a"], ["b"]) == 0.0


def test_cosine():
    assert alg.cosine_similarity(["a", "b"], ["a", "b", "c"]) == pytest.approx(
        2 / math.sqrt(6)
    )
    assert alg.cosine_similarity(["a", "a", "b"], ["a", "b"]) == pytest.approx(
        3 / math.sqrt(10)
    )
    assert alg.cosine_similarity(["a", "b"], ["a", "b"]) == 1.0
    assert alg.cosine_similarity(["a"], ["b"]) == 0.0
    assert alg.cosine_similarity([], []) == 1.0
    assert alg.cosine_similarity([], ["a"]) == 0.0
    assert alg.cosine_similarity(["a"], []) == 0.0


def test_cosine_from_counts_and_never_exceeds_one():
    big = {"x": 10**9, "y": 3 * 10**9}
    assert alg.cosine_from_counts(big, dict(big)) <= 1.0
    assert alg.cosine_from_counts({"a": 1}, {"a": 2}) == pytest.approx(1.0)
    assert alg.cosine_from_counts({}, {}) == 1.0
    assert alg.cosine_from_counts({"a": 1}, {}) == 0.0


@pytest.mark.parametrize(
    ("counts", "error"),
    [({"x": -1}, ValueError), ({"x": 1.5}, TypeError), ({"x": True}, TypeError)],
)
def test_cosine_from_counts_rejects_invalid_counts(counts, error):
    with pytest.raises(error):
        alg.cosine_from_counts(counts, {"x": 1})


def test_sequence_similarity():
    assert alg.sequence_similarity("abcd", "bcde") == 0.75
    assert alg.sequence_similarity("", "") == 1.0
    assert alg.sequence_similarity("", "a") == 0.0
    assert alg.sequence_similarity("a", "") == 0.0
    assert alg.sequence_similarity("abc", "abc") == 1.0
    assert alg.sequence_similarity("abc", "xyz") == 0.0
    assert alg.sequence_similarity(["a", "b"], ["a", "b", "c"]) == pytest.approx(0.8)


def test_sequence_similarity_documented_asymmetry():
    # Same pair as in the difflib documentation.
    assert alg.sequence_similarity("tide", "diet") == 0.25
    assert alg.sequence_similarity("diet", "tide") == 0.5


def test_sequence_similarity_not_affected_by_autojunk():
    a = "x" * 300 + "needle" + "x" * 300
    b = "y" * 5 + "needle" + "y" * 5
    # autojunk would treat the popular 'x' as junk for len >= 200; we disabled it
    expected = 2 * 6 / (len(a) + len(b))
    assert alg.sequence_similarity(a, b) == pytest.approx(expected)


def test_levenshtein_matches_naive_reference():
    def naive(a, b):
        d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
        for i in range(len(a) + 1):
            d[i][0] = i
        for j in range(len(b) + 1):
            d[0][j] = j
        for i in range(1, len(a) + 1):
            for j in range(1, len(b) + 1):
                d[i][j] = min(
                    d[i - 1][j] + 1,
                    d[i][j - 1] + 1,
                    d[i - 1][j - 1] + (a[i - 1] != b[j - 1]),
                )
        return d[-1][-1]

    samples = ["", "a", "ab", "abc", "abcabc", "cabcab", "مرحبا", "xxabcxx", "abxcdy"]
    for a in samples:
        for b in samples:
            assert alg.levenshtein_distance(a, b) == naive(a, b), (a, b)
