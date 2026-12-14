# Changelog

All notable changes are documented here. The project follows
[Semantic Versioning](https://semver.org/).

## [1.0.0] - 2026-12-09

First release candidate (built and verified locally; not published).

### Added
- `normalize_arabic` with independent options: diacritics, tatweel, alef,
  alef maksura, Farsi yeh, teh marbuta, Arabic punctuation, digit mapping.
- `normalize_english`: case, whitespace, punctuation, symbols, stopwords.
- `clean_text`: line breaks, whitespace, URLs, emails, HTML-like tags, numbers,
  punctuation.
- `tokenize`, `word_tokenize`, `whitespace_tokenize`.
- `analyze_text` / `TextStatistics`, `word_frequencies`.
- `extract_keywords` / `Keyword`.
- Lexical similarity: Levenshtein, Jaccard, cosine, sequence, word overlap via
  `similarity()` and named functions.
- `TextPipeline` / `Step`.
- `aztext` command line tool and `python -m aztext`.
- Typed package (`py.typed`), zero runtime dependencies.

### Fixed during development (covered by regression tests)
- A combining mark following punctuation was tokenized as a stray word.
- `analyze_text("_")` reported zero sentences for a one-word text.
