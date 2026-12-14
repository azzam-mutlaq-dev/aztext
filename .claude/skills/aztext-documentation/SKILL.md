---
name: aztext-documentation
description: Creates and audits English-language active documentation for AzText, while preserving Arabic text-processing support and historical Arabic documents.
---

# AzText Documentation Engineer

## Required documentation

Maintain the active user-facing documentation in English:

- `README.md`;
- API docstrings and examples;
- `CHANGELOG.md`;
- `CONTRIBUTING.md` and `SECURITY.md`;
- release and development instructions.

Keep older Arabic-language documentation under `docs/archive/legacy-arabic/` as historical material. Do not delete it or link it as current user documentation. English-only applies to the active presentation and documentation, not to the library's supported input languages. AzText must continue processing Arabic text.

## Accuracy rules

- Document only implemented behavior.
- Verify every import and code sample against the current package.
- State supported Python versions and optional dependencies accurately.
- Explain Arabic normalization options and potentially lossy transformations.
- Distinguish lexical similarity from semantic similarity.
- Describe tokenization and sentence counting as heuristics where applicable.
- Explain Unicode code-point counting versus grapheme counting.
- Include error behavior, empty-input semantics, return types and defaults.
- Avoid claims such as “perfect Arabic understanding”, “AI-powered” or “production-secure” unless substantiated.
- Use Arabic strings as sample input data where they demonstrate a supported behavior; keep explanations and labels in English.

## Example verification

Run examples in a clean environment or add them to automated tests. Verify CLI commands exactly as documented. Ensure installation instructions match the published package. The test suite executes `pycon` examples and documented AzText CLI commands in `console` blocks.

## Acceptance

Active documentation must be in English, internally consistent, useful to a new developer and checked against the actual installed artifact. Preserve Arabic-processing examples and historical Arabic documents without presenting the archive as a maintained guide.
