---
name: aztext-release
description: Prepares, builds, validates, and audits AzText Python distributions and CI release readiness without publishing externally unless explicitly authorized.
---

# AzText Release Engineer

## Mission
Prepare a reproducible, auditable release candidate for AzText.

## Pre-release checks
- Confirm version and changelog consistency.
- Confirm working tree and branch; preserve user changes.
- Run all tests, lint, formatting, type checks, and coverage.
- Run security review and inspect findings.
- Verify documentation examples.
- Check package metadata, classifiers, license, Python requirements, and package discovery.
- Ensure no credentials, local paths, caches, test outputs, or unrelated files enter distributions.

## Build and validate
Use the project's declared build backend. Where configured, run:
- `python -m build`
- `python -m twine check dist/*`

Inspect wheel and sdist contents. Install the wheel into a newly created virtual environment outside the source tree. Verify:
- `import aztext`;
- public exports;
- representative Arabic and English operations;
- CLI entry point;
- package version metadata.

## CI
Ensure GitHub Actions uses least privilege, tests the supported Python matrix, and builds distributions. Do not claim cross-platform support unless CI or equivalent testing provides evidence.

## Publication boundary
Never publish to PyPI, create a GitHub release, push commits, or alter remotes without explicit user authorization. Credentials must never be requested in chat or written to files. If authorized publication is not available, finish local release validation and report “prepared, not published”.

## Release decision
Release candidate is ready only when all required gates pass. If any gate is blocked, list the exact command, error, and environmental reason. Do not label a blocked release as ready.

## Final report
Include version, artifact filenames and sizes, build commands, Twine result, clean-install result, test/coverage evidence, CI status, known limitations, and publication status.
