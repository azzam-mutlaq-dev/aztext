# دليل التطوير

## إعداد البيئة

```console
$ python -m venv .venv
$ . .venv/bin/activate
$ python -m pip install -e ".[dev]"
```

أمر التفعيل لقشور POSIX. في Windows PowerShell استخدم `.venv\Scripts\Activate.ps1`.

## بنية المشروع

```text
src/aztext/
  __init__.py            الصادرات العامة دون عمل وقت الاستيراد
  _version.py            المصدر الوحيد لرقم الإصدار
  exceptions.py          AzTextError وAzTextTypeError وAzTextValueError وPipelineError
  stopwords.py           قوائم كلمات توقف افتراضية صغيرة
  normalization/         arabic.py وenglish.py
  cleaning/cleaner.py
  tokenization/tokenizer.py
  analysis/              statistics.py وkeywords.py
  similarity/            algorithms.py (خوارزميات صرفة) وmetrics.py (واجهة نصية)
  pipelines/pipeline.py
  utils/                 validation.py وunicode.py (أدوات داخلية)
  cli.py و__main__.py
tests/{unit,integration,regression,edge_cases}
benchmarks/  scripts/  examples/  docs/
```

اتجاه الاعتماديات بلا دورات: `utils` و`exceptions` و`stopwords` ← `normalization` و`tokenization` و`cleaning` ← `analysis` و`similarity` ← `pipelines` ← `cli`.

## قواعد التطوير

- تعتمد `src/` على المكتبة القياسية فقط؛ أدوات التطوير ضمن الإضافة `dev`.
- تتحقق الدوال العامة من المدخلات عند حدودها (النوع ← `TypeError`، والقيمة ← `ValueError`). لا تحوّل القيم باستخدام `str()`، ولا تعدّل المدخلات، ولا تستخدم حالة عامة قابلة للتغيير.
- يجب أن تكون التعابير النمطية خطية الزمن مع المدخلات العدائية. أضف حالة إلى `tests/edge_cases/test_adversarial_inputs.py` لكل تعبير جديد.
- ابدأ إصلاح العيب باختبار انحدار فاشل في `tests/regression`.

## الفحوص

شغّل الفحوص من جذر المستودع:

```console
$ ruff check .
$ ruff format --check .
$ mypy
$ HYPOTHESIS_PROFILE=ci pytest --cov=aztext --cov-branch --cov-report=term-missing
$ python benchmarks/bench.py --repeat 7
$ python scripts/verify_distribution.py
```

في Windows PowerShell، عيّن إعداد Hypothesis قبل pytest:

```powershell
$env:HYPOTHESIS_PROFILE = "ci"
pytest --cov=aztext --cov-branch --cov-report=term-missing
```

يشغل GitHub Actions بوابات الجودة ومجموعة الاختبارات عبر إصدارات Python وأنظمة التشغيل المدعومة. استخدم نتائج CI كسجل التحقق متعدد المنصات.

## الإصدار

راجع `RELEASE_CHECKLIST.md`. نشر PyPI والوسوم وإصدارات GitHub خطوة يدوية تتطلب تفويضاً صريحاً من المسؤول.
