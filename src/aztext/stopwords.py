"""Small, explicit default stopword lists.

These lists are intentionally short.  They are **not** comprehensive linguistic
resources: they cover only very frequent function words so that keyword
extraction and optional stopword filtering behave sensibly out of the box.
Callers who need a different list should pass their own ``stopwords``.

* English entries are lowercase ASCII words (no contractions).
* Arabic entries are listed *without* diacritics or tatweel.  Arabic matching in
  AzText folds diacritics/tatweel only (never hamza/alef variants), so a token
  spelled with a different alef form (for example ``الى`` for ``إلى``) is **not**
  matched.  No morphological analysis is performed, so clitic-attached forms
  such as ``وفي`` are not matched either.
"""

from __future__ import annotations

ENGLISH_STOPWORDS: frozenset[str] = frozenset(
    """
    a about above after again all also am an and any are as at be because been
    before being below between both but by can could did do does doing down
    during each few for from further had has have having he her here hers him
    his how i if in into is it its just me more most my no nor not now of off
    on once only or other our ours out over own same she should so some such
    than that the their theirs them then there these they this those through
    to too under until up very was we were what when where which while who
    whom why will with would you your yours
    """.split()
)

ARABIC_STOPWORDS: frozenset[str] = frozenset(
    """
    في من على إلى عن أن إن هذا هذه ذلك تلك هؤلاء أولئك هنا هناك الذي
    التي الذين اللذان اللتان هو هي هم هن هما أنا نحن أنت أنتم أنتن كان كانت
    كانوا يكون تكون ما ماذا لا لم لن لما قد كل بعض مع أو أم ثم بل لكن حتى إذا
    إذ عند عندما بعد قبل بين خلال حول ضد منذ دون غير أي كما كذلك أيضا فقط
    ليس ليست كي
    """.split()
)

DEFAULT_STOPWORDS: frozenset[str] = ENGLISH_STOPWORDS | ARABIC_STOPWORDS
