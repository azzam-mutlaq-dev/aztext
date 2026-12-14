import doctest
import importlib
import subprocess
import sys
from importlib import metadata

import pytest

import aztext

MODULES = [
    "aztext.normalization.arabic",
    "aztext.normalization.english",
    "aztext.cleaning.cleaner",
    "aztext.tokenization.tokenizer",
    "aztext.analysis.statistics",
    "aztext.analysis.keywords",
    "aztext.similarity.algorithms",
    "aztext.similarity.metrics",
    "aztext.pipelines.pipeline",
]


def test_all_exports_resolve():
    for name in aztext.__all__:
        assert hasattr(aztext, name), name
    assert len(aztext.__all__) == len(set(aztext.__all__))


def test_spec_example_imports_work():
    from aztext import (  # noqa: F401
        TextPipeline,
        analyze_text,
        clean_text,
        extract_keywords,
        normalize_arabic,
        normalize_english,
        similarity,
        tokenize,
    )


def test_version_is_consistent_with_metadata():
    assert aztext.__version__ == "1.0.0"
    assert metadata.version("aztext") == aztext.__version__


@pytest.mark.parametrize("module", MODULES)
def test_docstring_examples(module):
    mod = importlib.import_module(module)
    result = doctest.testmod(mod, optionflags=doctest.NORMALIZE_WHITESPACE)
    assert result.failed == 0
    assert result.attempted > 0


@pytest.mark.parametrize(
    "module",
    [*MODULES, "aztext.cli", "aztext.stopwords", "aztext.exceptions", "aztext.utils"],
)
def test_each_module_imports_cleanly_in_a_fresh_interpreter(module):
    proc = subprocess.run(
        [sys.executable, "-I", "-c", f"import {module}"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stderr == ""


def test_import_has_no_io_network_or_cli_side_effects():
    code = (
        "import sys, aztext;"
        "bad = [m for m in ('socket','ssl','http','urllib','subprocess','pickle',"
        "'aztext.cli','argparse') if m in sys.modules];"
        "print(bad)"
    )
    proc = subprocess.run(
        [sys.executable, "-I", "-c", code], capture_output=True, text=True, check=True
    )
    assert proc.stdout.strip() == "[]"


def test_stopword_lists_are_small_lowercase_and_distinct():
    from aztext import stopwords

    assert 50 < len(stopwords.ENGLISH_STOPWORDS) < 200
    assert 50 < len(stopwords.ARABIC_STOPWORDS) < 200
    assert all(w == w.lower() and w.isascii() for w in stopwords.ENGLISH_STOPWORDS)
    from aztext import normalize_arabic

    # Arabic entries must already be diacritic/tatweel free
    assert all(normalize_arabic(w) == w for w in stopwords.ARABIC_STOPWORDS)
    assert stopwords.DEFAULT_STOPWORDS == (
        stopwords.ENGLISH_STOPWORDS | stopwords.ARABIC_STOPWORDS
    )
