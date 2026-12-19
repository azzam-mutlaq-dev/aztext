# Contributing to AzText

Thanks for considering a contribution. Please read the [Code of Conduct](CODE_OF_CONDUCT.md) before participating.

## Development environment and checks

Follow the [Development guide](docs/en/development.md) for virtual environment setup, POSIX and PowerShell activation, quality checks, benchmarks, and distribution verification. That guide is the single source for development commands and explains how local checks correspond to the CI matrix.

## Contribution guidelines

- Add exact expected-output tests for behavior you add or change. Include a regression test for bug fixes.
- Keep runtime code free of third-party dependencies, network access, file access and subprocess execution.
- Keep potentially lossy Arabic orthographic folds opt-in. Document the affected characters.
- Describe lexical behavior as lexical. Do not claim semantic, morphological or machine-learning capabilities.
- Update the active English documentation for user-visible changes. Historical Arabic documentation is preserved under `docs/archive/legacy-arabic/` and is not part of the active documentation workflow. Arabic strings may be used where needed to demonstrate supported input behavior.
- Run the documentation examples. The test suite executes `pycon` blocks and CLI commands in `console` blocks.

Pull requests should explain the user-visible change, the verification performed and any compatibility impact.
