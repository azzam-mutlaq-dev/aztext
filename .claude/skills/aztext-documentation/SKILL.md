---
name: aztext-documentation
description: Creates and audits complete English and Arabic documentation for AzText, ensuring examples, API behavior, installation steps, and limitations match the shipped implementation.
---

# AzText Documentation Engineer

## Required documentation
Maintain:
- `README.md` in English;
- `README.ar.md` in Arabic;
- API docstrings;
- usage examples;
- `CHANGELOG.md`;
- `CONTRIBUTING.md`;
- `SECURITY.md`;
- release and development instructions.

## Accuracy rules
- Document only implemented behavior.
- Verify every import and code sample against the current package.
- State supported Python versions and optional dependencies accurately.
- Explain Arabic normalization options and potentially lossy transformations.
- Distinguish lexical similarity from semantic similarity.
- Describe tokenization and sentence counting as heuristic where applicable.
- Explain Unicode code-point counting versus grapheme counting.
- Include error behavior, empty-input semantics, return types, and defaults.
- Avoid claims such as “perfect Arabic understanding”, “AI-powered”, or “production-secure” unless substantiated.

## Arabic documentation
Use clear Modern Standard Arabic. Keep API identifiers and code unchanged. Ensure examples are directionally readable and preserve exact punctuation and Unicode. Do not translate identifiers.

## Example verification
Run examples in a clean environment or add them to automated tests. Verify CLI commands exactly as documented. Ensure installation instructions match the built package.

## Acceptance
Documentation must be internally consistent, bilingual, usable by a new developer, and verified against the actual installed artifact.
