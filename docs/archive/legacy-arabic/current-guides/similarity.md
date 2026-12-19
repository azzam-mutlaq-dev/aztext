# خوارزميات التشابه

كل الدرجات قيم `float` ضمن [0, 1]، حتمية ومعجمية؛ فهي تقارن المحارف أو رموز الكلمات ولا تقارن المعنى. في مقاييس مجموعات الرموز مثل Jaccard تكون درجة `car` و`automobile` صفراً لعدم وجود كلمات مشتركة. أما معنيَا `bank` المختلفان فدرجتهما 1 لأن الصيغة الظاهرة متطابقة. ليست الدرجات علامات تقييم ولا دليلاً على تساوي معنى نصين.

الحالات الحدية: مدخلان فارغان يعطيان `1.0`؛ ومدخل فارغ واحد يعطي `0.0`؛ ولا يحدث قسمة على صفر. المدخلات المتطابقة درجتها `1.0`.

| الطريقة | الوحدة | التعريف | متناظرة؟ | الزمن |
|---|---|---|---|---|
| `levenshtein` | نقاط Unicode | `1 − edit_distance / max(len a, len b)`؛ كلفة الإدراج والحذف والاستبدال 1 | نعم | O(mn)، ذاكرة O(min(m,n)) |
| `jaccard` | مجموعة رموز الكلمات | `|A∩B| / |A∪B|` | نعم | O(m+n) |
| `cosine` | أعداد تكرار رموز الكلمات | `Σ aᵢbᵢ / √(Σaᵢ² · Σbᵢ²)` | نعم | O(m+n) |
| `sequence` | نقاط Unicode | `2M / (len a + len b)`، حيث `M` مطابقات `difflib.SequenceMatcher` مع `autojunk=False` | ليست متناظرة بالضرورة | O(mn) في أسوأ الحالات |
| `overlap` | مجموعة رموز الكلمات | `|A∩B| / min(|A|,|B|)` | نعم | O(m+n) |

تستخدم طرق الرموز `word_tokenize`، وتحذف الترقيم وتحافظ على حالة الأحرف.

## التطبيع الصريح

لا يجري التطبيع ما لم تطلبه. مرر `preprocess=` لتطبيق الدالة على كلا المدخلين:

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

## أمثلة محسوبة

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

## اختيار الطريقة

استخدم `levenshtein` للأخطاء المطبعية والتعديلات الصغيرة في السلاسل القصيرة. استخدم `jaccard` أو `cosine` لتداخل المفردات بصرف النظر عن الترتيب؛ ويعطي `cosine` وزناً لتكرار الكلمات. يقيس `overlap` الاحتواء، بينما تتبع `sequence` سلوك كتل المطابقة الأطول في `difflib`.

## ضبط الكلفة

يزداد زمن `levenshtein` و`sequence` تربيعياً. يأخذ API في Python `max_length=None` افتراضياً، أي إن الحد غير مفعل. للمدخلات غير الموثوقة أو الطويلة مرر `max_length` صريحاً (ويحدث `AzTextValueError` عند تجاوزه) أو اختر مقياساً معجمياً على مستوى الكلمات. يضع CLI حداً افتراضياً قدره 1024 نقطة Unicode لطرق `levenshtein` و`sequence` و`all`، و100000 للمقاييس المعجمية. يمكن ضبط الحد عبر `--max-length N`، أو تعطيله صراحةً بـ`--max-length 0`؛ فالمدخلات تُرفض ولا تُقتطع.
