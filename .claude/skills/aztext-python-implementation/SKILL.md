---
name: aztext-python-implementation
description: Implements production-quality AzText Python features with explicit contracts, typing, Unicode correctness, maintainable code, and regression-safe changes.
---

# AzText Python Implementation

## Implementation standard
Write readable, idiomatic Python. Prefer straightforward algorithms and explicit behavior over cleverness. Follow project configuration and supported Python versions.

## Before coding
- Read the feature request, architecture notes, existing API, tests, and repository instructions.
- Identify affected public contracts and compatibility implications.
- Write acceptance criteria and tests before or alongside implementation.
- Inspect existing behavior; do not overwrite or refactor unrelated code.

## Required coding practices
- Add type annotations to public functions and meaningful internal boundaries.
- Add docstrings that explain behavior, options, return values, exceptions, and limitations.
- Validate external inputs at public boundaries.
- Use focused exceptions; do not catch broad `Exception` unless re-raising with context at a genuine boundary.
- Avoid mutable default arguments.
- Avoid global mutable state.
- Avoid hidden file, network, subprocess, or environment access in library functions.
- Keep deterministic behavior and stable ordering where promised.
- Keep functions focused and avoid premature abstraction.
- Never leave `TODO`, `FIXME`, `pass`, `NotImplementedError`, fake return values, or dead branches in shipped functionality. A deliberate abstract method must be justified and not presented as implemented functionality.

## Unicode requirements
- Do not assume ASCII.
- Use Unicode-aware operations intentionally; document where Python's `str` semantics are used.
- Test combining marks, Arabic diacritics, Tatweel, punctuation, emoji, supplementary characters, and mixed scripts.
- Avoid lossy encoding conversions.
- Do not normalize the caller's object in place; Python strings are immutable, and returned transformations must be explicit.

## Error contracts
Choose one consistent policy:
- Type errors for unsupported input types.
- Value errors for invalid values/options.
- Empty strings handled according to documented semantics.
Do not quietly coerce arbitrary objects using `str()` unless the API explicitly promises coercion.

## Implementation loop
1. Add or update tests.
2. Implement the smallest coherent change.
3. Run focused tests.
4. Run Ruff and type checking.
5. Inspect the diff.
6. Run broader tests for shared code.
7. Update docs and changelog for user-visible changes.

## Acceptance
A feature is accepted only when behavior is specified, implementation is real, types/docs are present, tests cover normal and edge behavior, and no unrelated regressions are introduced.
