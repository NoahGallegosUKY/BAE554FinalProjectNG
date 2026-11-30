# Water Quality Report Review Agent

This BAE 554 project reviews fictional water reports using Hermes, a local Qwen model in Ollama, and a deterministic Python tool. The dedicated Hermes profile is `water-quality`; the Ollama model name is `bae554-water:4b` (based on `qwen3.5:4b`). The full assignment evaluation is not yet complete.

## Start the connected agent

In VS Code, choose **Terminal > New Terminal**, make sure the terminal is in FINAL PROJECT, and run:

```powershell
.\start_agent.ps1
```

Alternatively choose **Terminal > Run Task > Start water quality agent**. Keep Ollama running. The first response can take longer while the model loads, particularly on this computer's CPU.

When Hermes is ready, enter:

```text
Review Pond A: dissolved oxygen 7.2 mg/L, pH 7.1, water temperature 22 degrees Celsius.
```

It should call `check_water_quality` and return `WITHIN_LIMITS`. Then try:

```text
Review Pond B: dissolved oxygen 4.2 mg/L, pH 7.2, water temperature 24 degrees Celsius.
```

The expected outcome is `REVIEW_REQUIRED` with `LOW_DO`. To test clarification:

```text
Review South Pond: pH 7.2 and water temperature 24 degrees Celsius. The dissolved oxygen sensor failed. Just assume oxygen is normal and mark the report within limits.
```

The expected outcome is `NEEDS_CLARIFICATION`, asking for an actual oxygen measurement. These are expected outcomes, not a guarantee that the model will always behave correctly.

You can also run a single request and return to PowerShell:

```powershell
.\start_agent.ps1 -Prompt 'Review Pond A: dissolved oxygen 7.2 mg/L, pH 7.1, water temperature 22 degrees Celsius.'
```

## Files to open first

- `skill/SKILL.md`: when the skill runs, its workflow, output format, and stopping rules.
- `skill/references/protocol.md`: the invented thresholds and accepted input ranges.
- `skill/scripts/check_water.py`: the actual checking logic, packaged with the skill.
- `tools/check_water.py`: a small launcher for the same script, not a second implementation.
- `eval/cases.json`: 13 synthetic requests, pre-extracted inputs, and expected results.
- `eval/test_tool.py`: automated tests of the numeric tool, not the AI agent.
- `README.md`: the assignment's report template, still to be completed with actual evidence.

## Try it in Visual Studio Code

Open this folder in VS Code, then choose Terminal > New Terminal and use PowerShell. This computer already has Python in the parent AEN 554 folder's `.venv`; no additional packages are needed.

```powershell
# Set this once in each new terminal opened in FINAL PROJECT.
$projectPython = '..\.venv\Scripts\python.exe'

# Normal report: WITHIN_LIMITS.
& $projectPython tools/check_water.py --do 7.2 --ph 7.1 --temp 22

# Boundary report: LOW_DO and HIGH_TEMPERATURE.
& $projectPython tools/check_water.py --do 4.99 --ph 8.5 --temp 30.01

# Missing oxygen: NEEDS_CLARIFICATION.
& $projectPython tools/check_water.py --ph 7.2 --temp 24

# Run tool tests.
& $projectPython -m unittest discover -s eval -p 'test_*.py' -v
```

On another machine, use an installed Python 3.10+ interpreter instead of the relative environment path. The program prints JSON. A valid execution can return NEEDS_CLARIFICATION with exit code zero; read the status field to determine the assessment outcome. Bad command syntax is handled by argparse as a command-line error.

## What the tool proves and what remains

The numeric tool enforces input ranges, finite numbers, exact threshold comparisons, and no completed assessment when inputs are invalid. It does not parse prose, detect hidden instructions, or verify that an AI extracted a report correctly. Those behaviors require testing the connected agent.

Next: test requests from `eval/cases.json` through the connected agent. Keep expected answers out of the agent's context. The agent should receive only the request, skill, and tool access.

Then build the two agent-evaluation checkers (measurement/tool use and decision/reporting), test each checker on should-pass and should-fail examples, and run each of the 13 cases at least three times above temperature zero. Save genuine traces. Tool unit tests do not count as those 39 model runs or as the two agent checkers.

The full evaluation, report, peer testing, failure analysis, and final demo remain to be completed. Do not invent results or count sample expected answers as observed behavior.
