"""Compose a custom pipeline (run: python examples/custom_pipeline.py)."""

import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")

from aztext import (
    TextPipeline,
    clean_text,
    normalize_arabic,
    normalize_english,
    similarity,
    tokenize,
)

pipeline = (
    TextPipeline(steps=[])
    .pipe(clean_text, remove_urls=True, remove_emails=True, remove_html_tags=True)
    .pipe(normalize_arabic, normalize_alef=True, normalize_teh_marbuta=True)
    .pipe(normalize_english, punctuation="remove", remove_stopwords=True)
    .pipe(tokenize)
)

a = "<p>أَهْلًا بِكُمْ في المَدْرَسَةِ! Visit https://example.com</p>"
b = "اهلا بكم في المدرسه"
tokens_a, tokens_b = pipeline.process(a), pipeline.process(b)
print(tokens_a, tokens_b)
print(similarity(" ".join(tokens_a), " ".join(tokens_b), method="jaccard"))

# normalize_english only knows English stopwords, so Arabic "في" is kept.
assert tokens_a == ["اهلا", "بكم", "في", "المدرسه", "visit"]
assert tokens_b == ["اهلا", "بكم", "في", "المدرسه"]
