# AzText - Execution Log

| Step | What | Result |
|---|---|---|
| 1 | Read skills pack, installed `.claude/skills`, copied pack docs to `docs/skills-pack` | done |
| 2 | (Pitfall guarded, not a shipped defect) alef collapse could be non-idempotent when tatweel/diacritic removal brings a madda mark next to alef | design review | handled in implementation; `tests/regression` r2 + idempotence property |
| 3 | Implemented modules A-I, public API, CLI | done |
| 4 | Wrote tests (unit, edge, integration, regression), docs tests, examples tests | 873 pass |
| 5 | Installed Python 3.10-3.13 via uv, ran suite on each | all pass |
| 6 | Benchmarks on 3.13 (`--repeat 7`) | `benchmarks/results/py3.13.*` |
| 7 | Built wheel + sdist, `scripts/verify_distribution.py` | verified |
| 8 | Security review (bandit, pip-audit, greps, scaling test) | `SECURITY_AUDIT.md` |

## Defects found and fixed
| # | Defect | Root cause | Fix / regression test |
|---|---|---|---|
| 1 | Combining mark after punctuation became a stray word token (Hypothesis) | word regex could start with a mark | words must start with `\w`; `tests/regression` r1 |
| 2 | `normalize_arabic` alef handling not idempotent for some option combinations | order of collapse vs madda removal | r2 + idempotence property |
| 3 | `analyze_text("_")` gave 0 sentences | `isalnum()` false for `_` | count `_`; r3 |
| 4 | `Keyword.count` shadowed `tuple.count` (mypy) | NamedTuple field name | renamed `frequency`; CLI JSON key stays `count` |
| 5 | sdist lacked tests/docs/CHANGELOG | no MANIFEST.in | added MANIFEST.in; verifier updated |
| 6 | verify script mis-parsed version | `split('"')` hit docstring | regex |
| 7 | Several doc examples had wrong outputs / missing imports | hand-written | corrected; now enforced by docs tests |
| 8 | bandit B101 `assert` in CLI | type narrowing | removed (SECURITY_AUDIT S-01) |

Wrong *test expectations* (code was right) were corrected, not the code, only after
checking the intended behavior; no assertion was weakened (a vacuous `or True` was removed).

## Decisions
- Levenshtein alternative loop was ~19% faster: not adopted.
- Classifier set to Beta (CI not yet run on real GitHub, Linux-only verification).
- Nothing committed, pushed or published.


## Recovery and release preparation (2026-12-14)

| Step | What | Result |
|---|---|---|
| 9 | Extracted archive to `/home/ubuntu/aztext-release`; no original `.git` history or remote was present | confirmed |
| 10 | Installed declared development extras and ran Ruff, formatting, strict MyPy and Bandit | all clean |
| 11 | First full run from an editable install | 856 passed, 17 failed because isolated `-I` tests cannot import editable source, and the console entry-point was not present in the interpreter's adjacent scripts directory. Failures were test-environment setup, not product regressions. |
| 12 | Built wheel/sdist, installed the wheel into `/tmp/aztext-clean`, reran all tests from outside the project with the installed wheel | 873 passed, 0 failed, 0 skipped; 100% line and branch coverage |
| 13 | Adapted console-script integration test to locate `aztext.exe` on Windows | change added; Linux run remains green |
| 14 | Queried official GitHub API and `git ls-remote` for all three CI action SHAs; pinned them; expanded CI matrix to 3 operating systems × 4 Python versions | completed locally; remote CI cannot run without repository access |
| 15 | Ran clean-environment `pip-audit`, Bandit, distribution verifier and Twine checks | audit clean; verifier and Twine passed |
| 16 | Checked credentials/remotes | no GitHub remote, GitHub token or PyPI token was configured; no external push or publication attempted |

The isolated interpreter failures in step 11 were fixed operationally by testing the actual built wheel in a clean venv, matching the package verification purpose. No assertions were weakened.
