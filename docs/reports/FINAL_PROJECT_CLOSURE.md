# AzText final engineering closure report

**Status date:** 2026-12-20
**Repository:** [azzam-mutlaq-dev/aztext](https://github.com/azzam-mutlaq-dev/aztext)
**Starting `main` commit:** `5467b98d554635a5b32247e183004780b4c3a59e`
**Working branch:** `engineering/final-closure-2026-12-19`
**PR:** [#9](https://github.com/azzam-mutlaq-dev/aztext/pull/9), open; final proposed changes are not yet merged.
**Outcome:** **PROJECT NOT FULLY CLOSED** while final-diff review, current-head CI, merge and post-merge CI remain outstanding.

## Executive decision

This report records the remaining closure work authorized by the project owner. The owner approved preserving and archiving the existing Arabic documentation while making current public documentation English-only. The owner also explicitly accepted the resource risk of retaining `max_length=None` as the backward-compatible Python API default. That risk remains a limitation; it is not represented as a fixed vulnerability.

No library algorithm, runtime behavior, public signature, package version, release workflow or publishing configuration is changed by the archival and testing work. The proposed changes remain on the existing PR #9. Do not declare closure until a genuinely independent reviewer completes a review of the final proposed diff, all 14 CI jobs pass on the latest PR head, the PR is merged, and CI succeeds on the actual merge commit.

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

**Status: pending.** The earlier completed fresh-context review inspected the base commit `5467b98d554635a5b32247e183004780b4c3a59e`, not this proposed diff, so it is not used as approval of the current changes. That baseline review reported no Critical/High issue, one Medium resource-limit concern and one Low ZWJ-count documentation error; the Low item was corrected in the earlier PR work. The previous attempted final-diff review stopped before a conclusion and is not counted.

A new independent reviewer must inspect the actual final PR diff and report reviewer identity/context, Critical/High/Medium/Low findings with evidence and affected files, compatibility, correctness, Unicode, docs, benchmarks, packaging, security and workflow coverage, and a clear approve/reject decision. This report must be updated with that completed result. No approval is claimed until then.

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

**Current proposed diff CI:** pending. The final 14 job results must be listed here after all 12 Python/OS matrix jobs, Bandit/dependency audit and distribution build pass on the latest PR commit. Do not treat a prior-head result as a check on a newer SHA.

**PR merge:** pending. **Post-merge CI:** not applicable until PR #9 is merged; after merge, record the exact main merge SHA and the run/job results here. No merge is authorized until independent review and current-head CI are complete.

## Release protection

The package version on the working source remains the unpublished candidate `1.0.1`. PyPI's published version remains `1.0.0`; its wheel SHA-256 is `567fb67692d0ade288a7f18067f45f94247ac7c7ffcd0a908f0ef80a10d0a880` and sdist SHA-256 is `99e432f26a818167750b326971904a1ed3d114624121c7d6ce8731b7d5c18101`. The existing `v1.0.0` tag reference remains `5959ed16d2ce7ded75de4402525eda289821c357`. No new version was uploaded, no release tag was created, and no Trusted Publishing setting was changed.

## Separate engineering ratings

Scores are engineering estimates, not certification; they reflect evidence currently available and deduct for stated limitations.

| Area | Score / 10 | Rationale |
|---|---:|---|
| Algorithm correctness | 9.0 | Reference and regression evidence is strong but not a proof over all inputs. |
| API compatibility | 9.5 | Public behavior/default preserved; final independent review remains pending. |
| Arabic and Unicode | 8.5 | 220 checked assertions pass; not exhaustive Unicode or linguistic equivalence. |
| Security and resource control | 8.0 | Audits show no known issue; accepted unbounded Python default remains a caller-managed risk. |
| Performance and memory | 8.5 | Reproducible single-host measurements with stated limits and sampling caveats. |
| Tests and CI | 8.0 | Local suite and prior CI pass; current-head CI and post-merge CI remain outstanding. |
| Packaging | 9.0 | Current sdist preserves archive, wheel and clean install pass; cross-platform build CI pending. |
| Documentation | 8.5 | Current navigation is English-only and Arabic material is preserved; final review pending. |
| Release protection | 9.5 | PyPI 1.0.0 and v1.0.0 remain unchanged; this does not imply a review of external account settings. |

## Remaining acceptance conditions

1. Complete and record an independent review of the actual final PR diff; resolve Critical/High and justified Medium findings or document explicit acceptance.
2. Pass all 14 required CI jobs on the latest PR head and record every result.
3. Merge PR #9 only after those conditions pass and repository permissions allow it.
4. Verify CI on the actual post-merge `main` commit and record its result.
5. Reconfirm the final repository/working-tree state and the unchanged PyPI 1.0.0 artifacts and `v1.0.0` tag.

Until those checks are complete, the result remains **PROJECT NOT FULLY CLOSED**. Do not claim 100% completion.
