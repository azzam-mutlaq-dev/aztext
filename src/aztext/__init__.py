"""AzText: lightweight text preprocessing for Arabic, English and mixed text.

AzText provides deterministic, dependency-free *lexical* tools: normalization,
cleaning, tokenization, statistics, frequency-based keywords, lexical
similarity and composable pipelines.  It does not perform semantic analysis,
machine learning or morphological analysis.

Importing this package performs no I/O and no other import-time work.
"""

from aztext._version import __version__
from aztext.analysis import (
    Keyword,
    TextStatistics,
    analyze_text,
    extract_keywords,
    word_frequencies,
)
from aztext.cleaning import clean_text
from aztext.exceptions import (
    AzTextError,
    AzTextTypeError,
    AzTextValueError,
    PipelineError,
)
from aztext.normalization import normalize_arabic, normalize_english
from aztext.pipelines import Step, TextPipeline
from aztext.similarity import (
    SIMILARITY_METHODS,
    cosine_similarity,
    jaccard_similarity,
    levenshtein_distance,
    levenshtein_similarity,
    sequence_similarity,
    similarity,
    word_overlap,
)
from aztext.tokenization import tokenize, whitespace_tokenize, word_tokenize

__all__ = [
    "SIMILARITY_METHODS",
    "AzTextError",
    "AzTextTypeError",
    "AzTextValueError",
    "Keyword",
    "PipelineError",
    "Step",
    "TextPipeline",
    "TextStatistics",
    "__version__",
    "analyze_text",
    "clean_text",
    "cosine_similarity",
    "extract_keywords",
    "jaccard_similarity",
    "levenshtein_distance",
    "levenshtein_similarity",
    "normalize_arabic",
    "normalize_english",
    "sequence_similarity",
    "similarity",
    "tokenize",
    "whitespace_tokenize",
    "word_frequencies",
    "word_overlap",
    "word_tokenize",
]
