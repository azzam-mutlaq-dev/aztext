r"""Configurable, Unicode-preserving text cleaning.

Steps run in this fixed order (each is an independent option):

1. ``normalize_newlines``   -- ``\r\n``, ``\r``, NEL, U+2028 -> ``\n``;
                               U+2029 -> ``\n\n``
2. ``remove_html_tags``     -- tags and comments are replaced by one space
3. ``remove_urls``          -- replaced by one space (trailing sentence
                               punctuation is kept)
4. ``remove_emails``        -- replaced by one space
5. ``remove_numbers``       -- deleted (all Unicode decimal digits, optionally
                               joined by ``.`` ``,`` U+066B U+066C)
6. ``remove_punctuation``   -- every Unicode ``P*`` character is deleted
7. ``collapse_whitespace``  -- runs of horizontal whitespace become one space,
                               spaces around newlines are dropped, three or more
                               consecutive newlines become two, ends are stripped

.. warning::
   ``remove_html_tags`` is a convenience for plain-text extraction.  It is
   **not** HTML sanitization and must never be used to make untrusted markup
   safe for a browser: it does not handle ``<script>`` contents, entities,
   malformed markup or browser parsing quirks.

All patterns are written to run in linear time on adversarial input.
"""

from __future__ import annotations

import re

from aztext.utils.unicode import is_punctuation, normalize_line_breaks, replace_where
from aztext.utils.validation import ensure_bool, ensure_str

# Tag: ``<`` + optional ``/``, ``!`` or ``?`` + a letter, then anything up to the
# next ``<`` or ``>``.  Excluding ``<`` from the body keeps matching linear.
_TAG = re.compile(r"<[/!?]?[A-Za-z][^<>]*>")
# URL: scheme (or ``www.``) followed by non-space, non-angle-bracket, non-quote
# characters.  Trailing sentence punctuation is trimmed in ``_url_repl``.
_URL = re.compile(r"\b(?:https?://|ftp://|www\.)[^\s<>\"]+")
_URL_TRAILING = ".,;:!?)]}'»”’،؛؟"
# Email: the lookbehind stops matches from starting inside a run of local-part
# characters, so each run is scanned once.
_EMAIL = re.compile(r"(?<![\w.+%-])[\w.+%-]+@[\w-]+(?:\.[\w-]+)+")
_NUMBER = re.compile(r"\d+(?:[.,٫٬]\d+)*")
_HORIZONTAL_WS = re.compile(r"[^\S\n]+")
_SPACES_AROUND_NEWLINE = re.compile(r" ?\n ?")
_MANY_NEWLINES = re.compile(r"\n{3,}")


def _url_repl(match: re.Match[str]) -> str:
    url = match.group()
    stripped = url.rstrip(_URL_TRAILING)
    return " " + url[len(stripped) :]


def _remove_comments(text: str) -> str:
    """Remove ``<!-- ... -->`` comments in linear time (unterminated: kept)."""
    if "<!--" not in text:
        return text
    parts: list[str] = []
    pos = 0
    while True:
        start = text.find("<!--", pos)
        if start == -1:
            parts.append(text[pos:])
            break
        end = text.find("-->", start + 4)
        if end == -1:
            parts.append(text[pos:])
            break
        parts.append(text[pos:start])
        parts.append(" ")
        pos = end + 3
    return "".join(parts)


def clean_text(
    text: str,
    *,
    remove_urls: bool = False,
    remove_emails: bool = False,
    remove_html_tags: bool = False,
    remove_punctuation: bool = False,
    remove_numbers: bool = False,
    normalize_newlines: bool = True,
    collapse_whitespace: bool = True,
) -> str:
    r"""Clean ``text`` according to the selected options.

    By default only line breaks are normalized and whitespace is collapsed; no
    information other than whitespace is removed.  All Unicode (Arabic, emoji,
    combining marks, ...) is preserved unless an option explicitly removes it.

    Args:
        text: Input string.
        remove_urls: Remove ``http://``, ``https://``, ``ftp://`` and ``www.``
            URLs (ending at whitespace, ``<``, ``>`` or ``"``).
        remove_emails: Remove addresses of the form ``local@domain.tld``.
        remove_html_tags: Remove HTML-like tags and comments (see warning in the
            module docstring: **not** a sanitizer).  Text between tags is kept.
        remove_punctuation: Delete Unicode ``P*`` characters.  Symbols such as
            ``$ + = < >`` and emoji are kept.
        remove_numbers: Delete numbers written with any Unicode decimal digits,
            e.g. ``3.14``, ``1,000``, ``٣٫١٤``.
        normalize_newlines: Convert all line-break conventions to ``\n``.
        collapse_whitespace: See the module docstring.  Also treats any
            remaining ``\r`` as horizontal whitespace.

    Returns:
        The cleaned string (``""`` for empty or whitespace-only input when
        ``collapse_whitespace`` is true).

    Raises:
        AzTextTypeError: If ``text`` is not a ``str`` or an option is not a ``bool``.

    Example:
        >>> clean_text("Hello   World")
        'Hello World'
        >>> clean_text("Mail me: a@b.com  now", remove_emails=True)
        'Mail me: now'
    """
    ensure_str(text)
    ensure_bool(remove_urls, "remove_urls")
    ensure_bool(remove_emails, "remove_emails")
    ensure_bool(remove_html_tags, "remove_html_tags")
    ensure_bool(remove_punctuation, "remove_punctuation")
    ensure_bool(remove_numbers, "remove_numbers")
    ensure_bool(normalize_newlines, "normalize_newlines")
    ensure_bool(collapse_whitespace, "collapse_whitespace")

    result = normalize_line_breaks(text) if normalize_newlines else text
    if remove_html_tags:
        result = _TAG.sub(" ", _remove_comments(result))
    if remove_urls:
        result = _URL.sub(_url_repl, result)
    if remove_emails:
        result = _EMAIL.sub(" ", result)
    if remove_numbers:
        result = _NUMBER.sub("", result)
    if remove_punctuation:
        result = replace_where(result, is_punctuation)
    if collapse_whitespace:
        result = _HORIZONTAL_WS.sub(" ", result)
        result = _SPACES_AROUND_NEWLINE.sub("\n", result)
        result = _MANY_NEWLINES.sub("\n\n", result)
        result = result.strip()
    return result
