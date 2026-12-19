# AzText final engineering closure report

**Status date:** 2026-12-20
**Repository:** [azzam-mutlaq-dev/aztext](https://github.com/azzam-mutlaq-dev/aztext)
**Starting `main` commit:** `5467b98d554635a5b32247e183004780b4c3a59e`
**Working branch:** `engineering/final-closure-2026-12-19`
**Latest fully reviewed/CI-verified PR checkpoint recorded here:** `4b4022f4fa1f0d2aa7e058fb2408accac06fe59f`
**PR:** [#9](https://github.com/azzam-mutlaq-dev/aztext/pull/9); at the last status check it was open and draft. Review and CI passed on the checkpoint above; check the live PR for any later report-only commit checks. Merge and post-merge CI remain outstanding.
**Outcome:** **PROJECT NOT FULLY CLOSED** until merge, post-merge CI and final release/repository checks are complete.

## Executive decision

This report records the remaining closure work authorized by the project owner. The owner approved preserving and archiving the existing Arabic documentation while making current public documentation English-only. The owner also explicitly accepted the resource risk of retaining `max_length=None` as the backward-compatible Python API default. That risk remains a limitation; it is not represented as a fixed vulnerability.

No library algorithm, public signature, package version, release workflow or publishing configuration is changed by the archival and testing work. PR #9 remains the sole change vehicle. An independent review and all 14 CI jobs passed on the latest fully verified checkpoint recorded above; do not declare closure until the live PR's latest required checks pass, PR #9 is merged, and CI succeeds on the actual merge commit.

## Documentation archival and active English-only navigation

The Arabic content is retained, not deleted. The following historical material was moved into the existing archival tree:

| Previous location | Preserved location |
|---|---|
| `README.ar.md` | `docs/archive/legacy-arabic/original-root/README.ar.original` (byte-for-byte source snapshot) and `docs/archive/legacy-arabic/root-README.ar.md` (archived copy with repaired historical links) |
| `docs/ar/*.md` | `docs/archive/legacy-arabic/current-guides/*.md` |
| `docs/reports/final-engineering-review-2026-12-19.md` | `docs/archive/legacy-arabic/reports/final-engineering-review-2026-12-19.md` |
| `docs/reports/repository-audit-2026-12-15.md` | `docs/archive/legacy-arabic/reports/repository-audit-2026-12-15.md` |
| Prior Arabic version of this closure report | `docs/archive/legacy-arabic/reports/FINAL_PROJECT_CLOSURE_2026-12-20.ar.md` |

The existing legacy archive was retained. Its archive notice now distinguishes the prior active guides and reports from current documentation. The root README and `docs/README.md` link only to English current guides. `CONTRIBUTING.md` now directs contributors to update active English documentation; Arabic strings remain valid in examples where they demonstrate supported input. Old direct links to `docs/ar` were removed from current navigation. Historic text in archived records is preserved as an archive and may describe the repository as it existed at the time.

`tests/integration/test_docs.py` now checks that the old root README and `docs/ar` active paths are absent, that representative Arabic archive records exist, and that active documentation does not link to archived guides. `scripts/verify_distribution.py` verifies current English guides and byte-for-byte archived Markdown in the sdist, and rejects an active root `README.ar.md`. `MANIFEST.in` no longer includes a root Arabic README; recursive documentation inclusion retains the archive under its archival path. The wheel remains code-only.

## Similarity resource-limit decision

The public API default remains `max_length=None`; no limit was silently introduced. Python callers using Levenshtein and Sequence similarity can invoke O(mn) worst-case CPU work when no limit is supplied. The default is intentionally retained for backward compatibility. The project owner explicitly accepts this residual resource risk. It is not resolved by documentation or by CLI limits.

The active similarity guide and API docstrings explain the complexity and that `None` disables the guard. Callers processing untrusted or potentially large inputs are instructed to supply a policy-appropriate explicit `max_length`. Regression coverage verifies that both quadratic methods continue to accept inputs above the CLI's 1,024-code-point default when the Python limit is omitted or explicitly `None`, and that an explicit exceeded limit raises `AzTextValueError`. No public signature or runtime behavior was changed.

## Independent final review

**Status: APPROVED for the reviewed diff at checkpoint `4b4022f4fa1f0d2aa7e058fb2408accac06fe59f`.** A fresh-context independent reviewer (separate from the primary task agent; no files modified) inspected the 40-path diff from base `5467b98d554635a5b32247e183004780b4c3a59e` and ran focused checks (113 tests passed). Decision: **APPROVE**. The reviewer noted that earlier report metadata named `2f253df…`; this report-only correction now distinguishes the last fully verified checkpoint from later PR metadata commits. Verify current checks on the live PR before merge.

| Severity | Finding and evidence | Disposition |
|---|---|---|
| Critical | None | — |
| High | None | — |
| Medium | None confirmed. The O(mn) residual risk from `max_length=None` is intentionally retained for compatibility, explicitly accepted by the owner, and documented/tested; it is not described as fixed. | Accepted residual limitation, not a blocker. |
| Low | `benchmarks/similarity_memory.py` and `benchmarks/results/similarity_memory_py312_aarch64.json`: `size_code_points` denotes target sizes, while some actual input lengths are one code point shorter; both actual lengths are recorded in JSON and docs describe target-size grouping. | Non-blocking; clarify target-size labels in future benchmark presentation. |
| Low | Review of commit `4b4022f…` found that the reports labeled checkpoint `2f253df…` as current and cited its older CI run. | This report-only update labels `4b4022f…` as the last fully verified checkpoint and directs readers to the live PR for later checks; recheck the wording before merge. |

The reviewer explicitly assessed compatibility/runtime correctness, Unicode and Arabic documentation, benchmarks, packaging, security/dependencies, workflows, and release controls. No runtime/API/version/publishing change or Critical/High/Medium finding was identified. The reviewer did not independently query PyPI or the remote tag in that review; this task separately rechecked both and records the result under Release protection. The Low benchmark-label note remains non-blocking: target sizes are stated, and actual input lengths are in the JSON.

## Arabic and Unicode validation

A separate independent audit on CPython 3.12.3 with Unicode database 15.0.0 passed **220/220 assertions** over Arabic and English normalization, NFC/NFD, diacritics, digits, whitespace, punctuation, symbols, emoji, ZWJ/ZWNJ, tokenization, statistics, all five similarity methods and pipelines. No defect was confirmed in that matrix. It does not establish linguistic equivalence or exhaustively cover Unicode.

Archiving does not change AzText's support for Arabic text. Current English guides continue to document Arabic processing, and active examples may contain Arabic text as test data.

## Performance and memory evidence

`benchmarks/similarity_memory.py` completed **118/118 cases** on CPython 3.12.3, Linux 6.18.38+, glibc 2.39, aarch64. The harness used one warm-up and two timing repetitions per case in fresh child processes, recording wall time, process CPU time, `tracemalloc` peak and `resource.getrusage(...).ru_maxrss` high-water RSS. Inputs included Arabic, English, mixed, Unicode-heavy and bounded adversarial cases. Levenshtein and Sequence were capped at 2,048 code points (adversarial cases at 512); lexical measures were measured up to 100,000 code points.

| Code points | Levenshtein (s) | Sequence (s) | Jaccard (s) | Cosine (s) | Overlap (s) | Max traced allocation | Max RSS high-water |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 0.001495 | 0.000105 | 0.000020 | 0.000032 | 0.000020 | 7.0 KiB | 16.1 MiB |
| 512 | 0.107586 | 0.004211 | 0.000085 | 0.000102 | 0.000086 | 57.9 KiB | 16.1 MiB |
| 2,048 | 1.898676 | 0.065472 | 0.000324 | 0.000352 | 0.000303 | 148.0 KiB | 16.7 MiB |
| 4,096 | not run | not run | 0.000601 | 0.000668 | 0.000604 | 137.8 KiB | 16.4 MiB |
| 16,384 | not run | not run | 0.002364 | 0.002612 | 0.002369 | 548.4 KiB | 17.4 MiB |
| 100,000 | not run | not run | 0.015166 | 0.016877 | 0.015018 | 3,320.6 KiB | 24.7 MiB |

RSS is a process high-water mark including the Python interpreter and imports, not sampled live allocation. `tracemalloc` covers traced Python allocations, not all native memory. CPU/wall median ratio at sizes 512 and above ranged from 0.968 to 1.000. This is a single-host observation, not a general performance guarantee, asymptotic proof or CI threshold. Raw data is in `benchmarks/results/similarity_memory_py312_aarch64.json`; detailed caveats are in `docs/en/benchmarks.md`.

## Local verification and packaging

The prior complete local verification on CPython 3.12.3 / Linux aarch64 reported 942 tests passed and 99% coverage (837 statements, one missed; 228 branches, one partial), Ruff lint/format success, MyPy success on 24 source files, zero Bandit findings, and no known vulnerabilities from `pip-audit --strict .`. The fresh local candidate wheel and sdist passed Twine, the distribution verifier and clean-install API/CLI smoke tests; the wheel contained 31 files and the sdist 137 before adding archived guide copies.

After this archival update, the full test suite passed **947 tests** with 99% coverage (837 statements, one missed; 228 branches, one partial) in a clean editable-install development environment. Ruff lint and format checks passed after formatting; MyPy passed on 24 source files; Bandit reported no findings; `pip-audit --strict .` found no known vulnerabilities. A local-link scan checked 92 relative Markdown links with zero broken. The distribution verifier built the unpublished local candidate `1.0.1`: the wheel contained 31 files and the sdist 143 files, including byte-for-byte archival copies and current English guides. Twine checks and clean-venv installation/API/CLI checks passed. No artifact was uploaded.

These local results are Linux/aarch64 and CPython 3.12.3 only. They do not substitute for the required GitHub Actions matrix.

## PR CI, merge and post-merge verification

PR #9 was initially tested at `0b9cb9e364814724be48c22ff3df55f2fa6a324b` by [run 50543340105](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50543340105), with all 14 jobs successful. The status-record commit `9300cc8294841982680cc6213cab9f4c66c92ef6` was then tested separately by [run 50544509803](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50544509803), also 14/14 successful. Those runs predate the currently proposed archive and regression changes.

**Latest fully documented PR CI checkpoint:** [run 50548843268](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50548843268), SHA `4b4022f4fa1f0d2aa7e058fb2408accac06fe59f`, completed successfully, 14/14 jobs. Confirm checks on the live PR for subsequent report-only commits.

| Job | Result |
|---|---|
| Python 3.10 / macos-latest | Success |
| Python 3.10 / ubuntu-latest | Success |
| Python 3.10 / windows-latest | Success |
| Python 3.11 / macos-latest | Success |
| Python 3.11 / ubuntu-latest | Success |
| Python 3.11 / windows-latest | Success |
| Python 3.12 / macos-latest | Success |
| Python 3.12 / ubuntu-latest | Success |
| Python 3.12 / windows-latest | Success |
| Python 3.13 / macos-latest | Success |
| Python 3.13 / ubuntu-latest | Success |
| Python 3.13 / windows-latest | Success |
| Bandit and dependency audit | Success |
| Build and verify distributions | Success |

**PR merge:** pending. **Post-merge CI:** not applicable until PR #9 is merged; after merge, record the exact main merge SHA and job results.

## Release protection

The package version on the working source remains the unpublished candidate `1.0.1`. PyPI's published version remains `1.0.0`; its wheel SHA-256 is `567fb67692d0ade288a7f18067f45f94247ac7c7ffcd0a908f0ef80a10d0a880` and sdist SHA-256 is `99e432f26a818167750b326971904a1ed3d114624121c7d6ce8731b7d5c18101`. The existing `v1.0.0` tag reference remains `5959ed16d2ce7ded75de4402525eda289821c357`. No new version was uploaded, no release tag was created, and no Trusted Publishing setting was changed.

## Separate engineering ratings

Scores are engineering estimates, not certification; they reflect evidence currently available and deduct for stated limitations.

| Area | Score / 10 | Rationale |
|---|---:|---|
| Algorithm correctness | 9.0 | Reference and regression evidence is strong but not a proof over all inputs. |
| API compatibility | 9.5 | Public behavior/default preserved; independent review approved the reviewed diff. |
| Arabic and Unicode | 8.5 | 220 checked assertions pass; not exhaustive Unicode or linguistic equivalence. |
| Security and resource control | 8.0 | Audits show no known issue; accepted unbounded Python default remains a caller-managed risk. |
| Performance and memory | 8.5 | Reproducible single-host measurements with stated limits and sampling caveats. |
| Tests and CI | 8.5 | Local suite and 14/14 jobs on the latest fully documented PR checkpoint pass; verify later PR commits and post-merge CI separately. |
| Packaging | 9.0 | Current sdist preserves archive; local clean install and current CI build job pass. |
| Documentation | 9.0 | Current navigation is English-only, Arabic material is preserved, and independent review approved with one non-blocking benchmark-label note. |
| Release protection | 9.5 | PyPI 1.0.0 and v1.0.0 remain unchanged; this does not imply a review of external account settings. |

## Remaining acceptance conditions

1. Recheck the report-only follow-up diff, then update PR #9 from draft and merge only if repository permissions and required checks allow it.
2. Verify CI on the actual post-merge `main` commit and record its result.
3. Reconfirm the final repository/working-tree state and unchanged PyPI 1.0.0 artifacts and `v1.0.0` tag.

Until merge and post-merge verification are complete, the result remains **PROJECT NOT FULLY CLOSED**. Do not claim 100% completion.
