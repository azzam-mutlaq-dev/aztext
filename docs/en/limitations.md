# Limitations

- **Lexical, not semantic.** Similarity and keywords compare surface forms.
  Synonyms, paraphrases, morphology and context are invisible.
- **No linguistic analysis.** AzText does not stem, lemmatize, split clitics,
  add diacritics, handle dialects, recognize named entities or detect language.
- **Arabic normalization is orthographic and partial.** See the
  [Arabic guide](arabic-processing.md). Diacritics and tatweel are removed by
  default. Other letter folds are opt-in. These changes cannot be reversed.
- **Tokenization is rule-based.** Words are runs of letters/digits/underscore
  with attached combining marks, optionally joined by an inner apostrophe or
  hyphen; decimals like `3.14` stay whole but `1,000` splits; ZWNJ/ZWJ separate
  tokens; emoji sequences are split when punctuation is kept.
- **Sentence counting is a heuristic.** `Dr. Smith` counts as two sentences;
  text without terminators counts as one sentence per paragraph.
- **Code points, not graphemes.** `char_count`, lengths and Levenshtein work on
  Unicode code points; `e` + U+0301 is two characters and a family emoji is
  several.
- **Keyword extraction is term frequency** after stopword removal; frequent does
  not mean important. `book`/`books` are different keywords.
- **Default stopword lists are small** and exact-match only.
- **`remove_html_tags` is not sanitization.** Script/style contents survive,
  entities are not decoded, and `a<b and c>d` is (wrongly) treated as a tag.
- **Pipelines are plain function composition**; no caching, parallelism or
  serialization.
- **Platforms:** the CI configuration covers CPython 3.10–3.13 on Ubuntu, macOS
  and Windows. PyPy is not covered by that matrix.
- **Performance:** pure Python. See [benchmarks](benchmarks.md).
