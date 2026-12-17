"""Property-based tests (Hypothesis) for the documented invariants."""

from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from aztext import (
    SIMILARITY_METHODS,
    TextPipeline,
    analyze_text,
    clean_text,
    extract_keywords,
    levenshtein_distance,
    normalize_arabic,
    normalize_english,
    similarity,
    tokenize,
    whitespace_tokenize,
    word_tokenize,
)

ARABIC_ALPHABET = "ابتثجحخدذرزسشصضطظعغفقكلمنهويىةءآأإؤئٱًٌٍَُِّْٰٕٓٔـ،؛؟٪٫٬۔ی٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹"
mixed_text = st.text(
    alphabet=st.one_of(
        st.sampled_from(ARABIC_ALPHABET),
        st.sampled_from("abcXYZ 019.,!?-'\n\t<>/@:é́😀$"),
        st.characters(blacklist_categories=("Cs",)),
    ),
    max_size=80,
)
any_text = st.text(max_size=120)

bool_ = st.booleans()


@given(
    text=mixed_text,
    d=bool_,
    t=bool_,
    alef=bool_,
    maksura=bool_,
    yeh=bool_,
    teh=bool_,
    punct=st.sampled_from(["keep", "remove", "latin"]),
    digits=st.sampled_from(["keep", "western"]),
)
def test_normalize_arabic_idempotent_deterministic_and_str(
    text, d, t, alef, maksura, yeh, teh, punct, digits
):
    kwargs = dict(
        remove_diacritics=d,
        remove_tatweel=t,
        normalize_alef=alef,
        normalize_alef_maksura=maksura,
        normalize_yeh=yeh,
        normalize_teh_marbuta=teh,
        punctuation=punct,
        digits=digits,
    )
    once = normalize_arabic(text, **kwargs)
    assert type(once) is str
    assert normalize_arabic(text, **kwargs) == once
    assert normalize_arabic(once, **kwargs) == once


@given(
    st.text(alphabet=st.characters(max_codepoint=0x05FF, blacklist_categories=("Cs",)))
)
def test_normalize_arabic_is_identity_below_the_arabic_block(text):
    assert (
        normalize_arabic(
            text,
            normalize_alef=True,
            normalize_alef_maksura=True,
            normalize_yeh=True,
            normalize_teh_marbuta=True,
            punctuation="latin",
            digits="western",
        )
        == text
    )


@given(mixed_text)
def test_normalize_arabic_never_lengthens(text):
    assert len(normalize_arabic(text, normalize_alef=True)) <= len(text)


@given(mixed_text)
def test_normalize_english_idempotent(text):
    for kwargs in (
        {},
        {"lowercase": False},
        {"punctuation": "remove", "remove_special_characters": True},
        {"punctuation": "space"},
    ):
        once = normalize_english(text, **kwargs)
        assert normalize_english(once, **kwargs) == once


@given(mixed_text)
def test_normalize_english_output_has_no_whitespace_runs(text):
    out = normalize_english(text)
    assert "  " not in out
    assert out == out.strip()


@given(any_text)
def test_clean_text_idempotent_default(text):
    once = clean_text(text)
    assert clean_text(once) == once
    assert "\r" not in once
    assert "\n\n\n" not in once


@given(any_text)
def test_clean_text_html_urls_emails_idempotent_individually(text):
    for kwargs in (
        {"remove_html_tags": True},
        {"remove_urls": True},
        {"remove_emails": True},
        {"remove_punctuation": True},
    ):
        once = clean_text(text, **kwargs)
        assert clean_text(once, **kwargs) == once


@given(any_text)
def test_clean_text_never_adds_non_whitespace_characters(text):
    out = clean_text(
        text,
        remove_urls=True,
        remove_emails=True,
        remove_html_tags=True,
        remove_punctuation=True,
        remove_numbers=True,
    )
    assert set(out) - set(text) <= {" ", "\n"}


@given(any_text)
def test_whitespace_tokenize_matches_split(text):
    assert whitespace_tokenize(text) == text.split()


@given(any_text)
def test_word_tokens_are_ordered_substrings_without_whitespace(text):
    pos = 0
    for token in word_tokenize(text, keep_punctuation=True):
        assert token
        assert not any(ch.isspace() for ch in token)
        found = text.find(token, pos)
        assert found >= 0
        pos = found + len(token)


@given(any_text)
def test_keep_punctuation_is_a_superset_of_default_tokens(text):
    plain = word_tokenize(text)
    with_punct = word_tokenize(text, keep_punctuation=True)
    iterator = iter(with_punct)
    assert all(token in iterator for token in plain)  # ordered subsequence


@given(any_text, st.integers(0, 6), st.integers(0, 6))
def test_tokenize_length_filters(text, lo, hi):
    for token in tokenize(text, min_length=lo, max_length=hi):
        assert lo <= len(token) <= hi


@given(mixed_text)
def test_statistics_are_internally_consistent(text):
    s = analyze_text(text)
    tokens = word_tokenize(text)
    assert s.char_count == len(text)
    assert 0 <= s.non_whitespace_char_count <= s.char_count
    assert s.word_count == len(tokens)
    assert sum(s.frequency_distribution.values()) == s.word_count
    assert s.unique_word_count == len(s.frequency_distribution) <= s.word_count
    assert 0.0 <= s.vocabulary_diversity <= 1.0
    assert (s.word_count == 0) == (s.average_token_length == 0.0)
    assert s.sentence_count >= 0 and s.paragraph_count >= 0
    if s.word_count:
        assert s.sentence_count >= 1 and s.paragraph_count >= 1
        counts = list(s.frequency_distribution.values())
        assert counts == sorted(counts, reverse=True)
    assert analyze_text(text) == s


@given(mixed_text)
def test_keywords_are_sorted_and_consistent(text):
    result = extract_keywords(text, max_results=None, min_length=0, stopwords=())
    counts = [k.frequency for k in result]
    assert counts == sorted(counts, reverse=True)
    assert len({k.word for k in result}) == len(result)
    assert sum(counts) <= len(word_tokenize(text))
    assert result == extract_keywords(
        text, max_results=None, min_length=0, stopwords=()
    )
    assert extract_keywords(text, max_results=3) == result_head(text)


def result_head(text):
    return extract_keywords(text, max_results=None)[:3]


@given(any_text, any_text, st.sampled_from(SIMILARITY_METHODS))
def test_similarity_bounds_and_identity(a, b, method):
    score = similarity(a, b, method=method)
    assert 0.0 <= score <= 1.0
    assert similarity(a, a, method=method) == 1.0


@given(
    any_text, any_text, st.sampled_from(["levenshtein", "jaccard", "cosine", "overlap"])
)
def test_symmetric_methods_are_symmetric(a, b, method):
    assert similarity(a, b, method=method) == similarity(b, a, method=method)


@given(st.text(max_size=25), st.text(max_size=25), st.text(max_size=25))
def test_levenshtein_is_a_metric(a, b, c):
    d = levenshtein_distance
    assert d(a, a) == 0
    assert (d(a, b) == 0) == (a == b)
    assert d(a, b) == d(b, a)
    assert d(a, b) <= max(len(a), len(b))
    assert d(a, b) >= abs(len(a) - len(b))
    assert d(a, c) <= d(a, b) + d(b, c)


@given(
    st.text(alphabet="abc", min_size=1, max_size=25),
    st.text(alphabet="xyz", min_size=1, max_size=25),
)
def test_disjoint_equal_length_strings_have_zero_character_similarity(a, b):
    size = min(len(a), len(b))
    a, b = a[:size], b[:size]
    assert len(a) == len(b) > 0
    assert set(a).isdisjoint(b)
    assert similarity(a, b, method="levenshtein") == 0.0
    assert similarity(a, b, method="sequence") == 0.0


def test_levenshtein_reference_distances():
    assert levenshtein_distance("kitten", "sitting") == 3
    assert levenshtein_distance("flaw", "lawn") == 2
    assert levenshtein_distance("abc", "xyz") == 3
    assert similarity("kitten", "sitting", method="levenshtein") == 4 / 7


@given(mixed_text)
def test_default_pipeline_is_deterministic_and_returns_str_tokens(text):
    p = TextPipeline()
    out = p.process(text)
    assert out == p.process(text)
    assert isinstance(out, list) and all(isinstance(t, str) and t for t in out)
