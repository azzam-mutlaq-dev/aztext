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

The audit is a source-level engineering review, not an external penetration test. As of the review snapshot dated 2026-12-14, GitHub Actions had not run on a remote repository. The later CI evidence above does not change what had run at that snapshot. Quadratic algorithms remain a caller-managed resource risk when library inputs are unbounded; callers processing untrusted text should set `max_length`.

## Engineering follow-up (2026-12-16)

A separate read-only review covered normalization, validation, analysis, similarity algorithms, pipelines, CLI, public exports, adversarial inputs, distribution configuration, documentation and visual assets. It reproduced five defects outside the 2026-12-14 snapshot. All were fixed in the untagged 1.0.1 candidate and received regression coverage:

| Finding | Resolution |
|---|---|
| Combining marks could be left orphaned when an unmarked English stopword prefix was removed. | Stopword matching now keeps Unicode combining marks with the word; regression tests cover marked and unmarked inputs. |
| `cosine_from_counts` accepted negative values and could return a score outside `[0, 1]`. | The low-level function rejects non-integer and negative counts with AzText exceptions. |
| Levenshtein prefix/suffix trimming copied sequence slices, exceeding the documented extra-space bound for skewed inputs. | Trimming now uses indices and retains O(min(m,n)) rolling-row memory. A no-slicing regression sequence verifies this. |
| `TextPipeline.pipe(..., name="")` silently substituted the callable name. | Explicit names, including the empty string, are preserved and covered by a regression test. |
| The feature overview SVG contained an unescaped ampersand and was not valid XML. | The text uses `&amp;`; all 13 repository SVG files parse as XML. |

Other audited areas had no additional reproducible finding in the reviewed scope. This remains an engineering source review, not a penetration test. The 1.0.1 candidate has not been tagged or published.

The candidate's CI Actions are pinned to verified Node.js 24 commits: checkout `3d3c42e5aac5ba805825da76410c181273ba90b1`, setup-python `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`, upload-artifact `043fb46d1a93c77aae656e7c1c64a875d1fc6a0a`, and download-artifact `9000827ccba6bdab643e8b6fd33ac0654aef8333`. Release publishing remains configured for PyPI Trusted Publishing via OIDC; the workflow was not dispatched.
