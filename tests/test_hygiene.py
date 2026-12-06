"""Repository hygiene: links, encoding, line endings, manifest coverage and CI wiring."""

from __future__ import annotations

import pathlib
import re
import zipfile

TEXT_SUFFIXES = {".md", ".csv", ".json", ".py", ".txt", ".yml", ".yaml", ".toml"}
SKIP_PARTS = {".git", "data/Req data", "__pycache__", ".pytest_cache", ".ruff_cache"}


def _text_files(root: pathlib.Path):
    for path in root.rglob("*"):
        if not path.is_file() or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        if any(part in path.parts for part in {"__pycache__", ".pytest_cache", ".ruff_cache"}):
            continue
        if "Req data" in path.parts:
            continue
        yield path


def test_relative_links_resolve(root):
    broken = []
    for path in root.rglob("*.md"):
        if ".git" in path.parts:
            continue
        for match in re.finditer(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
            target = match.group(1)
            if target.startswith(("http", "#", "mailto")):
                continue
            local = (path.parent / target.split("#")[0]).resolve()
            if not local.exists():
                broken.append((path.relative_to(root).as_posix(), target))
    assert not broken, broken


def test_text_files_are_utf8_without_bom(root):
    for path in _text_files(root):
        raw = path.read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf"), path
        raw.decode("utf-8")


def test_no_em_or_en_dashes(root):
    offenders = []
    for path in _text_files(root):
        text = path.read_text(encoding="utf-8")
        if "\u2013" in text or "\u2014" in text:
            offenders.append(path.relative_to(root).as_posix())
    assert not offenders, offenders


def test_line_endings_are_consistent_per_file(root):
    for path in _text_files(root):
        raw = path.read_bytes()
        crlf = raw.count(b"\r\n")
        lf = raw.count(b"\n")
        assert crlf in (0, lf), f"mixed line endings in {path}"


def test_no_trailing_whitespace_in_code_and_config(root):
    suffixes = {".py", ".yml", ".yaml", ".toml"}
    extra = {".gitattributes", ".editorconfig", ".gitignore"}
    for path in root.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        if path.suffix not in suffixes and path.name not in extra:
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
            assert line == line.rstrip(), f"{path}:{number} has trailing whitespace"


def test_gitattributes_normalises_text():
    from conftest import read_text

    text = read_text(".gitattributes")
    assert "text=auto" in text
    assert "eol=lf" in text
    for binary in ("*.png", "*.pdf", "*.pptx"):
        assert f"{binary} binary" in text


def test_editorconfig_is_present():
    from conftest import read_text

    text = read_text(".editorconfig")
    assert "root = true" in text
    assert "charset = utf-8" in text
    assert "end_of_line = lf" in text


def test_gitignore_covers_caches():
    from conftest import read_text

    text = read_text(".gitignore")
    for entry in ("__pycache__/", ".pytest_cache/", ".ruff_cache/", ".venv/"):
        assert entry in text


def test_manifest_covers_every_raw_file(root, manifest):
    raw = root / "data" / "raw"
    present = {
        path.relative_to(raw).as_posix()
        for path in raw.rglob("*")
        if path.is_file() and path.name not in {"README.md", "MANIFEST.csv"}
    }
    listed = {row["filename"] for row in manifest}
    assert present == listed, {"missing": sorted(present - listed), "extra": sorted(listed - present)}


def test_no_absolute_local_paths(root):
    offenders = []
    needle = "C:" + "\\Users\\"
    for path in _text_files(root):
        if "tests" in path.parts:
            continue
        text = path.read_text(encoding="utf-8")
        if needle in text or "/Users/" in text:
            offenders.append(path.relative_to(root).as_posix())
    assert not offenders, offenders


def test_ci_workflow_runs_the_gates():
    from conftest import read_text

    workflow = read_text(".github/workflows/ci.yml")
    assert "permissions:" in workflow
    assert "contents: read" in workflow
    assert "python -m ruff check ." in workflow
    assert "python run_all.py" in workflow
    assert "python -m pytest" in workflow
    assert "git diff --exit-code" in workflow


def test_check_script_exists():
    from conftest import read_text

    text = read_text("check.py")
    assert "--sync" in text
    assert "run_all.py" in text
    assert "pytest" in text
    assert "ruff" in text


def test_testing_doc_exists():
    from conftest import read_text

    text = read_text("docs/TESTING.md")
    assert "python check.py" in text
    assert "GitHub Actions" in text


def test_dependencies_are_pinned():
    from conftest import read_text

    runtime = read_text("requirements.txt")
    for package in ("pandas==", "numpy==", "matplotlib=="):
        assert package in runtime
    dev = read_text("requirements-dev.txt")
    assert "-r requirements.txt" in dev
    assert "pytest==" in dev
    assert "ruff==" in dev


def test_deck_is_unchanged(root):
    with zipfile.ZipFile(root / "deck" / "EV_Deck_Consulting_v1.pptx") as archive:
        slides = [n for n in archive.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
    assert len(slides) == 9
