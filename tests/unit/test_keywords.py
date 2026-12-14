import pytest

from aztext import AzTextTypeError, AzTextValueError, Keyword, extract_keywords


def test_basic_ranking():
    out = extract_keywords("apple banana apple cherry apple banana", max_results=2)
    assert out == [Keyword("apple", 3), Keyword("banana", 2)]
    assert out[0].word == "apple" and out[0].frequency == 3
    word, freq = out[1]
    assert (word, freq) == ("banana", 2)


def test_ties_broken_by_first_occurrence():
    assert extract_keywords("b a b a c", min_length=1, stopwords=()) == [
        ("b", 2),
        ("a", 2),
        ("c", 1),
    ]
    assert extract_keywords("c b a", min_length=1, stopwords=()) == [
        ("c", 1),
        ("b", 1),
        ("a", 1),
    ]


def test_default_stopwords():
    assert extract_keywords("the cat the dog the cat") == [("cat", 2), ("dog", 1)]
    assert extract_keywords("في البيت في الحديقة") == [("البيت", 1), ("الحديقة", 1)]


def test_custom_and_disabled_stopwords():
    assert extract_keywords("cat dog cat", stopwords=["cat"]) == [("dog", 1)]
    assert extract_keywords("the the cat", stopwords=()) == [("the", 2), ("cat", 1)]
    assert extract_keywords("The cat", stopwords=["THE"]) == [("cat", 1)]
    assert extract_keywords("The cat", stopwords=["the"], lowercase=False) == [
        ("The", 1),
        ("cat", 1),
    ]


def test_length_filters():
    assert extract_keywords("a b ab ab", stopwords=()) == [("ab", 2)]
    assert extract_keywords("a b ab ab", stopwords=(), min_length=1) == [
        ("ab", 2),
        ("a", 1),
        ("b", 1),
    ]
    assert extract_keywords("tiny enormous", max_length=4, stopwords=()) == [
        ("tiny", 1)
    ]


def test_result_limits():
    assert extract_keywords("aa bb", max_results=0) == []
    assert (
        len(extract_keywords(" ".join(f"w{i}" for i in range(30)), max_results=None))
        == 30
    )
    assert len(extract_keywords(" ".join(f"w{i}" for i in range(30)))) == 10


def test_arabic_folding():
    text = "السَّلَامُ عليكم السلام"
    assert extract_keywords(text) == [("السلام", 2), ("عليكم", 1)]
    unfolded = extract_keywords(text, fold_arabic=False)
    assert [k.frequency for k in unfolded] == [1, 1, 1]
    assert unfolded[0].word == "السَّلَامُ"


def test_arabic_stopword_with_diacritics_still_matches():
    assert extract_keywords("فِي البيت", stopwords=["في"]) == [("البيت", 1)]


def test_numbers():
    assert extract_keywords("42 42 apple 3.14") == [("apple", 1)]
    assert extract_keywords("42 42 apple 3.14", include_numbers=True) == [
        ("42", 2),
        ("apple", 1),
        ("3.14", 1),
    ]
    assert extract_keywords("٤٢ apple") == [("apple", 1)]
    assert extract_keywords("abc123 abc123") == [("abc123", 2)]


def test_case_handling():
    assert extract_keywords("Apple apple", lowercase=False) == [
        ("Apple", 1),
        ("apple", 1),
    ]
    assert extract_keywords("Apple apple") == [("apple", 2)]


def test_empty_inputs():
    assert extract_keywords("") == []
    assert extract_keywords("   ") == []
    assert extract_keywords("the and of") == []


def test_deterministic():
    text = "x y z x y x " * 5
    assert extract_keywords(text, min_length=1) == extract_keywords(text, min_length=1)


def test_validation():
    with pytest.raises(AzTextTypeError, match="bare"):
        extract_keywords("a", stopwords="the")  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        extract_keywords("a", stopwords=[1])  # type: ignore[list-item]
    with pytest.raises(AzTextValueError):
        extract_keywords("a", max_results=-1)
    with pytest.raises(AzTextValueError):
        extract_keywords("a", min_length=-1)
    with pytest.raises(AzTextValueError):
        extract_keywords("a", max_length=-1)
    with pytest.raises(AzTextTypeError):
        extract_keywords("a", max_results=True)  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        extract_keywords("a", lowercase=1)  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        extract_keywords("a", fold_arabic=None)  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        extract_keywords("a", include_numbers=0)  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        extract_keywords(None)  # type: ignore[arg-type]
