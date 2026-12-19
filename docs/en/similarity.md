# Similarity algorithms

All scores are `float`s in **[0, 1]**, deterministic, and **lexical**: they
compare characters or word tokens, never meaning. For token-set measures such
as Jaccard, `car`/`automobile` scores 0 because the words do not overlap. Two
different senses of `bank` still score 1 because the surface forms match. Scores
are not grades and must not be used as evidence that two texts mean the same
thing.

Degenerate cases: two empty inputs → `1.0`; exactly one empty → `0.0`; no
division by zero is possible. Identical inputs → `1.0`.

| Method | Unit | Definition | Symmetric | Time |
|---|---|---|---|---|
| `levenshtein` | code points | `1 − edit_distance / max(len a, len b)`; insert/delete/substitute cost 1 | yes | O(mn), O(min(m,n)) memory |
| `jaccard` | word-token **set** | `\|A∩B\| / \|A∪B\|` | yes | O(m+n) |
| `cosine` | word-token **counts** | `Σ aᵢbᵢ / √(Σaᵢ² · Σbᵢ²)` | yes | O(m+n) |
| `sequence` | code points | `2M / (len a + len b)`, `M` = matches from `difflib.SequenceMatcher` (`autojunk=False`) | **not guaranteed** | O(mn) worst case |
| `overlap` | word-token **set** | `\|A∩B\| / min(\|A\|,\|B\|)` | yes | O(m+n) |

Token-based methods use `word_tokenize` (punctuation dropped, case kept).

## Explicit normalization

Nothing is normalized unless you ask. Pass `preprocess=` (applied to both
inputs):

```pycon
>>> from aztext import similarity, normalize_arabic
>>> similarity("Hello", "hello", method="jaccard")
0.0
>>> similarity("Hello", "hello", method="jaccard", preprocess=str.lower)
1.0
>>> similarity("مَرْحَبًا", "مرحبا")
0.5555555555555556
>>> similarity("مَرْحَبًا", "مرحبا", preprocess=normalize_arabic)
1.0
```

## Worked values

```pycon
>>> from aztext import similarity, levenshtein_distance, sequence_similarity
>>> from aztext import cosine_similarity
>>> levenshtein_distance("kitten", "sitting")
3
>>> sequence_similarity("abcd", "bcde")
0.75
>>> sequence_similarity("tide", "diet"), sequence_similarity("diet", "tide")
(0.25, 0.5)
>>> round(cosine_similarity("a a b", "a b"), 4)
0.9487
>>> similarity("a b", "b a c", method="overlap")
1.0
```

## Choosing a method

- Typos / small edits in short strings → `levenshtein`.
- Shared vocabulary regardless of order → `jaccard` or `cosine`
  (`cosine` also weights repeated words).
- One text contained in another → `overlap`.
- `sequence` follows `difflib` semantics (longest matching blocks).

## Cost control

`levenshtein` and `sequence` have O(mn) worst-case CPU cost. The Python API
defaults `max_length` to `None`, which disables its guard. This default is
intentionally retained for backward compatibility and is an accepted resource
risk, not a CPU-time guarantee. Callers processing untrusted or potentially
large inputs should pass an explicit, policy-appropriate `max_length=` (a
`ValueError` is raised when exceeded) or use a token-based method. The CLI
defaults to 1,024 code points for `levenshtein`, `sequence` and `all`, and
100,000 for word-based methods. `--max-length N` sets an explicit limit;
`--max-length 0` disables the guard. Inputs are rejected, never truncated.
