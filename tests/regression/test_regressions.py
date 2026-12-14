"""One test per defect found during development (see EXECUTION_LOG.md)."""

from aztext import normalize_arabic, word_tokenize


def test_r1_stray_mark_after_punctuation_was_tokenized_as_a_word():
    assert word_tokenize(":\u0300") == []
    plain = word_tokenize("a:\u0300 b")
    with_punct = word_tokenize("a:\u0300 b", keep_punctuation=True)
    assert plain == ["a", "b"]
    assert with_punct == ["a", ":\u0300", "b"]


def test_r2_alef_collapse_is_idempotent_across_removed_characters():
    # Designed-in pitfall: tatweel/diacritic removal can bring a mark next to alef.
    raw = "ا\u0640\u0653"
    once = normalize_arabic(raw, normalize_alef=True)
    assert once == "ا"
    assert normalize_arabic(once, normalize_alef=True) == once


def test_r3_underscore_token_counts_a_sentence():
    # Found by Hypothesis: "_" is a word token but used to yield 0 sentences.
    from aztext import analyze_text

    s = analyze_text("_")
    assert (s.word_count, s.sentence_count, s.paragraph_count) == (1, 1, 1)
