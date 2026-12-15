# دليل الإعداد

لا يملك AzText إعدادات عامة أو متغيرات بيئة أو ملفات إعداد. يحدد كل استدعاء سلوكه عبر معاملات مسماة، ولذلك تعتمد النتيجة على الاستدعاء وحده. التحقق من الخيارات صارم:

- يجب أن تكون الأعلام من النوع `bool` فعلياً؛ والقيم `1` و`"false"` و`None` تطلق `AzTextTypeError`.
- يجب أن تطابق خيارات الاختيار إحدى السلاسل الموثقة، وإلا يطلق `AzTextValueError`.
- يجب أن تكون حدود الأعداد الصحيحة من النوع `int` لا `bool`، وألا تكون سالبة.
- يجب أن تكون كلمات التوقف مكرراً من `str`، وليس سلسلة مفردة.

## normalize_arabic

| الخيار | الافتراضي | الأثر |
|---|---|---|
| `remove_diacritics` | `True` | حذف U+064B–U+0652 وU+0670 |
| `remove_tatweel` | `True` | حذف U+0640 |
| `normalize_alef` | `False` | تحويل U+0622 وU+0623 وU+0625 وU+0671 إلى U+0627؛ ودمج U+0627 مع U+0653/4/5 |
| `normalize_alef_maksura` | `False` | تحويل U+0649 إلى U+064A |
| `normalize_yeh` | `False` | تحويل U+06CC إلى U+064A |
| `normalize_teh_marbuta` | `False` | تحويل U+0629 إلى U+0647 |
| `punctuation` | `"keep"` | يقبل `"remove"` أو `"latin"` لعلامات ، ؛ ؟ ٪ ٫ ٬ ۔ |
| `digits` | `"keep"` | يحول الأرقام العربية والهندية الموسعة إلى 0–9 عند `"western"` |

## normalize_english

ترتيب العمليات: تحويل إلى أحرف صغيرة ← الرموز الخاصة ← الترقيم ← كلمات التوقف ← المسافات.

| الخيار | الافتراضي | الأثر |
|---|---|---|
| `lowercase` | `True` | استخدام `str.lower()` |
| `normalize_whitespace` | `True` | دمج المسافات البيضاء بما فيها الأسطر إلى مسافة واحدة وإزالة الأطراف |
| `punctuation` | `"keep"` | `"remove"` يحذف علامات الترقيم، و`"space"` يستبدلها بمسافة (فئة Unicode `P*`) |
| `remove_special_characters` | `False` | حذف رموز Unicode من الفئة `S*` مثل emoji و`$` و`+` |
| `remove_stopwords` | `False` | حذف الكلمات الكاملة الموجودة في قائمة التوقف |
| `stopwords` | `None` | `None` يستخدم القائمة الإنجليزية المضمنة؛ و`()` لا يحذف شيئاً |

## clean_text

ترتيب العمليات: الأسطر الجديدة ← وسوم HTML ← الروابط ← البريد الإلكتروني ← الأرقام ← الترقيم ← المسافات.

| الخيار | الافتراضي |
|---|---|
| `normalize_newlines` | `True` |
| `collapse_whitespace` | `True` |
| `remove_html_tags` و`remove_urls` و`remove_emails` و`remove_numbers` و`remove_punctuation` | `False` |

تُستبدل الوسوم والروابط وعناوين البريد بمسافة؛ وتحذف الأرقام وعلامات الترقيم.

## tokenize

تشمل الخيارات `method` (`"word"` أو `"whitespace"`) و`keep_punctuation` و`lowercase` و`min_length` (الافتراضي 1) و`max_length` و`predicate`. تطبق المرشحات بالترتيب: تحويل الأحرف الصغيرة ← الطول ← predicate.

## extract_keywords

القيم الافتراضية: `max_results=10` (`None` تعني الكل)، و`min_length=2`، و`max_length=None`، و`stopwords=None` (القائمة الافتراضية الإنجليزية والعربية؛ و`()` تعني بلا كلمات توقف)، و`lowercase=True`، و`fold_arabic=True`، و`include_numbers=False`.

## similarity

القيم الافتراضية: `method="levenshtein"` و`preprocess=None` (دالة من `str` إلى `str`) و`max_length=None`. تقارن المدخلات كما وردت ما لم تطلب معالجة مسبقة.

## قوائم كلمات التوقف

`aztext.stopwords.ENGLISH_STOPWORDS` و`ARABIC_STOPWORDS` و`DEFAULT_STOPWORDS` مجموعات `frozenset` صغيرة. لتوسيعها:

```pycon
>>> from aztext import extract_keywords
>>> from aztext.stopwords import DEFAULT_STOPWORDS
>>> extract_keywords("cat dog cat", stopwords=DEFAULT_STOPWORDS | {"cat"})
[Keyword(word='dog', frequency=1)]
```
