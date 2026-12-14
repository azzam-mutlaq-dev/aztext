# AzText 1.0.0 test report

Verification date: 2026-12-14. Platform: Linux aarch64, CPython 3.12.3. Tests were executed from the extracted source tree while the installed package under test was the built wheel in a clean virtual environment.

## Current execution results

| Check | Result |
|---|---|
| Full suite (`python -m pytest -q --cov=aztext --cov-branch --cov-report=term-missing --cov-report=xml`) | 873 passed, 0 failed, 0 skipped |
| Line coverage | 722 statements, 0 missed: 100% |
| Branch coverage | 190 branches, 0 partial: 100% |
| Ruff (`ruff check .`) | All checks passed |
| Ruff format (`ruff format --check .`) | 100 files already formatted |
| MyPy strict (`mypy`) | No issues in 24 source files |
| Bandit (`bandit -q -r src`) | 0 findings |
| Distribution verifier (`python scripts/verify_distribution.py --skip-build`) | Passed; wheel and source distribution contents, clean install, imports, API and CLI verified |
| Twine (`python -m twine check dist/*`) | Both artifacts passed |

`coverage.xml` is the machine-readable coverage report produced by the test run. The suite includes unit, integration, regression, edge-case, Unicode, CLI subprocess, documentation-example and property-based tests.

## Scope limits

This execution directly tested only CPython 3.12.3 on Linux aarch64. It did not run GitHub Actions or test macOS/Windows and Python 3.10, 3.11 or 3.13. The checked-in CI matrix is configured for those platforms and versions, but remains unexecuted until a repository is pushed.

The inherited archive's report records 873 passing tests and 100% coverage on Python 3.10–3.13 on Linux x86_64 as prior execution results. Those historical results were not reproduced in this execution and are not included as current independent verification.
