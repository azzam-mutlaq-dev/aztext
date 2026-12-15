# Security policy

## Supported versions

| Version | Security updates |
|---|---|
| 1.0.x | Supported |

## Report a vulnerability

Please do not open a public issue or discussion for a suspected vulnerability. Use GitHub's private vulnerability reporting feature on the repository when it is available. If the private reporting option is not available, contact the maintainer privately through the GitHub account that owns the repository. Include the affected version, a minimal reproducer and the potential impact.

The project aims to acknowledge reports within seven days. This is a target, not a guaranteed response time.

## Security model and known limitations

AzText is an in-process text-processing library. It treats input strings as untrusted data. The library does not execute input, dynamically import modules, use `eval`, `exec` or `pickle`, access the network, spawn subprocesses, or read files. The CLI reads command-line arguments or UTF-8 text from standard input; standard input is capped at 10 MiB.

- `clean_text(..., remove_html_tags=True)` extracts text with a simple tag-removal rule. It is **not** an HTML sanitizer. Do not use it to make untrusted markup safe for a browser.
- Levenshtein and sequence similarity have quadratic worst-case time. Use `max_length=` for untrusted input. The CLI's `compare` command defaults to a 100,000-character maximum.
- Regular-expression behavior and adversarial-input checks are documented in [the security audit](https://github.com/azzam-mutlaq-dev/aztext/blob/main/SECURITY_AUDIT.md) and [the benchmark notes](docs/en/benchmarks.md). These checks do not replace application-level input limits.
