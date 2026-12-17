# دليل سطر الأوامر

```console
$ aztext --help
```

يأخذ كل أمر النص وسيطاً. استخدم `-` لقراءة نص UTF-8 من الإدخال القياسي، بحد أقصى 10 MiB وظهور واحد لـ`-` في الأمر. يكون الإخراج UTF-8 بصرف النظر عن إعداد اللغة. رمز الخروج `0` للنجاح و`2` لخطأ الاستخدام أو المدخل غير الصالح (رسالة إلى stderr ولا شيء إلى stdout).

تتحقق مجموعة الاختبارات من جميع المخرجات أدناه.

## clean

```console
$ aztext clean "Hello   World"
Hello World
$ aztext clean "a<b>x</b> http://u.v" --remove-html-tags --remove-urls
a x
$ aztext clean "a, b 12" --remove-punctuation --remove-numbers
a b
```

الخيارات: `--remove-urls --remove-emails --remove-html-tags --remove-punctuation --remove-numbers --no-normalize-newlines --no-collapse-whitespace`.

## normalize-arabic

```console
$ aztext normalize-arabic "السَّلَامُ"
السلام
$ aztext normalize-arabic "أحمد" --alef
احمد
$ aztext normalize-arabic "نعم،" --punctuation latin
نعم,
```

الخيارات: `--keep-diacritics --keep-tatweel --alef --alef-maksura --yeh --teh-marbuta --punctuation {keep,remove,latin} --digits {keep,western}`.

## normalize-english

```console
$ aztext normalize-english "  Hello,  WORLD "
hello, world
$ aztext normalize-english "the cat" --remove-stopwords
cat
```

الخيارات: `--keep-case --keep-whitespace --punctuation {keep,remove,space} --remove-special-characters --remove-stopwords`.

## tokenize

يعرض رمزاً واحداً في كل سطر، أو مصفوفة JSON عند تمرير `--json`:

```console
$ aztext tokenize "Hello World"
Hello
World
$ aztext tokenize "مرحبا بك" --json
["مرحبا", "بك"]
```

الخيارات: `--method {word,whitespace} --keep-punctuation --lowercase --min-length N --max-length N --json`.

## analyze

```console
$ aztext analyze "One two. Two three!"
char_count: 19
non_whitespace_char_count: 16
word_count: 4
sentence_count: 2
paragraph_count: 1
average_token_length: 3.5
unique_word_count: 3
vocabulary_diversity: 0.75
frequency_distribution:
  two	2
  one	1
  three	1
```

الخيارات: `--case-sensitive --json`.

## keywords

يعرض `word<TAB>count` من الأكثر تكراراً:

```console
$ aztext keywords "x y x z" --min-length 1
x	2
y	1
z	1
```

الخيارات: `--max-results N --min-length N --max-length N --no-stopwords --include-numbers --json`.

## compare

تُعرض الدرجة ضمن [0, 1] بأربع منازل عشرية. يقبل `--method` القيم `levenshtein` (الافتراضي) و`jaccard` و`cosine` و`sequence` و`overlap` أو `all`. الحد الافتراضي لـ`--max-length` هو 1024 محرفاً لطرق `levenshtein` و`sequence` و`all`، و100000 للمقاييس المعجمية (`jaccard` و`cosine` و`overlap`). اختر حداً آخر بتمرير `--max-length N`؛ والقيمة `0` تلغي الحماية صراحةً. زمن طرق المحارف تربيعي في أسوأ الحالات، وقد تستغرق المقارنة دقائق للمدخلات الطويلة عند إلغاء الحد. يرفض CLI المدخلات الطويلة ولا يقتطعها.

```console
$ aztext compare "kitten" "sitting"
0.5714
$ aztext compare "a b" "b c" --method jaccard
0.3333
$ aztext compare "a b" "a b" --method all
levenshtein: 1.0000
jaccard: 1.0000
cosine: 1.0000
sequence: 1.0000
overlap: 1.0000
```

خيارات المعالجة المسبقة للمدخلين: `--lowercase --normalize-arabic`.

## الأخطاء

```console
$ aztext tokenize "a" --min-length -1
aztext: error: min_length must be >= 0; got -1
```
