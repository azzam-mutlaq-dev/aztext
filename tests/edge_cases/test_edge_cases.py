"""Edge cases applied uniformly to every public text function."""

from __future__ import annotations

import pytest

from aztext import (
    AzTextTypeError,
    TextPipeline,
    analyze_text,
    clean_text,
    extract_keywords,
    normalize_arabic,
    normalize_english,
    similarity,
    tokenize,
    whitespace_tokenize,
    word_tokenize,
)

UNARY = [
    normalize_arabic,
    normalize_english,
    clean_text,
    tokenize,
    word_tokenize,
    whitespace_tokenize,
    analyze_text,
    extract_keywords,
    TextPipeline().process,
]
UNARY_IDS = [getattr(f, "__name__", "pipeline") for f in UNARY]

RLM = chr(0x200F)  # built with chr() to avoid bidi control characters in source
LRM = chr(0x200E)

INPUTS = {
    "empty": "",
    "space": " ",
    "whitespace_mix": " \t\r\n   ",
    "single_latin": "a",
    "single_arabic": "م",
    "single_mark": "َ",
    "arabic_only": "السَّلَامُ عَلَيْكُمْ وَرَحْمَةُ اللَّهِ",
    "english_only": "The quick brown fox jumps over the lazy dog.",
    "mixed": "Hello مَرْحَبًا World ١٢٣ 123",
    "tatweel": "مــــــرحبا",
    "arabic_punctuation": "نعم، لا؛ ماذا؟ ٪ ۔",
    "emoji": "😀😀 hi 👨‍👩‍👧 ❤️",
    "symbols": "© ™ € ∑ ≠ ← ✓",
    "combining": "é̂̃ à",
    "numerals": "0123 ٠١٢٣ ۰۱۲۳ 3.14 ٣٫١٤",
    "repeated": "go go go go go",
    "html_like": "<p class='x'>Hi <b>there</b></p><!-- c --><br/>",
    "urls": "see https://example.com/a?b=c and www.x.org, ftp://h/p.",
    "emails": "mail bob@example.com, أحمد@مثال.كوم",
    "controls": "a\x00b\x1fc\x7f",
    "newlines": "a\r\nb\rc\n\n\nd e",
    "rtl_marks": RLM + "مرحبا" + LRM + " hello" + RLM,
    "lone_noncharacter": "￾￿",
    "astral": "𝔘𝔫𝔦𝔠𝔬𝔡𝔢 𠜎",
    "very_long_latin": "word " * 40_000,
    "very_long_arabic": "كلمة " * 40_000,
    "very_long_no_spaces": "a" * 200_000,
}


@pytest.mark.parametrize("func", UNARY, ids=UNARY_IDS)
@pytest.mark.parametrize("name", INPUTS)
def test_every_function_handles_every_input(func, name):
    text = INPUTS[name]
    first = func(text)
    assert first is not None
    assert func(text) == first  # deterministic
    assert text == INPUTS[name]  # input untouched


@pytest.mark.parametrize("name", INPUTS)
def test_similarity_handles_every_input_pair_with_itself_and_empty(name):
    text = INPUTS[name]
    if len(text) > 5_000:
        methods = ("jaccard", "cosine", "overlap")  # quadratic methods skipped here
    else:
        methods = ("levenshtein", "jaccard", "cosine", "sequence", "overlap")
    for method in methods:
        assert similarity(text, text, method=method) == 1.0
        assert 0.0 <= similarity(text, "", method=method) <= 1.0


def test_similarity_long_inputs_with_cheap_methods():
    a = "word " * 100_000
    b = "word other " * 50_000
    for method in ("jaccard", "cosine", "overlap"):
        assert 0.0 <= similarity(a, b, method=method) <= 1.0


@pytest.mark.parametrize(
    "bad",
    [None, b"bytes", bytearray(b"x"), 1, 1.5, True, ["a"], ("a",), {"a"}, object()],
)
@pytest.mark.parametrize("func", UNARY, ids=UNARY_IDS)
def test_invalid_types_raise_type_error(func, bad):
    with pytest.raises(TypeError):
        func(bad)


@pytest.mark.parametrize("bad", [None, b"x", 1, ["a"]])
@pytest.mark.parametrize("position", [0, 1])
def test_similarity_invalid_types(bad, position):
    args = ["a", "a"]
    args[position] = bad
    with pytest.raises(AzTextTypeError):
        similarity(*args)


def test_single_character_results():
    assert normalize_arabic("م") == "م"
    assert normalize_arabic("َ") == ""
    assert clean_text(" a ") == "a"
    assert tokenize("a") == ["a"]
    assert analyze_text("a").vocabulary_diversity == 1.0
    assert similarity("a", "b") == 0.0


def test_repeated_words_statistics():
    s = analyze_text("go go go go go")
    assert s.word_count == 5 and s.unique_word_count == 1
    assert s.vocabulary_diversity == 0.2
    assert extract_keywords("go go go go go") == [("go", 5)]


def test_string_subclass_is_accepted_and_returns_plain_str():
    class S(str):
        pass

    assert normalize_english(S("ABC")) == "abc"
    assert type(normalize_english(S("ABC"))) is str


def test_text_with_unpaired_surrogate_does_not_crash_library():
    lone = "a\ud800b"
    assert normalize_arabic(lone) == lone
    assert clean_text(lone) == lone
    assert tokenize(lone) == ["a", "b"] or tokenize(lone) == ["a\ud800b"]
