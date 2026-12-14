# AzText project status

**Status date:** 2026-12-15. This file reflects the verified public release state and the documentation refresh underway on a separate branch.

## Published release

AzText 1.0.0 is published on PyPI. The public Git tag `v1.0.0` and GitHub release remain at commit `ff097ccd8ab4deb7e18ab6561010842cfccdef48`. The PyPI wheel SHA-256 is `567fb67692d0ade288a7f18067f45f94247ac7c7ffcd0a908f0ef80a10d0a880`; the source distribution SHA-256 is `99e432f26a818167750b326971904a1ed3d114624121c7d6ce8731b7d5c18101`. Both artifacts were downloaded and the wheel hash was matched locally.

GitHub Actions run [49396828867](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49396828867) completed successfully. Its 12 Python/OS matrix jobs and the distribution build-verification job passed. The PyPI publishing workflow run [49404497035](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49404497035) also completed successfully for the existing 1.0.0 release.

The GitHub repository description and topics were refreshed to describe deterministic Arabic, English and mixed-language text processing. Discussions remain disabled.

## Current documentation branch

The repository-presentation changes are on the independent `docs/premium-english-brand` branch, based on the release commit above. The branch is pushed for review and does not modify `main`, the `v1.0.0` tag, release assets, package version, runtime dependencies or public library behavior. No new release or merge is part of this work.

The published wheel was installed in a clean virtual environment. README API outputs and CLI examples were checked against it. Documentation and example integration tests passed: 57 passed.

The complete branch test suite passed: 873 tests, with 100% statement and branch coverage on Python 3.12.3. Ruff lint and format checks, strict MyPy on 24 source files, and Bandit passed. Local wheel and source-distribution builds passed `twine check`; metadata remained at version 1.0.0, Python >=3.10, and no runtime dependencies. Markdown links and image references had no broken local targets. The secret-pattern scan and `git diff --check` returned no findings.

The intro video at `assets/demos/aztext-intro.mp4` was decoded successfully. It is a silent H.264 MP4, exactly 5.00 seconds long, at a 16:9 frame ratio.

## Historical execution records

`TEST_REPORT.md`, `EXECUTION_LOG.md`, `SECURITY_AUDIT.md` and `RELEASE_CHECKLIST.md` retain dated records from before the public release. Statements in those records such as “not published” or “CI has not run” describe the state at the time they were written. Follow-up verification is recorded separately rather than rewriting those historical results.
