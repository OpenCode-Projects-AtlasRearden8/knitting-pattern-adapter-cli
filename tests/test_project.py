"""Tests for project-level requirements."""

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_readme_usage_section():
    readme = os.path.join(ROOT, "README.md")
    with open(readme, "r", encoding="utf-8") as f:
        content = f.read()
    assert "## Usage" in content
    # Should contain a copy-paste command invoking the module
    assert "python -m knitting_pattern_adapter" in content


def test_license_copyright_line():
    license_path = os.path.join(ROOT, "LICENSE")
    with open(license_path, "r", encoding="utf-8") as f:
        lines = f.readlines()
    # First non-empty line should be the copyright line
    first = next((l.strip() for l in lines if l.strip()), "")
    assert first == "Copyright (c) 2026 Asdale Dynamics, LLC"


def test_readme_credits_asdale_dynamics():
    readme = os.path.join(ROOT, "README.md")
    with open(readme, "r", encoding="utf-8") as f:
        content = f.read()
    assert "Asdale Dynamics, LLC" in content


def test_no_todos_or_stubs_in_source():
    for dirpath, _, filenames in os.walk(os.path.join(ROOT, "knitting_pattern_adapter")):
        for name in filenames:
            if name.endswith(".py"):
                path = os.path.join(dirpath, name)
                with open(path, "r", encoding="utf-8") as f:
                    text = f.read()
                # No TODO, FIXME, XXX, pass (as sole statement) etc.
                assert "TODO" not in text
                assert "FIXME" not in text
                assert "XXX" not in text
                # Should not have placeholder like "NotImplementedError" or "raise NotImplementedError"
                assert "NotImplementedError" not in text
                assert "raise NotImplementedError" not in text


def test_idea_md_exists():
    idea = os.path.join(ROOT, "idea.md")
    assert os.path.isfile(idea)
    with open(idea, "r", encoding="utf-8") as f:
        text = f.read()
    assert "Problem:" in text
    assert "Who:" in text
    assert "Today:" in text
    assert "Alternatives:" in text
    assert "Why this wins:" in text
    assert "VERDICT: BUILD" in text


def test_no_github_workflows():
    gh = os.path.join(ROOT, ".github")
    assert not os.path.isdir(gh), "No .github directory should exist"


def test_pyproject_toml_exists():
    assert os.path.isfile(os.path.join(ROOT, "pyproject.toml"))


def test_pattern_example_exists():
    assert os.path.isfile(os.path.join(ROOT, "pattern.json"))
