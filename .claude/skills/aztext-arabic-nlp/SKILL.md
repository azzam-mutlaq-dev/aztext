---
name: aztext-arabic-nlp
description: Implements and audits Arabic text normalization and Arabic-aware preprocessing in AzText, with conservative linguistic behavior and Unicode-focused tests.
---

# AzText Arabic NLP Engineering

## Mission
Provide practical Arabic text preprocessing without overstating linguistic intelligence. AzText is a lightweight preprocessing library, not a morphological analyzer, diacritizer, stemmer, lemmatizer, or semantic model unless such capabilities are separately implemented and validated.

## Core Arabic considerations
- Arabic letters may have multiple Unicode forms and combining marks.
- Diacritics are combining marks and must be handled using Unicode-aware logic.
- Tatweel (ـ) is a presentation elongation character.
- Alef variants, Alef Maksura, Yeh, and Teh Marbuta transformations can affect orthography or meaning.
- Arabic and Latin text can coexist in the same string.
- Numerals may be Arabic-Indic, Eastern Arabic-Indic, or Western digits.
- Punctuation includes Arabic-specific marks such as ، ؛ ؟ and common Latin punctuation.

## Normalization policy
Implement transformations as explicit, independently configurable operations:
- remove_diacritics;
- remove_tatweel;
- normalize_alef;
- normalize_alef_maksura;
- normalize_teh_marbuta;
- optional punctuation handling.

Do not silently enable potentially meaning-altering transformations by default. Keep conservative defaults and document exactly which code points or categories are changed. Avoid broad substitutions that collapse characters without a user-selected option.

## Correctness rules
- Prefer explicit Unicode code-point/category handling over fragile ranges when feasible.
- Do not delete all combining marks indiscriminately if the API promises only Arabic diacritic removal; define and test the exact scope.
- Preserve non-Arabic scripts and unrelated combining marks unless an option explicitly targets them.
- Make normalization idempotent where mathematically expected; test `f(f(text)) == f(text)`.
- Do not claim full Arabic linguistic normalization.
- Do not claim dialect understanding, semantic equivalence, or morphology.

## Required test matrix
Include:
- Arabic with and without diacritics;
- shadda and tanween;
- Tatweel;
- Alef with hamza above/below and madda;
- Alef Maksura and Yeh;
- Teh Marbuta;
- Arabic punctuation;
- Arabic-Indic and Western digits;
- Arabic plus English in one string;
- emoji adjacent to Arabic;
- non-Arabic combining marks;
- empty input and long input.

For each transformation, test both positive cases and preservation cases. Assert exact expected strings, not merely “does not crash”.

## Documentation
For every transformation, state:
- default enabled/disabled status;
- exact characters affected;
- whether distinctions may be lost;
- a before/after example;
- whether the operation is reversible (usually it is not).

## Acceptance
Arabic processing passes only when behavior is explicit, Unicode tests pass, non-Arabic content is preserved unless intentionally targeted, and documentation avoids claims beyond the implementation.
