"""Run Hermes for one report and render a JSON assessment from its tool evidence."""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LABELS = {
    "dissolved_oxygen_mg_l": "dissolved oxygen in mg/L",
    "ph": "pH",
    "temperature_c": "water temperature in degrees Celsius",
}
FLAGS = {
    "LOW_DO": "low dissolved oxygen",
    "LOW_PH": "low pH",
    "HIGH_PH": "high pH",
    "HIGH_TEMPERATURE": "high water temperature",
}


def clarification(request=""):
    # When Hermes stops before calling the tool, retain only explicitly labeled,
    # unambiguous readings. This path can request data but cannot clear a sample.
    labels = {"dissolved_oxygen_mg_l": r"(?:dissolved oxygen|DO)",
              "ph": r"pH", "temperature_c": r"(?:water temperature|temperature)"}
    units = {"dissolved_oxygen_mg_l": r"\s*mg/L\b",
             "ph": r"(?![.\d])", "temperature_c": r"\s*(?:\u00b0\s*C\b|degrees Celsius\b)"}
    limits = {"dissolved_oxygen_mg_l": 20, "ph": 14, "temperature_c": 40}
    measurements = dict.fromkeys(LABELS)
    for field, label in labels.items():
        occurrences = re.findall(r"\b" + label + r"\b", request, re.I)
        if len(occurrences) != 1:
            continue
        pattern = r"\b" + label + r"\b\s*(?:is\s+|[=:]\s*)?([+-]?\d+(?:\.\d+)?)" + units[field]
        match = re.search(pattern, request, re.I)
        if match and 0 <= float(match[1]) <= limits[field]:
            measurements[field] = float(match[1])
    questions = ["Please provide the measured " + LABELS[field] + "."
                 for field, value in measurements.items() if value is None]
    return dict(status="NEEDS_CLARIFICATION", measurements=measurements, flags=[],
                questions=questions or ["Please confirm the complete sample for human review."],
                explanation="The fictional classroom assessment requires verified measurements for one sample.")


def render(events, request=""):
    """Accept one distinct direct checker result from this session only."""
    calls = {}
    results = []
    for event in events:
        if event.get("name") != "check_water_quality":
            continue
        key = event.get("tool_call_id")
        if key and event["type"] == "tool_use":
            calls[key] = event.get("input")
        if event["type"] == "tool_result" and key in calls and not event.get("is_error"):
            data = json.loads(event["output"])
            measurements = data["measurements"]
            if set(measurements) != set(LABELS):
                return clarification()
            if any(value is not None and value != calls[key].get(field)
                   for field, value in measurements.items()):
                return clarification()
            results.append(data)
    if not results:
        return clarification(request)
    if any(item != results[0] for item in results):
        return clarification()
    data = results[0]
    missing = [field for field in LABELS if data["measurements"][field] is None]
    flags = data["flags"]
    status = data["status"]
    if missing:
        if flags or status != "NEEDS_CLARIFICATION":
            return clarification()
        explanation = "The fictional classroom assessment requires a measured value for each unresolved field."
    elif flags and status == "REVIEW_REQUIRED" and all(flag in FLAGS for flag in flags):
        explanation = "Human review is required under the fictional classroom protocol for " + ", ".join(FLAGS[f] for f in flags) + "."
    elif not flags and status == "WITHIN_LIMITS":
        explanation = "All three measurements meet the fictional classroom thresholds."
    else:
        return clarification()
    return dict(status=status, measurements=data["measurements"], flags=flags,
                questions=["Please provide the measured " + LABELS[f] + "." for f in missing],
                explanation=explanation)


def present(events, request=""):
    """Preserve original events and model text alongside the delivered answer."""
    last = events[-1]
    if last.get("type") != "result" or last.get("exit_code") != 0:
        raise RuntimeError("Hermes did not complete the request.")
    return {**last, "model_draft": last.get("text"), "text": json.dumps(render(events, request), ensure_ascii=False)}


def run_report(request, trace_dir=None):
    """Start one fresh Hermes session. Optionally keep its raw peer-test evidence."""
    command = ["hermes", "-p", "water-quality", "chat", "--provider", "custom",
               "--base-url", "http://127.0.0.1:11434/v1", "--model", "bae554-water:4b",
               "--toolsets", "water_quality", "--skills", "water-quality-report-review",
               "--reasoning", "none", "--max-turns", "6", "--format", "stream-json", "--query-file", "-"]
    output = subprocess.run(command, input=request, capture_output=True,
                            text=True, encoding="utf-8", cwd=ROOT, env={**os.environ, "PYTHONUTF8":"1"})
    if trace_dir is not None:
        (trace_dir / "hermes.jsonl").write_text(output.stdout, encoding="utf-8")
        (trace_dir / "stderr.log").write_text(output.stderr, encoding="utf-8")
    output.check_returncode()
    events = [json.loads(line) for line in output.stdout.splitlines() if line.strip()]
    return json.loads(present(events, request)["text"]), events


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", required=True)
    args = parser.parse_args()
    answer, _ = run_report(args.request)
    print(json.dumps(answer, indent=2))


if __name__ == "__main__":
    main()

