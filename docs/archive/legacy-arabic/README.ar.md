# AzText

العربية · [English](README.md)

AzText مكتبة بايثون صغيرة وخالية من الاعتماديات لمعالجة النصوص **معجميًا** (lexical) في اللغة العربية والإنجليزية والنصوص المختلطة: التطبيع، والتنظيف، والتقطيع إلى رموز، والإحصاءات، واستخراج الكلمات المفتاحية بالتكرار، وقياس التشابه المعجمي، وخطوط المعالجة القابلة لإعادة الاستخدام، وأداة سطر أوامر.

المكتبة بسيطة وحتمية (deterministic) عن قصد. وهي **لا** تقوم بتحليل دلالي، ولا تعلّم آلة، ولا تجذيع (stemming) ولا تحليلًا صرفيًا، ولا تدّعي تطبيعًا لغويًا عربيًا كاملًا (راجع [القيود](limitations.md)).

- لا اعتماديات وقت التشغيل (المكتبة القياسية فقط)، بايثون ‎3.10‎ فأحدث، وأنواع مضمّنة (typed)
- كل تحويل عربي قد يفقد معلومات هو **اختياري** ومعطَّل افتراضيًا
- التحقق من المدخلات: نوع خاطئ يرفع `TypeError`، وخيار غير صالح يرفع `ValueError`
- لا وصول للشبكة ولا تتبّع ولا قراءة ملفات (في المكتبة) ولا عمل وقت الاستيراد

## التثبيت

الإصدار 1.0.0 لم يُنشر على PyPI. ثبّته من نسخة المصدر أو من ملف wheel:

```console
$ pip install .
$ pip install dist/aztext-1.0.0-py3-none-any.whl
```

## بداية سريعة

```pycon
>>> from aztext import (
...     normalize_arabic,
...     normalize_english,
...     clean_text,
...     tokenize,
...     analyze_text,
...     extract_keywords,
...     similarity,
...     TextPipeline,
... )
>>> text = "السَّلَامُ عَلَيْكُمْ"
>>> normalize_arabic(text)
'السلام عليكم'
>>> clean_text("Hello   World")
'Hello World'
>>> tokenize("Hello, World!")
['Hello', 'World']
>>> extract_keywords("apple banana apple cherry", max_results=2)
[Keyword(word='apple', frequency=2), Keyword(word='banana', frequency=1)]
>>> stats = analyze_text("One two. Two three!")
>>> (stats.word_count, stats.sentence_count, stats.unique_word_count)
(4, 2, 3)
>>> round(similarity("الذكاء الاصطناعي", "الذكاء الاصطناعي الحديث"), 4)
0.6957
>>> TextPipeline().process(text)
['السلام', 'عليكم']
```

سطر الأوامر:

```console
$ aztext normalize-arabic "السَّلَامُ"
السلام
$ aztext tokenize "Hello World"
Hello
World
$ aztext compare "kitten" "sitting"
0.5714
```

## المحتويات

| المجال | الواجهة | ملاحظات |
|---|---|---|
| تطبيع العربية | `normalize_arabic` | خيارات مستقلة؛ المُفقِدة منها معطّلة افتراضيًا |
| تطبيع الإنجليزية | `normalize_english` | حالة الأحرف، المسافات، الترقيم، الرموز، الكلمات الشائعة |
| التنظيف | `clean_text` | المسافات، فواصل الأسطر، الروابط، البريد، الوسوم، الأرقام، الترقيم |
| التقطيع | `tokenize` `word_tokenize` `whitespace_tokenize` | قائم على قواعد، وليس لغويًا |
| الإحصاءات | `analyze_text` | كل مقياس معرَّف بدقة |
| الكلمات المفتاحية | `extract_keywords` | التكرار فقط |
| التشابه | `similarity` وغيرها | معجمي، النتيجة في [0, 1] |
| خطوط المعالجة | `TextPipeline` | غير قابلة للتعديل، قابلة للتركيب |
| سطر الأوامر | `aztext` | `clean` `normalize-arabic` `normalize-english` `tokenize` `analyze` `keywords` `compare` |

## التوثيق

[الفهرس العربي](README.md) · [التوثيق بالإنجليزية](../../en/api.md)

## قيود مهمة (ملخص)

- التشابه **معجمي**: `car` و`automobile` نتيجتهما 0. ليس تشابهًا دلاليًا وليس قرار تقييم.
- عدّ الجمل والتقطيع تقريبيان (heuristic).
- العدّ يتم بوحدات يونيكود (code points) لا بالحروف كما يراها المستخدم.
- الخيار `remove_html_tags` **ليس** تعقيمًا (sanitization) لـ HTML.

## الرخصة

MIT — راجع [../../../LICENSE](../../../LICENSE).
