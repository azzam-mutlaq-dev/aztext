# Benchmarks

All numbers below were produced by [`benchmarks/bench.py`](https://github.com/azzam-mutlaq-dev/aztext/blob/main/benchmarks/bench.py) and are copied from
[`benchmarks/results/py3.13.txt`](https://github.com/azzam-mutlaq-dev/aztext/blob/main/benchmarks/results/py3.13.txt) (raw data: [`benchmarks/results/py3.13.json`](https://github.com/azzam-mutlaq-dev/aztext/blob/main/benchmarks/results/py3.13.json)). Nothing here is estimated. They are micro-benchmarks on one machine; treat them as relative guidance, not guarantees.

## Environment

| Item | Value |
|---|---|
| Python | CPython 3.13.18 |
| OS | Linux-6.18.44-fc-v1422-x86_64 with glibc 2.39 (cloud container; CPU model not recorded) |
| Method | one warm-up, then `--repeat 7` timed calls; median reported |
| Memory | peak Python allocations via `tracemalloc` in a separate single run |
| Inputs | deterministic (no randomness): Arabic, English and mixed text at 60 / 2,000 / 100,000 characters |

Reproduce:

```bash
pip install -e ".[dev]"
python benchmarks/bench.py --repeat 7 --json benchmarks/results/py3.13.json
```

This command regenerates (overwrites) the checked-in `benchmarks/results/py3.13.json` file.

Only Python 3.13 was benchmarked. Results on other versions or machines will differ.

## Selected results (median seconds per call)

| Operation | 60 chars (en) | 2,000 chars (en) | 100,000 chars (en) | 100,000 chars (ar) |
|---|---|---|---|---|
| `normalize_arabic` (defaults) | 0.000002 | 0.000004 | 0.000055 | 0.005819 |
| `normalize_english` (defaults) | 0.000002 | 0.000032 | 0.001440 | 0.001486 |
| `clean_text` (defaults) | 0.000005 | 0.000062 | 0.002896 | 0.008600 |
| `clean_text` (all removals) | 0.000012 | 0.000235 | 0.011189 | 0.020261 |
| `tokenize` (word) | 0.000003 | 0.000064 | 0.003061 | 0.002354 |
| `analyze_text` | 0.000013 | 0.000173 | 0.008322 | 0.018327 |
| `extract_keywords` | 0.000229 | 0.000717 | 0.025218 | 0.020141 |
| `TextPipeline().process` | 0.000012 | 0.000168 | 0.007519 | 0.017367 |
| `similarity` jaccard | 0.000005 | 0.000126 | 0.006297 | 0.005204 |
| `similarity` cosine | 0.000009 | 0.000138 | 0.006838 | 0.005511 |
| `similarity` word overlap | 0.000005 | 0.000123 | 0.005957 | 0.005165 |
| `similarity` sequence | 0.000037 | 0.087077 | not run | not run |
| `similarity` levenshtein | 0.000298 | 0.451992 | not run | not run |

The full table (every operation, every language, peak memory) is in [the text results](https://github.com/azzam-mutlaq-dev/aztext/blob/main/benchmarks/results/py3.13.txt); [the raw JSON results](https://github.com/azzam-mutlaq-dev/aztext/blob/main/benchmarks/results/py3.13.json) are also available.

## Observations

- Word-level operations (tokenize, statistics, Jaccard, cosine, overlap, pipelines)
  take milliseconds for 100,000 characters and scale roughly linearly.
- **Character-level similarity is quadratic by design.** Levenshtein on 2,000-character
  inputs takes about 0.45-0.49 s, and `sequence` about 0.05-0.09 s. Both were skipped at
  100,000 characters because they would take minutes. The CLI defaults to 1,024
  characters for `levenshtein`, `sequence` and `all`, and 100,000 for word-based
  methods. `--max-length N` sets an explicit limit; `0` disables it. Inputs are rejected,
  never truncated. An opt-in unlimited run can take minutes on long strings.
- The Arabic `normalize_arabic` default is slower on Arabic text (5.8 ms per 100,000
  characters) than on English (0.055 ms) because the translate table and regex actually
  rewrite characters.
- Peak memory for 100,000-character inputs stays under about 6 MiB for the measured
  operations (`peakKiB` column).

A separate local run on CPython 3.12.3 / Linux aarch64 measured Levenshtein at 0.0222 s for 256 characters, 0.1055 s for 512, 0.4442 s for 1,024, 1.8080 s for 2,048, and 7.2762 s for 4,096. This was measured before the guard change using one call per size; it illustrates the approximately fourfold cost when input length doubles. These are machine-specific observations, not CI thresholds.

## Optimization decision

Optimization was only to be done if measurements justified it. The slowest operation,
Levenshtein, was examined with an alternative inner loop; it was only about 19 % faster
in a scratch experiment and was **not adopted**, because the gain did not justify the
extra complexity. No optimization was made in 1.0.0.

## Scaling check of the regular expressions

As part of the security review (see the [security audit](https://github.com/azzam-mutlaq-dev/aztext/blob/main/SECURITY_AUDIT.md)), eight adversarial input shapes
were run through cleaning (all removals), Arabic normalization, tokenization and
statistics at 100k, 200k and 400k characters. Quadrupling the input increased the time by
2.8x-4.9x for every shape (for example, `"a" + "." * n + "b"`: 0.029 s, 0.056 s, 0.141 s),
which is consistent with linear scaling and shows no super-linear (ReDoS-style) growth.
