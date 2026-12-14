"""Cross-module behavior: the pieces compose into sensible workflows."""

from __future__ import annotations

from aztext import (
    TextPipeline,
    analyze_text,
    clean_text,
    extract_keywords,
    normalize_arabic,
    normalize_english,
    similarity,
    tokenize,
)


def test_spec_example_end_to_end():
    text = "السَّلَامُ عَلَيْكُمْ"
    assert normalize_arabic(text) == "السلام عليكم"
    assert clean_text(text) == text
    assert tokenize(text) == ["السَّلَامُ", "عَلَيْكُمْ"]
    stats = analyze_text(text)
    assert (stats.word_count, stats.sentence_count, stats.paragraph_count) == (2, 1, 1)
    assert [(k.word, k.frequency) for k in extract_keywords(text)] == [
        ("السلام", 1),
        ("عليكم", 1),
    ]
    assert similarity("الذكاء الاصطناعي", "الذكاء الاصطناعي الحديث") == (1 - 7 / 23)
    assert TextPipeline().process(text) == ["السلام", "عليكم"]


def test_diacritized_and_plain_text_match_after_normalization_only():
    plain, marked = "كتب الطالب الدرس", "كَتَبَ الطَّالِبُ الدَّرْسَ"
    assert similarity(plain, marked, method="jaccard") == 0.0
    assert (
        similarity(plain, marked, method="jaccard", preprocess=normalize_arabic) == 1.0
    )


def test_pipeline_output_feeds_similarity_and_keywords():
    pipe = TextPipeline()
    a = " ".join(pipe.process("Machine   Learning, is FUN!  https://x.org"))
    b = " ".join(pipe.process("machine learning is fun https://x.org"))
    assert a == b
    assert similarity(a, b) == 1.0
    assert extract_keywords(a, max_results=2)[0].word in {"machine", "learning", "fun"}


def test_clean_then_analyze_html_document():
    html = "<h1>Title</h1>\r\n<p>First sentence. Second one!</p>\r\n\r\n<p>Para two</p>"
    cleaned = clean_text(html, remove_html_tags=True)
    assert cleaned == "Title\nFirst sentence. Second one!\n\nPara two"
    stats = analyze_text(cleaned)
    assert stats.paragraph_count == 2
    # A single newline is not a sentence boundary, so "Title" joins the first
    # sentence; the second paragraph has no terminator but still counts as one.
    assert stats.sentence_count == 3
    assert stats.word_count == 7


def test_mixed_language_workflow():
    text = "AI يغيّر العالم! الذكاء الاصطناعي (AI) في كل مكان."
    out = TextPipeline().process(text)
    assert out == [
        "ai",
        "يغير",
        "العالم",
        "الذكاء",
        "الاصطناعي",
        "ai",
        "في",
        "كل",
        "مكان",
    ]
    assert extract_keywords(text, max_results=1)[0] == ("ai", 2)


def test_english_stopword_pipeline_matches_manual_steps():
    pipe = (
        TextPipeline([])
        .pipe(clean_text)
        .pipe(normalize_english, punctuation="remove", remove_stopwords=True)
        .pipe(tokenize)
    )
    assert pipe.process("The cat, and the hat!") == ["cat", "hat"]
