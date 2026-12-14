# AzText 1.0.0 release checklist

This table records the pre-publication checklist snapshot from 2026-12-14. The
existing `v1.0.0` release was later published successfully. GitHub Actions run
[49396828867](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49396828867)
passed the CI matrix and build checks, and PyPI publishing run
[49404497035](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49404497035)
completed successfully. No new release is being prepared by the documentation
branch.

| Item | Status | Evidence |
|---|---|---|
| Version and package metadata | VERIFIED | `pyproject.toml`, wheel metadata, CLI and distribution verifier report 1.0.0 |
| MIT license, README metadata, dependency metadata | VERIFIED | Distribution verifier; no runtime dependencies |
| Wheel and source distribution built | VERIFIED | `dist/aztext-1.0.0-py3-none-any.whl` and `dist/aztext-1.0.0.tar.gz` |
| Twine validation | VERIFIED | `python -m twine check dist/*` passed both artifacts |
| Clean wheel installation and API/CLI smoke checks | VERIFIED | `python scripts/verify_distribution.py --skip-build` |
| Test suite and coverage | VERIFIED on CPython 3.12.3/Linux aarch64 | 873 passed; 100% line and branch coverage; see `TEST_REPORT.md` |
| Ruff, MyPy, Bandit | VERIFIED | All clean; see `TEST_REPORT.md` |
| pip-audit | VERIFIED | No known vulnerabilities in clean development environment; AzText has no runtime dependencies |
| Action commit pinning | VERIFIED | Official upstream refs checked and all actions SHA-pinned |
| Cross-platform workflow | CONFIGURED, NOT RUN | Matrix covers Ubuntu, macOS and Windows; Python 3.10–3.13 |
| GitHub Actions execution | BLOCKED | No configured Git remote or GitHub credentials |
| Local Git commit and annotated `v1.0.0` tag | VERIFIED | Commit `2cedaaf30fac5e5bdf322154b3a130da603f7c21`; tag points to this commit |
| PyPI publication | BLOCKED | No PyPI credentials; publication was not attempted |
| Native Arabic-speaker review | NOT DONE | Requires a qualified human reviewer |
