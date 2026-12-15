# AzText - Implementation Plan and Task Status

Status values: VERIFIED = checked by a command whose output was examined.

The table below preserves the 2026-12-14 verification snapshot for the published 1.0.0 release. Counts of 873 tests and 100% coverage are historical, not the latest candidate results. Current verification for the unpublished 1.0.1 source candidate is recorded after the table and in `TEST_REPORT.md`.

| Task | Location | Verification command | Result | Status |
|---|---|---|---|---|
| Arabic normalization | `src/aztext/normalization/arabic.py` | `pytest tests/unit/test_arabic_normalization.py` | pass | VERIFIED |
| English normalization | `normalization/english.py` | `pytest tests/unit/test_english_normalization.py` | pass | VERIFIED |
| Cleaning | `cleaning/cleaner.py` | `pytest tests/unit/test_cleaning.py` | pass | VERIFIED |
| Tokenization | `tokenization/tokenizer.py` | `pytest tests/unit/test_tokenization.py` | pass | VERIFIED |
| Statistics | `analysis/statistics.py` | `pytest tests/unit/test_statistics.py` | pass | VERIFIED |
| Keywords | `analysis/keywords.py` | `pytest tests/unit/test_keywords.py` | pass | VERIFIED |
| Similarity (5 methods) | `similarity/` | `pytest tests/unit/test_similarity_*.py` | pass | VERIFIED |
| Pipelines | `pipelines/pipeline.py` | `pytest tests/unit/test_pipeline.py` | pass | VERIFIED |
| Validation/exceptions | `utils/validation.py`, `exceptions.py` | `pytest tests/unit/test_validation.py` | pass | VERIFIED |
| CLI | `cli.py` | `pytest tests/integration/test_cli.py` | pass | VERIFIED |
| Tests (historical 873) | `tests/` | `pytest` on 3.10-3.13 | 873 pass in the 2026-12-14 snapshot | HISTORICAL |
| Coverage (historical) | - | `pytest --cov=aztext --cov-branch` | 100% in the 2026-12-14 snapshot | HISTORICAL |
| Lint/format/types | - | `ruff check .`, `ruff format --check .`, `mypy` | clean | VERIFIED |
| Security audit | `SECURITY_AUDIT.md` | bandit, pip-audit, greps | no High/Med | VERIFIED (S-02 open, Low) |
| Benchmarks | `benchmarks/`, `docs/en/benchmarks.md` | `python benchmarks/bench.py` | recorded (3.13 only) | VERIFIED |
| Docs EN + AR | `README*.md`, `docs/` | `pytest tests/integration/test_docs.py` | pass | VERIFIED (code examples); Arabic prose not reviewed by a native reviewer |
| CI workflow | `.github/workflows/ci.yml` | GitHub Actions on push and pull request | Executed on `main` and PR branches; see current Actions history and `TEST_REPORT.md` | VERIFIED |
| Packaging | `pyproject.toml`, `dist/` | `python scripts/verify_distribution.py` | verified | VERIFIED |
| Publishing | `.github/workflows/publish-pypi.yml` | Existing release workflow run `49404497035` | AzText 1.0.0 was published successfully; no new release is part of this task | VERIFIED (existing release) |

## Quality-hardening candidate verification (2026-12-16)

The candidate is source version `1.0.1`, prepared but not published. The 937-test suite passed on CPython 3.12.3/Linux aarch64 with 99% coverage (810 statements, 3 missed; 220 branches, 1 partial). Ruff lint and formatting, MyPy strict on 24 source files, Bandit, pip-audit, documentation examples, local Markdown links, SVG XML parsing, and distribution verification passed. The candidate wheel and sdist passed Twine checks and clean-install API/CLI smoke tests. See `TEST_REPORT.md` for commands and detailed results.

GitHub CI is an independent merge gate: require successful CI on the pull request and verify the post-merge run on `main`. No publication was performed as part of this candidate preparation.
