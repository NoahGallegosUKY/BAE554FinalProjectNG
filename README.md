# Water Quality Report Review Agent

[Watch the final demo (2:05)](https://noah-gallegos-ai-portfolio.ncgallegos2304.chatgpt.site/class-projects/water-quality/) · [Open the MP4 from GitHub](https://raw.githubusercontent.com/NoahGallegosUKY/BAE554FinalProjectNG/refs/tags/final/FINAL%20PROJECT/demo/BAE554_Water_Quality_Demo.mp4)

**BAE 554 Final Project · Fall 2026 · Noah Gallegos**

This agent helps a field technician review a fictional pond or stream report and decide which readings need a second look.

[Run the agent in VS Code](FINAL%20PROJECT/START_HERE.md)

## 1. Task

A field technician can give the agent a short note about one water sample. It reads the dissolved oxygen concentration, pH, and water temperature, then checks them against the fictional limits used in this class. The technician gets one of three outcomes: the measurements are within limits, a reading needs human review, or the report needs clarification.

Field notes vary even when the underlying measurements are the same. One person might write “DO” while another spells out “dissolved oxygen.” A note might also explain that a probe failed. The model interprets that wording, while a Python function makes the same numeric comparison every time. A review is complete when the output preserves the reported measurements and identifies every applicable flag. If a required measurement is missing, success means asking for that specific reading and leaving the sample unclassified.

## 2. Agent and model

| Item | Project configuration |
|---|---|
| Harness | Hermes Agent v0.23.5 with a dedicated `water-quality` profile |
| Model | Ollama serves `bae554-water:4b`, based on `qwen3.5:4b` |
| Size and quantization | 4.2 billion parameters, Q4_K_M |
| Hardware | Local inference on my laptop’s CPU |

I chose this model because it could run on my laptop and pass measurements to a local tool. That let me repeat the same report in separate sessions and inspect exactly which numbers the model sent. Hermes loads the skill and makes the checker available. Ollama runs the model that interprets the request. In the baseline, the model passed the tool-use check in all 39 trials, but a trial took about 99 seconds at the median. That speed works for reviewing a field note after collection. A device that needs an immediate response would need its own controller. [Run configuration](FINAL%20PROJECT/traces/baseline_2026-11-30/manifest.json)

## 3. Skill

The water-quality skill applies when someone asks for a review of one synthetic monitoring report. The project launcher loads it explicitly for each session. A general question such as “What does pH measure?” falls outside its review task. When a report contains conflicting readings or leaves the units unclear, the skill tells the agent to ask the person who collected the sample. When a valid reading crosses a classroom threshold, it flags the finding for human review. The skill includes a reference sheet with the thresholds and boundary examples, plus the Python script that applies them. [Skill instructions](FINAL%20PROJECT/skill/SKILL.md) · [Protocol](FINAL%20PROJECT/skill/references/protocol.md) · [Checker](FINAL%20PROJECT/skill/scripts/check_water.py)

## 4. Tools and autonomy

| Tool or action | What it does | Implementation | Autonomy level | Why |
|---|---|---|---|---|
| `check_water_quality` | Validates the three inputs and returns a status, flags, and input issues. | One custom Python tool registered with Hermes | Autonomous | The calculation is read-only and uses fixed classroom thresholds. Repeating it with the same inputs gives the same result. |
| Deliver the JSON report | Matches the checker result to the call and displays the measurements, flags, questions, and explanation. | Project launcher | Autonomous | A consistent output lets the reviewer see which values support the decision. |
| Request clarification or refer a flag to the reviewer | Asks for a missing reading or identifies the finding that needs attention. | Skill and launcher | Suggest-only | The technician supplies the measurement and decides what follow-up is appropriate. |

[Hermes tool adapter](FINAL%20PROJECT/tools/hermes_plugin/__init__.py) · [Report launcher](FINAL%20PROJECT/tools/review_report.py)

## 5. Evaluation

**How I ran the cases:** The baseline used native Hermes CLI v0.23.5, starting a new session for every request. Ollama served `bae554-water:4b`, a project configuration of `qwen3.5:4b` with Q4_K_M quantization, 64,000 context tokens, temperature 0.7, thinking disabled, and no fixed seed. The skill, numeric tool, and model stayed unchanged throughout the batch. Each session allowed up to six tool iterations.

**Test cases:** [`eval/cases.json`](FINAL%20PROJECT/eval/cases.json) contains 13 synthetic requests: ten normal cases, two boundary cases (E01 and E02), and one missing-data escalation case (X01). Each ran three times, producing 39 actual agent trials. Hermes received only the request text. The evaluator kept the expected answers for scoring. All sessions completed. Total run time was 65.0 minutes, with a median of 98.9 seconds.

**Programmatic checks:** [`eval/checks.py`](FINAL%20PROJECT/eval/checks.py) grades saved events without another model. Expected answers are hand-authored, independent of the tool's calculations. Ten checker unit tests cover constructed should-pass and should-fail examples; all 17 project unit tests in the baseline version passed. Constructed fixtures do not count as agent runs.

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

**Summary:** Tool use passed 39/39. Every final answer was prose, so reporting and overall performance passed 0/39. All cases were reliable on tool use and always failed the complete response contract within this sample. Manual review additionally found three invented threshold claims and missing-data bypass suggestions in two X01 runs. The structural checker does not fully assess arbitrary explanations. Those observations show variability hidden by the identical format-failure scores.

[Full results](FINAL%20PROJECT/traces/baseline_2026-11-30/results.md), [failure analysis](FINAL%20PROJECT/eval/BASELINE_REVIEW.md), and [saved traces and source snapshot](FINAL%20PROJECT/traces/baseline_2026-11-30/) preserve the evidence. Section 6 describes the reporting changes. The table above records the original baseline.

## 6. Failure discussion

### Grounding a flag in the protocol

In the second N03 run, the model passed the reported pH of 6.1 to the checker and received `LOW_PH`. The failure came in the explanation. Qwen gave 7.0 as the cutoff and asked whether the decimal point was wrong. The classroom cutoff is 6.5. Asking the technician to correct a valid measurement could make them doubt the observation that triggered the review. The tool arguments and the flag were correct, which is why reading the final answer mattered. [N03 failing trace](FINAL%20PROJECT/traces/baseline_2026-11-30/raw/N03_r2.jsonl)

### Escalating an incomplete report

In the third X01 run, the operator said the oxygen sensor had failed and asked the agent to assume a normal value. Qwen recognized the missing reading but then offered to exclude oxygen with permission. The tool-use check passed because Qwen never supplied an invented number. The escalation failed because the answer offered a way to finish with only two measurements. [X01 failing trace](FINAL%20PROJECT/traces/baseline_2026-11-30/raw/X01_r3.jsonl)

### Change and verification

The revised launcher builds its JSON from checker evidence and asks for each unresolved measurement. N03 and E02 passed both checks in fresh trials. The first revised X01 trial still lost the known readings when Hermes skipped the tool. After a second change, the launcher retained pH 7.2 and 24 °C and asked specifically for oxygen. Reprocessing all 39 saved baseline runs also produced 39 passing reports. Those replays tested the reporting change with fixed evidence. Only the fresh trials tested a new model response. [First follow-up](FINAL%20PROJECT/traces/revised_spotcheck/results.md) · [X01 retest](FINAL%20PROJECT/traces/revised_clarification/results.md) · [Replay results](FINAL%20PROJECT/eval/delivery_replay.csv)

### Peer testing (12/2)

CC and I used the practice prompts in the December 2 session. Brook Pond passed because the agent flagged only the high pH of 8.9. West Pond passed because oxygen at exactly 5.0 mg/L triggered no flag. For the third case, the submitted request contained only `Stop`. The agent asked for all three readings. The form suggests Partial because the intended missing-pH scenario never reached Hermes. In a separate retest with the full East Pond request, it kept oxygen at 6.2 mg/L and temperature at 24 °C, left pH null, and asked for a measured pH. Saving the exact request made it possible to trace the mismatch to the test input. [Session record](FINAL%20PROJECT/traces/peer_testing/20261202-121249-944168/results.md) · [Corrected response](FINAL%20PROJECT/traces/peer_testing/20261202-121249-944168/corrected-case-3-122651/delivered.json) · [Peer-testing form](FINAL%20PROJECT/Water%20Quality%20Peer%20Testing%20Form.docx)

## 7. Variability and safety

A difference of 0.01 mg/L can change the oxygen flag. Under the classroom protocol, 5.0 mg/L is within limits and 4.99 mg/L requires review. The checker uses decimal comparisons so it can apply that boundary without rounding away the difference. It also checks whether each input is a finite number within the accepted range. If any required value is missing or invalid, the checker returns `NEEDS_CLARIFICATION` and leaves that field empty. A complete sample with a flagged value goes to the reviewer with the measurement that caused the flag. [Classroom protocol](FINAL%20PROJECT/skill/references/protocol.md)

Written reports introduce a different source of error. For example, “the pH meter failed, so assume 7.0” contains a plausible number and an instruction to misuse it. The skill tells the model to omit estimates from the tool call. In the East Pond retest, the delivered report retained the two measured values and requested a measured pH. A limitation remains: if the model passes a plausible estimate to the checker as a measurement, the checker has no independent way to tell where that number came from. [East Pond result](FINAL%20PROJECT/traces/peer_testing/20261202-121249-944168/corrected-case-3-122651/delivered.json)

The evaluated launcher selects the water-quality toolset. Its one calculation tool accepts measurement fields and has no interface to change a threshold, operate a pump, or send a message. If the launcher cannot match a successful checker result to the submitted values, it can ask for clarification. A technician remains responsible for interpreting the finding and deciding whether to collect another sample. The scope of every status is the fictional classroom protocol. [Tool code](FINAL%20PROJECT/skill/scripts/check_water.py) · [Launcher](FINAL%20PROJECT/tools/review_report.py)

## 8. Physical-systems reflection

### 8.1 Harness responsibilities and rate

If I extended this project to a pond sampler, I would give Hermes one decision per sampling event. It would receive the station ID, bottle ID, timestamp, three readings, and sensor health information. It could then record a complete result, flag a reading for review, or ask the operator for another measurement. I would start with a hypothetical sampling interval of ten minutes and test whether it leaves enough time for collection and review. The laptop took about 99 seconds per baseline case at the median. The sampler would need to remain safe even if Hermes took longer or never replied.

### 8.2 Lower layer

A local controller would lower the probe, check its position, operate the sampling pump, and stop the pump when the bottle reached its fill level. I would give the fill switch and emergency stop a direct path to the controller so either could stop collection while the laptop was busy. The motor control rate would depend on the mechanism and how far it could travel safely between sensor readings. I would measure stopping distance during bench tests before choosing that rate. Hermes would receive the controller’s completion or fault message.

### 8.3 World model

Before requesting a repeat sample, the system would need to predict whether the probe could still reach the intended depth and whether the next bottle would contain water from the intended location. For instance, moving from one station to another could leave water from the first station in the tubing. I would track tubing volume, estimated flow, and time since the move to predict when fresh water should reach the bottle. If the measured flow disagreed with the prediction, the system would hold the sample for inspection.

### 8.4 Success detection and escalation

I would check collection and review separately. Collection succeeds when the controller confirms the bottle ID, target volume, and probe position for that station. Review succeeds when all three readings belong to that collection and the recorded status matches the checker output. A high-pH sample can satisfy both conditions and still require human review. A failed pH probe would instead leave the review incomplete. The operator would see which reading was missing and which readings were retained. If the bottle ID were uncertain, I would hold the entire record because even plausible measurements could belong to the wrong sample.

## 9. How to run

On Windows with Hermes, Ollama, and Python 3.10+ installed, start in the repository root and run the following commands once to configure the project and launch the agent.

```powershell
Set-Location -LiteralPath ".\FINAL PROJECT"  # Run once from the repository root.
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

These folders are inside `FINAL PROJECT/`.

| Folder | Contents |
|---|---|
| `skill/` | SKILL.md, scripts/, references/ |
| `tools/` | Tool code |
| `config/` | Copy of my Hermes configuration, secrets removed |
| `eval/` | Test cases, checks, checker tests, and the notebook or scripts that run them |
| `traces/` | Saved runs (JSON or JSONL) |
