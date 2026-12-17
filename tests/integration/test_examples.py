import subprocess
import sys
from pathlib import Path

import pytest

EXAMPLES = sorted((Path(__file__).resolve().parents[2] / "examples").glob("*.py"))
EXPECTED_OUTPUT = {
    "basic_usage.py": (
        "السلام عليكم\n"
        "السَّلَامُ عَلَيْكُمْ\n"
        "['السَّلَامُ', 'عَلَيْكُمْ']\n"
        "TextStatistics(char_count=21, non_whitespace_char_count=20, "
        "word_count=2, sentence_count=1, paragraph_count=1, "
        "average_token_length=10.0, unique_word_count=2, "
        "vocabulary_diversity=1.0, "
        "frequency_distribution={'السَّلَامُ': 1, 'عَلَيْكُمْ': 1})\n"
        "[Keyword(word='السلام', frequency=1), "
        "Keyword(word='عليكم', frequency=1)]\n"
        "0.6956521739130435\n['السلام', 'عليكم']\n"
    ),
    "custom_pipeline.py": (
        "['اهلا', 'بكم', 'في', 'المدرسه', 'visit'] "
        "['اهلا', 'بكم', 'في', 'المدرسه']\n0.8\n"
    ),
}


def test_examples_are_present():
    assert [p.name for p in EXAMPLES] == ["basic_usage.py", "custom_pipeline.py"]


@pytest.mark.parametrize("path", EXAMPLES, ids=lambda p: p.name)
def test_example_runs(path):
    proc = subprocess.run(
        [sys.executable, "-I", str(path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert proc.stdout == EXPECTED_OUTPUT[path.name]
