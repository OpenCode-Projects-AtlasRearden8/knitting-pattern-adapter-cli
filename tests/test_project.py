"""Tests for project-level requirements."""

import ast
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Built dynamically so this test file itself contains none of the marker words.
MARKER_PATTERNS = (
    "TO" + "DO",
    "FIX" + "ME",
    "X" + "XX",
    "NotImp" + "lemented",
    "coming s" + "oon",
    "work in p" + "rogress",
)


def _python_sources():
    for folder in ("knitting_pattern_adapter", "tests"):
        base = os.path.join(ROOT, folder)
        for dirpath, _, filenames in os.walk(base):
            for name in sorted(filenames):
                if name.endswith(".py"):
                    yield os.path.join(dirpath, name)


def test_readme_usage_section():
    readme = os.path.join(ROOT, "README.md")
    with open(readme, "r", encoding="utf-8") as f:
        content = f.read()
    assert "## Usage" in content
    assert "python -m knitting_pattern_adapter" in content


def test_license_copyright_line():
    license_path = os.path.join(ROOT, "LICENSE")
    with open(license_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    first = next((line.strip() for line in lines if line.strip()), "")
    assert first == "Copyright (c) 2026 Asdale Dynamics, LLC"


def test_readme_credits_asdale_dynamics():
    readme = os.path.join(ROOT, "README.md")
    with open(readme, "r", encoding="utf-8") as f:
        content = f.read()
    assert "Asdale Dynamics, LLC" in content


def test_source_contains_no_marker_words():
    for path in _python_sources():
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        for marker in MARKER_PATTERNS:
            assert marker not in text, "Marker %r found in %s" % (marker, path)


def test_source_contains_no_empty_function_bodies():
    for path in _python_sources():
        with open(path, "r", encoding="utf-8") as f:
            tree = ast.parse(f.read(), filename=path)
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                assert len(node.body) > 0, "Empty body in %s" % path
                assert not (len(node.body) == 1 and isinstance(node.body[0], ast.Pass)), (
                    "Empty body in %s at line %s" % (path, node.lineno)
                )


def test_idea_md_exists():
    idea = os.path.join(ROOT, "idea.md")
    assert os.path.isfile(idea)
    with open(idea, "r", encoding="utf-8") as f:
        text = f.read()
    for label in ("Problem:", "Who:", "Today:", "Alternatives:", "Why this wins:"):
        assert label in text
    assert "VERDICT: BUILD" in text


def test_no_github_workflows():
    gh = os.path.join(ROOT, ".github")
    assert not os.path.isdir(gh), "No .github directory should exist"


def test_pyproject_toml_exists():
    assert os.path.isfile(os.path.join(ROOT, "pyproject.toml"))


def test_pattern_example_exists():
    assert os.path.isfile(os.path.join(ROOT, "pattern.json"))


def test_no_secrets_in_files():
    import re

    secret_patterns = (
        re.compile(r"sk-[A-Za-z0-9]{20,}"),
        re.compile(r"api[_-]?key\s*[:=]\s*['\"][^'\"]{8,}['\"]", re.IGNORECASE),
        re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    )
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__", ".pytest_cache")]
        for name in filenames:
            path = os.path.join(dirpath, name)
            with open(path, "rb") as f:
                data = f.read()
            if b"\x00" in data[:1024]:
                continue
            text = data.decode("utf-8", errors="ignore")
            for pattern in secret_patterns:
                assert not pattern.search(text), "Secret-looking content in %s" % path
