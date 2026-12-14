# AzText

[العربية](README.ar.md) · English

AzText is a small, dependency-free Python library for **lexical** text
preprocessing of Arabic, English and mixed-language text: normalization,
cleaning, tokenization, statistics, frequency-based keywords, lexical
similarity, reusable pipelines and a command-line tool.

It is deliberately simple and deterministic. It does **not** do semantic
analysis, machine learning, stemming, lemmatization or morphological analysis,
and it does not claim complete Arabic linguistic normalization (see
[Limitations](docs/en/limitations.md)).

- Zero runtime dependencies (standard library only), Python ≥ 3.10, fully typed
- Every Arabic transformation that can lose information is **opt-in**
- Input is validated: wrong types raise `TypeError`, bad options `ValueError`
- No network access, telemetry, file access (library) or import-time work

## Installation

AzText 1.0.0 has not been published to PyPI. Install from a checkout or from a
built wheel:

```console
$ pip install .                     # from the repository root
$ pip install dist/aztext-1.0.0-py3-none-any.whl
```

See [docs/en/installation.md](docs/en/installation.md).

## Quick start

```pycon
>>> from aztext import (
...     normalize_arabic,
...     normalize_english,
...     clean_text,
...     tokenize,
...     analyze_text,
...     extract_keywords,
...     similarity,
...     TextPipeline,
... )
>>> text = "السَّلَامُ عَلَيْكُمْ"
>>> normalize_arabic(text)
'السلام عليكم'
>>> clean_text("Hello   World")
'Hello World'
>>> tokenize("Hello, World!")
['Hello', 'World']
>>> normalize_english("  Hello,   WORLD!  ")
'hello, world!'
>>> extract_keywords("apple banana apple cherry", max_results=2)
[Keyword(word='apple', frequency=2), Keyword(word='banana', frequency=1)]
>>> stats = analyze_text("One two. Two three!")
>>> (stats.word_count, stats.sentence_count, stats.unique_word_count)
(4, 2, 3)
>>> round(similarity("الذكاء الاصطناعي", "الذكاء الاصطناعي الحديث"), 4)
0.6957
>>> TextPipeline().process(text)
['السلام', 'عليكم']
```

Command line:

```console
$ aztext clean "Hello   World"
Hello World
$ aztext normalize-arabic "السَّلَامُ"
السلام
$ aztext tokenize "Hello World"
Hello
World
$ aztext compare "kitten" "sitting"
0.5714
```

## What is included

| Area | API | Notes |
|---|---|---|
| Arabic normalization | `normalize_arabic` | independent options; lossy ones off by default |
| English normalization | `normalize_english` | case, whitespace, punctuation, symbols, stopwords |
| Cleaning | `clean_text` | whitespace, line breaks, URLs, emails, tags, numbers, punctuation |
| Tokenization | `tokenize`, `word_tokenize`, `whitespace_tokenize` | rule-based, not linguistic |
| Statistics | `analyze_text`, `word_frequencies` | every metric precisely defined |
| Keywords | `extract_keywords` | term frequency only |
| Similarity | `similarity`, `levenshtein_similarity`, `jaccard_similarity`, `cosine_similarity`, `sequence_similarity`, `word_overlap` | lexical, scores in [0, 1] |
| Pipelines | `TextPipeline`, `Step` | immutable, composable |
| CLI | `aztext`, `python -m aztext` | `clean`, `normalize-arabic`, `normalize-english`, `tokenize`, `analyze`, `keywords`, `compare` |

## Documentation

- [Installation](docs/en/installation.md) · [Quick start & usage](docs/en/usage.md)
- [API reference](docs/en/api.md) · [Configuration guide](docs/en/configuration.md)
- [CLI guide](docs/en/cli.md) · [Arabic processing guide](docs/en/arabic-processing.md)
- [Similarity algorithms](docs/en/similarity.md) · [Limitations](docs/en/limitations.md)
- [Development](docs/en/development.md) · [Testing](docs/en/testing.md) · [Benchmarks](docs/en/benchmarks.md)
- [Changelog](CHANGELOG.md) · [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md)
- Arabic documentation: [docs/ar](docs/ar/README.md)

## Important limitations (summary)

- Similarity is **lexical**: `car` vs `automobile` scores 0. It is not semantic
  similarity and not a grading decision.
- Sentence counting and tokenization are heuristics.
- Counts are Unicode **code points**, not user-perceived characters.
- `remove_html_tags` is **not** HTML sanitization.

## License

MIT — see [LICENSE](LICENSE).
