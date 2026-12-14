"""The public API tour from the README (run: python examples/basic_usage.py)."""

import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")

from aztext import (
    TextPipeline,
    analyze_text,
    clean_text,
    extract_keywords,
    normalize_arabic,
    similarity,
    tokenize,
)

text = "السَّلَامُ عَلَيْكُمْ"

normalized = normalize_arabic(text)
print(normalized)
print(clean_text(text))
print(tokenize(text))
print(analyze_text(text))
print(extract_keywords(text))
score = similarity("الذكاء الاصطناعي", "الذكاء الاصطناعي الحديث")
print(score)
print(TextPipeline().process(text))

assert normalized == "السلام عليكم"
assert round(score, 4) == 0.6957
