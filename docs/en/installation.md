# Installation

AzText requires **Python 3.10 or newer** and has **no runtime dependencies**. Version 1.0.0 is published on PyPI.

## Install from PyPI

```console
$ python -m pip install aztext
```

To install a specific release:

```console
$ python -m pip install aztext==1.0.0
```

## Verify the installation

```console
$ aztext --version
aztext 1.0.0
$ python -m aztext --version
aztext 1.0.0
```

## Install from a source checkout

```console
$ git clone https://github.com/azzam-mutlaq-dev/aztext.git
$ cd aztext
$ python -m venv .venv
$ . .venv/bin/activate
$ python -m pip install .
```

The activation command above is for POSIX shells. On Windows PowerShell, activate with `.venv\\Scripts\\Activate.ps1`.

## Development install

The `dev` extra installs pytest, pytest-cov, Hypothesis, Ruff, mypy, build and twine.

```console
$ python -m pip install -e ".[dev]"
```

The package source is pure Python and the CI workflow covers CPython 3.10–3.13 on Ubuntu, macOS and Windows. The release was also installed and exercised from a clean environment. See the [testing guide](testing.md) for project checks.
