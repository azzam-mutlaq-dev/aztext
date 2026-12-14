# AzText Skills Index and Invocation Map

## Primary entry point
`$aztext-orchestrator`

Use it for new project sessions, multi-stage work, release preparation, and final audits.

## Skill routing

| Work item | Invoke |
|---|---|
| Package layout, API, dependency policy | `$aztext-python-architecture` |
| Implement Python functions and refactors | `$aztext-python-implementation` |
| Arabic normalization, diacritics, Tatweel | `$aztext-arabic-nlp` |
| Cleaning, tokenization, metrics, keywords, similarity | `$aztext-text-processing` |
| Test design, failures, coverage, compatibility | `$aztext-testing` |
| Maintainability, typing, lint, diff review | `$aztext-code-quality` |
| Threat model, regex risks, CI permissions, packaging audit | `$aztext-security` |
| Benchmarks and measured optimization | `$aztext-performance` |
| English active docs, Arabic examples and archive preservation | `$aztext-documentation` |
| Wheel, sdist, clean install, release candidate | `$aztext-release` |

## Required cross-skill handoffs
- Feature design: architecture -> implementation -> testing -> code quality.
- Arabic feature: Arabic NLP + implementation -> testing -> documentation.
- Similarity feature: text processing + implementation -> testing + performance + documentation.
- Release: orchestrator -> testing + quality + security + documentation -> release.
- Bug fix: relevant specialist -> regression test -> code quality -> orchestrator status update.

## Conflict resolution
1. User's explicit requirements and repository instructions take precedence, unless unsafe or impossible.
2. Actual behavior and test evidence take precedence over skill assumptions.
3. Security and data preservation constraints take precedence over speed.
4. The orchestrator resolves scope conflicts and records the decision in project notes.
5. Never silently change public API behavior; document and test the decision.
