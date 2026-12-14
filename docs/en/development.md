# Development guide

## Layout

```text
src/aztext/
  __init__.py            public exports (no import-time work)
  _version.py            single source of truth for the version
  exceptions.py          AzTextError, AzTextTypeError, AzTextValueError, PipelineError
  stopwords.py           small default stopword sets
  normalization/         arabic.py, english.py
  cleaning/cleaner.py
  tokenization/tokenizer.py
  analysis/              statistics.py, keywords.py
  similarity/            algorithms.py (pure), metrics.py (string API)
  pipelines/pipeline.py
  utils/                 validation.py, unicode.py (internal helpers)
  cli.py, __main__.py
tests/{unit,integration,regression,edge_cases}
benchmarks/  scripts/  examples/  docs/
```

Dependency direction (no cycles): `utils`, `exceptions`, `stopwords` ← `normalization`,
`tokenization`, `cleaning` ← `analysis`, `similarity` ← `pipelines` ← `cli`.

## Rules

- Standard library only in `src/`; dev tools live in the `dev` extra.
- Public functions validate input at the boundary (type → `TypeError`,
  value → `ValueError`), never coerce with `str()`, never mutate, never use
  global mutable state.
- Regexes must be linear-time on adversarial input; add a case to
  `tests/edge_cases/test_adversarial_inputs.py` for every new pattern.
- Fix = failing regression test first (`tests/regression`).

## Commands

```console
$ pip install -e ".[dev]"
$ ruff check . && ruff format --check . && mypy
$ pytest --cov=aztext --cov-branch --cov-report=term-missing
$ python benchmarks/bench.py --repeat 7
$ python scripts/verify_distribution.py     # build + clean-venv install check
```

## Release

See `RELEASE_CHECKLIST.md`. Publishing (PyPI, tags, GitHub releases) is a manual
step that requires explicit maintainer authorization.
