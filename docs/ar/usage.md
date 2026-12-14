# التثبيت والاستخدام

## التثبيت

تتطلب AzText بايثون **3.10 أو أحدث** ولا تحتاج أي اعتمادية. الإصدار 1.0.0 غير منشور على PyPI، فالتثبيت من المصدر أو من ملف wheel:

```console
$ pip install .
$ pip install dist/aztext-1.0.0-py3-none-any.whl
```

للتحقق:

```console
$ aztext --version
aztext 1.0.0
```

اختُبرت المكتبة على لينكس مع CPython ‎3.10.20‎ و‎3.11.18‎ و‎3.12.3‎ و‎3.13.18‎. لم تُختبر أنظمة أخرى.

## تطبيع العربية

الافتراضي يحذف التشكيل والتطويل فقط:

```pycon
>>> from aztext import normalize_arabic
>>> normalize_arabic("السَّلَامُ عَلَيْكُمْ")
'السلام عليكم'
>>> normalize_arabic("مــرحبا")
'مرحبا'
```

التحويلات التي تفقد معلومات اختيارية:

```pycon
>>> from aztext import normalize_arabic
>>> normalize_arabic("أحمد إبراهيم", normalize_alef=True)
'احمد ابراهيم'
>>> normalize_arabic("مدرسة", normalize_teh_marbuta=True)
'مدرسه'
>>> normalize_arabic("نعم، لا؟", punctuation="latin")
'نعم, لا?'
>>> normalize_arabic("٣٫١٤", digits="western", punctuation="latin")
'3.14'
```

## تطبيع الإنجليزية والتنظيف

```pycon
>>> from aztext import normalize_english, clean_text
>>> normalize_english("  Hello,   WORLD!  ")
'hello, world!'
>>> clean_text("a \t b\r\n\r\n\r\n c")
'a b\n\nc'
>>> clean_text("<p>Hi <b>there</b></p>", remove_html_tags=True)
'Hi there'
```

حذف الوسوم ليس تعقيمًا لـ HTML ولا يصلح لجعل محتوى غير موثوق آمنًا للعرض في المتصفح.

## التقطيع

```pycon
>>> from aztext import tokenize
>>> tokenize("نعم، السَّلَامُ عَلَيْكُمْ؟")
['نعم', 'السَّلَامُ', 'عَلَيْكُمْ']
>>> tokenize("Hi!", keep_punctuation=True)
['Hi', '!']
```

## الإحصاءات والكلمات المفتاحية

```pycon
>>> from aztext import analyze_text, extract_keywords
>>> s = analyze_text("One two. Two three!")
>>> s.char_count, s.word_count, s.sentence_count, s.paragraph_count
(19, 4, 2, 1)
>>> s.frequency_distribution
{'two': 2, 'one': 1, 'three': 1}
>>> extract_keywords("السَّلَامُ عليكم السلام")
[Keyword(word='السلام', frequency=2), Keyword(word='عليكم', frequency=1)]
```

## التشابه

```pycon
>>> from aztext import similarity, normalize_arabic
>>> a, b = "الذكاء الاصطناعي", "الذكاء الاصطناعي الحديث"
>>> similarity(a, b, method="jaccard")
0.6666666666666666
>>> similarity(a, b, method="overlap")
1.0
>>> similarity("مَرْحَبًا", "مرحبا")
0.5555555555555556
>>> similarity("مَرْحَبًا", "مرحبا", preprocess=normalize_arabic)
1.0
```

## خطوط المعالجة

```pycon
>>> from aztext import TextPipeline, clean_text, normalize_english, tokenize
>>> TextPipeline().process("  Hello   WORLD! ")
['hello', 'world']
>>> pipe = (
...     TextPipeline(steps=[])
...     .pipe(clean_text, remove_urls=True)
...     .pipe(normalize_english)
...     .pipe(tokenize)
... )
>>> pipe.process("Visit https://example.com NOW")
['visit', 'now']
```

## الأخطاء

نوع المُدخل الخاطئ يرفع `AzTextTypeError` (وهو `TypeError`)، والقيمة غير الصالحة ترفع `AzTextValueError` (وهو `ValueError`). لا تُحوَّل الكائنات إلى نص بصمت.

```pycon
>>> from aztext import normalize_arabic
>>> try:
...     normalize_arabic(b"bytes")
... except TypeError as exc:
...     print(type(exc).__name__, exc)
AzTextTypeError text must be str, not bytes
```
