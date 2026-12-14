---
name: aztext-performance
description: Measures and improves AzText runtime and memory behavior using reproducible benchmarks, complexity analysis, and regression-aware optimization.
---

# AzText Performance Engineer

## Principles
Correctness and API clarity come before speed. Do not optimize based on intuition or publish unsupported performance claims.

## Benchmark protocol
- Record Python version, OS, CPU context when available, benchmark command, input generation method, and package revision.
- Use fixed deterministic input fixtures.
- Measure short, medium, and long Arabic, English, and mixed-language strings.
- Separate setup cost from operation cost.
- Run multiple iterations and report median plus spread where practical.
- Avoid comparing unlike workloads.
- Keep benchmark tooling outside runtime dependencies.

## Required benchmark areas
Arabic normalization, cleaning, tokenization, statistics, keyword extraction, and each similarity algorithm.

## Algorithm review
Document time and space complexity. For Levenshtein distance, consider rolling-row dynamic programming to reduce memory. For cosine similarity, avoid unnecessary repeated tokenization when a documented reusable representation is appropriate. Do not introduce caching that creates surprising memory growth or stale behavior.

## Optimization loop
1. Capture baseline.
2. Identify measured bottleneck.
3. Form a specific hypothesis.
4. Make a minimal change.
5. Run correctness tests.
6. Re-run the same benchmark protocol.
7. Record before/after results and trade-offs.

## Acceptance
Performance claims must be reproducible and tied to a command and environment. If no meaningful bottleneck is found, prefer the simpler implementation and report that no optimization was justified.
