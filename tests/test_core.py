"""Tests for the core adaptation logic."""

import json

from knitting_pattern_adapter.core import (
    adapt,
    load_spec,
    render_json,
    render_markdown,
    resolve_target,
    YARN_WEIGHTS,
)


def test_adapt_worsted_to_sport():
    spec = {
        "name": "Test sweater",
        "gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0},
        "sections": [
            {"name": "Body", "stitches": 200, "rows": 120},
            {"name": "Sleeves", "stitches": 60, "rows": 140},
        ],
    }
    target = {"stitches_per_inch": 5.5, "rows_per_inch": 5.5}
    result = adapt(spec, target, size_scale=1.0)

    assert result["original_gauge"] == {"stitches_per_inch": 4.0, "rows_per_inch": 4.0}
    assert result["target_gauge"] == target
    assert result["size_scale"] == 1.0

    body = next(s for s in result["sections"] if s["name"] == "Body")
    assert body["stitches"] == max(1, round(200 * 5.5 / 4))
    assert body["rows"] == max(1, round(120 * 5.5 / 4))
    assert abs(body["width_in"] - (body["stitches"] / 5.5)) < 0.01
    assert abs(body["height_in"] - (body["rows"] / 5.5)) < 0.01

    sleeve = next(s for s in result["sections"] if s["name"] == "Sleeves")
    assert sleeve["stitches"] == max(1, round(60 * 5.5 / 4))
    assert sleeve["rows"] == max(1, round(140 * 5.5 / 4))

    assert result["total_stitches"] == 275 + 82
    assert result["total_rows"] == 165 + 192


def test_adapt_with_size_scale():
    spec = {
        "gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0},
        "sections": [{"name": "Body", "stitches": 200, "rows": 120}],
    }
    target = {"stitches_per_inch": 5.0, "rows_per_inch": 5.0}
    result = adapt(spec, target, size_scale=0.9)

    body = result["sections"][0]
    assert abs(body["width_in"] - (250 / 5.0 * 0.9)) < 0.01
    assert abs(body["height_in"] - (150 / 5.0 * 0.9)) < 0.01


def test_adapt_size_scale_from_measurements():
    spec = {
        "gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0},
        "measurements": {"width_in": 50, "height_in": 30},
        "sections": [{"name": "Body", "stitches": 200, "rows": 120}],
    }
    target = {"stitches_per_inch": 4.0, "rows_per_inch": 4.0}
    result = adapt(spec, target, size_scale=None)

    assert abs(result["size_scale"] - 1.0) < 0.01  # pattern area matches measurements (50x30)


def test_resolve_target_yarn_weight():
    class Args:
        yarn_weight = "sport"
        stitches_per_inch = None
        rows_per_inch = None

    spec = {"gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0}}
    target = resolve_target(Args(), spec)
    assert target == YARN_WEIGHTS["sport"]


def test_resolve_target_explicit_gauge():
    class Args:
        yarn_weight = None
        stitches_per_inch = 5.0
        rows_per_inch = 5.5

    spec = {"gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0}}
    target = resolve_target(Args(), spec)
    assert target == {"stitches_per_inch": 5.0, "rows_per_inch": 5.5}


def test_resolve_target_partial_fallback():
    class Args:
        yarn_weight = None
        stitches_per_inch = 5.0
        rows_per_inch = None

    spec = {"gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.5}}
    target = resolve_target(Args(), spec)
    assert target["stitches_per_inch"] == 5.0
    assert target["rows_per_inch"] == 4.5


def test_resolve_target_missing_errors():
    class Args:
        yarn_weight = None
        stitches_per_inch = None
        rows_per_inch = None

    spec = {"gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0}}
    try:
        resolve_target(Args(), spec)
    except ValueError as exc:
        assert "No target gauge" in str(exc)
    else:
        assert False, "Expected ValueError"


def test_render_markdown_contains_key_fields():
    result = {
        "name": "Test",
        "description": "",
        "original_gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0},
        "target_gauge": {"stitches_per_inch": 5.0, "rows_per_inch": 5.0},
        "size_scale": 1.0,
        "sections": [
            {
                "name": "Body",
                "original_stitches": 200,
                "original_rows": 120,
                "stitches": 250,
                "rows": 150,
                "width_in": 50.0,
                "height_in": 30.0,
                "yardage": 1500.0,
            }
        ],
        "total_stitches": 250,
        "total_rows": 150,
        "total_yardage": 1500.0,
    }
    md = render_markdown(result)
    assert "Pattern adaptation: Test" in md
    assert "Original gauge: 4.0 stitches/inch" in md
    assert "Target gauge: 5.0 stitches/inch" in md
    assert "Adjusted stitches: 250" in md
    assert "Total adjusted stitches: 250" in md
    assert "Total yardage estimate: 1500.0 yd" in md


def test_render_json():
    result = {"name": "Test", "sections": []}
    js = render_json(result)
    parsed = json.loads(js)
    assert parsed["name"] == "Test"
    assert "sections" in parsed


def test_load_spec(tmp_path):
    spec = {"name": "Demo", "gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0}, "sections": []}
    p = tmp_path / "pattern.json"
    p.write_text(json.dumps(spec))
    loaded = load_spec(str(p))
    assert loaded["name"] == "Demo"
