<div align="center">
  <p><a href="README.md">English</a> | <a href="README.ar.md">العربية</a></p>
  <img src="https://raw.githubusercontent.com/azzam-mutlaq-dev/aztext/main/assets/brand/logo.png" alt="AzText logo" width="720">
  <p><strong>Practical lexical text processing for Arabic, English and mixed-language input.</strong></p>
  <p>
    <a href="https://pypi.org/project/aztext/"><img src="https://img.shields.io/pypi/v/aztext?color=8B5CF6&label=PyPI" alt="PyPI version"></a>
    <a href="https://pypi.org/project/aztext/"><img src="https://img.shields.io/pypi/pyversions/aztext?color=22D3EE" alt="Supported Python versions"></a>
    <a href="LICENSE"><img src="https://img.shields.io/github/license/azzam-mutlaq-dev/aztext?color=F8FAFC" alt="MIT license"></a>
    <a href="https://github.com/azzam-mutlaq-dev/aztext/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/azzam-mutlaq-dev/aztext/ci.yml?branch=main&label=CI" alt="CI status"></a>
  </p>
</div>

AzText is a small, dependency-free Python library for lexical preprocessing. It provides Arabic and English normalization, text cleaning, tokenization, text statistics, frequency-based keywords, lexical similarity, reusable pipelines and a command-line interface.

It is deterministic and local. It does not perform semantic analysis, machine learning, stemming, lemmatization or morphological analysis. Arabic normalization is orthographic and intentionally limited; potentially lossy letter folds are opt-in.

## Install

AzText 1.0.0 is published on PyPI. It requires Python 3.10 or newer and has no runtime dependencies.

```console
python -m pip install aztext
```

## Quick start

```python
from aztext import TextPipeline, analyze_text, normalize_arabic, tokenize

print(normalize_arabic("السَّلَامُ عَلَيْكُمْ"))
# السلام عليكم

print(tokenize("Hello, world!"))
# ['Hello', 'world']

stats = analyze_text("One two. Two three!")
print(stats.word_count, stats.sentence_count, stats.unique_word_count)
# 4 2 3

print(TextPipeline().process("  Hello   WORLD! "))
# ['hello', 'world']
```

The examples above were run against the published `aztext==1.0.0` package. The repository test suite also executes the documentation's `pycon` and CLI examples.

## Terminal demo

![Animated terminal demo using a clean PyPI install and real AzText commands](https://raw.githubusercontent.com/azzam-mutlaq-dev/aztext/main/assets/demos/terminal-demo.gif)

The animation shows command output captured from a fresh installation of `aztext==1.0.0`. The [plain-text transcript](https://raw.githubusercontent.com/azzam-mutlaq-dev/aztext/main/assets/demos/terminal-transcript.txt) preserves the exact command output.

Watch the [five-second AzText intro video](https://raw.githubusercontent.com/azzam-mutlaq-dev/aztext/main/assets/demos/aztext-intro.mp4).

## Features

![AzText feature overview](https://raw.githubusercontent.com/azzam-mutlaq-dev/aztext/main/assets/brand/feature-overview.png)

| Area | Public API | Scope |
|---|---|---|
| Arabic normalization | `normalize_arabic` | Diacritics and tatweel removal by default; orthographic folds and digit/punctuation mapping are configurable. |
| English normalization | `normalize_english` | Case, whitespace, punctuation, symbols and optional stopwords. |
| Cleaning | `clean_text` | Configurable whitespace and removal of URLs, emails, HTML-like tags, numbers and punctuation. |
| Tokenization | `tokenize`, `word_tokenize`, `whitespace_tokenize` | Rule-based splitting, not a linguistic tokenizer. |
| Analysis | `analyze_text`, `word_frequencies`, `extract_keywords` | Defined counts and frequency-based results. |
| Similarity | `similarity`, named measures | Lexical scores from 0 to 1; no semantic inference. |
| Pipelines | `TextPipeline`, `Step` | Reusable function composition. |
| CLI | `aztext` or `python -m aztext` | Clean, normalize, tokenize, analyze, extract keywords and compare. |

## Python API

```python
from aztext import extract_keywords, normalize_arabic, similarity

text = "أَزْتِكْس يعالج text مختلطًا"
print(normalize_arabic(text))
# أزتكس يعالج text مختلطا

print(extract_keywords("apple banana apple cherry", max_results=2))
# [Keyword(word='apple', frequency=2), Keyword(word='banana', frequency=1)]

print(round(similarity("الذكاء الاصطناعي", "الذكاء الاصطناعي الحديث"), 4))
# 0.6957
```

The mixed-language example demonstrates that the normalization function applies Arabic-specific rules to the string while leaving Latin text intact. Similarity examples are lexical; the score does not represent meaning.

## Command line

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

Use `-` as the text argument to read UTF-8 input from standard input. The CLI also has `analyze`, `keywords` and `normalize-english` commands. Run `aztext --help` for all options.

## Architecture

![AzText architecture diagram](https://raw.githubusercontent.com/azzam-mutlaq-dev/aztext/main/assets/diagrams/architecture.png)

## Before and after

![Arabic normalization example using the published API](https://raw.githubusercontent.com/azzam-mutlaq-dev/aztext/main/assets/brand/before-after.png)

## Documentation

Start at the [English documentation index](docs/README.md) or the [Arabic documentation index](docs/ar/README.md). Both link to installation, quick start, API reference, CLI, configuration, Arabic processing, similarity, limitations, development, testing and benchmark notes.

## Scope and limitations

AzText compares surface forms. It does not understand synonyms, context, morphology or paraphrases. Tokenization and sentence counts use deterministic heuristics. Counts operate on Unicode code points rather than user-perceived grapheme clusters. `remove_html_tags=True` is a text-extraction convenience, not HTML sanitization. See [Limitations](docs/en/limitations.md) or [القيود](docs/ar/limitations.md) before using scores or cleaning results in security-sensitive workflows.

## Contributing and security

Contributions should follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md). Report security issues privately as described in [SECURITY.md](SECURITY.md); do not post vulnerability details in a public issue.

## License

AzText is distributed under the MIT License. See [LICENSE](LICENSE).

---

The Arabic-language README and documentation from the original repository are preserved as historical files in `docs/archive/legacy-arabic/` and are not part of the active documentation navigation.
