# Quick start and usage

All examples on this page are executed by the test suite.

## Arabic normalization

By default only diacritics and tatweel are removed:

```pycon
>>> from aztext import normalize_arabic
>>> normalize_arabic("السَّلَامُ عَلَيْكُمْ")
'السلام عليكم'
>>> normalize_arabic("مــرحبا")
'مرحبا'
```

Lossy mappings are opt-in:

```pycon
>>> from aztext import normalize_arabic
>>> normalize_arabic("أحمد إبراهيم", normalize_alef=True)
'احمد ابراهيم'
>>> normalize_arabic("مدرسة", normalize_teh_marbuta=True)
'مدرسه'
>>> normalize_arabic("نعم، لا؟", punctuation="latin")
'نعم, لا?'
>>> normalize_arabic("٣٫١٤", digits="western")
'3٫14'
>>> normalize_arabic("٣٫١٤", digits="western", punctuation="latin")
'3.14'
```

## English normalization

```pycon
>>> from aztext import normalize_english
>>> normalize_english("  Hello,   WORLD!  ")
'hello, world!'
>>> normalize_english("Hello, World!", lowercase=False)
'Hello, World!'
>>> normalize_english("The cat, and the hat!", punctuation="remove", remove_stopwords=True)
'cat hat'
```

## Cleaning

```pycon
>>> from aztext import clean_text
>>> clean_text("a \t b\r\n\r\n\r\n c")
'a b\n\nc'
>>> clean_text("Mail a@b.org or see https://x.org/a.", remove_emails=True, remove_urls=True)
'Mail or see .'
>>> clean_text("<p>Hi <b>there</b></p>", remove_html_tags=True)
'Hi there'
```

`remove_html_tags` is a text-extraction convenience, **not** a sanitizer.

## Tokenization

```pycon
>>> from aztext import tokenize, word_tokenize, whitespace_tokenize
>>> tokenize("Don't stop, state-of-the-art!")
["Don't", 'stop', 'state-of-the-art']
>>> word_tokenize("Hi!", keep_punctuation=True)
['Hi', '!']
>>> whitespace_tokenize("Hi, you")
['Hi,', 'you']
>>> tokenize("The quick brown fox", min_length=4, lowercase=True)
['quick', 'brown']
```

## Statistics

```pycon
>>> from aztext import analyze_text
>>> s = analyze_text("One two. Two three!")
>>> s.char_count, s.non_whitespace_char_count, s.word_count
(19, 16, 4)
>>> s.sentence_count, s.paragraph_count
(2, 1)
>>> s.average_token_length, s.unique_word_count, s.vocabulary_diversity
(3.5, 3, 0.75)
>>> s.frequency_distribution
{'two': 2, 'one': 1, 'three': 1}
```

## Keywords

```pycon
>>> from aztext import extract_keywords
>>> extract_keywords("the cat the dog the cat")
[Keyword(word='cat', frequency=2), Keyword(word='dog', frequency=1)]
>>> extract_keywords("السَّلَامُ عليكم السلام")
[Keyword(word='السلام', frequency=2), Keyword(word='عليكم', frequency=1)]
>>> extract_keywords("the cat", stopwords=())
[Keyword(word='the', frequency=1), Keyword(word='cat', frequency=1)]
```

## Similarity

```pycon
>>> from aztext import similarity, normalize_arabic
>>> a, b = "الذكاء الاصطناعي", "الذكاء الاصطناعي الحديث"
>>> similarity(a, b, method="jaccard")
0.6666666666666666
>>> similarity(a, b, method="overlap")
1.0
>>> similarity("Hello", "hello")
0.8
>>> similarity("Hello", "hello", preprocess=str.lower)
1.0
>>> similarity("مَرْحَبًا", "مرحبا", preprocess=normalize_arabic)
1.0
```

## Pipelines

```pycon
>>> from aztext import TextPipeline, clean_text, normalize_english, tokenize
>>> TextPipeline().process("  Hello   WORLD! ")
['hello', 'world']
>>> pipe = (
...     TextPipeline(steps=[])
...     .pipe(clean_text, remove_urls=True)
...     .pipe(normalize_english)
...     .pipe(tokenize)
... )
>>> pipe.process("Visit https://example.com NOW")
['visit', 'now']
>>> pipe.step_names
('clean_text', 'normalize_english', 'tokenize')
```

## Errors

```pycon
>>> from aztext import normalize_arabic, similarity, AzTextTypeError
>>> try:
...     normalize_arabic(b"bytes")
... except TypeError as exc:
...     print(type(exc).__name__, exc)
AzTextTypeError text must be str, not bytes
>>> similarity("a", "b", method="semantic")
Traceback (most recent call last):
    ...
aztext.exceptions.AzTextValueError: method must be one of 'cosine', 'jaccard', 'levenshtein', 'overlap', 'sequence'; got 'semantic'
```
