# AzText project status

**Status date:** 2026-12-20. Active public documentation is English-only. Arabic documentation is retained under `docs/archive/legacy-arabic/`; AzText continues to support Arabic text.

## Final closure attempt (started 2026-12-19; merge and post-merge verification pending)

Started from `main` at `5467b98d554635a5b32247e183004780b4c3a59e` on branch
`engineering/final-closure-2026-12-19`; the latest fully reviewed/CI-verified checkpoint recorded here is `4b4022f4fa1f0d2aa7e058fb2408accac06fe59f`.
At the last status check, [PR #9](https://github.com/azzam-mutlaq-dev/aztext/pull/9) was open as a draft. Independent final-diff review approved that checkpoint, and [CI run 50548843268](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50548843268) passed all 14 jobs on it. Check the live PR for any later report-only commits and their required checks. Merge and post-merge CI remain pending; do not declare closure before both complete. Current evidence and limitations are in [`TEST_REPORT.md`](TEST_REPORT.md) and [`FINAL_PROJECT_CLOSURE.md`](docs/reports/FINAL_PROJECT_CLOSURE.md).

The owner explicitly approved moving historic Arabic documentation into the archive and keeping active public documentation English-only. The root Arabic README, former `docs/ar` guides and historical Arabic reports are preserved under `docs/archive/legacy-arabic/`; they are removed from active navigation. Tests and the distribution verifier now check this distinction.

The owner also explicitly accepted the residual resource risk of Python similarity calls with `max_length=None`, retained for backward compatibility. This is not a resolved vulnerability: callers processing untrusted or potentially large text must set an appropriate explicit limit. Regression tests cover unbounded default/`None` behavior and rejection when an explicit bound is exceeded.

The independent review found no Critical, High or confirmed Medium issues. It recorded a non-blocking Low note that benchmark sizes are target lengths (actual input lengths are separately recorded), and a Low note that report metadata lagged behind the PR head. These reports now distinguish the last verified checkpoint from subsequent report-only commits; confirm current PR checks before merge. The PR remains unmerged pending that check and post-merge verification.

The PyPI `1.0.0` release and tag `v1.0.0` are protected and unchanged. Source metadata continues to identify the local, unpublished candidate as `1.0.1`; no upload or release tag was created.

## Final engineering follow-up

The final quality follow-up started from `764a95bcebdcc55518d642383fedc19d` and was
merged through [PR #7](https://github.com/azzam-mutlaq-dev/aztext/pull/7) at
`f5ae53394960a3c6c713e25929b1f3eb21bdec0e`. It closes `dict` base-method mutation
bypasses in `TextStatistics.frequency_distribution`, documents the shallow immutability
of pipeline callables, and adds repeatable regex scaling measurements. Local verification
passed 942 tests at 99% coverage, Ruff, MyPy, Bandit, pip-audit and distribution checks.
Post-merge [CI run 50398673703](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50398673703)
passed all 14 matrix, security and distribution jobs. Details are in [TEST_REPORT.md](TEST_REPORT.md).

The published PyPI version remains `1.0.0`, and `v1.0.0` remains unchanged. The source
candidate remains `1.0.1` and unpublished. No release or tag was created. An independent
post-implementation reviewer could not finish because the review session exhausted its
available credits; this limitation is recorded in the report.

## Published release

AzText 1.0.0 is published on PyPI. The public Git tag `v1.0.0` and GitHub release remain at commit `ff097ccd8ab4deb7e18ab6561010842cfccdef48`. The PyPI wheel SHA-256 is `567fb67692d0ade288a7f18067f45f94247ac7c7ffcd0a908f0ef80a10d0a880`; the source distribution SHA-256 is `99e432f26a818167750b326971904a1ed3d114624121c7d6ce8731b7d5c18101`. Both artifacts were downloaded and the wheel hash was matched locally.

GitHub Actions run [49396828867](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49396828867) completed successfully. Its 12 Python/OS matrix jobs and the distribution build-verification job passed. The PyPI publishing workflow run [49404497035](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49404497035) also completed successfully for the existing 1.0.0 release.

## Merged documentation update

The documentation and branding changes were merged through [PR #1](https://github.com/azzam-mutlaq-dev/aztext/pull/1) into `main` at merge commit `232397809a221a71b4e1879055e01ec5db531af4`.

Post-merge GitHub Actions run [49418267038](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49418267038) completed with an overall `failure` conclusion. Eleven of 12 Python/OS matrix jobs passed. `Python 3.10 / macos-latest` was cancelled after 15 minutes without a runner assignment or executed steps; GitHub reported macOS runner capacity constraints. `Build and verify distributions` was skipped. The [TEST_REPORT.md](TEST_REPORT.md) lists every job result and link. No test-step failure was reported in the completed matrix jobs.

The published wheel was installed in a clean virtual environment. README API outputs and CLI examples were checked against it. Documentation and example integration tests passed: 57 passed. The complete branch test suite passed: 873 tests, with 100% statement and branch coverage on Python 3.12.3. Ruff lint and format checks, strict MyPy on 24 source files, and Bandit passed. Local wheel and source-distribution builds passed `twine check`; package metadata remained at version 1.0.0, Python >=3.10, with no runtime dependencies.

The intro video at `assets/demos/aztext-intro.mp4` was decoded successfully. It is a silent H.264 MP4, exactly 5.00 seconds long, at a 16:9 frame ratio.

## Release stability

The documentation merge did not change library source code, public APIs, runtime dependencies or the package version. PyPI remains at `1.0.0`; tag `v1.0.0` remains unchanged. No new release was published.

## Historical quality-hardening snapshot (2026-12-16)

The follow-up work is prepared on branch `engineering/quality-hardening-2026-12`, based on `main` at `98593d0b2e16e41c4eea0ab7d5bccb171afed7c1`. The source version is `1.0.1`, recorded in `CHANGELOG.md` as prepared and unpublished. No `v1.0.1` tag was created and the PyPI publishing workflow was not dispatched.

Local verification on CPython 3.12.3/Linux aarch64 passed 937 tests. Coverage was 99% (810 statements, 3 missed; 220 branches, 1 partial). Ruff lint and formatting, MyPy strict, Bandit, pip-audit, documentation examples, local-link checks, SVG XML parsing, and the distribution verifier passed. The candidate wheel and sdist contain 31 and 135 files; Twine validation and clean installation with API/CLI smoke checks passed. Detailed commands and results are in the follow-up section of `TEST_REPORT.md`.

This preparation does not alter the historical PyPI `1.0.0` release or tag `v1.0.0`. The follow-up does not publish a new release.

## Reliability hardening merged

Reliability hardening was merged through [PR #5](https://github.com/azzam-mutlaq-dev/aztext/pull/5) at commit `06baba2e319f29739063705153743588b4b899be`, based on approved commit `584905e8f323b29e2abcd28305c47e245773319d`. The fixes add algorithm-aware CLI limits, prevent reinitialization of the frequency mapping, and prevent reassignment/deletion of pipeline steps. Regression tests assert exact example output and equal-length disjoint-character similarity results.

Local verification in a clean CPython 3.12.3 / Linux aarch64 virtual environment passed 942 tests. Coverage is 99% (830 statements, 1 missed; 228 branches, 1 partial). Ruff, MyPy, Bandit, pip-audit, and fresh wheel/sdist verification passed. PR CI run [50164164347](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347) passed all 12 Python/OS jobs, the security audit, and distribution build. Post-merge CI run [50170884357](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357) passed all 12 matrix jobs, the security audit, and distribution build on merge commit `06baba2e319f29739063705153743588b4b899be`.

PyPI remains at `1.0.0`; `v1.0.0` remains unchanged. Source metadata still identifies the unpublished candidate as `1.0.1`; this work did not publish it or create a `v1.0.1` tag.

## Historical execution records

`TEST_REPORT.md`, `EXECUTION_LOG.md`, `SECURITY_AUDIT.md` and `RELEASE_CHECKLIST.md` retain dated records from before the public release. Statements in those records such as “not published” or “CI has not run” describe the state at the time they were written. Follow-up verification is recorded separately rather than rewriting those historical results.
