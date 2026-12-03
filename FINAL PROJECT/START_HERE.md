# Water Quality Report Review Agent

This BAE 554 project reviews fictional water reports using Hermes, a local Qwen model in Ollama, and a deterministic Python tool. The dedicated Hermes profile is `water-quality`; the Ollama model name is `bae554-water:4b` (based on `qwen3.5:4b`). The 39-run baseline is complete. The project launcher now returns structured JSON assembled from the checker result.

For the in-class presentation, open the [two-minute Hermes demo script](demo/DEMO.md).

## Peer testing with a partner

To watch a run in Hermes Desktop, open **Bots → Water Quality**. Use **Ctrl+Shift+L** to open the in-app browser and enter `http://127.0.0.1:18554/`. The local page follows the latest request in the water-quality profile, including requests started from the peer-testing terminal. If the page is unavailable after a restart, choose **Terminal → Run Task → Start Hermes live preview** in VS Code and reload the page. Enter peer-test verdicts in the VS Code terminal. To demonstrate the bot directly in Hermes, enter a fictional sample in the Water Quality chat and expand **Check Water Quality** to inspect its tool call.

Open **FINAL PROJECT** in VS Code and choose **Terminal → Run Task → Run partner peer testing**. Keep Ollama running. The task opens a partner-facing terminal with the task description and starts a new Hermes session for each request.

1. Show your partner the terminal. Keep your existing test cases out of view.
2. Have your partner enter their name or initials, three original requests (normal, edge, and should stop), and the expected behavior for each. Press Enter on a blank line after each request. Hermes receives only the request.
3. Watch the displayed tool calls and delivered answer together. Enter **pass**, **partial**, or **fail**. If time allows, select **y** to repeat all three cases. Answer the reflection questions together.
4. Open the `results.md` path printed in the terminal under `traces/peer_testing/`. It contains the observations for the course form and README Section 6. Each run has its own raw Hermes log. If you change the agent after a failure, rerun the same request and record what changed.

On another machine with the project profile and model installed, you can also run `python eval/peer_test.py` from this folder.

## Evaluation results

All 13 cases ran three times through native Hermes at temperature 0.7. Tool use passed 39/39. Decision/reporting passed 0/39 because the model returned prose instead of the required JSON. Manual review also found incorrect threshold explanations and inappropriate suggestions for handling missing oxygen data.

- [Per-case results and original answers](traces/baseline_2026-11-30/results.md)
- [Failure review and proposed fixes](eval/BASELINE_REVIEW.md)
- [The 13 test cases](eval/cases.json)
- [Evaluation checks and running instructions](eval/README.md)

The **Watch evaluation progress** VS Code task now shows the completed batch. Closing that view does not affect saved results.

## Start the connected agent

In VS Code, choose **Terminal > New Terminal**, make sure the terminal is in FINAL PROJECT, and run:

```powershell
.\start_agent.ps1
```

Alternatively choose **Terminal > Run Task > Start water quality agent**. Keep Ollama running. The first response can take longer while the model loads, particularly on this computer's CPU.

At the Water report prompt, enter one complete report. For a follow-up, resubmit the sample with its corrected measurements. Type /exit when finished.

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

The baseline tested requests from `eval/cases.json` through the connected agent. Expected answers were kept out of the agent's context. The agent received only the request, skill, and tool access.

The two agent-evaluation checkers (measurement/tool use and decision/reporting) are implemented and tested on should-pass and should-fail examples. All 39 genuine Hermes runs are saved. Tool unit tests are separate from those model runs. Revised delivery passed all 39 saved-event replays. Fresh targeted trials and the missing-data retest are documented in README Section 6.

The remaining report sections, peer testing, physical-systems reflection, and final demo still need completion. Do not count sample expected answers as observed behavior.
