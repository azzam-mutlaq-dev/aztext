"""Lexical (not semantic) text similarity."""

from aztext.similarity.algorithms import levenshtein_distance
from aztext.similarity.metrics import (
    SIMILARITY_METHODS,
    cosine_similarity,
    jaccard_similarity,
    levenshtein_similarity,
    sequence_similarity,
    similarity,
    word_overlap,
)

__all__ = [
    "SIMILARITY_METHODS",
    "cosine_similarity",
    "jaccard_similarity",
    "levenshtein_distance",
    "levenshtein_similarity",
    "sequence_similarity",
    "similarity",
    "word_overlap",
]
