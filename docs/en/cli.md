# Command-line guide

```console
$ aztext --help
```

Every command takes the text as an argument. Use `-` to read UTF-8 text from
standard input (at most 10 MiB; at most one `-` per command). Output is always
UTF-8 regardless of locale. Exit codes: `0` success, `2` usage error or invalid
input (message on stderr, nothing on stdout).

All outputs below are verified by the test suite.

## clean

```console
$ aztext clean "Hello   World"
Hello World
$ aztext clean "a<b>x</b> http://u.v" --remove-html-tags --remove-urls
a x
$ aztext clean "a, b 12" --remove-punctuation --remove-numbers
a b
```

Options: `--remove-urls --remove-emails --remove-html-tags --remove-punctuation
--remove-numbers --no-normalize-newlines --no-collapse-whitespace`.

## normalize-arabic

```console
$ aztext normalize-arabic "السَّلَامُ"
السلام
$ aztext normalize-arabic "أحمد" --alef
احمد
$ aztext normalize-arabic "نعم،" --punctuation latin
نعم,
```

Options: `--keep-diacritics --keep-tatweel --alef --alef-maksura --yeh
--teh-marbuta --punctuation {keep,remove,latin} --digits {keep,western}`.

## normalize-english

```console
$ aztext normalize-english "  Hello,  WORLD "
hello, world
$ aztext normalize-english "the cat" --remove-stopwords
cat
```

Options: `--keep-case --keep-whitespace --punctuation {keep,remove,space}
--remove-special-characters --remove-stopwords`.

## tokenize

One token per line, or a JSON array with `--json`:

```console
$ aztext tokenize "Hello World"
Hello
World
$ aztext tokenize "مرحبا بك" --json
["مرحبا", "بك"]
```

Options: `--method {word,whitespace} --keep-punctuation --lowercase
--min-length N --max-length N --json`.

## analyze

```console
$ aztext analyze "One two. Two three!"
char_count: 19
non_whitespace_char_count: 16
word_count: 4
sentence_count: 2
paragraph_count: 1
average_token_length: 3.5
unique_word_count: 3
vocabulary_diversity: 0.75
frequency_distribution:
  two	2
  one	1
  three	1
```

Options: `--case-sensitive --json`.

## keywords

Tab-separated `word<TAB>count`, most frequent first:

```console
$ aztext keywords "x y x z" --min-length 1
x	2
y	1
z	1
```

Options: `--max-results N --min-length N --max-length N --no-stopwords
--include-numbers --json`.

## compare

Prints a score in `[0, 1]` with four decimals. `--method` is one of
`levenshtein` (default), `jaccard`, `cosine`, `sequence`, `overlap` or `all`.
The default `--max-length` is 1,024 characters for `levenshtein`, `sequence` and
`all`, and 100,000 for word-based methods (`jaccard`, `cosine`, `overlap`).
These limits prevent unexpectedly expensive character-level comparisons. Set
`--max-length N` to choose a different limit; `0` explicitly disables the guard.
The character-level methods have quadratic worst-case time, so disabling the guard
can take minutes for long inputs. Inputs are rejected, never truncated.

```console
$ aztext compare "kitten" "sitting"
0.5714
$ aztext compare "a b" "b c" --method jaccard
0.3333
$ aztext compare "a b" "a b" --method all
levenshtein: 1.0000
jaccard: 1.0000
cosine: 1.0000
sequence: 1.0000
overlap: 1.0000
```

Preprocessing flags for both inputs: `--lowercase`, `--normalize-arabic`.

## Errors

```console
$ aztext tokenize "a" --min-length -1
aztext: error: min_length must be >= 0; got -1
```
