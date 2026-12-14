# Installation

AzText requires **Python 3.10 or newer** and has **no runtime dependencies**.

AzText 1.0.0 is not published on PyPI. Install from source or from a wheel:

```console
$ git clone <repository-url> aztext && cd aztext
$ python -m venv .venv && . .venv/bin/activate
$ pip install .
```

From a built wheel:

```console
$ python -m build
$ pip install dist/aztext-1.0.0-py3-none-any.whl
```

Verify:

```console
$ aztext --version
aztext 1.0.0
$ python -m aztext --version
aztext 1.0.0
```

Development install (adds pytest, Hypothesis, Ruff, mypy, build, twine):

```console
$ pip install -e ".[dev]"
```

## Tested environments

The test suite was run on Linux with CPython 3.10.20, 3.11.18, 3.12.3 and
3.13.18. Other operating systems are expected to work (the code is pure Python
and uses no platform-specific calls) but have **not** been tested.
