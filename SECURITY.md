# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| 1.0.x | yes |

## Reporting a vulnerability

Please do **not** open a public issue for security problems. Use GitHub's
private vulnerability reporting ("Security" tab → "Report a vulnerability") on
the project repository once it is published. Include a minimal reproducer, the
affected version and the expected impact. Maintainers aim to acknowledge
reports within 7 days.

## Security model

AzText is an in-process text-processing library. Input strings are treated as
**untrusted**. The library does not execute input, import modules dynamically,
use `eval`/`exec`/`pickle`, access the network, spawn subprocesses or read
files. The CLI reads only command-line arguments and (for `-`) standard input,
capped at 10 MiB.

Known, documented characteristics (see `SECURITY_AUDIT.md`):

- `clean_text(..., remove_html_tags=True)` is **not** an HTML sanitizer. Never
  use it to make untrusted markup safe for rendering in a browser.
- `levenshtein` and `sequence` similarity cost O(len(a)·len(b)). For untrusted
  input pass `max_length=` (the CLI defaults to 100,000 characters).
- Regular expressions are written to run in linear time; adversarial inputs of
  hundreds of thousands of characters are covered by tests.
