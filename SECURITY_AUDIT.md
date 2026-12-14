# AzText 1.0.0 security audit

## Follow-up CI evidence (2026-12-15)

The review below is a source-level snapshot dated 2026-12-14. GitHub Actions run [49396828867](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/49396828867) later passed on release commit `ff097ccd8ab4deb7e18ab6561010842cfccdef48`, including the 12-platform/version matrix and distribution build check. This does not extend the audit into a penetration test or change its original scope.

Scope: source package, packaging metadata and GitHub Actions workflow. Review date: 2026-12-14. Direct execution platform: Linux aarch64, CPython 3.12.3.

## Findings

| ID | Severity | Finding | Status |
|---|---|---|---|
| S-01 | Low | CLI type-narrowing `assert` flagged by Bandit | Fixed before this audit; Bandit reports 0 findings |
| S-02 | Low | GitHub Actions referenced by mutable tags | Resolved: checkout, setup-python and upload-artifact pinned to upstream-verified full commit SHAs |
| S-03 | Low, by design | Character-level similarity may take quadratic time | Documented and mitigated through `max_length`; CLI compare defaults to a limit |
| S-04 | Informational | Regex HTML-tag removal is not sanitization | Documented in API and user guides |
| S-05 | Informational | CLI stdin has a 10 MiB cap | Intentional and documented |

No critical, high or medium finding was identified in the reviewed project scope.

## Verification

- `bandit -q -r src`: 0 findings.
- `pip-audit --path /tmp/aztext-clean/lib/python3.12/site-packages`: no known vulnerabilities found in the isolated development environment. The local AzText project is not available from PyPI to the auditor, and AzText declares no runtime dependencies.
- The initial inherited Python environment contained vulnerable old versions of pip, setuptools and wheel. The clean verification virtual environment was upgraded before its audit; its audit was clean.
- Source search found no dynamic evaluation, shell or subprocess execution in the library, network clients, or file-opening calls.
- GitHub workflow has `contents: read`, disables checkout credential persistence, defines no publishing credentials or publication step, and pins all third-party Actions to official upstream commit IDs.
- Action commit IDs were checked via the official GitHub API tag references and `git ls-remote`:
  - `actions/checkout@v4`: `11d5960a326750d5838078e36cf38b85af677262`
  - `actions/setup-python@v5`: `a26af69be951a213d495a4c3e4e4022e16d87065`
  - `actions/upload-artifact@v4`: `ea165f8d65b6e75b540449e92b4886f43607fa02`

## Remaining limitations

The audit is a source-level engineering review, not an external penetration test. GitHub Actions has not run on a remote repository. Quadratic algorithms remain a caller-managed resource risk when library inputs are unbounded; callers processing untrusted text should set `max_length`.
