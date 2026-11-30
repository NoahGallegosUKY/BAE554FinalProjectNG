"""Apply today's delivery logic to saved baseline events. No model calls."""
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from review_report import present
from checks import score


def main():
    batch = ROOT / "traces/baseline_2026-11-30"
    cases = {c["id"]: c for c in json.loads((batch / "snapshot/eval/cases.json").read_text(encoding="utf-8"))}
    rows = []
    for line in (batch / "runs.jsonl").read_text(encoding="utf-8").splitlines():
        run = json.loads(line)
        original = run["overall_pass"]
        run["events"][-1] = present(run["events"], run["request"])
        result = score(cases[run["case_id"]], run)
        rows.append([run["run_id"], original, result["overall_pass"], run["events"][-1]["text"]])
    path = ROOT / "eval/delivery_replay.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["baseline_run_id", "original_pass", "replay_pass", "delivered_json"])
        writer.writerows(rows)
    print(f"{sum(row[2] for row in rows)}/{len(rows)} passed in replay of saved events.")


if __name__ == "__main__":
    main()

