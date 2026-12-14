# Configuration guide

AzText has **no global configuration, environment variables or files**. Every
behavior is chosen through keyword-only arguments, so results depend only on the
call. Option validation is strict:

- flags must be real `bool`s (`1`, `"false"`, `None` raise `AzTextTypeError`)
- choice options must be one of the documented strings (`AzTextValueError`)
- integer limits must be `int` (not `bool`) and non-negative
- stopwords must be an iterable of `str`, never a bare string

## normalize_arabic

| Option | Default | Effect |
|---|---|---|
| `remove_diacritics` | `True` | delete U+064B–U+0652 and U+0670 |
| `remove_tatweel` | `True` | delete U+0640 |
| `normalize_alef` | `False` | U+0622 U+0623 U+0625 U+0671 → U+0627; collapse U+0627 + U+0653/4/5 |
| `normalize_alef_maksura` | `False` | U+0649 → U+064A |
| `normalize_yeh` | `False` | U+06CC → U+064A |
| `normalize_teh_marbuta` | `False` | U+0629 → U+0647 |
| `punctuation` | `"keep"` | `"remove"` or `"latin"` for ، ؛ ؟ ٪ ٫ ٬ ۔ |
| `digits` | `"keep"` | `"western"` maps Arabic-Indic and Extended Arabic-Indic digits to 0–9 |

## normalize_english

Order: lowercase → special characters → punctuation → stopwords → whitespace.

| Option | Default | Effect |
|---|---|---|
| `lowercase` | `True` | `str.lower()` |
| `normalize_whitespace` | `True` | collapse all whitespace (incl. newlines) to one space, strip |
| `punctuation` | `"keep"` | `"remove"` deletes, `"space"` replaces with a space (Unicode `P*`) |
| `remove_special_characters` | `False` | delete Unicode symbols `S*` (emoji, `$`, `+`, …) |
| `remove_stopwords` | `False` | remove whole words found in `stopwords` |
| `stopwords` | `None` | `None` = built-in English list; `()` = remove nothing |

## clean_text

Order: newlines → HTML tags → URLs → emails → numbers → punctuation → whitespace.

| Option | Default |
|---|---|
| `normalize_newlines` | `True` |
| `collapse_whitespace` | `True` |
| `remove_html_tags`, `remove_urls`, `remove_emails`, `remove_numbers`, `remove_punctuation` | `False` |

Tags, URLs and emails are replaced by a space; numbers and punctuation are
deleted.

## tokenize

`method` (`"word"`/`"whitespace"`), `keep_punctuation`, `lowercase`,
`min_length` (default 1), `max_length`, `predicate`. Filters apply in the order
lowercase → length → predicate.

## extract_keywords

`max_results=10` (`None` = all), `min_length=2`, `max_length=None`,
`stopwords=None` (built-in English+Arabic; `()` = none), `lowercase=True`,
`fold_arabic=True`, `include_numbers=False`.

## similarity

`method="levenshtein"`, `preprocess=None` (any `str -> str`), `max_length=None`.
By default inputs are compared exactly as given.

## Stopword lists

`aztext.stopwords.ENGLISH_STOPWORDS`, `ARABIC_STOPWORDS` and `DEFAULT_STOPWORDS`
are small `frozenset`s. To extend:

```pycon
>>> from aztext import extract_keywords
>>> from aztext.stopwords import DEFAULT_STOPWORDS
>>> extract_keywords("cat dog cat", stopwords=DEFAULT_STOPWORDS | {"cat"})
[Keyword(word='dog', frequency=1)]
```
