# Testing guide

```console
$ pytest                                   # whole suite (~15 s)
$ pytest tests/unit                        # fast unit tests
$ pytest tests/integration                 # modules together + CLI subprocesses
$ pytest tests/edge_cases tests/regression
$ HYPOTHESIS_PROFILE=ci pytest             # deterministic Hypothesis run
$ pytest --cov=aztext --cov-branch --cov-report=term-missing
```

| Directory | Purpose |
|---|---|
| `tests/unit` | exact-value tests per function/option, validation, property tests (Hypothesis) |
| `tests/integration` | cross-module workflows, CLI via `subprocess` and in-process, documentation examples |
| `tests/edge_cases` | every function × Unicode/empty/long/invalid-type inputs; bounded-time adversarial inputs |
| `tests/regression` | one test per defect found |

Property tests check: idempotence (normalization, default cleaning), determinism,
score bounds and identity (`similarity(a, a) == 1`), symmetry, Levenshtein metric
axioms, token/order/substring invariants and internal consistency of statistics.

Documentation examples are real tests: `pycon` blocks run as doctests and
`console` blocks run the actual CLI and compare output
(`tests/integration/test_docs.py`).

Coverage is measured with branch coverage and **no exclusions**.
