---
name: aztext-python-architecture
description: Designs and reviews AzText's Python package structure, public API boundaries, configuration model, dependency policy, and maintainable internal architecture.
---

# AzText Python Library Architecture

## Objective
Design AzText as a small, predictable, dependency-free-by-default Python library for Arabic, English, and mixed-language text preprocessing.

## Required principles
- Prefer a simple architecture over speculative abstraction.
- Keep the runtime core on the Python standard library.
- Keep optional integrations in explicit extras; never import optional dependencies during ordinary `import aztext`.
- Separate public API, implementation modules, validation, and CLI concerns.
- Avoid circular imports, global mutable configuration, hidden I/O, network calls, telemetry, and import-time work.
- Use explicit types, stable return contracts, deterministic behavior, and meaningful exceptions.
- Preserve backwards compatibility within a released major version unless a documented breaking change is necessary.

## Recommended package layout
Use `src/aztext/` with cohesive modules for normalization, cleaning, tokenization, analysis, similarity, validation, and CLI. Keep public exports in `aztext/__init__.py`. Do not create a module merely to match a diagram; create modules around real cohesive responsibilities.

## API design checklist
For every public function specify:
1. Purpose and exact behavior.
2. Accepted input types and invalid-input behavior.
3. Defaults and configurable transformations.
4. Return type and ordering guarantees.
5. Unicode and language assumptions.
6. Complexity for nontrivial algorithms.
7. Examples and edge cases.

Use keyword-only options when they improve clarity. Avoid a large number of boolean flags when a small options object or separate focused functions are clearer. Do not silently normalize text unless the function's name and docs promise it.

## Unicode and text contracts
- Treat Python strings as Unicode code-point sequences; document that this is not necessarily user-perceived grapheme counting.
- Do not claim grapheme-cluster counting without a correct implementation and dependency policy.
- Preserve input values; functions should return new values.
- Keep Arabic transformations opt-in when they may collapse meaningful distinctions.
- Document whether punctuation and whitespace are preserved or transformed.
- Ensure mixed Arabic/Latin strings remain valid and stable.

## Dependency and compatibility policy
- Declare `requires-python` accurately (initial target Python >=3.10).
- Runtime dependencies: none for the core.
- Development tools belong in optional development dependencies.
- Test the declared Python range. Do not claim support for versions not actually tested.
- Avoid relying on undocumented interpreter behavior.

## Architecture review
Inspect for:
- duplicated logic;
- unnecessary layers;
- broad `utils.py` dumping grounds;
- hidden state;
- overly generic abstractions;
- unstable private/public boundaries;
- import cycles;
- inconsistent error behavior;
- optional dependency leakage.

## Acceptance
Architecture passes when the package installs using standard packaging, imports cleanly, exposes a documented stable API, has no circular imports, and each module has a cohesive reason to exist. Record intentional deviations and rationale in the architecture notes.
