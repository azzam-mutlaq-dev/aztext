import pytest

from aztext import (
    AzTextTypeError,
    AzTextValueError,
    tokenize,
    whitespace_tokenize,
    word_tokenize,
)


def test_word_tokenize_basic():
    assert word_tokenize("Hello, world!") == ["Hello", "world"]
    assert word_tokenize("") == []
    assert word_tokenize("   ") == []
    assert word_tokenize("!!!") == []


def test_keep_punctuation():
    assert word_tokenize("Hello, world!", keep_punctuation=True) == [
        "Hello",
        ",",
        "world",
        "!",
    ]
    assert word_tokenize("a...b", keep_punctuation=True) == ["a", ".", ".", ".", "b"]


def test_contractions_and_hyphens():
    assert word_tokenize("don't stop") == ["don't", "stop"]
    assert word_tokenize("it’s") == ["it’s"]
    assert word_tokenize("state-of-the-art idea") == ["state-of-the-art", "idea"]
    assert word_tokenize("well- done") == ["well", "done"]
    assert word_tokenize("well- done", keep_punctuation=True) == ["well", "-", "done"]
    assert word_tokenize("'quoted'") == ["quoted"]
    assert word_tokenize("snake_case") == ["snake_case"]


def test_numbers():
    assert word_tokenize("3.14 and ٣٫١٤ and 1,000") == [
        "3.14",
        "and",
        "٣٫١٤",
        "and",
        "1",
        "000",
    ]
    assert word_tokenize("abc123") == ["abc123"]
    assert word_tokenize("1.2.3") == ["1.2.3"]
    assert word_tokenize("5.") == ["5"]


def test_arabic_with_diacritics_stays_whole(arabic_sample):
    assert word_tokenize(arabic_sample) == arabic_sample.split()
    assert word_tokenize("مــرحبا") == ["مــرحبا"]


def test_arabic_punctuation():
    assert word_tokenize("نعم، لا؛ ماذا؟") == ["نعم", "لا", "ماذا"]
    assert word_tokenize("نعم، لا؛ ماذا؟", keep_punctuation=True) == [
        "نعم",
        "،",
        "لا",
        "؛",
        "ماذا",
        "؟",
    ]


def test_mixed_language():
    assert word_tokenize("Hello مرحبا World") == ["Hello", "مرحبا", "World"]
    assert word_tokenize("Hello،مرحبا") == ["Hello", "مرحبا"]
    assert word_tokenize("AI الذكاء-الاصطناعي") == ["AI", "الذكاء-الاصطناعي"]


def test_emoji_and_symbols():
    assert word_tokenize("Hi 😀!") == ["Hi"]
    assert word_tokenize("Hi 😀!", keep_punctuation=True) == ["Hi", "😀", "!"]
    assert word_tokenize("❤️", keep_punctuation=True) == ["❤️"]
    assert word_tokenize("a+b", keep_punctuation=True) == ["a", "+", "b"]


def test_combining_marks_stay_with_word():
    assert word_tokenize("café au") == ["café", "au"]


def test_non_breaking_and_exotic_whitespace_separate_tokens():
    assert word_tokenize("a b c\td\ne") == ["a", "b", "c", "d", "e"]


def test_whitespace_tokenize():
    assert whitespace_tokenize("a\tb\n c  d") == ["a", "b", "c", "d"]
    assert whitespace_tokenize("Hello, world!") == ["Hello,", "world!"]
    assert whitespace_tokenize("") == []
    assert whitespace_tokenize("  \n ") == []
    assert whitespace_tokenize("a b") == ["a", "b"]


def test_tokenize_methods():
    assert tokenize("Hello, world!") == ["Hello", "world"]
    assert tokenize("Hello, world!", method="whitespace") == ["Hello,", "world!"]
    assert tokenize("Hi!", keep_punctuation=True) == ["Hi", "!"]


def test_tokenize_filters_and_order():
    assert tokenize("The Quick brown FOX", lowercase=True) == [
        "the",
        "quick",
        "brown",
        "fox",
    ]
    assert tokenize("The quick brown fox", min_length=4) == ["quick", "brown"]
    assert tokenize("The quick brown fox", max_length=3) == ["The", "fox"]
    assert tokenize("a bb ccc dddd", min_length=2, max_length=3) == ["bb", "ccc"]
    assert tokenize("a bb ccc", min_length=0) == ["a", "bb", "ccc"]
    assert tokenize("a bb ccc", predicate=lambda t: t != "bb") == ["a", "ccc"]
    # filters apply in the documented order: lowercase -> length -> predicate
    assert tokenize("AB cd", lowercase=True, predicate=lambda t: t == "ab") == ["ab"]


def test_tokenize_validation():
    with pytest.raises(AzTextValueError, match="keep_punctuation"):
        tokenize("a b", method="whitespace", keep_punctuation=True)
    with pytest.raises(AzTextValueError, match="method"):
        tokenize("a", method="regex")  # type: ignore[arg-type]
    with pytest.raises(AzTextValueError):
        tokenize("a", min_length=-1)
    with pytest.raises(AzTextValueError):
        tokenize("a", max_length=-1)
    with pytest.raises(AzTextTypeError):
        tokenize("a", min_length="1")  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        tokenize("a", max_length=1.5)  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError, match="predicate"):
        tokenize("a", predicate="x")  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        tokenize("a", lowercase=1)  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        tokenize("a", keep_punctuation="no")  # type: ignore[arg-type]


@pytest.mark.parametrize("func", [tokenize, word_tokenize, whitespace_tokenize])
@pytest.mark.parametrize("bad", [None, b"a b", 1, ["a"]])
def test_invalid_text_type(func, bad):
    with pytest.raises(AzTextTypeError):
        func(bad)


def test_word_tokenize_flag_type():
    with pytest.raises(AzTextTypeError):
        word_tokenize("a", keep_punctuation=1)  # type: ignore[arg-type]


def test_stray_combining_mark_is_not_a_word():
    # Found by Hypothesis: a mark after punctuation used to become a word token.
    assert word_tokenize(":\u0300") == []
    assert word_tokenize(":\u0300", keep_punctuation=True) == [":\u0300"]
    assert word_tokenize("\u0301", keep_punctuation=True) == ["\u0301"]
    assert word_tokenize("\u0301") == []
