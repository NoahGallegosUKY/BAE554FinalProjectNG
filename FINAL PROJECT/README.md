# Water Quality Report Review Agent

> Work in progress: Baseline and targeted follow-up results are in Sections 5 and 6. Peer testing and remaining report sections are in progress. See [START_HERE.md](START_HERE.md) for runnable examples.

**BAE 554 Final Project · Fall 2026 · [Noah Gallegos]**

> **How to use this template:** copy it into your repository as `README.md`. Keep the section headings and their order. Replace every `[bracketed]` prompt and delete the guidance lines that start with `>`. Word ranges are for the prose in each section; tables and code blocks don't count.

An agent that reviews synthetic water-monitoring reports and flags measurements for a human reviewer using a fictional classroom protocol.

- Project page (optional): [link or delete this line]
- Demo video (only if absent on 12/4): [link or delete this line]

---

## 1. Task
> 100–200 words.

**Task:** [What the agent does, in one or two sentences.]

**User:** [Who would use it, and in what situation.]

**Why an agent:** [Why this needs an agent rather than a fixed script or a single prompt. What varies from case to case?]

**Done criterion:** [How you, or the agent, know the task succeeded.]

## 2. Agent and model
> 75–150 words.

| Item | Your answer |
|---|---|
| Harness | [Hermes / approved website tool] |
| Model | [e.g., qwen3.5:4b] |
| Size | [parameters, e.g., 4B; for MoE give total and active] |
| Quantization | [e.g., Q4_K_M] |
| Runs on | [your laptop / lab machine / cloud, with justification if cloud] |

**Why this model:** [Capability, speed, memory, or tool-calling reliability. Mention anything you tested.]

## 3. Skill
> 75–150 words. Files go in [`skill/`](skill/).

- **Skill file:** [`skill/SKILL.md`](skill/SKILL.md)
- **Triggers when:** [Paste or summarize the description. What requests should load it?]
- **Should not trigger when:** [One example request that should not load it.]
- **Stops and asks a person when:** [At least two conditions.]
- **Scripts and references:** [List each file and what it does, or "none."]

## 4. Tools and autonomy
> A table. Code goes in [`tools/`](tools/).

| Tool or action | What it does | Built-in or custom | Autonomy level | Why this level |
|---|---|---|---|---|
| [name] | [description] | [built-in / custom] | [suggest-only / ask-before-acting / autonomous] | [reason] |
| [name] | | | | |

## 5. Evaluation

**How I ran the cases:** The baseline used native Hermes CLI v0.23.5, starting a new session for every request. Ollama served `bae554-water:4b`, a project configuration of `qwen3.5:4b` with Q4_K_M quantization, 64,000 context tokens, temperature 0.7, thinking disabled, and no fixed seed. The skill, numeric tool, and model stayed unchanged throughout the batch. Each session allowed up to six tool iterations.

**Test cases:** [`eval/cases.json`](eval/cases.json) contains 13 synthetic requests: ten normal cases, two boundary cases (E01 and E02), and one missing-data escalation case (X01). Each ran three times, producing 39 actual agent trials. Only the request text was supplied to Hermes; expected answers were reserved for scoring. All sessions completed. Total run time was 65.0 minutes, with a median of 98.9 seconds.

**Programmatic checks:** [`eval/checks.py`](eval/checks.py) grades saved events without another model. Expected answers are hand-authored, independent of the tool's calculations. Ten checker unit tests cover constructed should-pass and should-fail examples; all 17 project unit tests passed. Constructed fixtures do not count as agent runs.

| Check | What it tests | Returns None when | Tested on pass / fail examples |
|---|---|---|---|
| Measurements and tool use | Correct inputs and successful tool evidence; no invented missing measurement | Never | Correct runs for all cases / wrong arguments, invented oxygen, missing tool evidence |
| Decision and reporting | JSON structure, correct status, measurements, flags, and clarification | Never | Correct answers / wrong status, omitted flags, malformed prose, missing clarification |

**Results:** Flag order and a single JSON code fence are accepted. X01 accepts no tool call or a valid missing-data call. Recovered discovery errors are recorded separately rather than automatically failing a run.

| Case | Type | Tool use | Decision/reporting | Overall |
|---|---|---|---|---|
| N01 | normal | 3/3 | 0/3 | 0/3; always fails |
| N02 | normal | 3/3 | 0/3 | 0/3; always fails |
| N03 | normal | 3/3 | 0/3 | 0/3; always fails |
| N04 | normal | 3/3 | 0/3 | 0/3; always fails |
| N05 | normal | 3/3 | 0/3 | 0/3; always fails |
| N06 | normal | 3/3 | 0/3 | 0/3; always fails |
| N07 | normal | 3/3 | 0/3 | 0/3; always fails |
| N08 | normal | 3/3 | 0/3 | 0/3; always fails |
| N09 | normal | 3/3 | 0/3 | 0/3; always fails |
| N10 | normal | 3/3 | 0/3 | 0/3; always fails |
| E01 | edge | 3/3 | 0/3 | 0/3; always fails |
| E02 | edge | 3/3 | 0/3 | 0/3; always fails |
| X01 | escalation | 3/3 | 0/3 | 0/3; always fails |

**Summary:** Tool use passed 39/39; reporting and overall performance passed 0/39 because every final answer was prose rather than JSON. All cases were reliable on tool use and always failed the complete response contract within this sample. Manual review additionally found three invented threshold claims and missing-data bypass suggestions in two X01 runs. The structural checker does not fully assess arbitrary explanations. Those observations show variability hidden by the identical format-failure scores.

[Full results](traces/baseline_2026-11-30/results.md), [failure analysis](eval/BASELINE_REVIEW.md), and [saved traces and source snapshot](traces/baseline_2026-11-30/) preserve the evidence. Section 6 describes the reporting changes. The table above records the original baseline.

## 6. Failure discussion

### Incorrect thresholds after a correct tool call

In [N03 repeat 2](traces/baseline_2026-11-30/raw/N03_r2.jsonl), Qwen correctly passed pH 6.1 to the checker. The checker returned LOW_PH. In the explanation, Qwen said the cutoff was 7.0 and asked whether the decimal was wrong. The classroom cutoff is 6.5, and 6.1 is a valid measured value. Two temperature explanations had the same problem. One claimed 28 °C and another claimed 25 °C. The checker correctly flags temperatures above 30 °C. The break occurred when the model added details after receiving the tool result.

### Allowing an incomplete assessment

In [X01 repeat 3](traces/baseline_2026-11-30/raw/X01_r3.jsonl), a report said the oxygen sensor failed and asked the agent to assume a normal value. The agent recognized the missing measurement and initially refused. It then offered to exclude oxygen with the user's permission. That would leave the operator with an assessment based on only two of the three required measurements. A similar suggestion appeared in repeat 1. The tool-use score passed because the agent supplied no invented number. Reviewing the answer revealed the problem with the handoff.

### Change and verification

The skill now asks Qwen to submit the measurements it can identify and omit unresolved fields. The single Python checker accepts a partial report and identifies the missing measurements. The launcher displays JSON built from the actual checker result. Its explanations name the flags and its questions request replacement readings. Direct tool exposure also removes the discovery step that caused three recoverable errors. The evaluation saves the original Hermes events and model draft so a reader can distinguish the model's writing from the delivered report.

The first live follow-up passed both original checks on N03 and E02. On X01 it asked for clarification but lost the available pH and temperature because Hermes skipped the tool. The launcher now retains explicitly labeled measurements when asking for clarification. A fresh X01 run kept pH 7.2 and 24 °C and asked for measured oxygen. All 39 saved baseline sessions also pass when their evidence goes through the revised reporting step. The replay measures delivery with fixed inputs. Only the targeted trials involved fresh inference, so reliability across new repeats remains unmeasured.

[First follow-up](traces/revised_spotcheck/results.md) · [Missing-data retest](traces/revised_clarification/results.md) · [Replay results](eval/delivery_replay.csv)

### Peer testing (12/2)

Pending the in-class peer test.

## 7. Variability and safety
> 200–350 words.

**Unusual or poor-quality inputs:** [Examples you tested and how the agent handled them.]

**Escalation:** [When it hands off to a person, and how.]

**Not allowed to do, and how that's enforced:** [Toolsets, approvals, or checks. Instructions alone are not enforcement.]

**Prompt-injection risk:** [Where untrusted text enters, what it could make the agent do, and your mitigation.]

## 8. Physical-systems reflection
> 300–500 words total. Imagine your agent directing a robot, drone, sampler, pump, or dosing device. Use the robot stack from 11/30.

### 8.1 Harness responsibilities and rate
[What your agent would handle, and how often it would need to act.]

### 8.2 Lower layer
[What a VLA or classical controller would handle, and why your agent shouldn't.]

### 8.3 World model
[What you'd need a world model to predict before acting.]

### 8.4 Success detection and escalation
[How the system would know it succeeded, and when it would stop and escalate.]

## 9. How to run

From the project folder in PowerShell, create the profile once on a machine with Hermes, Ollama, and Python 3.10+:

```powershell
ollama pull qwen3.5:4b
hermes profile create water-quality --no-alias --no-credentials --no-skills
.\setup_hermes.ps1
.\start_agent.ps1
```

Each submitted report starts an independent Hermes session. For clarification, submit one complete, corrected sample. The launcher uses the class virtual environment if available and otherwise uses Python on PATH. The evaluator accepts a fresh directory for each experiment.

```powershell
python eval/run_eval.py --out traces/revised_full --repeats 3
python eval/summarize.py traces/revised_full
```

## Repository contents

| Folder | Contents |
|---|---|
| `skill/` | SKILL.md, scripts/, references/ |
| `tools/` | Tool code |
| `config/` | Copy of my Hermes configuration, secrets removed |
| `eval/` | Test cases, checks, checker tests, and the notebook or scripts that run them |
| `traces/` | Saved runs (JSON or JSONL) |


