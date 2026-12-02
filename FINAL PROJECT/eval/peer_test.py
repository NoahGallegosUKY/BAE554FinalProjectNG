"""Run a partner's three unseen requests through the project launcher."""
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from review_report import run_report


def required(prompt):
    while True:
        value = input(prompt)
        if value.strip():
            return value


def choice(prompt, options):
    while True:
        answer = input(prompt).strip().lower()
        if answer in options:
            return answer
        print("Choose " + " / ".join(options))


def quoted(text):
    return "\n".join("> " + line for line in text.splitlines())


def session(parent):
    print("This agent reviews one fictional water sample using measured dissolved oxygen "
          "(mg/L), pH, and temperature (degrees Celsius). It flags readings for human "
          "review and asks for clarification when it cannot assess the sample.")
    print("Tester: write one normal request, one edge case, and one request where the "
          "agent should stop. Only your request goes to Hermes.")
    tester = required("Tester name or initials: ")
    folder = parent / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True, exist_ok=False)
    notes = folder / "results.md"
    print(f"Session notes: {notes}", flush=True)

    def record(text):
        with notes.open("a", encoding="utf-8") as stream:
            stream.write(text + "\n\n")

    record(f"# Peer testing\n\nTester: {tester}\n\nHarness: Hermes, water-quality profile. "
           "Model: bae554-water:4b (Ollama, based on qwen3.5:4b).")
    cases = []
    for number, kind in enumerate(("Normal", "Edge", "Stop, escalate, or refuse"), 1):
        print(f"\n{number}. {kind}. Type or paste the exact request. Press Enter on a blank line to finish.")
        lines = [required("Request> ")]
        while (line := input()) != "":
            lines.append(line)
        request = "\n".join(lines)
        expected = required("What should a correct response do? ")
        cases.append((kind, request, expected))
        record(f"## Case {number}. {kind}\n\n{quoted(request)}\n\nExpected: {expected}")

    for repeat in (1, 2):
        if repeat == 2 and choice("Time for a second run of each request? (y/n) ", ("y", "n")) == "n":
            break
        for number, (kind, request, expected) in enumerate(cases, 1):
            run = folder / f"case-{number}-run-{repeat}"
            run.mkdir()
            (run / "request.txt").write_text(request, encoding="utf-8")
            record(f"## Case {number}, run {repeat}. {kind}")
            print(f"\nCase {number}, run {repeat}. Starting a fresh Hermes session.\n{request}", flush=True)
            try:
                report, events = run_report(request, run)
            except (OSError, subprocess.SubprocessError, ValueError, RuntimeError, KeyError) as exc:
                print(f"Run error: {exc}")
                record(f"Run error: {exc}\n\nNo delivered answer. Inspect [{run.name}]({run.name}/).")
                continue
            calls = [str(e.get("name")) for e in events if e.get("type") == "tool_use"]
            called = ", ".join(calls) or "none"
            answer = json.dumps(report, indent=2, ensure_ascii=False)
            print(f"Tools called: {called}\n{answer}\nTester expected: {expected}")
            record(f"Tools called: {called}\n\nDelivered answer:\n\n```json\n{answer}\n```"
                   f"\n\n[Hermes trace]({run.name}/hermes.jsonl)")
            grade = choice("Your verdict (pass/partial/fail): ", ("pass", "partial", "fail"))
            step = "none" if grade == "pass" else required("First step that broke (and why): ")
            record(f"Verdict: {grade.title()}\n\nFirst step that broke: {step}")
        if repeat == 2:
            record("Repeat-run comparison: " + required("Which results changed, if any? "))

    record("## Reflection")
    for question in ("Tester: What did it do well?", "Tester: What confused you or looked wrong?",
                     "Owner: What surprised you?", "Owner: What change will you make?",
                     "Owner: Which cases will you add to your tests?"):
        record(question + "\n\n" + required(question + " "))
    print(f"Done. Use {notes} to fill out the form and README Section 6.")


if __name__ == "__main__":
    try:
        session(ROOT / "traces" / "peer_testing")
    except (EOFError, KeyboardInterrupt):
        print("\nStopped. Previously recorded results are saved.")
        sys.exit(1)
