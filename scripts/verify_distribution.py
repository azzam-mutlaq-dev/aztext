"""Build (optionally) and verify the wheel and sdist in a clean virtualenv.

Usage:  python scripts/verify_distribution.py [--skip-build] [--keep]

Steps: build -> twine check -> inspect wheel/sdist contents -> create a fresh
venv outside the source tree -> install the wheel -> import from a neutral
directory -> run API and CLI smoke checks -> verify version metadata.
Exits non-zero on the first failed check. Nothing is published.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
import tarfile
import tempfile
import venv
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN = (
    ".git/",
    ".claude/",
    "tests/",
    ".github/",
    "benchmarks/",
    ".venv",
    "__pycache__",
    ".pyc",
    ".env",
)


def run(*cmd: str, cwd: Path | None = None) -> str:
    print("$", " ".join(cmd))
    proc = subprocess.run(
        cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", check=False
    )
    if proc.returncode:
        sys.exit(
            f"FAILED ({proc.returncode}): {' '.join(cmd)}\n{proc.stdout}{proc.stderr}"
        )
    return proc.stdout


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-build", action="store_true")
    args = parser.parse_args()

    dist = ROOT / "dist"
    if not args.skip_build:
        run(sys.executable, "-m", "build", cwd=ROOT)
    version_src = (ROOT / "src/aztext/_version.py").read_text(encoding="utf-8")
    match = re.search(r'__version__ = "([^"]+)"', version_src)
    assert match, "cannot parse __version__"
    version = match.group(1)
    wheels = sorted(dist.glob(f"aztext-{version}-*.whl"))
    sdists = sorted(dist.glob(f"aztext-{version}.tar.gz"))
    assert len(wheels) == 1 and len(sdists) == 1, f"expected one wheel+sdist in {dist}"
    wheel, sdist = wheels[0], sdists[0]
    print(run(sys.executable, "-m", "twine", "check", str(wheel), str(sdist)))

    with zipfile.ZipFile(wheel) as zf:
        wheel_names = zf.namelist()
    with tarfile.open(sdist) as tf:
        sdist_names = tf.getnames()
    for label, names in (("wheel", wheel_names), ("sdist", sdist_names)):
        bad = [
            n
            for n in names
            for f in FORBIDDEN
            if f in n and not (label == "sdist" and n.endswith("PKG-INFO"))
        ]
        if label == "wheel":
            assert not bad, f"unexpected files in wheel: {bad}"
        else:
            bad = [
                n for n in bad if "/tests/" not in n and "/benchmarks/" not in n
            ]  # may ship in the sdist
            assert not bad, f"unexpected files in sdist: {bad}"
    assert any(n.endswith("aztext/py.typed") for n in wheel_names), "py.typed missing"
    assert any(n.endswith("entry_points.txt") for n in wheel_names), (
        "entry points missing"
    )
    assert any("licenses/LICENSE" in n or n.endswith("LICENSE") for n in wheel_names), (
        "LICENSE missing"
    )
    print(
        f"wheel: {len(wheel_names)} files, sdist: {len(sdist_names)} files - contents OK"
    )

    with tempfile.TemporaryDirectory() as tmp:
        env_dir = Path(tmp) / "venv"
        venv.EnvBuilder(with_pip=True, clear=True).create(env_dir)
        py = str(env_dir / "bin" / "python")
        neutral = Path(tmp) / "neutral"
        neutral.mkdir()
        run(py, "-m", "pip", "install", "--quiet", str(wheel), cwd=neutral)
        out = run(
            py,
            "-I",
            "-c",
            (
                "import aztext, pathlib;"
                "assert 'site-packages' in aztext.__file__, aztext.__file__;"
                "from aztext import normalize_arabic, TextPipeline, similarity, analyze_text;"
                "assert normalize_arabic('السَّلَامُ') == 'السلام';"
                "assert TextPipeline().process('Hello   WORLD') == ['hello', 'world'];"
                "assert similarity('a', 'a') == 1.0;"
                "assert analyze_text('a b').word_count == 2;"
                "from importlib.metadata import version;"
                f"assert version('aztext') == aztext.__version__ == '{version}';"
                "print('import+api ok', aztext.__version__)"
            ),
            cwd=neutral,
        )
        print(out.strip())
        script = env_dir / "bin" / "aztext"
        assert run(str(script), "--version", cwd=neutral).strip() == f"aztext {version}"
        assert (
            run(str(script), "clean", "Hello   World", cwd=neutral).strip()
            == "Hello World"
        )
        assert (
            run(str(script), "normalize-arabic", "السَّلَامُ", cwd=neutral).strip()
            == "السلام"
        )
        assert (
            run(py, "-m", "aztext", "compare", "kitten", "sitting", cwd=neutral).strip()
            == "0.5714"
        )
        deps = run(py, "-m", "pip", "list", "--format=freeze", cwd=neutral).split()
        extra = [
            d for d in deps if not d.lower().startswith(("aztext", "pip", "setuptools"))
        ]
        assert not extra, f"unexpected installed packages (runtime deps?): {extra}"
    print("DISTRIBUTION VERIFIED:", wheel.name, sdist.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
