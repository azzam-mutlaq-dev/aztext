# Changelog

All notable changes are recorded here. AzText follows [Semantic Versioning](https://semver.org/).

## [1.0.1] - Prepared, not published

The source tree is prepared for the next patch release. PyPI remains at 1.0.0;
this candidate has not been tagged or published.

### Fixed

- Store `TextStatistics.frequency_distribution` in a copied immutable `Mapping` that cannot be changed through `dict` base-class mutators; `to_dict()` remains an independent JSON-serializable `dict`.
- Reject a bare string, non-string token items, and non-boolean `lowercase` values in `word_frequencies`.
- Enforce the UTF-8 byte limit for text-only CLI stdin streams and reject invalid Unicode input through the CLI error path.
- Validate directly constructed `Step` instances when they are created.
- Correct the documented decimal separators accepted by numeric keyword extraction.
- Keep Unicode combining marks attached during English stopword matching, so a marked spelling is not partly deleted.
- Reject negative or non-integer values in the low-level `cosine_from_counts` API.
- Avoid copying input slices in Levenshtein distance while retaining the documented rolling-row memory bound.
- Preserve an explicitly supplied empty pipeline step name instead of silently replacing it.
- Escape the ampersand in the feature SVG so the asset is valid XML.
- Correct the documented code-point count for a ZWJ emoji family.
- Clarify that Python similarity functions have no default input-length guard; callers handling untrusted input should set `max_length`.

### Packaging and maintenance

- Preserve historical Arabic README files, guides and reports under `docs/archive/legacy-arabic/`; keep active public documentation English-only.
- Verify that active English guides and preserved archival documentation are present in the source distribution.
- Mark the public 1.x package as Production/Stable in PyPI classifiers, consistent with the published 1.0.0 stable release.
- Make release publishing require an exact tagged version and verify the tag and package version before building; retain PyPI Trusted Publishing through GitHub OIDC.
- Pin CI actions to verified Node.js 24 releases.
- Correct benchmark output instructions and date-scope the security-audit CI statement.

### Tests and documentation

- Strengthen the Levenshtein reference checks, Unicode and emoji cases, and executable CLI documentation checks.

### Compatibility note for the unpublished candidate

`frequency_distribution` remains a read-only mapping with stable iteration order, but it is no longer a `dict` subclass. Code that requires a mutable JSON object should use `stats.to_dict()` or `dict(stats.frequency_distribution)`.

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
