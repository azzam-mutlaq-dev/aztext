# AzText test report: 1.0.0 release and 1.0.1 candidate

## Final closure attempt (2026-12-19 onward; documentation and resource-risk decisions approved)

Started from `main` at `5467b98d554635a5b32247e183004780b4c3a59e` on branch
`engineering/final-closure-2026-12-19`. The owner approved archiving all former Arabic
documentation without deletion and explicitly accepted the residual risk of the compatible
`max_length=None` Python default. The Arabic root README, former active Arabic guides, and
historical Arabic reports are retained under `docs/archive/legacy-arabic/`; active public
documentation and navigation are English-only. The default was not changed, and a new
regression test covers default/`None` behavior and explicit-limit rejection.

The prior check on commit `9300cc8294841982680cc6213cab9f4c66c92ef6` passed locally and its
[CI run 50544509803](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50544509803)
passed 14/14 jobs. That run predates the archive and regression-test changes and is historical
evidence only. The current local re-check after the archive changes produced:

| Check | Current result |
|---|---|
| Full suite with branch coverage | 947 passed on CPython 3.12.3 / Linux aarch64; 99% (837 statements, 1 missed; 228 branches, 1 partial) |
| Documentation tests | Active navigation excludes archived Arabic guides; archived Markdown examples remain executable |
| Ruff | `check .` passed; `format --check .` passed (128 files) |
| MyPy | Passed on 24 source files |
| Bandit / pip-audit | No Bandit findings; no known dependency vulnerabilities |
| Distribution verifier | Passed; wheel 31 files and sdist 143 files; current English guides and Arabic archive verified byte-for-byte; clean install and API/CLI checks passed |
| Relative Markdown links | 92 checked; zero broken |
| Twine | Wheel and sdist passed |
| Resource-limit regression | Default and explicit `None` remain unbounded for both quadratic methods; explicit exceeded limits raise `AzTextValueError` |
| Release invariant | Local candidate `1.0.1` only; no upload or tag; published `1.0.0` and `v1.0.0` remain protected |

The latest fully documented CI checkpoint is `4b4022f4fa1f0d2aa7e058fb2408accac06fe59f`; it passed all 14 required jobs. A separate fresh-context independent reviewer approved that reviewed diff with no Critical/High/Medium finding. The review noted report metadata lagged the PR head; this update now distinguishes that completed checkpoint from subsequent report-only commits. Check the live PR for required checks on its latest SHA before merge. PR #9 remains unmerged, and post-merge CI still requires verification.

### Latest fully documented PR #9 CI checkpoint: `4b4022f4fa1f0d2aa7e058fb2408accac06fe59f`

Run [50548843268](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50548843268) completed with conclusion `success` (14/14 jobs):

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

The independent review examined the 40-path diff, checked compatibility, correctness, Unicode, documentation, benchmarks, packaging, security and workflows, and ran 113 focused tests successfully. It returned **APPROVE** with no Critical/High/Medium findings. Its Low benchmark note is that some actual input lengths are one point shorter than the target-size label; actual lengths are present in the JSON, so this is non-blocking. The reviewer also noted that report metadata lagged the PR head; this corrected report-only follow-up is to be rechecked before merge. The reviewer did not independently query PyPI or the remote tag; the current task separately rechecked these invariants.

Earlier local evidence on the pre-archive candidate, to be distinguished from the re-run for
this update:

| Check | Prior result on pre-archive working tree |
|---|---|
| Full test suite with branch coverage | 942 passed on CPython 3.12.3 / Linux aarch64; 99% (837 statements, 1 missed; 228 branches, 1 partial) |
| Independent Arabic/Unicode audit | 220/220 assertions passed; Unicode database 15.0.0; no confirmed defect in the checked matrix |
| Ruff | `check .` and `format --check .` passed (126 files) |
| MyPy | Passed on 24 source files |
| Bandit / pip-audit | No Bandit findings; no known dependency vulnerabilities |
| Similarity benchmark | 118/118 cases completed; CPython 3.12.3 / Linux aarch64; two timed repetitions per case |
| Wheel/sdist | Candidate `1.0.1` built locally; Twine and verifier passed; wheel 31 files, sdist 137 files; clean install and API/CLI smoke checks passed |
| Release invariant | No PyPI upload or new tag; published `1.0.0` and `v1.0.0` unchanged |

### Historical PR #9 CI results on `0b9cb9e364814724be48c22ff3df55f2fa6a324b`

Run [50543340105](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50543340105) completed successfully. It had zero cancelled, failing or skipped jobs.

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

The benchmark's raw results are in [`benchmarks/results/similarity_memory_py312_aarch64.json`](benchmarks/results/similarity_memory_py312_aarch64.json), and its harness is [`benchmarks/similarity_memory.py`](benchmarks/similarity_memory.py). The run measured wall time, process CPU time, `tracemalloc` peak and process RSS high-water mark. RSS includes the interpreter/import baseline and is not sampled live memory. Full methods, limits and results are documented in [`docs/reports/FINAL_PROJECT_CLOSURE.md`](docs/reports/FINAL_PROJECT_CLOSURE.md).

The completed independent fresh-context review examined the base commit, not this final diff. It found no Critical or High issue and recorded one Medium resource risk for the unlimited API default and one Low documentation error in the emoji `char_count` example; the latter is corrected in this branch. The default was retained for API compatibility, with clearer warnings. That documentation change does not remove the resource risk for callers that omit a limit. A separate reviewer started on the final diff but stopped before reaching a conclusion because the session ran out of credits; it is not counted as approval.

## Final engineering follow-up (2026-12-19; merged)

This work is based on `main` at `764a95bcebdcc55518d642383fedc19d`. It was merged through
[PR #7](https://github.com/azzam-mutlaq-dev/aztext/pull/7) at
`f5ae53394960a3c6c713e25929b1f3eb21bdec0e`. It changes the frequency-distribution mapping
to prevent `dict` base-class mutation bypasses, clarifies that pipeline immutability is
structural rather than deep, and adds a reproducible regex scaling harness. Post-merge CI
[run 50398673703](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50398673703)
passed all 14 jobs on the merge commit. It does not change the candidate package version,
publish a release, or create a tag. PyPI remains at `1.0.0`; `v1.0.0` remains unchanged.

| Check | Result |
|---|---|
| Full test suite with branch coverage | 942 passed on CPython 3.12.3 / Linux aarch64; 99% coverage (837 statements, 1 missed; 228 branches, 1 partial) |
| Focused statistics and pipeline tests | 62 passed |
| Ruff lint and format | Passed; 124 files formatted |
| MyPy strict | Passed on 24 source files |
| Bandit | Passed; no findings in source |
| `pip-audit --strict .` | Passed; no known vulnerabilities |
| Wheel/sdist build and verification | Built candidate `1.0.1` locally in `/tmp`; Twine, metadata/content checks, clean install, API and CLI smoke checks passed; no upload |
| Regex scaling run | CPython 3.12.3 / Linux 6.18.38+ aarch64; 432 records, three samples per case; 400k/100k median ratio 3.18×–4.30× (median 4.00×), across 144 case/operation pairs |

The raw scaling samples are in [`benchmarks/results/regex_scaling_py3.12.json`](benchmarks/results/regex_scaling_py3.12.json); the harness is [`benchmarks/regex_scaling.py`](benchmarks/regex_scaling.py). These single-machine measurements are observations, not proof of asymptotic complexity or CI thresholds. A separate external review of the final diff did not finish because that reviewer session exhausted its available credits; no approval from that review is claimed. The code changes were merged after all CI checks succeeded.

## Reliability-hardening verification (2026-12-18)

This follow-up is based on approved commit `584905e8f323b29e2abcd28305c47e245773319d` and was merged through [PR #5](https://github.com/azzam-mutlaq-dev/aztext/pull/5) at `06baba2e319f29739063705153743588b4b899be`. Local verification is recorded above; PR CI and post-merge CI are recorded separately below. PyPI remains at `1.0.0`, and the existing `v1.0.0` tag is unchanged. No release or tag was created.

| Check | Result |
|---|---|
| Full test suite with branch coverage | 942 passed; 99% coverage (830 statements, 1 missed; 228 branches, 1 partial) |
| Unit, edge-case and regression CI group | 733 passed |
| CLI and examples integration tests | 114 passed |
| Ruff lint and format | Passed |
| MyPy | Passed on 24 source files |
| Bandit (`-ll`) | Passed; 0 findings |
| `pip-audit --strict .` | Passed; no known vulnerabilities |
| Distribution build and verification | Passed in a fresh temporary directory; wheel and sdist each passed Twine, metadata/content checks and clean-install API/CLI smoke tests |
| Default comparison guard | A 1,025-character Levenshtein input was rejected at `max_length=1024` before comparison; explicit `--max-length 0` override was tested |
| Performance sample | CPython 3.12.3 / Linux aarch64: Levenshtein 256 chars 0.0227 s, 512 chars 0.1092 s, 1,024 chars 0.4526 s |

The CLI and example tests ran in a clean virtual environment with the unpublished source candidate installed. The complete test suite ran on CPython 3.12.3 / Linux aarch64 with the `ci` Hypothesis profile. The distribution check built the current source candidate version `1.0.1` only into a fresh `/tmp` directory; no PyPI upload was performed. The previous 2026-12-16 candidate record and the older release/merge history below remain historical snapshots.

## PR CI results

Run [50164164347](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347) passed on PR head `44ed7a4ba384df6611d63239a84c97bdbb4bf3ee`. The first attempt cancelled the Python 3.12 / macOS job after the runner did not start; the distribution build was skipped as a dependent job. The workflow was rerun. Every job then completed successfully.

| Job | Result |
|---|---|
| [Python 3.10 / macos-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709885757) | Success |
| [Python 3.10 / ubuntu-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709886124) | Success |
| [Python 3.10 / windows-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709885936) | Success |
| [Python 3.11 / macos-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709885781) | Success |
| [Python 3.11 / ubuntu-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709886121) | Success |
| [Python 3.11 / windows-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709885806) | Success |
| [Python 3.12 / macos-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709886063) | Success |
| [Python 3.12 / ubuntu-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709885873) | Success |
| [Python 3.12 / windows-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709886160) | Success |
| [Python 3.13 / macos-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709886014) | Success |
| [Python 3.13 / ubuntu-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709885848) | Success |
| [Python 3.13 / windows-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709886004) | Success |
| [Bandit and dependency audit](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154709885449) | Success |
| [Build and verify distributions](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50164164347/job/154717455319) | Success |

## Post-merge CI results

Run [50170884357](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357) completed successfully on merge commit `06baba2e319f29739063705153743588b4b899be`. Two earlier attempts cancelled the Python 3.10 / macOS job before it received a runner; the build job was skipped because it depends on the test matrix. The cancelled job was rerun successfully, and the distribution build then passed.

| Job | Result |
|---|---|
| [Python 3.10 / macos-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747621634) | Success on rerun |
| [Python 3.10 / ubuntu-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747622140) | Success |
| [Python 3.10 / windows-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747623540) | Success |
| [Python 3.11 / macos-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747624874) | Success |
| [Python 3.11 / ubuntu-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747623781) | Success |
| [Python 3.11 / windows-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747623756) | Success |
| [Python 3.12 / macos-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747716286) | Success |
| [Python 3.12 / ubuntu-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747708318) | Success |
| [Python 3.12 / windows-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747624519) | Success |
| [Python 3.13 / macos-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747623508) | Success |
| [Python 3.13 / ubuntu-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747623314) | Success |
| [Python 3.13 / windows-latest](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747625349) | Success |
| [Bandit and dependency audit](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154747623899) | Success |
| [Build and verify distributions](https://github.com/azzam-mutlaq-dev/aztext/actions/runs/50170884357/job/154748998717) | Success |

## Quality-hardening candidate verification (2026-12-16)

This section records the local verification of the unpublished source candidate `1.0.1`. It is separate from the 1.0.0 release results and the post-merge CI record below. No new PyPI release or tag was created.

| Check | Result |
|---|---|
| Full test suite (`pytest -q --cov=aztext --cov-branch`) | 937 passed |
| Coverage | 99%: 810 statements, 3 missed; 220 branches, 1 partial |
| Documentation and integration examples | 92 passed |
| Ruff lint and format | Passed |
| MyPy strict | Passed on 24 source files |
| Bandit | Passed; 0 findings |
| `pip-audit .` | No known vulnerable dependencies reported |
| Markdown local links | 71 files checked; no broken local links |
| SVG XML parsing | 13 files parsed successfully |
| Distribution verifier | Passed for wheel and sdist, including metadata, active EN/AR documentation, clean install, API and CLI checks |
| Twine | Both artifacts passed `twine check` |

The tests ran on Linux aarch64 with CPython 3.12.3. The verified candidate wheel contains 31 files and the sdist contains 135 files. Artifacts were built in an empty temporary directory, installed into a clean virtual environment, and exercised through public API and CLI smoke checks.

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
