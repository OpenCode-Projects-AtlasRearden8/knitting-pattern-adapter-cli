"""Entry point and CLI for the knitting pattern adapter."""

import argparse
import json
import os
import sys

from .core import adapt, load_spec, render_json, render_markdown, resolve_target, YARN_WEIGHTS, YARDS_PER_SQ_IN
from .explain import explain


def build_parser():
    p = argparse.ArgumentParser(
        prog="knit-adapt",
        description="Adapt knitting patterns to different gauges, yarn weights, or sizes. "
                    "Inputs original gauge, target gauge, and key measurements; "
                    "outputs adjusted stitch counts, row counts, and yardage estimates.",
    )
    p.add_argument("pattern", help="Path to pattern JSON file")
    p.add_argument("--stitches-per-inch", type=float, default=None,
                    help="Target stitches per inch")
    p.add_argument("--rows-per-inch", type=float, default=None,
                    help="Target rows per inch")
    p.add_argument("--yarn-weight", choices=sorted(YARN_WEIGHTS.keys()), default=None,
                    help="Target yarn weight (uses built-in gauge table)")
    p.add_argument("--size-scale", type=float, default=1.0,
                    help="Scale physical dimensions of the finished garment (default 1.0)")
    p.add_argument("--output", default=None,
                    help="Write output to file instead of stdout")
    p.add_argument("--format", choices=["markdown", "json"], default="markdown",
                    help="Output format (default: markdown)")
    p.add_argument("--explain", action="store_true",
                    help="Request an LLM explanation via the configured endpoint")
    p.add_argument("--endpoint", default="http://localhost:11434",
                    help="OpenAI-compatible endpoint URL (default: http://localhost:11434 for Ollama)")
    p.add_argument("--model", default="llama3",
                    help="LLM model name for explanations")
    p.add_argument("--description", default="",
                    help="Free-text description of the pattern")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)

    # Load pattern spec
    try:
        spec = load_spec(args.pattern)
    except Exception as exc:
        print("Error loading pattern: %s" % exc, file=sys.stderr)
        return 1

    # Override description if given on CLI
    if args.description:
        spec["description"] = args.description

    # Resolve target gauge
    try:
        target = resolve_target(args, spec)
    except ValueError as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 1

    # Adapt pattern
    result = adapt(spec, target, size_scale=args.size_scale)

    # Render output
    if args.format == "markdown":
        text = render_markdown(result)
    else:
        text = render_json(result)

    if args.output:
        out_dir = os.path.dirname(args.output)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)

    # Optionally request LLM explanation
    if args.explain:
        try:
            exc = explain(result, args.endpoint, args.model)
            print("\n--- LLM explanation ---\n%s" % exc)
        except Exception as exc:
            print("LLM explanation skipped: %s" % exc, file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main() or 0)
