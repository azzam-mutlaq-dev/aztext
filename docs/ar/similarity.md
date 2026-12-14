# خوارزميات التشابه

كل النتائج أعداد `float` في المجال **[0, 1]**، حتمية، و**معجمية**: تقارن الأحرف أو الكلمات لا المعنى. فـ`car` و`automobile` نتيجتهما 0، وكلمتا `bank` بمعنيين مختلفين نتيجتهما 1. النتيجة ليست درجة تقييم ولا دليلًا على تطابق المعنى.

الحالات الحدّية: مُدخلان فارغان ← `1.0`؛ واحد فارغ فقط ← `0.0`؛ مُدخلان متطابقان ← `1.0`؛ ولا قسمة على صفر.

| الطريقة | الوحدة | التعريف |
|---|---|---|
| `levenshtein` | حرف | `1 − المسافة ÷ max(الطولين)`؛ الإدراج والحذف والاستبدال كلفتها 1 |
| `jaccard` | مجموعة كلمات | `‏|A∩B| ÷ |A∪B|‏` |
| `cosine` | تكرارات الكلمات | `Σ aᵢbᵢ ÷ √(Σaᵢ² · Σbᵢ²)` |
| `sequence` | حرف | `2M ÷ (len a + len b)` من `difflib.SequenceMatcher` (قد لا تكون متناظرة) |
| `overlap` | مجموعة كلمات | `‏|A∩B| ÷ min(|A|,|B|)‏` |

لا يوجد تطبيع خفي: تُقارَن المُدخلات كما هي ما لم تمرّر `preprocess=`.

```pycon
>>> from aztext import similarity, normalize_arabic
>>> similarity("Hello", "hello", method="jaccard")
0.0
>>> similarity("Hello", "hello", method="jaccard", preprocess=str.lower)
1.0
>>> similarity("مَرْحَبًا", "مرحبا", preprocess=normalize_arabic)
1.0
>>> similarity("car", "automobile", method="jaccard")
0.0
```

## الكلفة

`levenshtein` و`sequence` تربيعيتان في الطول. للمدخلات الطويلة أو غير الموثوقة مرّر `max_length=` أو استخدم طريقة قائمة على الكلمات.
