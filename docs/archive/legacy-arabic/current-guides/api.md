# مرجع API

كل الأسماء أدناه قابلة للاستيراد من الحزمة العليا `aztext`. المعاملات بعد `*` لا تقبل إلا وسيطاً مسمى. تتطلب دوال معالجة النصوص قيمة `str`؛ وتطلق `AzTextTypeError`، وهي فئة فرعية من `TypeError`، عند تمرير نوع غير صالح. تقبل `word_frequencies` مكرراً من السلاسل لا سلسلة مفردة، بينما تقبل `levenshtein_distance` تسلسلين. لا تعدل الدوال المدخلات. للتفاصيل الكاملة راجع docstrings، مثل `help(aztext.normalize_arabic)`.

تأخذ دوال التشابه النصية `max_length=None` افتراضياً، لذلك لا تضع حداً لطول المدخل. أسوأ زمن لـLevenshtein وsequence تربيعي؛ مرر حداً صريحاً عند معالجة مدخلات غير موثوقة.

## الاستثناءات

| الاسم | الفئات الأساسية | سبب الإطلاق |
|---|---|---|
| `AzTextError` | `Exception` | الفئة الأساسية للاستثناءات التالية |
| `AzTextTypeError` | `AzTextError`, `TypeError` | نوع وسيط غير صحيح |
| `AzTextValueError` | `AzTextError`, `ValueError` | خيار أو قيمة غير صالحة |
| `PipelineError` | `AzTextError` | فشل خطوة في Pipeline؛ يحفظ `__cause__` الاستثناء الأصلي |

## الدوال

| التوقيع | القيمة المعادة |
|---|---|
| `normalize_arabic(text, *, remove_diacritics=True, remove_tatweel=True, normalize_alef=False, normalize_alef_maksura=False, normalize_yeh=False, normalize_teh_marbuta=False, punctuation="keep", digits="keep")` | `str` |
| `normalize_english(text, *, lowercase=True, normalize_whitespace=True, punctuation="keep", remove_special_characters=False, remove_stopwords=False, stopwords=None)` | `str` |
| `clean_text(text, *, remove_urls=False, remove_emails=False, remove_html_tags=False, remove_punctuation=False, remove_numbers=False, normalize_newlines=True, collapse_whitespace=True)` | `str` |
| `tokenize(text, *, method="word", keep_punctuation=False, lowercase=False, min_length=1, max_length=None, predicate=None)` | `list[str]` |
| `word_tokenize(text, *, keep_punctuation=False)` | `list[str]` |
| `whitespace_tokenize(text)` | `list[str]` |
| `analyze_text(text, *, lowercase=True)` | `TextStatistics` |
| `word_frequencies(tokens, *, lowercase=False)` | `dict[str, int]` |
| `extract_keywords(text, *, max_results=10, min_length=2, max_length=None, stopwords=None, lowercase=True, fold_arabic=True, include_numbers=False)` | `list[Keyword]` |
| `similarity(a, b, *, method="levenshtein", preprocess=None, max_length=None)` | `float` ضمن [0, 1] |
| `levenshtein_similarity`, `jaccard_similarity`, `cosine_similarity`, `sequence_similarity`, `word_overlap` — `(a, b, *, preprocess=None, max_length=None)` | `float` ضمن [0, 1] |
| `levenshtein_distance(a, b)` | `int`، لتسلسلين كيفيين |

## الأنواع

- `TextStatistics`: dataclass مجمدة تضم `char_count` و`non_whitespace_char_count` و`word_count` و`sentence_count` و`paragraph_count` و`average_token_length` و`unique_word_count` و`vocabulary_diversity` و`frequency_distribution`. الخاصية خريطة `Mapping` غير قابلة للتغيير وليست `dict`. استخدم `to_dict()` لتسلسل JSON؛ فهو يعيد قاموساً عادياً ونسخة مستقلة قابلة للتعديل من الخريطة.
- `Keyword`: نوع `NamedTuple` بحقلَي `word: str` و`frequency: int`.
- `TextPipeline(steps=None)`: خط معالجة؛ انظر أدناه. `Step(name, func)` هو dataclass مجمد.
- `SIMILARITY_METHODS`: tuple ثابتة بأسماء `method` الصالحة.

## تعريف المقاييس الإحصائية

| المقياس | التعريف |
|---|---|
| `char_count` | `len(text)`، أي نقاط Unicode البرمجية لا العناقيد الرسومية |
| `non_whitespace_char_count` | عدد النقاط التي تكون فيها `str.isspace()` كاذبة |
| `word_count` | عدد الرموز من `word_tokenize`؛ وتُحسب الأرقام |
| `sentence_count` | تقدير: تقسيم الفقرات بعد تتابع `. ! ? … ؟ ۔` (مع علامات إغلاق اختيارية) عند مسافة أو نهاية النص؛ تُحسب الأجزاء المحتوية على حرف أو رقم أو `_` |
| `paragraph_count` | كتل الأسطر غير الفارغة المفصولة بأسطر فارغة بعد توحيد فواصل الأسطر |
| `average_token_length` | مجموع `len(t)` مقسوماً على عدد الكلمات، بنقاط Unicode؛ `0.0` إذا لم توجد كلمات |
| `unique_word_count` | عدد الرموز المختلفة، بعد تحويلها إلى أحرف صغيرة إذا كان `lowercase=True` |
| `vocabulary_diversity` | `unique_word_count / word_count`؛ و`0.0` عند غياب الكلمات |
| `frequency_distribution` | خريطة الرمز إلى عدد تكراره، مرتبة بالتكرار تنازلياً ثم بأول ظهور |

## TextPipeline

- `TextPipeline()` يستخدم الخطوات الافتراضية `clean_text → normalize_arabic → normalize_english → tokenize` ويعيد `list[str]`.
- `TextPipeline(steps=[])` خط هوية. تقبل الخطوات `Step` أو `(name, callable)` أو callable ويسمى افتراضياً باسم `__name__`. يجب أن تكون أسماء الخطوات فريدة.
- `.pipe(func, *, name=None, **options)` يعيد Pipeline جديداً مع ربط الخيارات وإضافة الدالة.
- `.process(text)` و`.process_many(texts)` و`pipeline(text)`؛ والخصائص `.steps` و`.step_names` و`len(pipeline)`.
- فشل خطوة يطلق `PipelineError` يتضمن اسمها. أخطاء نوع الإدخال ترفع مباشرة.
- تسلسل الخطوات ثابت بنيوياً، لكنه ليس ثباتاً عميقاً؛ قد تبقى الدوال وخياراتها المرتبطة والحالة الخارجية التي تلتقطها قابلة للتغيير.

## الوحدات منخفضة المستوى

يمكن استيراد `aztext.similarity.algorithms` (خوارزميات صرفة على التسلسلات والمجموعات والعدادات: `levenshtein_distance` و`levenshtein_similarity` و`jaccard_similarity` و`overlap_coefficient` و`cosine_similarity` و`cosine_from_counts` و`sequence_similarity`) و`aztext.stopwords` وأدوات التحقق في `aztext.utils`. لكن ضمان التوافق يشمل أسماء الحزمة العليا المذكورة أعلاه فقط.

تتطلب `cosine_from_counts` قيماً صحيحة غير سالبة، وتطلق استثناء نوع أو قيمة من AzText عند وجود قيمة غير صالحة.
