import pytest
"""Tests for the CLI."""

import json
import subprocess
import sys

from knitting_pattern_adapter.cli import main
from knitting_pattern_adapter.core import YARN_WEIGHTS


def test_cli_basic(tmp_path):
    spec = {
        "name": "CLI test",
        "gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0},
        "sections": [{"name": "Body", "stitches": 200, "rows": 120}],
    }
    p = tmp_path / "pattern.json"
    p.write_text(json.dumps(spec))
    out = tmp_path / "out.md"

    rc = main([str(p), "--stitches-per-inch", "5.5", "--rows-per-inch", "5.5", "--output", str(out)])
    assert rc == 0
    text = out.read_text()
    assert "Pattern adaptation: CLI test" in text
    assert "Original gauge: 4.0 stitches/inch" in text
    assert "Target gauge: 5.5 stitches/inch" in text
    assert "Adjusted stitches: 275" in text  # round(200 * 5.5/4)
    assert "Total adjusted stitches: 275" in text


def test_cli_yarn_weight(tmp_path):
    spec = {
        "gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0},
        "sections": [{"name": "Body", "stitches": 200, "rows": 120}],
    }
    p = tmp_path / "pattern.json"
    p.write_text(json.dumps(spec))
    out = tmp_path / "out.md"

    rc = main([str(p), "--yarn-weight", "sport", "--output", str(out)])
    assert rc == 0
    text = out.read_text()
    assert "Target gauge: 5.5 stitches/inch" in text


def test_cli_json_format(tmp_path):
    spec = {"gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0}, "sections": []}
    p = tmp_path / "pattern.json"
    p.write_text(json.dumps(spec))
    out = tmp_path / "out.json"

    rc = main([str(p), "--yarn-weight", "dk", "--output", str(out), "--format", "json"])
    assert rc == 0
    data = json.loads(out.read_text())
    assert data["target_gauge"] == YARN_WEIGHTS["dk"]


def test_cli_size_scale(tmp_path):
    spec = {
        "gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0},
        "sections": [{"name": "Body", "stitches": 200, "rows": 120}],
    }
    p = tmp_path / "pattern.json"
    p.write_text(json.dumps(spec))
    out = tmp_path / "out.md"

    rc = main([str(p), "--yarn-weight", "worsted", "--size-scale", "0.9", "--output", str(out)])
    assert rc == 0
    text = out.read_text()
    assert "Size scale: 0.9" in text


def test_cli_explain_skipped_when_endpoint_unreachable(tmp_path, capsys):
    spec = {"gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0}, "sections": []}
    p = tmp_path / "pattern.json"
    p.write_text(json.dumps(spec))

    # Default endpoint is http://localhost:11434; no Ollama running -> should skip gracefully
    rc = main([str(p), "--yarn-weight", "sport", "--explain", "--endpoint", "http://127.0.0.1:1"])
    assert rc == 0
    err = capsys.readouterr().err
    assert "LLM explanation skipped" in err


def test_cli_help(capsys):
    import pytest

    with pytest.raises(SystemExit) as excinfo:
        main(["--help"])
    assert excinfo.value.code == 0
    out = capsys.readouterr().out
    assert "knit-adapt" in out


def test_cli_missing_target_errors(tmp_path):
    spec = {"gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0}, "sections": []}
    p = tmp_path / "pattern.json"
    p.write_text(json.dumps(spec))

    rc = main([str(p)])  # no target gauge
    assert rc != 0


def test_cli_unknown_yarn_weight(tmp_path, capsys):
    spec = {"gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0}, "sections": []}
    p = tmp_path / "pattern.json"
    p.write_text(json.dumps(spec))

    with pytest.raises(SystemExit) as excinfo:
        main([str(p), "--yarn-weight", "unknown"])
    assert excinfo.value.code == 2


def test_cli_runs_as_module(tmp_path):
    spec = {"gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0}, "sections": []}
    p = tmp_path / "pattern.json"
    p.write_text(json.dumps(spec))
    out = tmp_path / "out.md"

    # Run via python -m knitting_pattern_adapter
    cmd = [
        sys.executable,
        "-m",
        "knitting_pattern_adapter",
        str(p),
        "--yarn-weight",
        "sport",
        "--output",
        str(out),
    ]
    import os

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    proc = subprocess.run(cmd, capture_output=True, text=True, cwd=root)
    assert proc.returncode == 0
    assert out.exists()
