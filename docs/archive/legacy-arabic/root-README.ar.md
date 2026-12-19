<div dir="rtl" align="right">

# AzText

معالجة معجمية عملية للنصوص العربية والإنجليزية والنصوص المختلطة.

[English documentation](../../../README.md) | العربية

</div>

AzText مكتبة Python صغيرة لا تعتمد على مكتبات تشغيل خارجية، مخصصة للمعالجة المسبقة المعجمية. توفر تطبيعاً للنصوص العربية والإنجليزية، وتنظيف النصوص وتجزئتها إلى رموز، وإحصاءات نصية، واستخراج كلمات مفتاحية بحسب التكرار، وقياس التشابه المعجمي، وخطوط معالجة قابلة لإعادة الاستخدام، وواجهة سطر أوامر.

النتائج حتمية ومحلية. لا تنفذ المكتبة تحليلاً دلالياً أو تعلماً آلياً أو اشتقاقاً أو إرجاعاً إلى الجذر أو تحليلاً صرفياً. التطبيع العربي إملائي ومحدود عمداً، وعمليات توحيد الحروف التي قد تفقد معلومات اختيارية.

## التثبيت

يتطلب AzText الإصدار 3.10 أو أحدث من Python، ولا يتطلب اعتماديات تشغيل.

```console
python -m pip install aztext
```

## بدء سريع

```python
from aztext import TextPipeline, analyze_text, normalize_arabic, tokenize

print(normalize_arabic("السَّلَامُ عَلَيْكُمْ"))
# السلام عليكم

print(tokenize("Hello, world!"))
# ['Hello', 'world']

stats = analyze_text("One two. Two three!")
print(stats.word_count, stats.sentence_count, stats.unique_word_count)
# 4 2 3

print(TextPipeline().process("  Hello   WORLD! "))
# ['hello', 'world']
```

## الواجهة البرمجية في Python

```python
from aztext import extract_keywords, normalize_arabic, similarity

text = "أَزْتِكْس يعالج text مختلطًا"
print(normalize_arabic(text))
# أزتكس يعالج text مختلطا

print(extract_keywords("apple banana apple cherry", max_results=2))
# [Keyword(word='apple', frequency=2), Keyword(word='banana', frequency=1)]

print(round(similarity("الذكاء الاصطناعي", "الذكاء الاصطناعي الحديث"), 4))
# 0.6957
```

تطبق دالة التطبيع قواعد العربية على السلسلة وتترك النص اللاتيني فيها كما هو. مقاييس التشابه معجمية ولا تعبّر عن المعنى.

## سطر الأوامر

```console
$ aztext clean "Hello   World"
Hello World
$ aztext normalize-arabic "السَّلَامُ"
السلام
$ aztext tokenize "Hello World"
Hello
World
$ aztext compare "kitten" "sitting"
0.5714
```

استخدم `-` وسيطاً للنص لقراءة مدخلات UTF-8 من الإدخال القياسي. تتوفر أيضاً أوامر `analyze` و`keywords` و`normalize-english`. اعرض `aztext --help` للاطلاع على جميع الخيارات.

## النطاق والقيود

تقارن AzText الصيغ الظاهرة للكلمات؛ ولا تفهم المرادفات أو السياق أو الصرف أو إعادة الصياغة. يعتمد تقسيم النصوص وحساب الجمل على قواعد استدلالية حتمية. تعمل العدادات على نقاط Unicode البرمجية، لا على العناقيد الرسومية التي يراها المستخدم محرفاً واحداً. الخيار `remove_html_tags=True` مخصص لاستخراج النص وليس لتنقية HTML لأغراض الأمان. راجع [القيود المؤرشفة](current-guides/limitations.md) قبل استخدام الدرجات أو نتائج التنظيف في سياقات حساسة أمنياً.

## التوثيق والتطوير

هذه نسخة تاريخية من README. فهرس الأدلة العربية المؤرشفة هو [الفهرس العربي القديم](current-guides/README.md)، أما المعلومات الحالية فتوجد في [فهرس الوثائق الإنجليزية](../../README.md).

للمساهمة، راجع [دليل المساهمة العربي المؤرشف](current-guides/contributing.md) و[مدونة السلوك](../../../CODE_OF_CONDUCT.md). أُرشفت سياسة الأمان العربية و[سجل التغييرات العربي](current-guides/changelog.md) مع بقية الأدلة، ولا تُعد هذه النسخة دليلاً حالياً للمستخدمين.

## الترخيص

توزع AzText بموجب رخصة MIT. راجع [LICENSE](../../../LICENSE).

---

[English documentation](../../../README.md) | العربية
