# التطوير والاختبار

## البنية

```text
src/aztext/   normalization/ cleaning/ tokenization/ analysis/ similarity/ pipelines/ utils/ cli.py
tests/        unit/ integration/ regression/ edge_cases/
benchmarks/   scripts/   examples/   docs/
```

## القواعد

- المكتبة القياسية فقط في `src/`؛ أدوات التطوير في `dev` الاختيارية.
- التحقق من المدخلات عند حدود الواجهة، وعدم تحويل الكائنات إلى نص بصمت، وعدم تعديل المُدخل، وعدم وجود حالة عامة.
- التعابير النمطية يجب أن تعمل بزمن خطي على المدخلات العدائية، مع حالة اختبار لكل نمط جديد.
- كل إصلاح يبدأ باختبار انحدار (regression) فاشل.

## الأوامر

```console
$ pip install -e ".[dev]"
$ ruff check . && ruff format --check . && mypy
$ pytest --cov=aztext --cov-branch --cov-report=term-missing
$ python benchmarks/bench.py --repeat 7
```

## الاختبارات

- `tests/unit`: قيم دقيقة لكل دالة وخيار، والتحقق، واختبارات الخصائص (Hypothesis).
- `tests/integration`: تكامل الوحدات، وسطر الأوامر عبر `subprocess` وداخل العملية، وأمثلة التوثيق.
- `tests/edge_cases`: كل دالة × مدخلات يونيكود/فارغة/طويلة/أنواع خاطئة، ومدخلات عدائية محدودة الزمن.
- `tests/regression`: اختبار لكل عيب وُجد.

أمثلة `pycon` و`console` في التوثيق تُنفَّذ فعليًا ضمن الاختبارات.
