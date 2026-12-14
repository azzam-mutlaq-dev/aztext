"""Reproducible AzText micro-benchmarks (stdlib only).

Run:  python benchmarks/bench.py [--repeat 7] [--json benchmarks/results.json]

Inputs are generated deterministically (no randomness) from fixed word lists, so
two runs on the same machine measure identical workloads.  Each operation is run
``--repeat`` times (after one warm-up) and the median / min / max wall-clock
seconds per call are reported.  Peak Python memory (``tracemalloc``) is measured
in a separate single run so tracing overhead does not distort timings.

Quadratic character-level similarity (levenshtein, sequence) is only run for the
short and medium sizes; at "long" size it would take minutes by design.
"""

from __future__ import annotations

import argparse
import json
import platform
import statistics
import sys
import time
import tracemalloc
from collections.abc import Callable

import aztext
from aztext import (
    TextPipeline,
    analyze_text,
    clean_text,
    extract_keywords,
    normalize_arabic,
    normalize_english,
    similarity,
    tokenize,
)

AR_WORDS = "السَّلَامُ عَلَيْكُمْ الذَّكَاءُ الِاصْطِنَاعِيُّ مَدْرَسَةٌ كِتَابٌ جَمِيلٌ مَرْحَبًا".split()
EN_WORDS = "The quick brown fox jumps over the lazy dog, again and again!".split()
MIXED_WORDS = [w for pair in zip(AR_WORDS, EN_WORDS, strict=False) for w in pair]
NOISE = " https://example.com/a?b=1 <b>bold</b> user@example.org 12,345 "

SIZES = {"short": 60, "medium": 2_000, "long": 100_000}


def make_text(words: list[str], size: int, noisy: bool = False) -> str:
    parts: list[str] = []
    length = 0
    i = 0
    while length < size:
        word = words[i % len(words)]
        if noisy and i % 40 == 39:
            word += NOISE
        parts.append(word)
        length += len(word) + 1
        i += 1
    return " ".join(parts)[:size]


def operations(
    text: str, other: str, size_name: str
) -> dict[str, Callable[[], object]]:
    pipeline = TextPipeline()
    ops: dict[str, Callable[[], object]] = {
        "normalize_arabic (defaults)": lambda: normalize_arabic(text),
        "normalize_arabic (all options)": lambda: normalize_arabic(
            text,
            normalize_alef=True,
            normalize_alef_maksura=True,
            normalize_yeh=True,
            normalize_teh_marbuta=True,
            punctuation="latin",
            digits="western",
        ),
        "normalize_english (defaults)": lambda: normalize_english(text),
        "normalize_english (punct+stopwords)": lambda: normalize_english(
            text, punctuation="remove", remove_stopwords=True
        ),
        "clean_text (defaults)": lambda: clean_text(text),
        "clean_text (all removals)": lambda: clean_text(
            text,
            remove_urls=True,
            remove_emails=True,
            remove_html_tags=True,
            remove_punctuation=True,
            remove_numbers=True,
        ),
        "tokenize (word)": lambda: tokenize(text),
        "tokenize (word + punctuation)": lambda: tokenize(text, keep_punctuation=True),
        "tokenize (whitespace)": lambda: tokenize(text, method="whitespace"),
        "analyze_text": lambda: analyze_text(text),
        "extract_keywords": lambda: extract_keywords(text),
        "TextPipeline().process": lambda: pipeline.process(text),
        "similarity jaccard": lambda: similarity(text, other, method="jaccard"),
        "similarity cosine": lambda: similarity(text, other, method="cosine"),
        "similarity overlap": lambda: similarity(text, other, method="overlap"),
    }
    if size_name != "long":
        ops["similarity levenshtein"] = lambda: similarity(
            text, other, method="levenshtein"
        )
        ops["similarity sequence"] = lambda: similarity(text, other, method="sequence")
    return ops


def measure(func: Callable[[], object], repeat: int) -> dict[str, float]:
    func()  # warm-up
    samples = []
    for _ in range(repeat):
        start = time.perf_counter()
        func()
        samples.append(time.perf_counter() - start)
    tracemalloc.start()
    func()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return {
        "median_s": statistics.median(samples),
        "min_s": min(samples),
        "max_s": max(samples),
        "peak_kib": peak / 1024,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repeat", type=int, default=7)
    parser.add_argument("--json", default=None, help="write raw results to this path")
    args = parser.parse_args()

    env = {
        "aztext": aztext.__version__,
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "processor": platform.processor() or "unknown",
        "repeat": args.repeat,
        "sizes_chars": SIZES,
        "command": " ".join(["python", *sys.argv]),
    }
    results = []
    corpora = {"arabic": AR_WORDS, "english": EN_WORDS, "mixed": MIXED_WORDS}
    for lang, words in corpora.items():
        for size_name, size in SIZES.items():
            text = make_text(words, size, noisy=True)
            other = make_text(words[::-1], size, noisy=True)
            for name, func in operations(text, other, size_name).items():
                row = {
                    "language": lang,
                    "size": size_name,
                    "chars": len(text),
                    "operation": name,
                }
                row.update(measure(func, args.repeat))
                results.append(row)

    print(
        f"# AzText {env['aztext']} benchmarks - Python {env['python']} on {env['platform']}"
    )
    print(f"# repeat={args.repeat}; times are seconds per call (median [min..max])\n")
    print(
        f"{'language':8} {'size':6} {'chars':>7}  {'operation':38} {'median':>10} {'min':>10} {'max':>10} {'peakKiB':>9}"
    )
    for r in results:
        print(
            f"{r['language']:8} {r['size']:6} {r['chars']:>7}  {r['operation']:38} "
            f"{r['median_s']:>10.6f} {r['min_s']:>10.6f} {r['max_s']:>10.6f} {r['peak_kib']:>9.1f}"
        )
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump(
                {"environment": env, "results": results},
                fh,
                ensure_ascii=False,
                indent=1,
            )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
