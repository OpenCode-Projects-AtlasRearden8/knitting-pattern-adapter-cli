"""LLM explanation (Ollama/OpenAI-compatible) for pattern adjustments. No keys required; local-first."""

import json
import sys
import urllib.error
import urllib.request

# Use an opener that ignores system proxy settings to avoid hangs on localhost.
_PROXYLESS_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def explain(result, endpoint="http://localhost:11434", model="llama3", timeout=10):
    prompt = _build_prompt(result)
    payload = {"model": model, "messages": [{"role": "user", "content": prompt}], "stream": False}
    return _call_llm(endpoint, payload, timeout)


def _build_prompt(result):
    lines = []
    lines.append("Explain the knitting pattern gauge adaptation in plain English for a knitter.")
    lines.append("Pattern: %s" % result["name"])
    lines.append("Original gauge: %s st/in, %s rows/in" % (
        result["original_gauge"]["stitches_per_inch"],
        result["original_gauge"]["rows_per_inch"],
    ))
    lines.append("Target gauge: %s st/in, %s rows/in" % (
        result["target_gauge"]["stitches_per_inch"],
        result["target_gauge"]["rows_per_inch"],
    ))
    lines.append("Size scale factor: %s" % result["size_scale"])
    lines.append("")
    lines.append("Adjusted sections:")
    for item in result["sections"]:
        lines.append(
            "- %s: was %s sts × %s rows, now %s sts × %s rows, "
            "≈ %.1f in × %.1f in, yardage %.1f yd"
            % (
                item["name"],
                item["original_stitches"],
                item["original_rows"],
                item["stitches"],
                item["rows"],
                item["width_in"],
                item["height_in"],
                item["yardage"],
            )
        )
    lines.append("")
    lines.append("Totals: %s sts, %s rows, %.1f yd" % (
        result["total_stitches"], result["total_rows"], result["total_yardage"]
    ))
    return "\n".join(lines)


def _call_llm(endpoint, payload, timeout=10):
    url = endpoint.rstrip("/") + "/api/chat"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with _PROXYLESS_OPENER.open(req, timeout=timeout) as response:
            body = json.loads(response.read().decode("utf-8"))
        return body.get("message", {}).get("content", "").strip()
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as exc:
        raise RuntimeError("LLM request failed: %s" % exc) from exc
