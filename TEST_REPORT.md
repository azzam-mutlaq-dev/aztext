# AzText 1.0.0 test report

## Follow-up verification (2026-12-15)

The original report below records the local pre-publication run dated 2026-12-14. After that snapshot, GitHub Actions run [49396828867](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49396828867) passed all 12 CPython/OS matrix jobs and the distribution build-verification job on release commit `ff097ccd8ab4deb7e18ab6561010842cfccdef48`.

The documentation update was later merged into `main` through [PR #1](https://github.com/azzam-mutlaq-dev/aztext/pull/1), at merge commit `232397809a221a71b4e1879055e01ec5db531af4`. The workflow triggered by that merge completed as run [49418267038](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038). Its job-by-job results are below. The historical local results that follow remain the 2026-12-14 snapshot.

## Post-merge CI results

Run: [49418267038](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038), event `push`, commit `232397809a221a71b4e1879055e01ec5db531af4`.

| Job | Result |
|---|---|
| [Python 3.10 / macos-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152111530531) | Cancelled. The job had no assigned runner and executed no steps; GitHub reported macOS runner-capacity constraints. |
| [Python 3.10 / windows-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152111530839) | Success |
| [Python 3.11 / ubuntu-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152111530846) | Success |
| [Python 3.13 / ubuntu-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152111530867) | Success |
| [Python 3.13 / windows-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152111530899) | Success |
| [Python 3.12 / macos-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152111530934) | Success |
| [Python 3.11 / macos-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152111530968) | Success |
| [Python 3.12 / ubuntu-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152111530992) | Success |
| [Python 3.10 / ubuntu-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152111531007) | Success |
| [Python 3.13 / macos-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152111531135) | Success |
| [Python 3.11 / windows-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152111531160) | Success |
| [Python 3.12 / windows-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152111531223) | Success |
| [Build and verify distributions](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038/job/152120434219) | Skipped |

The run concluded with `failure`: 11 matrix jobs succeeded, one macOS job was cancelled, and the distribution job was skipped. The cancelled job waited 15 minutes without a runner and has no recorded execution steps. The run reported macOS runner-capacity constraints; no documentation, test or build failure was reported by the completed matrix jobs. The skipped distribution job did not execute in this run.

## Historical local verification

Verification date: 2026-12-14. Platform: Linux aarch64, CPython 3.12.3. Tests were executed from the extracted source tree while the installed package under test was the built wheel in a clean virtual environment.

### Local execution results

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

## Scope of the historical local run

That local execution tested CPython 3.12.3 on Linux aarch64 only. It did not itself run GitHub Actions or test macOS, Windows, Python 3.10, 3.11 or 3.13. Later remote CI results are documented above and in the linked workflow runs.

The inherited archive's report records 873 passing tests and 100% coverage on Python 3.10–3.13 on Linux x86_64 as prior execution results. Those historical results were not reproduced in the 2026-12-14 local execution and are not included as current independent verification.
