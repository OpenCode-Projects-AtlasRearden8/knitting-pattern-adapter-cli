"""Core logic for adapting knitting patterns to different gauges, yarn weights, or sizes."""

import json

YARDS_PER_SQ_IN = 1.0

YARN_WEIGHTS = {
    "sport": {"stitches_per_inch": 5.5, "rows_per_inch": 5.5},
    "dk": {"stitches_per_inch": 6.5, "rows_per_inch": 6.5},
    "worsted": {"stitches_per_inch": 7.0, "rows_per_inch": 7.0},
    "aran": {"stitches_per_inch": 8.0, "rows_per_inch": 8.0},
    "bulky": {"stitches_per_inch": 10.0, "rows_per_inch": 10.0},
}


def load_spec(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def resolve_target(args, spec):
    """Return the target gauge dict.

    The target may come from --yarn-weight, or from --stitches-per-inch
    and/or --rows-per-inch (missing pieces fall back to the original gauge).
    At least one target override must be supplied.
    """
    if args.yarn_weight is not None:
        if args.yarn_weight not in YARN_WEIGHTS:
            raise ValueError("Unknown yarn weight: %s" % args.yarn_weight)
        return dict(YARN_WEIGHTS[args.yarn_weight])
    supplied = args.stitches_per_inch is not None or args.rows_per_inch is not None
    if not supplied:
        raise ValueError(
            "No target gauge: pass --yarn-weight, or --stitches-per-inch and/or --rows-per-inch"
        )
    gauge = spec.get("gauge", {})
    target = {}
    if args.stitches_per_inch is not None:
        target["stitches_per_inch"] = args.stitches_per_inch
    elif "stitches_per_inch" in gauge:
        target["stitches_per_inch"] = gauge["stitches_per_inch"]
    if args.rows_per_inch is not None:
        target["rows_per_inch"] = args.rows_per_inch
    elif "rows_per_inch" in gauge:
        target["rows_per_inch"] = gauge["rows_per_inch"]
    if "stitches_per_inch" not in target or "rows_per_inch" not in target:
        raise ValueError(
            "Incomplete target gauge: need --stitches-per-inch and/or --rows-per-inch, or --yarn-weight"
        )
    return target


def _compute_size_scale(spec, default=1.0):
    """Derive a size scale from the pattern's key measurements when available."""
    measurements = spec.get("measurements")
    if not measurements:
        return default
    pattern_area = 0.0
    for section in spec.get("sections", []):
        width_in = section["stitches"] / spec["gauge"]["stitches_per_inch"]
        height_in = section["rows"] / spec["gauge"]["rows_per_inch"]
        pattern_area += width_in * height_in
    garment_area = measurements["width_in"] * measurements["height_in"]
    if pattern_area > 0:
        return garment_area / pattern_area
    return default


def adapt(spec, target_gauge, size_scale=None):
    """Adapt a pattern spec to a target gauge.

    Returns a result dict with adjusted per-section stitch/row counts,
    dimensions, yardage estimates, and totals.
    """
    orig_sp = spec["gauge"]["stitches_per_inch"]
    orig_rpi = spec["gauge"]["rows_per_inch"]
    if size_scale is None:
        size_scale = _compute_size_scale(spec)
    target_sp = target_gauge["stitches_per_inch"]
    target_rpi = target_gauge["rows_per_inch"]

    stitch_scale = target_sp / orig_sp
    row_scale = target_rpi / orig_rpi

    sections = []
    for section in spec.get("sections", []):
        new_stitches = max(1, round(section["stitches"] * stitch_scale))
        new_rows = max(1, round(section["rows"] * row_scale))
        width_in = new_stitches / target_sp * size_scale
        height_in = new_rows / target_rpi * size_scale
        yardage = width_in * height_in * YARDS_PER_SQ_IN
        sections.append(
            {
                "name": section["name"],
                "original_stitches": section["stitches"],
                "original_rows": section["rows"],
                "stitches": new_stitches,
                "rows": new_rows,
                "width_in": width_in,
                "height_in": height_in,
                "yardage": yardage,
            }
        )

    total_stitches = sum(item["stitches"] for item in sections)
    total_rows = sum(item["rows"] for item in sections)
    total_yardage = sum(item["yardage"] for item in sections)

    return {
        "name": spec.get("name", "pattern"),
        "description": spec.get("description", ""),
        "original_gauge": {"stitches_per_inch": orig_sp, "rows_per_inch": orig_rpi},
        "target_gauge": {"stitches_per_inch": target_sp, "rows_per_inch": target_rpi},
        "size_scale": size_scale,
        "sections": sections,
        "total_stitches": total_stitches,
        "total_rows": total_rows,
        "total_yardage": total_yardage,
    }


def render_markdown(result):
    lines = []
    lines.append("# Pattern adaptation: %s" % result["name"])
    if result["description"]:
        lines.append("")
        lines.append(result["description"])
    lines.append("")
    lines.append(
        "Original gauge: %s stitches/inch, %s rows/inch"
        % (result["original_gauge"]["stitches_per_inch"], result["original_gauge"]["rows_per_inch"])
    )
    lines.append(
        "Target gauge: %s stitches/inch, %s rows/inch"
        % (result["target_gauge"]["stitches_per_inch"], result["target_gauge"]["rows_per_inch"])
    )
    lines.append("")
    lines.append("Size scale: %s" % result["size_scale"])
    lines.append("")
    lines.append("## Adjusted sections")
    for item in result["sections"]:
        lines.append("")
        lines.append("### %s" % item["name"])
        lines.append("")
        lines.append(
            "- Original stitches: %s, rows: %s"
            % (item["original_stitches"], item["original_rows"])
        )
        lines.append(
            "- Adjusted stitches: %s, rows: %s"
            % (item["stitches"], item["rows"])
        )
        lines.append("- Width: %.1f in, Height: %.1f in" % (item["width_in"], item["height_in"]))
        lines.append("- Yardage estimate: %.1f yd" % item["yardage"])
    lines.append("")
    lines.append("## Totals")
    lines.append("")
    lines.append("- Total adjusted stitches: %s" % result["total_stitches"])
    lines.append("- Total adjusted rows: %s" % result["total_rows"])
    lines.append("- Total yardage estimate: %.1f yd" % result["total_yardage"])
    return "\n".join(lines) + "\n"


def render_json(result):
    return json.dumps(result, indent=2) + "\n"
