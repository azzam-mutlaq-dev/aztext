---
name: aztext-testing
description: Designs and executes AzText unit, integration, regression, property-based, CLI, packaging, and compatibility tests; enforces evidence-based quality gates.
---

# AzText Testing Engineering

## Mission
Prove behavior, not merely exercise lines. Tests must detect regressions and encode public contracts.

## Test layers
1. Unit tests for each public function and meaningful internal algorithm.
2. Integration tests across normalization, cleaning, tokenization, analysis, and similarity.
3. Regression tests for every fixed defect.
4. Edge-case tests for Unicode and invalid inputs.
5. CLI tests using subprocesses.
6. Packaging tests using built artifacts in a clean environment.
7. Compatibility tests across supported Python versions.

## Required edge cases
Empty strings, one-character strings, very long strings, whitespace-only input, repeated whitespace, tabs, line endings, Arabic diacritics, Tatweel, Arabic punctuation, English punctuation, mixed scripts, emoji, combining marks, digits, HTML-like text, URLs, repeated tokens, invalid types, and extreme similarity cases.

## Property tests
Use Hypothesis as a development-only dependency when feasible. Useful invariants:
- deterministic output;
- normalized output remains a string;
- similarity score remains within its documented interval;
- idempotence for operations designed to be idempotent;
- no crash for valid Unicode strings;
- token counts and statistics agree with their documented definitions.

Property tests supplement exact examples; they do not replace them.

## Coverage policy
Target >=95% line coverage for the core package. Report the actual measured number. Do not exclude difficult code to inflate the metric. Any exclusions require a written reason. Coverage is not proof of correctness.

## Test quality rules
- No tests that merely assert `True`.
- Avoid excessive mocking of pure functions.
- Do not mock the algorithm being tested.
- Do not use network access in ordinary test runs.
- Ensure tests are deterministic and isolated.
- Use temporary directories and controlled environment variables for filesystem/CLI tests.
- Do not silently skip tests. If platform-specific tests are skipped, explain why.

## Failure workflow
On failure: preserve output -> reproduce -> identify root cause -> fix -> add regression case -> rerun focused test -> rerun full suite.

## Required commands
Use project-configured commands where present. Typical checks:
- `python -m pytest`
- `python -m pytest --cov=aztext --cov-report=term-missing`
- `ruff check .`
- `ruff format --check .`
- `mypy src/aztext`

## Acceptance
Report exact commands, exit codes, test counts, skips, failures, and coverage. Never infer that a command passed because it was started.
