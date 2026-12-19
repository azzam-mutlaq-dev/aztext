import math

import pytest

from aztext import (
    SIMILARITY_METHODS,
    AzTextTypeError,
    AzTextValueError,
    cosine_similarity,
    jaccard_similarity,
    levenshtein_similarity,
    normalize_arabic,
    sequence_similarity,
    similarity,
    word_overlap,
)

A = "الذكاء الاصطناعي"
B = "الذكاء الاصطناعي الحديث"


def test_spec_example_values():
    assert similarity(A, B) == pytest.approx(1 - 7 / 23)
    assert similarity(A, B, method="levenshtein") == levenshtein_similarity(A, B)
    assert jaccard_similarity(A, B) == pytest.approx(2 / 3)
    assert cosine_similarity(A, B) == pytest.approx(2 / math.sqrt(6))
    assert word_overlap(A, B) == 1.0
    assert sequence_similarity(A, B) == pytest.approx(2 * 16 / 39)


def test_dispatch_matches_named_functions():
    funcs = {
        "levenshtein": levenshtein_similarity,
        "jaccard": jaccard_similarity,
        "cosine": cosine_similarity,
        "sequence": sequence_similarity,
        "overlap": word_overlap,
    }
    assert set(funcs) == set(SIMILARITY_METHODS)
    for name, func in funcs.items():
        assert similarity(A, B, method=name) == func(A, B)


@pytest.mark.parametrize("method", SIMILARITY_METHODS)
def test_degenerate_cases(method):
    assert similarity("", "", method=method) == 1.0
    assert similarity("", "abc", method=method) == 0.0
    assert similarity("abc", "", method=method) == 0.0
    # whitespace-only: no tokens (token methods) vs. three code points (char methods)
    expected = 1.0 if method in ("jaccard", "cosine", "overlap") else 0.0
    assert similarity("   ", "", method=method) == expected
    assert similarity("same words here", "same words here", method=method) == 1.0
    assert similarity("abc", "xyz", method=method) == 0.0
    assert similarity("مرحبا", "مرحبا", method=method) == 1.0


@pytest.mark.parametrize("method", SIMILARITY_METHODS)
def test_scores_in_unit_interval(method):
    for a, b in [(A, B), ("a b c", "c d e"), ("😀", "😀😀"), ("x", "xx yy")]:
        assert 0.0 <= similarity(a, b, method=method) <= 1.0


def test_default_is_exact_comparison_without_hidden_normalization():
    assert similarity("Hello", "hello") < 1.0
    assert similarity("مَرْحَبًا", "مرحبا") < 1.0
    assert jaccard_similarity("Hello, world", "hello world") == pytest.approx(1 / 3)


def test_preprocess_applies_to_both_inputs():
    assert similarity("Hello", "hello", preprocess=str.lower) == 1.0
    assert similarity("مَرْحَبًا", "مرحبا", preprocess=normalize_arabic) == 1.0
    assert (
        jaccard_similarity("Hello, world", "hello world", preprocess=str.lower) == 1.0
    )
    assert word_overlap("A b", "a B", preprocess=str.lower) == 1.0
    assert cosine_similarity("A a", "a A", preprocess=str.lower) == 1.0
    assert sequence_similarity("ABC", "abc", preprocess=str.lower) == 1.0


def test_punctuation_ignored_by_token_methods_only():
    assert jaccard_similarity("a, b!", "a b") == 1.0
    assert cosine_similarity("a, b!", "a b") == 1.0
    assert word_overlap("a, b!", "a b") == 1.0
    assert levenshtein_similarity("a, b!", "a b") < 1.0


def test_lexical_not_semantic():
    assert similarity("car", "automobile", method="jaccard") == 0.0
    assert similarity("bank", "bank", method="jaccard") == 1.0


def test_max_length_guard():
    similarity("abc", "abd", max_length=3)
    with pytest.raises(AzTextValueError, match="exceeds max_length=2"):
        similarity("abc", "ab", max_length=2)
    with pytest.raises(AzTextValueError):
        similarity("ab", "abc", max_length=2, method="jaccard")
    # guard is applied after preprocessing
    similarity("a" * 10, "b", max_length=1, preprocess=lambda s: s[:1])
    with pytest.raises(AzTextValueError):
        similarity("a", "b", max_length=-1)


@pytest.mark.parametrize("method", ["levenshtein", "sequence"])
def test_quadratic_similarity_limit_remains_optional_for_compatibility(method):
    long_input = "x" * 1_025
    assert similarity(long_input, "", method=method) == 0.0
    assert similarity(long_input, "", method=method, max_length=None) == 0.0
    with pytest.raises(AzTextValueError, match="exceeds max_length=1024"):
        similarity(long_input, "", method=method, max_length=1_024)


def test_validation():
    with pytest.raises(AzTextValueError, match="method must be one of"):
        similarity("a", "b", method="semantic")  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        similarity("a", None)  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        similarity(b"a", "a")  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError, match="preprocess"):
        similarity("a", "b", preprocess="lower")  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError, match=r"preprocess\(a\)"):
        similarity("a", "b", preprocess=lambda s: 1)  # type: ignore[arg-type,return-value]
    with pytest.raises(AzTextTypeError):
        similarity("a", "b", max_length="3")  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        similarity("a", "b", "levenshtein")  # type: ignore[misc]


def test_symmetry_of_symmetric_methods():
    for method in ("levenshtein", "jaccard", "cosine", "overlap"):
        assert similarity(A, B, method=method) == similarity(B, A, method=method)
