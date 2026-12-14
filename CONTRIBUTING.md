# Contributing to AzText

Thank you for helping! Please read the [Code of Conduct](CODE_OF_CONDUCT.md).

## Setup

```console
$ python -m venv .venv && . .venv/bin/activate
$ pip install -e ".[dev]"
```

## Before opening a pull request

```console
$ ruff check .
$ ruff format --check .
$ mypy
$ pytest --cov=aztext --cov-branch --cov-report=term-missing
```

All four must pass. Please also:

1. Add tests with **exact expected outputs** for every behavior you add or
   change; add a regression test for every bug fix.
2. Keep the core free of runtime dependencies and of network/file/subprocess
   access. No `eval`, `exec` or `pickle`.
3. Keep Arabic transformations that can collapse distinctions **opt-in**, and
   document every affected code point.
4. Do not describe lexical features as semantic, and do not add claims the code
   does not support.
5. Update `CHANGELOG.md` and the English **and** Arabic docs for user-visible
   changes. Docs examples (`pycon` / `console` blocks) are executed by the test
   suite.

See [docs/en/development.md](docs/en/development.md) for architecture notes.
