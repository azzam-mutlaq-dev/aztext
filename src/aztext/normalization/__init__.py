"""Arabic and English text normalization."""

from aztext.normalization.arabic import normalize_arabic
from aztext.normalization.english import normalize_english

__all__ = ["normalize_arabic", "normalize_english"]
