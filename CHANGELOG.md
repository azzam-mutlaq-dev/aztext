# Changelog

All notable changes are recorded here. AzText follows [Semantic Versioning](https://semver.org/).

## Unreleased

- Refresh the English documentation, repository templates and visual identity.
- Preserve the previous Arabic-language documentation as an archive outside the active documentation navigation.
- No public API, runtime dependency or library behavior changes are included in this repository-presentation update.

## [1.0.0] - 2026-12-14

Initial release.

### Added

- `normalize_arabic` with independent options for diacritics, tatweel, alef, alef maksura, Farsi yeh, teh marbuta, Arabic punctuation and digit mapping.
- `normalize_english` for case, whitespace, punctuation, symbols and optional stopword removal.
- `clean_text` for line breaks, whitespace, URLs, emails, HTML-like tags, numbers and punctuation.
- `tokenize`, `word_tokenize` and `whitespace_tokenize`.
- `analyze_text` / `TextStatistics`, `word_frequencies` and `extract_keywords` / `Keyword`.
- Lexical similarity: Levenshtein, Jaccard, cosine, sequence and word overlap via `similarity()` and named functions.
- `TextPipeline` / `Step` and the `aztext` command-line tool (`python -m aztext` is also available).
- Typed package (`py.typed`) with zero runtime dependencies.

### Fixed during development

- A combining mark following punctuation was tokenized as a stray word.
- `analyze_text("_")` reported zero sentences for a one-word text.
