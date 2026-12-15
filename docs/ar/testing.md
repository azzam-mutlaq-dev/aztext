# دليل الاختبارات

```console
$ pytest                                   # مجموعة الاختبارات كلها
$ pytest tests/unit                        # اختبارات الوحدة السريعة
$ pytest tests/integration                 # تكامل الوحدات وعمليات CLI الفرعية
$ pytest tests/edge_cases tests/regression
$ HYPOTHESIS_PROFILE=ci pytest             # تشغيل Hypothesis حتمي
$ pytest --cov=aztext --cov-branch --cov-report=term-missing
```

| المجلد | الغرض |
|---|---|
| `tests/unit` | نتائج محددة لكل دالة وخيار، والتحقق واختبارات الخصائص باستخدام Hypothesis |
| `tests/integration` | تدفقات متعددة الوحدات وCLI عبر `subprocess` وداخل العملية وأمثلة التوثيق |
| `tests/edge_cases` | إدخال فارغ وطويل وغير صالح وUnicode لكل الدوال، ومدخلات عدائية بحدود زمنية |
| `tests/regression` | اختبار لكل عيب يُكتشف |

تختبر خصائص النظام عدم تغيّر النتائج عند تكرار التطبيع والتنظيف الافتراضي، والحتمية وحدود الدرجات وهوية مقارنة النص بنفسه، والتناظر وبديهيات متريّة Levenshtein، وثوابت الرموز والترتيب والاحتواء واتساق الإحصاءات.

أمثلة التوثيق اختبارات فعلية: تعمل كتل `pycon` عبر doctest، وتعمل كتل `console` عبر CLI الحقيقي مع مقارنة المخرجات في `tests/integration/test_docs.py`.

تُقاس التغطية على مستوى الفروع دون استثناءات.
