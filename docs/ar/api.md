# مرجع الواجهة والإعدادات

كل ما يلي يُستورد من الحزمة `aztext`. المعاملات بعد `*` تُمرَّر بالاسم فقط. كل الدوال تقبل `str` فقط، ولا تعدّل المُدخل. لا توجد إعدادات عامة أو متغيرات بيئة: السلوك يتحدد بوسائط الاستدعاء وحدها. الأعلام يجب أن تكون `bool` حقيقية، والخيارات النصية من القيم الموثّقة فقط.

## الدوال

| الدالة | القيمة المعادة |
|---|---|
| `normalize_arabic(text, *, remove_diacritics=True, remove_tatweel=True, normalize_alef=False, normalize_alef_maksura=False, normalize_yeh=False, normalize_teh_marbuta=False, punctuation="keep", digits="keep")` | `str` |
| `normalize_english(text, *, lowercase=True, normalize_whitespace=True, punctuation="keep", remove_special_characters=False, remove_stopwords=False, stopwords=None)` | `str` |
| `clean_text(text, *, remove_urls=False, remove_emails=False, remove_html_tags=False, remove_punctuation=False, remove_numbers=False, normalize_newlines=True, collapse_whitespace=True)` | `str` |
| `tokenize(text, *, method="word", keep_punctuation=False, lowercase=False, min_length=1, max_length=None, predicate=None)` | `list[str]` |
| `word_tokenize` / `whitespace_tokenize` | `list[str]` |
| `analyze_text(text, *, lowercase=True)` | `TextStatistics` |
| `extract_keywords(text, *, max_results=10, min_length=2, max_length=None, stopwords=None, lowercase=True, fold_arabic=True, include_numbers=False)` | `list[Keyword]` |
| `similarity(a, b, *, method="levenshtein", preprocess=None, max_length=None)` | `float` في [0, 1] |
| `levenshtein_similarity` `jaccard_similarity` `cosine_similarity` `sequence_similarity` `word_overlap` | `float` في [0, 1] |
| `levenshtein_distance(a, b)` | `int` |

## ترتيب العمليات

- `normalize_english`: تحويل للأحرف الصغيرة ← الرموز الخاصة ← الترقيم ← الكلمات الشائعة ← المسافات.
- `clean_text`: فواصل الأسطر ← وسوم HTML ← الروابط ← البريد ← الأرقام ← الترقيم ← المسافات. تُستبدل الوسوم والروابط والبريد بمسافة، وتُحذف الأرقام والترقيم.
- `tokenize`: الأحرف الصغيرة ← الطول ← `predicate`.

## تعريف مقاييس الإحصاءات

| المقياس | التعريف |
|---|---|
| `char_count` | `len(text)` بوحدات يونيكود (code points) لا بالحروف كما تُرى |
| `non_whitespace_char_count` | الوحدات التي `isspace()` فيها خطأ |
| `word_count` | عدد رموز `word_tokenize` (الأرقام تُعد) |
| `sentence_count` | تقريبي: تُقسَّم كل فقرة بعد سلاسل `. ! ? … ؟ ۔` متبوعة بمسافة أو نهاية، وتُعد القطع التي فيها حرف أو رقم أو `_` |
| `paragraph_count` | كتل الأسطر غير الفارغة المفصولة بسطر فارغ أو مسافات فقط |
| `average_token_length` | مجموع أطوال الرموز ÷ `word_count`، و`0.0` إن لم توجد رموز |
| `unique_word_count` | عدد الرموز المختلفة |
| `vocabulary_diversity` | `unique_word_count ÷ word_count`، و`0.0` إن لم توجد رموز |
| `frequency_distribution` | الرمز ← عدد مراته، مرتبة تنازليًا ثم بأسبقية الظهور |

## الأخطاء

`AzTextError` (الأساس) ← `AzTextTypeError` (و`TypeError`) ← `AzTextValueError` (و`ValueError`) ← `PipelineError` (فشل خطوة في خط المعالجة، والخطأ الأصلي في `__cause__`).

## TextPipeline

- `TextPipeline()` الخطوات الافتراضية: `clean_text ← normalize_arabic ← normalize_english ← tokenize`، وتُعيد قائمة رموز.
- `TextPipeline(steps=[])` خط هوية (يعيد النص كما هو).
- `.pipe(func, *, name=None, **options)` يعيد خطًا **جديدًا** (الأصل لا يتغير).
- `.process(text)` `.process_many(texts)` `.steps` `.step_names`.
