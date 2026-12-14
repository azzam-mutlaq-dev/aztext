# Arabic processing guide

`normalize_arabic` performs **character-level orthographic normalization only**.
It is not a stemmer, lemmatizer, diacritizer or morphological analyzer, and it
makes no claim of complete Arabic linguistic normalization. Dialects and
semantics are out of scope.

## Exact characters affected

| Option (default) | Characters | Lossy? | Reversible? |
|---|---|---|---|
| `remove_diacritics` (on) | U+064B fathatan, U+064C dammatan, U+064D kasratan, U+064E fatha, U+064F damma, U+0650 kasra, U+0651 shadda, U+0652 sukun, U+0670 superscript alef → deleted | yes (vocalization) | no |
| `remove_tatweel` (on) | U+0640 → deleted | yes (the character is removed; usually presentational) | no |
| `normalize_alef` (off) | U+0622 آ, U+0623 أ, U+0625 إ, U+0671 ٱ → U+0627 ا; U+0627 followed by U+0653/U+0654/U+0655 → U+0627 | yes | no |
| `normalize_alef_maksura` (off) | U+0649 ى → U+064A ي | yes | no |
| `normalize_yeh` (off) | U+06CC ی (Farsi yeh) → U+064A ي | yes | no |
| `normalize_teh_marbuta` (off) | U+0629 ة → U+0647 ه | yes | no |
| `punctuation="latin"` | ، → `,`  ؛ → `;`  ؟ → `?`  ٪ → `%`  ٫ → `.`  ٬ → `,`  ۔ → `.` | yes | no |
| `punctuation="remove"` | the seven characters above → deleted | yes | no |
| `digits="western"` | U+0660–0669 and U+06F0–06F9 → `0`–`9` | mild | no |

Examples (executed by the tests):

```pycon
>>> from aztext import normalize_arabic
>>> normalize_arabic("الرَّحْمٰن")
'الرحمن'
>>> normalize_arabic("أإآٱ", normalize_alef=True)
'اااا'
>>> normalize_arabic("على", normalize_alef_maksura=True)
'علي'
>>> normalize_arabic("فارسی", normalize_yeh=True)
'فارسي'
>>> normalize_arabic("٠١٢ ۰۱۲", digits="western")
'012 012'
```

## What is preserved

Latin and every other script, emoji, whitespace, hamza carriers (ؤ ئ), and
combining marks that are not in the list above are left untouched (U+0653–0655
are *not* removed by `remove_diacritics` because they can carry hamza
information):

```pycon
>>> from aztext import normalize_arabic
>>> normalize_arabic("Hello مَرْحَبًا 😀")
'Hello مرحبا 😀'
>>> normalize_arabic("e\u0301") == "e\u0301"
True
```

## Idempotence

`normalize_arabic(normalize_arabic(x, **o), **o) == normalize_arabic(x, **o)` for
every option combination (property-tested).

## Choosing options

The defaults remove diacritics, so they ignore vocalization differences. For
search-style matching add `normalize_alef`, `normalize_alef_maksura` and
`normalize_teh_marbuta` **knowingly**: they merge distinct spellings and can
collapse distinctions such as `إن` / `أن` / `ان`. Keep these letter folds off
when exact spelling matters.

## Tokenization and statistics

Arabic words stay whole, with their diacritics and tatweel; Arabic punctuation
separates tokens. No clitic splitting (`وال`, `بال`, …) is done.

```pycon
>>> from aztext import tokenize
>>> tokenize("نعم، السَّلَامُ عَلَيْكُمْ؟")
['نعم', 'السَّلَامُ', 'عَلَيْكُمْ']
```

## Stopwords

The built-in Arabic list is short (about 70 function words) and matched exactly
after diacritic/tatweel folding. A different alef form (`الى` vs `إلى`) or an
attached clitic (`وفي`) is **not** matched. Pass your own `stopwords=` for
anything beyond a quick start.
