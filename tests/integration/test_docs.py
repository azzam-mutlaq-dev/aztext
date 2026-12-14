"""Documentation examples are executed so docs cannot drift from the code.

* ```pycon blocks run as doctests (fresh namespace per block).
* ```console blocks: lines starting with ``$ aztext`` / ``$ python -m aztext`` are
  run; following lines are the exact expected output (stdout+stderr).  Other
  ``$`` commands (pip, git, build...) are documentation only and are skipped.
"""

from __future__ import annotations

import doctest
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
DOC_FILES = sorted(
    [ROOT / "README.md", *ROOT.glob("docs/**/*.md")],
    key=str,
)
FENCE = re.compile(r"^```(\w+)\n(.*?)^```", re.DOTALL | re.MULTILINE)


def blocks(kind: str) -> list:
    found = []
    for path in DOC_FILES:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for index, match in enumerate(FENCE.finditer(text)):
            if match.group(1) == kind:
                found.append(
                    pytest.param(match.group(2), id=f"{path.relative_to(ROOT)}#{index}")
                )
    return found


def test_documentation_files_exist():
    assert len(DOC_FILES) >= 10
    for required in (
        "README.md",
        "docs/archive/legacy-arabic/README.ar.md",
        "CHANGELOG.md",
        "SECURITY.md",
    ):
        assert (ROOT / required).is_file()


@pytest.mark.parametrize("source", blocks("pycon"))
def test_pycon_blocks(source):
    parser = doctest.DocTestParser()
    test = parser.get_doctest(source, {}, "doc", "doc", 0)
    assert test.examples, "pycon block without examples"
    runner = doctest.DocTestRunner(optionflags=doctest.NORMALIZE_WHITESPACE)
    runner.run(test)
    assert runner.failures == 0, f"{runner.failures} failing example(s) in:\n{source}"


def _parse_console(source: str):
    commands: list[tuple[str, list[str]]] = []
    for line in source.splitlines():
        if line.startswith("$ "):
            commands.append((line[2:], []))
        elif commands:
            commands[-1][1].append(line)
    return commands


@pytest.mark.parametrize("source", blocks("console"))
def test_console_blocks(source):
    ran = 0
    for command, expected in _parse_console(source):
        argv = shlex.split(command)
        if argv[:1] == ["aztext"]:
            argv = [sys.executable, "-m", "aztext", *argv[1:]]
        elif argv[:3] == ["python", "-m", "aztext"]:
            argv = [sys.executable, *argv[1:]]
        else:
            continue
        proc = subprocess.run(
            argv, capture_output=True, text=True, encoding="utf-8", check=False
        )
        actual = (proc.stdout + proc.stderr).rstrip("\n")
        if expected:
            assert actual == "\n".join(expected), command
            is_error = expected[0].startswith("aztext: error:")
            assert proc.returncode == (2 if is_error else 0), command
        else:
            assert proc.returncode == 0, command
        ran += 1
    # blocks that only contain non-aztext commands are fine (ran == 0)
    assert ran >= 0
