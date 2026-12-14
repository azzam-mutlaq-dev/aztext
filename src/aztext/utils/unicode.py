"""Small Unicode helpers shared by cleaning, normalization and analysis."""

from __future__ import annotations

import unicodedata
from collections.abc import Callable

# Mapping used to normalise line breaks.  ``\r\n`` is handled first by ``replace``.
_LINE_BREAKS = {
    0x0D: "\n",  # CR
    0x85: "\n",  # NEL
    0x2028: "\n",  # LINE SEPARATOR
    0x2029: "\n\n",  # PARAGRAPH SEPARATOR
}


def normalize_line_breaks(text: str) -> str:
    r"""Convert ``\r\n``, ``\r``, NEL and U+2028 to ``\n`` and U+2029 to ``\n\n``.

    Form feed, vertical tab and the C0 separators are *not* treated as line
    breaks.
    """
    return text.replace("\r\n", "\n").translate(_LINE_BREAKS)


def is_punctuation(char: str) -> bool:
    """Return ``True`` if ``char`` is in Unicode general category ``P*``.

    Symbols (category ``S*``, e.g. ``$ + < = > ^ ` | ~`` and emoji) are *not*
    punctuation under this definition.
    """
    return unicodedata.category(char)[0] == "P"


def is_symbol(char: str) -> bool:
    """Return ``True`` if ``char`` is in Unicode general category ``S*``."""
    return unicodedata.category(char)[0] == "S"


def replace_where(
    text: str, predicate: Callable[[str], bool], replacement: str = ""
) -> str:
    """Replace every character for which ``predicate(char)`` is true."""
    return "".join(replacement if predicate(ch) else ch for ch in text)
