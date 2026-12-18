# knitting-pattern-adapter

A Python CLI for knitters who want to adapt a knitting pattern to a different gauge, yarn weight, or size — without spreadsheets.

Given the original gauge, a target gauge (or a target yarn weight), and the pattern's key measurements, it outputs the adjusted stitch counts, row counts, and yardage estimates in Markdown or JSON. An optional LLM step (Ollama by default, or any OpenAI-compatible endpoint) explains the adjustments in plain English. No API keys are required.

## Requirements

- Python 3.8+

## Install (no dependencies)

The package is pure Python and runs from the source folder with `python -m knitting_pattern_adapter`.

## Usage

All commands are copy-paste ready.

Adapt a pattern to an explicit target gauge (stitches and rows per inch), writing Markdown:

```bash
python -m knitting_pattern_adapter pattern.json --stitches-per-inch 5.5 --rows-per-inch 5.5 --output adapted.md
```

Adapt a pattern to a target yarn weight using the built-in gauge table:

```bash
python -m knitting_pattern_adapter pattern.json --yarn-weight sport --output adapted.md
```

Output JSON instead of Markdown:

```bash
python -m knitting_pattern_adapter pattern.json --yarn-weight sport --output adapted.json --format json
```

Change the physical size of the finished garment:

```bash
python -m knitting_pattern_adapter pattern.json --yarn-weight aran --size-scale 0.9 --output adapted.md
```

Use the pattern's key measurements (width and height in inches) to derive the size scale automatically:

```bash
python -m knitting_pattern_adapter pattern.json --yarn-weight dk
```

Ask the local LLM (Ollama at http://localhost:11434 by default) to explain the adjustments:

```bash
python -m knitting_pattern_adapter pattern.json --yarn-weight sport --explain
```

Point at a different OpenAI-compatible endpoint:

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

- `gauge` is the original gauge.
- `sections` list the stitch count and row count of each pattern block.
- `measurements` (optional) gives the finished garment's width and height in inches; when present and no `--size-scale` is given, it is used to derive the size scale.

Yarn weights are `sport`, `dk`, `worsted`, `aran`, and `bulky`. A target gauge can also be given explicitly with `--stitches-per-inch` and `--rows-per-inch`.

## Output

The output lists, per section, the original and adjusted stitch counts, row counts, width and height in inches, and a yardage estimate; then totals. Markdown or JSON is supported via `--format` and `--output`.

## Testing

```bash
python -m pytest
```

## License

MIT License. See [LICENSE](LICENSE). Copyright (c) 2026 Asdale Dynamics, LLC. Built by Asdale Dynamics, LLC.
