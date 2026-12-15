# AzText 1.0.0 release checklist

This table records the pre-publication checklist snapshot from 2026-12-14. The
existing `v1.0.0` release was later published successfully. GitHub Actions run
[49396828867](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49396828867)
passed the CI matrix and build checks, and PyPI publishing run
[49404497035](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49404497035)
completed successfully. At the time of this pre-publication snapshot, the
documentation branch did not prepare a new release. A separate 1.0.1 source
candidate has since been prepared; its status is recorded below.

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

## Unpublished 1.0.1 engineering candidate (2026-12-16)

This is a preparation record, not a publication authorization. The source version is 1.0.1 and is not published on PyPI. No `v1.0.1` tag was created, the existing PyPI 1.0.0 files were not replaced, and the Trusted Publishing workflow was not dispatched. The candidate wheel and sdist passed distribution verification, Twine checks, and clean-install API/CLI smoke checks. Full local results are in `TEST_REPORT.md`.

Before any future publication, require successful pull-request CI and post-merge CI on `main`, verify PyPI Trusted Publishing permissions and environment configuration, and confirm the 1.0.0 files and `v1.0.0` tag remain unchanged. These checks do not authorize publication within this task.
