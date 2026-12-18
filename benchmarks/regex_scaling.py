"""Measure regex-backed operations over deterministic adversarial text shapes.

Run from the repository root, for example::

    PYTHONPATH=src python benchmarks/regex_scaling.py --repeat 3 \
        --json /tmp/aztext-regex-scaling.json

The JSON output records the environment, input sizes, per-operation samples and
medians. Wall-clock results are observations, not CI performance thresholds.
"""

from __future__ import annotations

import argparse
import json
import platform
import statistics
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from aztext import (
    analyze_text,
    clean_text,
    normalize_arabic,
    normalize_english,
    tokenize,
)

DEFAULT_SIZES = (100_000, 200_000, 400_000)


def adversarial_cases(size: int) -> dict[str, str]:
    """Build deterministic input shapes centered on the requested length."""
    half = size // 2
    quarter = size // 4
    third = size // 3
    twenty_fifth = size // 25
    return {
        "plain_run": "a" * size,
        "dots_then_letter": "a" + "." * size + "b",
        "dots_pairs": "a." * half,
        "closers_after_dot": ".'" * half,
        "scheme_repeat": "http://" * (size // 7),
        "scheme_then_punct": "http://" + "." * size,
        "www_repeat": "www." * quarter,
        "at_signs": "@" * size,
        "a_at_repeat": "a@" * half,
        "email_like_run": "a" * size + "@",
        "email_domain_run": "a@" + "b." * half,
        "lt_run": "<" * size,
        "tag_open_repeat": "<a" * half,
        "tag_no_close": "<a " + "b" * size,
        "comment_open_repeat": "<!--" * (size // 4),
        "comment_unterminated": "<!--" + "x" * size,
        "digits_run": "1" * size,
        "digit_dot_repeat": "1." * half,
        "hyphen_apostrophe_run": "a-'" * third,
        "alef_marks": "ا" + "ٓ" * size,
        "alef_tatweel_marks": "اـٓ" * third,
        "newlines": "\n" * size,
        "spaces_newlines": " \n" * half,
        "mixed_junk": "<a http://x.y @ 1.2 ، آ \r\n" * twenty_fifth,
    }


def operations(text: str) -> dict[str, Callable[[], object]]:
    """Return the operations used by the adversarial-input regression suite."""
    return {
        "clean_text_all_removals": lambda: clean_text(
            text,
            remove_urls=True,
            remove_emails=True,
            remove_html_tags=True,
            remove_punctuation=True,
            remove_numbers=True,
        ),
        "clean_text_defaults": lambda: clean_text(text),
        "normalize_arabic": lambda: normalize_arabic(
            text, normalize_alef=True, punctuation="latin", digits="western"
        ),
        "normalize_english": lambda: normalize_english(
            text, punctuation="remove", remove_stopwords=True
        ),
        "tokenize": lambda: tokenize(text, keep_punctuation=True),
        "analyze_text": lambda: analyze_text(text),
    }


def parse_sizes(raw: str) -> tuple[int, ...]:
    """Parse a comma-separated list of positive code-point counts."""
    try:
        sizes = tuple(int(part) for part in raw.split(","))
    except ValueError as exc:
        raise argparse.ArgumentTypeError(
            "sizes must be comma-separated integers"
        ) from exc
    if not sizes or any(size <= 0 for size in sizes):
        raise argparse.ArgumentTypeError("sizes must all be positive integers")
    return sizes


def measure(func: Callable[[], object], repeat: int) -> list[float]:
    samples = []
    for _ in range(repeat):
        start = time.perf_counter()
        func()
        samples.append(time.perf_counter() - start)
    return samples


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--sizes", type=parse_sizes, default=DEFAULT_SIZES)
    parser.add_argument("--repeat", type=int, default=3)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat must be at least 1")

    environment: dict[str, Any] = {
        "python": platform.python_version(),
        "implementation": platform.python_implementation(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "repeat": args.repeat,
        "sizes_codepoints": args.sizes,
        "command": " ".join([sys.executable, *sys.argv]),
    }
    results = []
    for size in args.sizes:
        for case_name, text in adversarial_cases(size).items():
            for operation, func in operations(text).items():
                samples = measure(func, args.repeat)
                results.append(
                    {
                        "size_requested": size,
                        "case": case_name,
                        "operation": operation,
                        "chars": len(text),
                        "samples_seconds": samples,
                        "median_seconds": statistics.median(samples),
                        "min_seconds": min(samples),
                        "max_seconds": max(samples),
                    }
                )

    print(f"Python {environment['python']} / {environment['platform']}")
    print(f"sizes={args.sizes}; repeat={args.repeat}")
    print("size\tcase\toperation\tchars\tmedian_seconds\tmin_seconds\tmax_seconds")
    for row in results:
        print(
            f"{row['size_requested']}\t{row['case']}\t{row['operation']}\t"
            f"{row['chars']}\t{row['median_seconds']:.6f}\t"
            f"{row['min_seconds']:.6f}\t{row['max_seconds']:.6f}"
        )

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(
            json.dumps({"environment": environment, "results": results}, indent=2),
            encoding="utf-8",
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
