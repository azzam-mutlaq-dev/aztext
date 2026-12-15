import pytest

from aztext import AzTextTypeError, AzTextValueError, normalize_english


def test_default():
    assert normalize_english("  Hello,   WORLD!  ") == "hello, world!"


def test_preserve_case():
    assert normalize_english("Hello, WORLD!", lowercase=False) == "Hello, WORLD!"


def test_whitespace_options():
    assert normalize_english("A  B\n\tC") == "a b c"
    assert normalize_english("A  B", normalize_whitespace=False) == "a  b"
    assert normalize_english("a b") == "a b"
    assert normalize_english("   \n ") == ""


def test_punctuation_modes():
    raw = "Hello, World! Don't."
    assert normalize_english(raw) == "hello, world! don't."
    assert normalize_english(raw, punctuation="remove") == "hello world dont"
    assert normalize_english(raw, punctuation="space") == "hello world don t"
    assert normalize_english("a,b", punctuation="remove") == "ab"
    assert normalize_english("a,b", punctuation="space") == "a b"


def test_punctuation_option_is_script_independent():
    assert normalize_english("مرحبا، يا عالم", punctuation="remove") == "مرحبا يا عالم"


def test_special_characters():
    raw = "Price: $5 + 3 = 8 😀"
    assert normalize_english(raw, remove_special_characters=True) == "price: 5 3 8"
    assert normalize_english(raw) == "price: $5 + 3 = 8 😀"


def test_nfc_and_nfd_are_not_implicitly_normalized():
    nfc = "é"
    nfd = "e\u0301"
    assert normalize_english(nfc) == nfc
    assert normalize_english(nfd) == nfd
    assert normalize_english(nfc) != normalize_english(nfd)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("😀", ""),
        ("❤️", "️"),  # U+FE0F is a mark, not a symbol, so it is retained.
        ("👩🏽‍💻", "‍"),  # Symbols (emoji and skin tone) are deleted; ZWJ is retained.
    ],
)
def test_remove_special_characters_deletes_symbol_codepoints_only(text, expected):
    assert normalize_english(text, remove_special_characters=True) == expected


def test_default_stopwords():
    assert normalize_english("The cat and the hat", remove_stopwords=True) == "cat hat"
    assert normalize_english("The cat, the hat.", remove_stopwords=True) == "cat, hat."
    assert normalize_english("THE Cat", remove_stopwords=True, lowercase=False) == "Cat"


def test_custom_stopwords():
    out = normalize_english(
        "The cat and the hat", remove_stopwords=True, stopwords=["CAT"]
    )
    assert out == "the and the hat"
    assert (
        normalize_english("the cat", remove_stopwords=True, stopwords=()) == "the cat"
    )


def test_stopwords_ignored_unless_enabled():
    assert normalize_english("the cat") == "the cat"
    assert normalize_english("the cat", stopwords=["the"]) == "the cat"


def test_stopword_matching_is_whole_word_only():
    assert (
        normalize_english("theory of others", remove_stopwords=True) == "theory others"
    )


def test_stopword_matching_keeps_combining_marks_attached_to_words():
    text = "the\u0301 cat"
    result = normalize_english(text, remove_stopwords=True, stopwords=["the"])
    assert result == text
    assert (
        normalize_english("the\u0301 cat", remove_stopwords=True, stopwords=["cat"])
        == "the\u0301"
    )


def test_apostrophe_words_not_split_for_stopwords():
    assert (
        normalize_english("don't stop", remove_stopwords=True, stopwords=["don"])
        == "don't stop"
    )


def test_arabic_text_is_untouched():
    assert normalize_english("مرحبا Hello") == "مرحبا hello"
    assert normalize_english("السَّلَامُ") == "السَّلَامُ"


def test_input_unchanged_and_type():
    raw = "ABC"
    out = normalize_english(raw)
    assert raw == "ABC" and type(out) is str


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"punctuation": "remove", "remove_special_characters": True},
        {"punctuation": "space", "remove_stopwords": True},
    ],
)
def test_idempotent_on_sample(kwargs):
    raw = "  The Quick, brown fox! Don't jump over $5 😀 the lazy dog.  "
    once = normalize_english(raw, **kwargs)
    assert normalize_english(once, **kwargs) == once


def test_errors():
    with pytest.raises(AzTextTypeError):
        normalize_english(None)  # type: ignore[arg-type]
    with pytest.raises(AzTextValueError):
        normalize_english("x", punctuation="strip")  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        normalize_english("x", lowercase="yes")  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        normalize_english("x", remove_stopwords=1)  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        normalize_english("x", remove_special_characters=None)  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError):
        normalize_english("x", normalize_whitespace=0)  # type: ignore[arg-type]
    with pytest.raises(AzTextTypeError, match="bare"):
        normalize_english("x", remove_stopwords=True, stopwords="the")  # type: ignore[arg-type]
