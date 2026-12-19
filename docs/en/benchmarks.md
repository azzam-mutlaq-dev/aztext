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

The [security audit](https://github.com/azzam-mutlaq-dev/aztext/blob/main/SECURITY_AUDIT.md)
records historical measurements at 100k, 200k and 400k characters. The original harness
and raw samples were not retained, so those exact figures cannot be reproduced from the
repository. For a repeatable future check, run the deterministic workloads in
[`benchmarks/regex_scaling.py`](https://github.com/azzam-mutlaq-dev/aztext/blob/main/benchmarks/regex_scaling.py):

```bash
PYTHONPATH=src python benchmarks/regex_scaling.py --repeat 3 \
  --json /tmp/aztext-regex-scaling.json
```

The script records per-operation samples, medians and the environment. Its results are
new measurements and must not be substituted for the historical figures above.

### Reproduced run (2026-12-19)

On CPython 3.12.3 / Linux 6.18.38+ (aarch64, glibc 2.39), `--repeat 3` produced 432
records (24 input shapes × 6 operations × 3 sizes). Across the 144 shape/operation pairs,
the 400k-to-100k median-time ratio ranged from 3.18× to 4.30× (median 4.00×). For
`dots_then_letter` through `clean_text_all_removals`, medians were 0.0263 s, 0.0524 s and
0.1051 s at 100k, 200k and 400k code points. The [raw JSON results](https://github.com/azzam-mutlaq-dev/aztext/blob/main/benchmarks/results/regex_scaling_py3.12.json)
contain every sample and the exact command/environment. This run is one machine-specific
observation, not a proof of asymptotic complexity or a CI performance threshold.

## Similarity time and memory measurements (2026-12-19)

The reproducible harness [`benchmarks/similarity_memory.py`](https://github.com/azzam-mutlaq-dev/aztext/blob/main/benchmarks/similarity_memory.py)
measures wall and CPU time, peak `tracemalloc`, and process RSS high-water mark for all
five lexical methods. It ran 118 cases with two timed repetitions and one warm-up per case.
Inputs cover Arabic, English, mixed-language, Unicode-heavy, and bounded adversarial text.
The [raw measurements](https://github.com/azzam-mutlaq-dev/aztext/blob/main/benchmarks/results/similarity_memory_py312_aarch64.json)
record input code-point and UTF-8 byte lengths, result scores, per-case timings, and environment.

| Code points | Levenshtein (s) | Sequence (s) | Jaccard (s) | Cosine (s) | Overlap (s) | Peak traced (KiB) | Peak RSS (MiB) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 0.001495 | 0.000105 | 0.000020 | 0.000032 | 0.000020 | 7.0 | 16.1 |
| 512 | 0.107586 | 0.004211 | 0.000085 | 0.000102 | 0.000086 | 57.9 | 16.1 |
| 2,048 | 1.898676 | 0.065472 | 0.000324 | 0.000352 | 0.000303 | 148.0 | 16.7 |
| 4,096 | not run | not run | 0.000601 | 0.000668 | 0.000604 | 137.8 | 16.4 |
| 16,384 | not run | not run | 0.002364 | 0.002612 | 0.002369 | 548.4 | 17.4 |
| 100,000 | not run | not run | 0.015166 | 0.016877 | 0.015018 | 3,320.6 | 24.7 |

Times are medians across available corpus measurements at each size; memory columns are
the largest individual observation for that size. Levenshtein and Sequence were bounded at
2,048 code points, and their adversarial cases at 512, to limit CPU use. The three word-based
methods were measured through 100,000 code points. At that size the highest process RSS was
about 24.7 MiB, including the Python interpreter and imports; peak Python-traced allocation
was about 3.2 MiB. RSS is the operating-system high-water mark, not sampled live memory.
The raw JSON also records CPU time: at sizes 512 and above, per-method median CPU/wall
ratios were 0.968–1.000, consistent with these single-process workloads being CPU-bound;
ratios are lower for very short calls where process/timer overhead is material.

The run used CPython 3.12.3 on Linux 6.18.38+ / aarch64 / glibc 2.39. Each case ran in a
fresh process, with one warm-up and two timed repetitions; `resource.getrusage` supplied
RSS, so no live RSS sampling or CPU temperature/frequency data was available. These are
observations from one host, not universal performance guarantees. Reproduce with:

```bash
PYTHONPATH=src python benchmarks/similarity_memory.py --repeat 2 \
  --out /tmp/aztext-similarity-memory.json
```

The Python similarity API defaults `max_length` to `None`; it does not guard untrusted input.
Pass an explicit limit for Levenshtein or Sequence workloads, whose worst-case time is
quadratic. The CLI applies separate finite defaults; see [similarity cost control](similarity.md#cost-control).
