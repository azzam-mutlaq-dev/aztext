#!/usr/bin/env python3
"""Bounded, reproducible measurements for AzText lexical similarity methods.

Run from a checkout with the package installed, or use ``PYTHONPATH=src``.
Each input/method pair runs in a fresh subprocess so the reported process RSS
high-water mark is not contaminated by previous cases.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import subprocess
import sys
import time
import tracemalloc
from pathlib import Path
from typing import Any

from aztext import __version__, similarity

try:
    import resource
except ImportError:  # pragma: no cover - resource is unavailable on Windows
    resource = None  # type: ignore[assignment]

ROOT = Path(__file__).resolve().parents[1]

CORPORA = {
    "arabic": ["الذَّكَاءُ", "العَرَبِيَّة", "مَدْرَسَة", "كِتَاب", "مرحبا", "لغة"],
    "english": ["alpha", "similarity", "benchmark", "text", "token", "repeat"],
    "mixed": ["العربية", "alpha", "مَرْحَبًا", "Unicode", "نص", "text"],
    "unicode-heavy": ["é", "e\u0301", "𝄞", "🙂", "漢字", "किताब", "مَرْحَبًا", "𐍈"],
    "adversarial": ["a", "aa", "aaa", "aaaa", "aaaaa", "aaaaaa"],
}
METHODS = ("levenshtein", "jaccard", "cosine", "sequence", "overlap")
SIZES = (
    ("small", 64),
    ("medium", 512),
    ("large", 2048),
    ("very-large", 4096),
    ("linear-16k", 16_384),
    ("linear-100k", 100_000),
)


def make_text(kind: str, target_length: int, variant: int) -> str:
    """Create a deterministic bounded input near the requested code-point size."""
    words = CORPORA[kind]
    parts: list[str] = []
    length = 0
    index = 0
    offset = variant * (len(words) // 2)
    while length < target_length:
        word = words[(index + offset) % len(words)]
        parts.append(word)
        length += len(word) + 1
        index += 1
    return " ".join(parts)[:target_length]


def measure_worker(kind: str, size: int, method: str, repeats: int) -> dict[str, Any]:
    first = make_text(kind, size, 0)
    second = make_text(kind, size, 1)

    def run() -> float:
        return similarity(first, second, method=method)  # type: ignore[arg-type]

    run()  # warm-up
    wall_samples: list[float] = []
    cpu_samples: list[float] = []
    result = 0.0
    for _ in range(repeats):
        wall_start = time.perf_counter()
        cpu_start = time.process_time()
        result = run()
        cpu_samples.append(time.process_time() - cpu_start)
        wall_samples.append(time.perf_counter() - wall_start)

    tracemalloc.start()
    run()
    traced_peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()

    rss_high_water_bytes = None
    if resource is not None:
        usage = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        # Linux reports KiB; macOS reports bytes.
        rss_high_water_bytes = int(
            usage * (1024 if sys.platform.startswith("linux") else 1)
        )

    return {
        "corpus": kind,
        "input_chars_a": len(first),
        "input_chars_b": len(second),
        "input_utf8_bytes_a": len(first.encode("utf-8")),
        "input_utf8_bytes_b": len(second.encode("utf-8")),
        "method": method,
        "repeats": repeats,
        "wall_median_seconds": statistics.median(wall_samples),
        "wall_min_seconds": min(wall_samples),
        "wall_max_seconds": max(wall_samples),
        "cpu_median_seconds": statistics.median(cpu_samples),
        "tracemalloc_peak_bytes": traced_peak,
        "process_rss_high_water_bytes": rss_high_water_bytes,
        "result": result,
    }


def worker_main(spec: str) -> None:
    kind, size_text, method, repeats_text = spec.split("|")
    row = measure_worker(kind, int(size_text), method, int(repeats_text))
    print(json.dumps(row, ensure_ascii=False))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--worker", help=argparse.SUPPRESS)
    parser.add_argument(
        "--repeat", type=int, default=3, help="timed repetitions per case"
    )
    parser.add_argument(
        "--timeout", type=int, default=90, help="per-case subprocess timeout"
    )
    parser.add_argument(
        "--out", type=Path, default=Path("/tmp/aztext_similarity_memory.json")
    )
    parser.add_argument(
        "--smoke", action="store_true", help="run only the 64-code-point cases"
    )
    args = parser.parse_args()

    if args.worker:
        worker_main(args.worker)
        return 0
    if args.repeat < 1 or args.timeout < 1:
        parser.error("--repeat and --timeout must be positive")

    sizes = SIZES[:1] if args.smoke else SIZES
    rows: list[dict[str, Any]] = []
    cases: list[tuple[str, int, str, str]] = []
    for label, size in sizes:
        active_methods = METHODS if size <= 2_048 else ("jaccard", "cosine", "overlap")
        for corpus in CORPORA:
            for method in active_methods:
                if (
                    corpus == "adversarial"
                    and method in ("levenshtein", "sequence")
                    and size > 512
                ):
                    continue
                cases.append((label, size, corpus, method))

    environment = {
        "aztext_version": __version__,
        "python": sys.version,
        "implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor() or "unknown",
        "cpu_count": os.cpu_count(),
        "logical_cpu_affinity": sorted(os.sched_getaffinity(0))
        if hasattr(os, "sched_getaffinity")
        else None,
        "rss_method": "resource.getrusage(RUSAGE_SELF).ru_maxrss high-water mark; includes interpreter/import baseline",
        "tracemalloc_note": "Python allocations only; separate pass from timing",
        "sizes_code_points": dict(SIZES),
        "repetitions": args.repeat,
        "warmup_calls_per_case": 1,
        "case_order": "fixed; each case runs in a fresh Python subprocess",
    }

    for index, (label, size, corpus, method) in enumerate(cases, start=1):
        spec = f"{corpus}|{size}|{method}|{args.repeat}"
        command = [sys.executable, str(Path(__file__).resolve()), "--worker", spec]
        environment_vars = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
        try:
            completed = subprocess.run(
                command,
                cwd=ROOT,
                env=environment_vars,
                capture_output=True,
                text=True,
                timeout=args.timeout,
                check=False,
            )
            if completed.returncode:
                row = {"status": "FAILED", "error": completed.stderr[-2000:]}
            else:
                row = json.loads(completed.stdout.strip().splitlines()[-1])
                row["size_label"] = label
                row["status"] = "completed"
        except subprocess.TimeoutExpired:
            row = {"status": "TIMEOUT", "error": f"exceeded {args.timeout} seconds"}
        row.update(
            {
                "case": index,
                "corpus": corpus,
                "size_code_points": size,
                "method": method,
            }
        )
        rows.append(row)
        print(
            f"{index}/{len(cases)} {corpus} {label} {method}: {row['status']}",
            flush=True,
        )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(
        json.dumps(
            {"environment": environment, "results": rows}, ensure_ascii=False, indent=2
        )
        + "\n",
        encoding="utf-8",
    )
    print(
        f"Wrote {args.out}; completed={sum(row['status'] == 'completed' for row in rows)}/{len(rows)}"
    )
    return 0 if all(row["status"] == "completed" for row in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
