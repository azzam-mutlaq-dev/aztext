"""Configurable Arabic orthographic normalization.

This module performs **character-level orthographic normalization only**.  It is
not a morphological analyser, stemmer, diacritizer or semantic model, and it does
not attempt complete Arabic linguistic normalization.

Every transformation is an independent, explicit option.  Transformations that
can collapse orthographic distinctions (and therefore cannot be reversed) are
**disabled by default**; see the table below.

========================  =======  ===========================================
Option                    Default  Characters affected
========================  =======  ===========================================
``remove_diacritics``     on       U+064B-U+0652 (fathatan, dammatan, kasratan,
                                   fatha, damma, kasra, shadda, sukun) and
                                   U+0670 (superscript alef) are deleted.
                                   Lossy: vocalization is lost.
``remove_tatweel``        on       U+0640 (tatweel/kashida) is deleted.  Purely
                                   presentational.
``normalize_alef``        off      U+0622, U+0623, U+0625, U+0671 -> U+0627.
                                   Also collapses U+0627 followed by combining
                                   U+0653/U+0654/U+0655 to U+0627.  Lossy.
``normalize_alef_maksura``  off    U+0649 -> U+064A.  Lossy.
``normalize_yeh``         off      U+06CC (Farsi yeh) -> U+064A.  Lossy.
``normalize_teh_marbuta`` off      U+0629 -> U+0647.  Lossy.
``punctuation``           keep     ``"remove"`` deletes, ``"latin"`` maps
                                   Arabic punctuation (see
                                   :data:`ARABIC_PUNCTUATION_TO_LATIN`).
``digits``                keep     ``"western"`` maps U+0660-0669 and
                                   U+06F0-06F9 to ``0``-``9``.
========================  =======  ===========================================

Everything else (Latin and other scripts, emoji, unrelated combining marks,
whitespace) is preserved exactly.  Combining marks U+0653-U+0655 are *not*
removed by ``remove_diacritics`` because they can carry hamza information.

The function is idempotent for every combination of options.
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import Literal

from aztext.utils.validation import ensure_bool, ensure_choice, ensure_str

DIACRITICS: frozenset[str] = frozenset({chr(c) for c in range(0x064B, 0x0653)} | {"ٰ"})
"""Characters removed by ``remove_diacritics`` (harakat, shadda, sukun, dagger alef)."""

TATWEEL = "ـ"
ALEF_VARIANTS: frozenset[str] = frozenset({"آ", "أ", "إ", "ٱ"})
ALEF = "ا"
ALEF_MAKSURA = "ى"
FARSI_YEH = "ی"
YEH = "ي"
TEH_MARBUTA = "ة"
HEH = "ه"

ARABIC_PUNCTUATION_TO_LATIN: dict[str, str] = {
    "،": ",",  # ARABIC COMMA
    "؛": ";",  # ARABIC SEMICOLON
    "؟": "?",  # ARABIC QUESTION MARK
    "٪": "%",  # ARABIC PERCENT SIGN
    "٫": ".",  # ARABIC DECIMAL SEPARATOR
    "٬": ",",  # ARABIC THOUSANDS SEPARATOR
    "۔": ".",  # ARABIC FULL STOP
}
"""Arabic punctuation handled by the ``punctuation`` option."""

_ARABIC_INDIC_DIGITS = {0x0660 + i: str(i) for i in range(10)}
_EXTENDED_ARABIC_INDIC_DIGITS = {0x06F0 + i: str(i) for i in range(10)}

# Decomposed alef + combining hamza/madda marks.  The ``+`` makes a single pass
# consume the whole mark run, which keeps the function idempotent.
_ALEF_WITH_MARKS = re.compile("ا[ٕٓٔ]+")

PunctuationMode = Literal["keep", "remove", "latin"]
DigitMode = Literal["keep", "western"]


@lru_cache(maxsize=64)
def _build_table(
    *,
    remove_diacritics: bool,
    remove_tatweel: bool,
    normalize_alef: bool,
    normalize_alef_maksura: bool,
    normalize_yeh: bool,
    normalize_teh_marbuta: bool,
    punctuation: str,
    digits: str,
) -> dict[int, str | None]:
    """Build a ``str.translate`` table for the given options (bounded cache)."""
    table: dict[int, str | None] = {}
    if remove_diacritics:
        table.update(dict.fromkeys(map(ord, DIACRITICS)))
    if remove_tatweel:
        table[ord(TATWEEL)] = None
    if normalize_alef:
        table.update(dict.fromkeys(map(ord, ALEF_VARIANTS), ALEF))
    if normalize_alef_maksura:
        table[ord(ALEF_MAKSURA)] = YEH
    if normalize_yeh:
        table[ord(FARSI_YEH)] = YEH
    if normalize_teh_marbuta:
        table[ord(TEH_MARBUTA)] = HEH
    if punctuation == "remove":
        table.update(dict.fromkeys(map(ord, ARABIC_PUNCTUATION_TO_LATIN)))
    elif punctuation == "latin":
        table.update({ord(k): v for k, v in ARABIC_PUNCTUATION_TO_LATIN.items()})
    if digits == "western":
        table.update(_ARABIC_INDIC_DIGITS)
        table.update(_EXTENDED_ARABIC_INDIC_DIGITS)
    return table


def normalize_arabic(
    text: str,
    *,
    remove_diacritics: bool = True,
    remove_tatweel: bool = True,
    normalize_alef: bool = False,
    normalize_alef_maksura: bool = False,
    normalize_yeh: bool = False,
    normalize_teh_marbuta: bool = False,
    punctuation: PunctuationMode = "keep",
    digits: DigitMode = "keep",
) -> str:
    """Apply independent Arabic orthographic normalizations to ``text``.

    The input is never modified; a new string is returned.  An empty string
    yields an empty string.  See the module docstring for the exact characters
    affected by each option and which options lose information.

    Args:
        text: Input string (Arabic, Latin, mixed or any other script).
        remove_diacritics: Delete harakat, shadda, sukun and superscript alef.
        remove_tatweel: Delete tatweel (kashida).
        normalize_alef: Map alef with hamza/madda/wasla to bare alef.
        normalize_alef_maksura: Map alef maksura (ى) to yeh (ي).
        normalize_yeh: Map Farsi yeh (ی) to Arabic yeh (ي).
        normalize_teh_marbuta: Map teh marbuta (ة) to heh (ه).
        punctuation: ``"keep"`` (default), ``"remove"`` or ``"latin"``.
        digits: ``"keep"`` (default) or ``"western"``.

    Returns:
        The normalized string.

    Raises:
        AzTextTypeError: If ``text`` is not a ``str`` or a flag is not a ``bool``.
        AzTextValueError: If ``punctuation`` or ``digits`` is not a valid choice.

    Example:
        >>> normalize_arabic("السَّلَامُ عَلَيْكُمْ")
        'السلام عليكم'
    """
    ensure_str(text)
    ensure_bool(remove_diacritics, "remove_diacritics")
    ensure_bool(remove_tatweel, "remove_tatweel")
    ensure_bool(normalize_alef, "normalize_alef")
    ensure_bool(normalize_alef_maksura, "normalize_alef_maksura")
    ensure_bool(normalize_yeh, "normalize_yeh")
    ensure_bool(normalize_teh_marbuta, "normalize_teh_marbuta")
    ensure_choice(punctuation, "punctuation", ("keep", "remove", "latin"))
    ensure_choice(digits, "digits", ("keep", "western"))

    table = _build_table(
        remove_diacritics=remove_diacritics,
        remove_tatweel=remove_tatweel,
        normalize_alef=normalize_alef,
        normalize_alef_maksura=normalize_alef_maksura,
        normalize_yeh=normalize_yeh,
        normalize_teh_marbuta=normalize_teh_marbuta,
        punctuation=punctuation,
        digits=digits,
    )
    result = text.translate(table) if table else text
    if normalize_alef:
        # Must run after removals above so that marks separated from the alef by
        # a deleted diacritic/tatweel are still collapsed in this same pass.
        result = _ALEF_WITH_MARKS.sub(ALEF, result)
    return result
