# knitting-pattern-adapter

A Python CLI for knitters who want to adapt a knitting pattern to a different gauge, yarn weight, or size — without spreadsheets.

Given the original gauge, a target gauge (or a target yarn weight), and the pattern's key measurements, it outputs the adjusted stitch counts, row counts, and yardage estimates in Markdown or JSON. An optional LLM step (Ollama by default, or any OpenAI-compatible endpoint) explains the adjustments in plain English. No API keys are required.

Built by Asdale Dynamics, LLC.

## Features

- Adapts stitch counts and row counts when the target gauge differs from the original gauge.
- Accepts a target yarn weight (`sport`, `dk`, `worsted`, `aran`, `bulky`) with a built-in gauge table.
- Accepts an explicit target gauge via `--stitches-per-inch` and `--rows-per-inch`.
- Scales physical dimensions for size changes, using `--size-scale` or the pattern's key measurements.
- Outputs Markdown or JSON (default Markdown), with a `--output` file option.
- Optional plain-English explanation of the adjustments via a local LLM (Ollama at `http://localhost:11434` by default; any OpenAI-compatible endpoint can be used with `--endpoint`).

Everything runs locally and offline; no secrets, accounts, or API keys are needed unless you explicitly ask for the LLM explanation.

## Requirements

- Python 3.8 or newer (no third-party packages needed for the CLI itself).
- To run the tests: `python3 -m pytest` (pytest must be installed; tests use only the standard library otherwise).

## Usage

All commands are copy-paste ready.

Adapt `pattern.json` to a target gauge (5.5 stitches/inch and 5.5 rows/inch), writing Markdown:

```bash
python -m knitting_pattern_adapter pattern.json --stitches-per-inch 5.5 --rows-per-inch 5.5 --output adapted.md
```

Adapt `pattern.json` to the `sport` yarn weight using the built-in gauge table:

```bash
python -m knitting_pattern_adapter pattern.json --yarn-weight sport --output adapted.md
```

Write JSON instead of Markdown:

```bash
python -m knitting_pattern_adapter pattern.json --yarn-weight sport --output adapted.json --format json
```

Change the size of the finished garment (scale physical dimensions by 0.9):

```bash
python -m knitting_pattern_adapter pattern.json --yarn-weight aran --size-scale 0.9 --output adapted.md
```

Derive the size scale from the pattern's key measurements (width and height in inches):

```bash
python -m knitting_pattern_adapter pattern.json --yarn-weight dk
```

Ask the local LLM (Ollama at `http://localhost:11434` by default) to explain the adjustments:

```bash
python -m knitting_pattern_adapter pattern.json --yarn-weight sport --explain
```

Point at a different OpenAI-compatible endpoint and model:

```bash
python -m knitting_pattern_adapter pattern.json --yarn-weight sport --explain --endpoint http://localhost:8000 --model llama3
```

See all options:

```bash
python -m knitting_pattern_adapter --help
```

## Input format (pattern.json)

```json
{
  "name": "Lacy crewneck",
  "description": "A simple lacy crewneck",
  "gauge": {"stitches_per_inch": 4.0, "rows_per_inch": 4.0},
  "measurements": {"width_in": 40, "height_in": 60},
  "sections": [
    {"name": "Ribbing", "stitches": 24, "rows": 8},
    {"name": "Body", "stitches": 200, "rows": 120},
    {"name": "Sleeves", "stitches": 60, "rows": 140}
  ]
}
```

- `gauge` is the original gauge (`stitches_per_inch`, `rows_per_inch`).
- `sections` list each pattern block with its stitch count and row count.
- `measurements` (optional) gives the finished garment's width and height in inches.

Yarn weights are `sport`, `dk`, `worsted`, `aran`, and `bulky`. A target gauge can also be given explicitly with `--stitches-per-inch` and `--rows-per-inch`; missing pieces fall back to the original gauge.

## How the math works

- Stitch counts scale by the ratio of target stitches/inch to original stitches/inch.
- Row counts scale by the ratio of target rows/inch to original rows/inch.
- Each section's adjusted width is (adjusted stitches) / (target stitches per inch); its adjusted height is (adjusted rows) / (target rows per inch).
- Yardage is estimated as the sum of each section's area (width × height) times a yards-per-square-inch factor (1.0 by default; not yarn-specific).
- With `measurements` present and no `--size-scale`, the size scale is derived from the ratio of the garment area to the pattern area.

## Output

The output lists, per section, the original and adjusted stitch counts, row counts, width and height in inches, and a yardage estimate; then totals. Markdown or JSON is supported via `--format` and `--output`.

Example output (Markdown, after adapting the sample pattern to the `sport` yarn weight):

```markdown
# Pattern adaptation: Lacy crewneck

A simple lacy crewneck

Original gauge: 4.0 stitches/inch, 4.0 rows/inch
Target gauge: 5.5 stitches/inch, 5.5 rows/inch

Size scale: 1.0

## Adjusted sections

### Ribbing

- Original stitches: 24, rows: 8
- Adjusted stitches: 33, rows: 11
- Width: 6.0 in, Height: 2.0 in
- Yardage estimate: 12.0 yd

### Body

- Original stitches: 200, rows: 120
- Adjusted stitches: 275, rows: 165
- Width: 50.0 in, Height: 30.0 in
- Yardage estimate: 1500.0 yd

### Sleeves

- Original stitches: 60, rows: 140
- Adjusted stitches: 82, rows: 192
- Width: 14.9 in, Height: 34.9 in
- Yardage estimate: 520.5 yd

## Totals

- Total adjusted stitches: 390
- Total adjusted rows: 368
- Total yardage estimate: 2032.5 yd
```

## Testing

```bash
python3 -m pytest
```

The suite is offline and covers the scaling math, gauge resolution, CLI behavior, and project file requirements (README usage section, LICENSE copyright line, Asdale Dynamics credit, and absence of fake code and secrets).

## Troubleshooting

- "No target gauge" — pass `--yarn-weight` or at least one of `--stitches-per-inch` / `--rows-per-inch`.
- Invalid yarn weight — use one of: sport, dk, worsted, aran, bulky.
- LLM explanation skipped — the endpoint was not reachable; run a local Ollama (`ollama serve`) or pass `--endpoint`.
- Output to a nested folder — `--output` creates missing directories.

## License

MIT License. See [LICENSE](LICENSE). Copyright (c) 2026 Asdale Dynamics, LLC.
