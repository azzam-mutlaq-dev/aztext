"""Bounded adversarial inputs: every regex-backed function must stay ~linear.

Each case is 100k-400k characters.  A quadratic regex would need minutes;
the 5 s limit is deliberately generous so the tests are not timing-flaky.
"""

from __future__ import annotations

import time

import pytest

from aztext import (
    analyze_text,
    clean_text,
    extract_keywords,
    normalize_arabic,
    normalize_english,
    tokenize,
)

N = 200_000
LIMIT_SECONDS = 5.0

CASES = {
    "plain_run": "a" * N,
    "dots_then_letter": "a" + "." * N + "b",
    "dots_pairs": "a." * (N // 2),
    "closers_after_dot": ".'" * (N // 2),
    "scheme_repeat": "http://" * (N // 7),
    "scheme_then_punct": "http://" + "." * N,
    "www_repeat": "www." * (N // 4),
    "at_signs": "@" * N,
    "a_at_repeat": "a@" * (N // 2),
    "email_like_run": "a" * N + "@",
    "email_domain_run": "a@" + "b." * (N // 2),
    "lt_run": "<" * N,
    "tag_open_repeat": "<a" * (N // 2),
    "tag_no_close": "<a " + "b" * N,
    "comment_open_repeat": "<!--" * (N // 4),
    "comment_unterminated": "<!--" + "x" * N,
    "digits_run": "1" * N,
    "digit_dot_repeat": "1." * (N // 2),
    "hyphen_apostrophe_run": "a-'" * (N // 3),
    "alef_marks": "ا" + "ٓ" * N,
    "alef_tatweel_marks": "اـٓ" * (N // 3),
    "newlines": "\n" * N,
    "spaces_newlines": " \n" * (N // 2),
    "mixed_junk": "<a http://x.y @ 1.2 ، آ \r\n" * (N // 25),
}


@pytest.mark.parametrize("name", CASES)
def test_functions_run_in_bounded_time(name):
    text = CASES[name]
    start = time.perf_counter()
    clean_text(
        text,
        remove_urls=True,
        remove_emails=True,
        remove_html_tags=True,
        remove_punctuation=True,
        remove_numbers=True,
    )
    clean_text(text)
    normalize_arabic(text, normalize_alef=True, punctuation="latin", digits="western")
    normalize_english(text, punctuation="remove", remove_stopwords=True)
    tokenize(text, keep_punctuation=True)
    analyze_text(text)
    extract_keywords(text)
    elapsed = time.perf_counter() - start
    assert elapsed < LIMIT_SECONDS, f"{name}: {elapsed:.2f}s"
