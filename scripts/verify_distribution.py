"""Build (optionally) and verify the wheel and sdist in a clean virtualenv.

Usage:  python scripts/verify_distribution.py [--skip-build] [--dist-dir PATH]

Steps: build -> twine check -> inspect metadata and contents -> create a fresh
venv outside the source tree -> install the wheel -> import from a neutral
directory -> run API and CLI smoke checks. Nothing is published.
"""

from __future__ import annotations

import argparse
import email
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
EXPECTED_URLS = {
    "Homepage": "https://github.com/azzam-mutlaq-dev/aztext",
    "Repository": "https://github.com/azzam-mutlaq-dev/aztext",
    "Documentation": "https://github.com/azzam-mutlaq-dev/aztext/tree/main/docs",
    "Issues": "https://github.com/azzam-mutlaq-dev/aztext/issues",
    "Changelog": "https://github.com/azzam-mutlaq-dev/aztext/blob/main/CHANGELOG.md",
}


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


def check_metadata(metadata: email.message.Message, version: str, label: str) -> None:
    assert metadata.get("Name") == "aztext", (
        f"{label}: wrong Name: {metadata.get('Name')}"
    )
    assert metadata.get("Version") == version, (
        f"{label}: wrong Version: {metadata.get('Version')}"
    )
    assert metadata.get("Requires-Python") == ">=3.10", (
        f"{label}: wrong Requires-Python: {metadata.get('Requires-Python')}"
    )
    project_urls = {
        label.strip(): url.strip()
        for item in metadata.get_all("Project-URL", [])
        for label, separator, url in [item.partition(",")]
        if separator
    }
    assert project_urls == EXPECTED_URLS, (
        f"{label}: wrong Project-URL metadata: {project_urls}"
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-build", action="store_true")
    parser.add_argument(
        "--dist-dir",
        type=Path,
        help="build and inspect distributions here (default: ROOT/dist)",
    )
    args = parser.parse_args()

    dist = args.dist_dir.resolve() if args.dist_dir else ROOT / "dist"
    if not args.skip_build:
        dist.mkdir(parents=True, exist_ok=True)
        run(sys.executable, "-m", "build", "--outdir", str(dist), cwd=ROOT)
    version_src = (ROOT / "src/aztext/_version.py").read_text(encoding="utf-8")
    match = re.search(r'__version__ = "([^\"]+)"', version_src)
    assert match, "cannot parse __version__"
    version = match.group(1)
    wheels = sorted(dist.glob(f"aztext-{version}-*.whl"))
    sdists = sorted(dist.glob(f"aztext-{version}.tar.gz"))
    assert len(wheels) == 1 and len(sdists) == 1, f"expected one wheel+sdist in {dist}"
    wheel, sdist = wheels[0], sdists[0]
    print(run(sys.executable, "-m", "twine", "check", str(wheel), str(sdist)))

    source_readmes = {
        "README.md": (ROOT / "README.md").read_bytes(),
    }
    source_docs = {
        path.relative_to(ROOT).as_posix(): path.read_bytes()
        for path in sorted((ROOT / "docs" / "en").glob("*.md"))
    }
    archive_docs = {
        path.relative_to(ROOT).as_posix(): path.read_bytes()
        for path in sorted((ROOT / "docs/archive/legacy-arabic").rglob("*"))
        if path.is_file()
        and (path.suffix == ".md" or path.name == "README.ar.original")
    }
    assert not (ROOT / "README.ar.md").exists(), "Arabic README must be archived"
    assert not (ROOT / "docs/ar").exists(), "Arabic guides must be archived"
    with zipfile.ZipFile(wheel) as zf:
        wheel_names = zf.namelist()
        metadata_paths = [n for n in wheel_names if n.endswith(".dist-info/METADATA")]
        assert len(metadata_paths) == 1, (
            f"expected one wheel METADATA: {metadata_paths}"
        )
        wheel_metadata = email.message_from_bytes(zf.read(metadata_paths[0]))
        assert wheel_metadata.get("Description-Content-Type") == "text/markdown", (
            "wheel METADATA long description content type is not text/markdown"
        )
        assert wheel_metadata.get_payload().strip(), (
            "wheel METADATA long description is empty"
        )
    with tarfile.open(sdist) as tf:
        sdist_names = tf.getnames()
        assert not any(
            Path(n).name == "README.ar.md" and len(Path(n).parts) == 2
            for n in sdist_names
        ), "active root README.ar.md must not be included"
        for filename, source_bytes in source_readmes.items():
            matches = [
                n
                for n in sdist_names
                if Path(n).name == filename and len(Path(n).parts) == 2
            ]
            assert len(matches) == 1, (
                f"{filename} missing or duplicated in sdist: {matches}"
            )
            member = tf.extractfile(matches[0])
            assert member is not None and member.read() == source_bytes, (
                f"sdist {filename} differs from current source bytes"
            )
        for filename, source_bytes in source_docs.items():
            matches = [
                n
                for n in sdist_names
                if len(Path(n).parts) == len(Path(filename).parts) + 1
                and Path(n).parts[1:] == Path(filename).parts
            ]
            assert len(matches) == 1, (
                f"active guide {filename} missing or duplicated in sdist: {matches}"
            )
            member = tf.extractfile(matches[0])
            assert member is not None and member.read() == source_bytes, (
                f"sdist {filename} differs from current source bytes"
            )
        for filename, source_bytes in archive_docs.items():
            matches = [
                n
                for n in sdist_names
                if len(Path(n).parts) == len(Path(filename).parts) + 1
                and Path(n).parts[1:] == Path(filename).parts
            ]
            assert len(matches) == 1, (
                f"archived guide {filename} missing or duplicated in sdist: {matches}"
            )
            member = tf.extractfile(matches[0])
            assert member is not None and member.read() == source_bytes, (
                f"sdist archive file {filename} differs from current source bytes"
            )
        pkg_info_paths = [
            n
            for n in sdist_names
            if Path(n).name == "PKG-INFO" and len(Path(n).parts) == 2
        ]
        assert len(pkg_info_paths) == 1, (
            f"expected one sdist PKG-INFO: {pkg_info_paths}"
        )
        pkg_info_file = tf.extractfile(pkg_info_paths[0])
        assert pkg_info_file is not None
        sdist_metadata = email.message_from_bytes(pkg_info_file.read())
    check_metadata(wheel_metadata, version, "wheel METADATA")
    check_metadata(sdist_metadata, version, "sdist PKG-INFO")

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
            bad = [n for n in bad if "/tests/" not in n and "/benchmarks/" not in n]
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
