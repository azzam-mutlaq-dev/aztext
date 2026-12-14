# AzText project status

Version: 1.0.0. Release candidate prepared locally on 2026-12-14.

## Verified in this execution

- Full test suite: 873 passed, 0 failed, 0 skipped on CPython 3.12.3, Linux aarch64.
- Coverage: 100% line coverage (722 statements) and 100% branch coverage (190 branches).
- Ruff lint and format checks: clean.
- MyPy strict: no issues in 24 source files.
- Bandit: 0 findings.
- `pip-audit`: no known vulnerabilities in the isolated development environment; AzText itself has no runtime dependencies and is not yet indexed on PyPI.
- Built wheel and source distribution; Twine validation and clean wheel installation passed.
- Distribution verifier: wheel 31 files, source distribution 113 files; import, API, Unicode normalization and CLI checks passed.
- GitHub Actions references are pinned to upstream-verified commit SHAs. The test matrix now covers Ubuntu, macOS and Windows on Python 3.10–3.13.

## Not executed here

- GitHub Actions has not run because no GitHub remote or credentials are configured.
- Python 3.10, 3.11 and 3.13 and macOS/Windows were not run locally. The updated GitHub workflow is configured to test them.
- PyPI publication was not performed. No PyPI credentials are configured, and no package-name or release availability check was performed.
- Arabic documentation has not received native-speaker review.

See `TEST_REPORT.md`, `SECURITY_AUDIT.md`, `RELEASE_CHECKLIST.md` and `EXECUTION_LOG.md` for command-level records.
