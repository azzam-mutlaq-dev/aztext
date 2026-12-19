# التثبيت

يتطلب AzText إصدار Python 3.10 أو أحدث، ولا يملك اعتماديات تشغيل. الإصدار 1.0.0 منشور على PyPI.

## التثبيت من PyPI

```console
$ python -m pip install aztext
```

لتثبيت إصدار بعينه:

```console
$ python -m pip install aztext==1.0.0
```

## التحقق من التثبيت

```console
$ aztext --version
aztext 1.0.0
$ python -m aztext --version
aztext 1.0.0
```

## التثبيت من نسخة المصدر

```console
$ git clone https://github.com/azzam-mutlaq-dev/aztext.git
$ cd aztext
$ python -m venv .venv
$ . .venv/bin/activate
$ python -m pip install .
```

أمر التفعيل أعلاه لقشور POSIX. في Windows PowerShell استخدم `.venv\Scripts\Activate.ps1`.

## التثبيت لأغراض التطوير

تضيف مجموعة `dev` أدوات pytest وpytest-cov وHypothesis وRuff وmypy وbuild وtwine.

```console
$ python -m pip install -e ".[dev]"
```

المصدر Python خالص. يغطي CI إصدارات CPython من 3.10 إلى 3.13 على Ubuntu وmacOS وWindows. راجع [دليل الاختبارات](testing.md) لفحوص المشروع.
