# سطر الأوامر

```console
$ aztext --help
```

كل أمر يستقبل النص كوسيط. استخدم `-` لقراءة نص UTF-8 من الإدخال القياسي (حتى 10 ميبيبايت، و`-` واحدة على الأكثر). الإخراج دائمًا UTF-8. رموز الخروج: `0` نجاح، `2` خطأ استخدام أو مُدخل غير صالح (الرسالة في stderr).

## الأوامر

```console
$ aztext clean "Hello   World"
Hello World
$ aztext normalize-arabic "السَّلَامُ"
السلام
$ aztext normalize-arabic "أحمد" --alef
احمد
$ aztext normalize-english "  Hello,  WORLD "
hello, world
$ aztext tokenize "مرحبا بك" --json
["مرحبا", "بك"]
$ aztext keywords "x y x z" --min-length 1
x	2
y	1
z	1
$ aztext compare "kitten" "sitting"
0.5714
$ aztext compare "a b" "b c" --method jaccard
0.3333
```

`analyze` يطبع المقاييس سطرًا لكل مقياس، أو JSON مع `--json`.

| الأمر | خيارات |
|---|---|
| `clean` | `--remove-urls --remove-emails --remove-html-tags --remove-punctuation --remove-numbers --no-normalize-newlines --no-collapse-whitespace` |
| `normalize-arabic` | `--keep-diacritics --keep-tatweel --alef --alef-maksura --yeh --teh-marbuta --punctuation {keep,remove,latin} --digits {keep,western}` |
| `normalize-english` | `--keep-case --keep-whitespace --punctuation {keep,remove,space} --remove-special-characters --remove-stopwords` |
| `tokenize` | `--method {word,whitespace} --keep-punctuation --lowercase --min-length --max-length --json` |
| `analyze` | `--case-sensitive --json` |
| `keywords` | `--max-results --min-length --max-length --no-stopwords --include-numbers --json` |
| `compare` | `--method {levenshtein,jaccard,cosine,sequence,overlap,all} --lowercase --normalize-arabic --max-length --json` |

يرفض `compare` المدخلات الأطول من `--max-length` حرفًا (الافتراضي 100000، والقيمة `0` تعني بلا حد) لأن طريقتين من الطرق الخمس تربيعيتان.

## الأخطاء

```console
$ aztext tokenize "a" --min-length -1
aztext: error: min_length must be >= 0; got -1
```
