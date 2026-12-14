# Contributing to AzText

Thanks for considering a contribution. Please read the [Code of Conduct](CODE_OF_CONDUCT.md) before participating.

## Set up a development environment

```console
$ python -m venv .venv
$ . .venv/bin/activate
$ python -m pip install -e ".[dev]"
```

The activation command is for POSIX shells. In Windows PowerShell, use `.venv\\Scripts\\Activate.ps1`.

## Run the project checks

```console
$ ruff check .
$ ruff format --check .
$ mypy
$ HYPOTHESIS_PROFILE=ci pytest --cov=aztext --cov-branch --cov-report=term-missing
```

These checks match the local quality gates and the GitHub Actions workflow. The CI matrix also runs on supported Python versions and operating systems.

## Contribution guidelines

- Add exact expected-output tests for behavior you add or change. Include a regression test for bug fixes.
- Keep runtime code free of third-party dependencies, network access, file access and subprocess execution.
- Keep potentially lossy Arabic orthographic folds opt-in. Document the affected characters.
- Describe lexical behavior as lexical. Do not claim semantic, morphological or machine-learning capabilities.
- Update the active English documentation for user-visible changes. The historical Arabic documentation under `docs/archive/legacy-arabic/` is preserved and is not part of the active update workflow.
- Run the documentation examples. The test suite executes `pycon` blocks and CLI commands in `console` blocks.

See the [development guide](docs/en/development.md) for the source layout and additional checks. Pull requests should explain the user-visible change, the verification performed and any compatibility impact.
