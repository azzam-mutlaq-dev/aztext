# API reference

Everything below is importable from the top-level `aztext` package. Parameters
after `*` are keyword-only. Text-processing functions require `str` inputs;
invalid types raise `AzTextTypeError` (a subclass of `TypeError`).
`word_frequencies` accepts an iterable of strings (not a single string), and
`levenshtein_distance` accepts two sequences. Inputs are never modified. See the docstrings
(`help(aztext.normalize_arabic)`) for full details.

The string-level similarity functions default `max_length` to `None`, so they
do not impose an input-length limit. Levenshtein and sequence similarity have
quadratic worst-case time; pass an explicit limit when processing untrusted input.

## Exceptions

| Name | Base classes | Raised for |
|---|---|---|
| `AzTextError` | `Exception` | base of all below |
| `AzTextTypeError` | `AzTextError`, `TypeError` | wrong argument type |
| `AzTextValueError` | `AzTextError`, `ValueError` | invalid option/value |
| `PipelineError` | `AzTextError` | a pipeline step failed (`__cause__` has the original) |

## Functions

| Signature | Returns |
|---|---|
| `normalize_arabic(text, *, remove_diacritics=True, remove_tatweel=True, normalize_alef=False, normalize_alef_maksura=False, normalize_yeh=False, normalize_teh_marbuta=False, punctuation="keep", digits="keep")` | `str` |
| `normalize_english(text, *, lowercase=True, normalize_whitespace=True, punctuation="keep", remove_special_characters=False, remove_stopwords=False, stopwords=None)` | `str` |
| `clean_text(text, *, remove_urls=False, remove_emails=False, remove_html_tags=False, remove_punctuation=False, remove_numbers=False, normalize_newlines=True, collapse_whitespace=True)` | `str` |
| `tokenize(text, *, method="word", keep_punctuation=False, lowercase=False, min_length=1, max_length=None, predicate=None)` | `list[str]` |
| `word_tokenize(text, *, keep_punctuation=False)` | `list[str]` |
| `whitespace_tokenize(text)` | `list[str]` |
| `analyze_text(text, *, lowercase=True)` | `TextStatistics` |
| `word_frequencies(tokens, *, lowercase=False)` | `dict[str, int]` |
| `extract_keywords(text, *, max_results=10, min_length=2, max_length=None, stopwords=None, lowercase=True, fold_arabic=True, include_numbers=False)` | `list[Keyword]` |
| `similarity(a, b, *, method="levenshtein", preprocess=None, max_length=None)` | `float` in [0, 1] |
| `levenshtein_similarity`, `jaccard_similarity`, `cosine_similarity`, `sequence_similarity`, `word_overlap` — `(a, b, *, preprocess=None, max_length=None)` | `float` in [0, 1] |
| `levenshtein_distance(a, b)` | `int` (works on any two sequences) |

## Types

- `TextStatistics` — frozen dataclass: `char_count`, `non_whitespace_char_count`,
  `word_count`, `sentence_count`, `paragraph_count`, `average_token_length`,
  `unique_word_count`, `vocabulary_diversity`, `frequency_distribution`;
  its `frequency_distribution` is an immutable `Mapping`, not a `dict` subclass.
  Use `to_dict()` for JSON serialization; it returns a plain `dict` with an
  independent mutable copy of the frequency mapping.
- `Keyword` — `NamedTuple(word: str, frequency: int)`.
- `TextPipeline(steps=None)` — see below. `Step(name, func)` — frozen dataclass.
- `SIMILARITY_METHODS` — tuple of valid `method` names.

## Statistics definitions

| Metric | Definition |
|---|---|
| `char_count` | `len(text)` — Unicode **code points**, not grapheme clusters |
| `non_whitespace_char_count` | code points with `str.isspace()` false |
| `word_count` | number of tokens from `word_tokenize` (numbers count) |
| `sentence_count` | heuristic: split each paragraph after runs of `. ! ? … ؟ ۔` (+ closing quotes/brackets) followed by whitespace/end; count pieces holding a letter, digit or `_` |
| `paragraph_count` | blocks of non-blank lines separated by blank (empty/whitespace-only) lines, after line-break normalization |
| `average_token_length` | `sum(len(t)) / word_count` in code points; `0.0` if no tokens |
| `unique_word_count` | distinct tokens (lowercased if `lowercase=True`) |
| `vocabulary_diversity` | `unique_word_count / word_count`; `0.0` if no tokens |
| `frequency_distribution` | token → count, ordered by count descending then first occurrence |

## TextPipeline

- `TextPipeline()` → steps `clean_text → normalize_arabic → normalize_english → tokenize` (defaults); returns `list[str]`.
- `TextPipeline(steps=[])` → identity. Steps may be `Step`, `(name, callable)` or a callable (named by `__name__`); names must be unique.
- `.pipe(func, *, name=None, **options)` → **new** pipeline with `func` (options bound) appended.
- `.process(text)`, `.process_many(texts)`, `pipeline(text)`; `.steps`, `.step_names`, `len(pipeline)`.
- A failing step raises `PipelineError` naming the step; input type errors are raised directly.
- The step sequence is structurally immutable, not deeply immutable. Callables,
  their bound options, and external state they capture may be mutable.

## Low-level modules

`aztext.similarity.algorithms` (pure algorithms over sequences/sets/counts:
`levenshtein_distance`, `levenshtein_similarity`, `jaccard_similarity`,
`overlap_coefficient`, `cosine_similarity`, `cosine_from_counts`,
`sequence_similarity`), `aztext.stopwords`, and the validation helpers in
`aztext.utils` are importable but only the top-level names above are covered by
the compatibility promise. `cosine_from_counts` requires non-negative integer
values and raises an AzText type/value exception for invalid counts.
