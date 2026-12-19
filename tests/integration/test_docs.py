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

from aztext._version import __version__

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


def active_console_sources() -> list[str]:
    sources = []
    for path in DOC_FILES:
        if not path.exists() or "docs/archive/" in path.relative_to(ROOT).as_posix():
            continue
        text = path.read_text(encoding="utf-8")
        sources.extend(
            match.group(2)
            for match in FENCE.finditer(text)
            if match.group(1) == "console"
        )
    return sources


def test_active_docs_have_both_executable_cli_spellings():
    commands = [
        command
        for source in active_console_sources()
        for command, _ in _parse_console(source)
    ]
    assert any(shlex.split(command)[:1] == ["aztext"] for command in commands)
    assert any(
        shlex.split(command)[:3] == ["python", "-m", "aztext"] for command in commands
    )


def test_documentation_files_exist():
    assert len(DOC_FILES) >= 10
    for required in (
        "README.md",
        "docs/archive/legacy-arabic/original-root/README.ar.original",
        "docs/archive/legacy-arabic/root-README.ar.md",
        "docs/archive/legacy-arabic/current-guides/README.md",
        "docs/archive/legacy-arabic/current-guides/similarity.md",
        "docs/archive/legacy-arabic/reports/FINAL_PROJECT_CLOSURE_2026-12-20.ar.md",
        "CHANGELOG.md",
        "SECURITY.md",
    ):
        assert (ROOT / required).is_file()
    assert not (ROOT / "README.ar.md").exists()
    assert not (ROOT / "docs/ar").exists()


def test_active_documentation_does_not_navigate_to_archived_guides():
    active_docs = [
        ROOT / "README.md",
        ROOT / "docs/README.md",
        ROOT / "CONTRIBUTING.md",
        ROOT / "examples/README.md",
        ROOT / "docs/github-maintenance.md",
        *sorted((ROOT / "docs/en").glob("*.md")),
    ]
    inactive_targets = ("docs/ar/", "README.ar.md", "docs/archive/legacy-arabic/")
    for path in active_docs:
        text = path.read_text(encoding="utf-8")
        targets = re.findall(r"\[[^\]]+\]\(([^)]+)\)", text)
        assert not any(
            target.startswith(inactive_targets)
            or any(marker in target for marker in inactive_targets)
            for target in targets
        ), f"active documentation links to archived Arabic guides: {path}"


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
    intended = 0
    for command, expected in _parse_console(source):
        argv = shlex.split(command)
        if argv[:1] == ["aztext"]:
            intended += 1
            argv = [sys.executable, "-m", "aztext", *argv[1:]]
        elif argv[:3] == ["python", "-m", "aztext"]:
            intended += 1
            argv = [sys.executable, *argv[1:]]
        else:
            continue
        proc = subprocess.run(
            argv, capture_output=True, text=True, encoding="utf-8", check=False
        )
        actual = (proc.stdout + proc.stderr).rstrip("\n")
        expected_lines = expected
        if (
            argv[-1:] == ["--version"]
            and expected_lines
            and expected_lines[0].startswith("aztext ")
        ):
            expected_lines = [f"aztext {__version__}"]
        if expected_lines:
            assert actual == "\n".join(expected_lines), command
            is_error = expected_lines[0].startswith("aztext: error:")
            assert proc.returncode == (2 if is_error else 0), command
        else:
            assert proc.returncode == 0, command
        ran += 1
    assert ran == intended
    if intended:
        assert ran > 0, "CLI example block contained commands but executed none"
