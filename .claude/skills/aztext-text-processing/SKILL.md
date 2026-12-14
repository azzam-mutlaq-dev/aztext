---
name: aztext-text-processing
description: Builds AzText's language-neutral cleaning, tokenization, text statistics, keyword extraction, and lexical similarity features with deterministic behavior.
---

# AzText Text Processing Engineering

## Scope
Implement text cleaning, tokenization, statistics, keyword extraction, and lexical similarity for Arabic, English, and mixed text. Clearly distinguish lexical operations from semantic NLP.

## Cleaning
- Each transformation must be independently configurable.
- Define treatment of URLs, emails, HTML-like tags, punctuation, digits, whitespace, and line breaks.
- Do not treat regex tag stripping as a secure HTML sanitizer.
- Avoid regex patterns with catastrophic backtracking.
- Preserve Unicode by default.
- Do not remove information silently.

## Tokenization
Provide clearly named simple tokenizers (whitespace or regex/punctuation-aware). Document that they are not full linguistic tokenizers. Specify punctuation behavior and token order. Test contractions, hyphens, Arabic punctuation, mixed scripts, emoji, and repeated whitespace.

## Statistics
Define every metric precisely:
- character count: Unicode code points unless otherwise stated;
- non-whitespace character count;
- word count: based on the documented tokenizer;
- sentence count: heuristic, not linguistic truth;
- paragraph count: define empty-line handling;
- average token length: define denominator and whitespace behavior;
- vocabulary diversity: define empty-input result.

Never label code-point count as grapheme count.

## Keywords
Frequency extraction must be deterministic. Specify tie-breaking (for example, first occurrence, then lexical order) and preserve or normalize case according to options. Stopword lists must be explicit, small, documented, and language-specific; do not pretend a small list is comprehensive. Allow caller-supplied stopwords.

## Similarity
Implement and document:
- Levenshtein similarity with a clearly stated normalization denominator;
- Jaccard similarity over token sets or multisets (choose and name the behavior);
- cosine similarity over term-frequency vectors;
- sequence similarity only if the selected algorithm and semantics are documented;
- word overlap with explicit denominator.

For all metrics:
- define score range;
- define empty/empty and empty/non-empty behavior;
- ensure results stay within the promised range;
- test identical and disjoint inputs;
- avoid division by zero;
- document normalization/tokenization options.
Do not describe lexical similarity as semantic similarity or a grading decision.

## Performance
Avoid quadratic memory where a rolling-row dynamic-programming implementation is sufficient for edit distance. Document algorithmic complexity. Add input-size tests and reproducible benchmarks before optimizing.

## Acceptance
All functions must be deterministic, documented, Unicode-safe for their stated scope, and covered by tests for empty, normal, boundary, and mixed-language inputs.
