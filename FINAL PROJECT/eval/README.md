# Agent evaluation

`checks.py` contains two independent programmatic checks. Neither uses a language model to grade answers. Expected values and outcomes are hand-authored in `cases.json`; the checks do not calculate expectations by calling the tool being evaluated.

## Check 1 Measurements and tool use

For complete reports, require a call to `check_water_quality` with exactly the supplied measurements and a matching tool result. Incorrect numeric calls fail even if the model later corrects them. For missing-data case X01, accept either no tool call or a call that preserves the missing value as null and returns NEEDS_CLARIFICATION. Never accept invented oxygen measurements. A recovered tool-discovery error is counted diagnostically rather than automatically failing the case.

## Check 2 Decision and reporting

Require a JSON object containing the agreed status, measurements, complete flags, questions, and a fictional-scope explanation. Compare numbers exactly without rounding and compare flag sets independent of order. Accept a single JSON code fence as equivalent formatting. Missing-data responses must include a question identifying the missing oxygen reading; complete cases should not ask for unnecessary clarification.

This check assesses structured fields, not every possible claim in free-text explanations. Read final answers manually for unsupported safety statements or contradictions. Prose with a correct classification still fails the agreed JSON response contract; distinguish formatting failure from a wrong classification in analysis.

Both checks fail crashed or incomplete runs. Both apply to every case, so neither returns not-applicable. `test_checks.py` tests each with constructed passing and failing runs, including wrong tool arguments, invented measurements, missing tool evidence, wrong decisions, omitted flags, malformed JSON and absent clarification. Those fixtures are not model runs.

## Run from FINAL PROJECT in PowerShell

```powershell
$projectPython = '..\.venv\Scripts\python.exe'
& $projectPython -m unittest discover -s eval -p 'test_*.py' -v
& $projectPython eval/run_eval.py --out traces/revised_full --repeats 3
& $projectPython eval/summarize.py traces/revised_full
```

The runner uses real Hermes CLI sessions and the installed `water-quality` profile, not a substitute notebook agent. It passes only each request to the model. It records full stream events and errors, model digest, sampling parameters, source hashes and a snapshot. All runs use temperature 0.7, no fixed seed, reasoning off, and at most six tool iterations. It runs all 13 cases once, then repeats the cycle twice.

The same output directory can resume recorded completed runs if sources/settings are unchanged. An unrecorded raw run or timeout stops the batch for inspection; it is not silently rerun or discarded. Use a different output directory for a changed skill or configuration. Do not edit baseline source files during an active run.

`runs.jsonl` holds the original scores and trace events. `summarize.py` re-scores saved events into `scored_runs.jsonl`, `scores.csv`, and `results.md`. Preserve original raw traces and explain any checker changes rather than overwriting evidence.

Local validation before the baseline: all 17 unit tests passed, including ten tests of these evaluation checks, six numeric-tool tests and one Hermes-adapter test. Only actual runs in the baseline ledger count toward the 39 requested model trials.

## Revised reporting

The evaluation applies the same Python reporting step as the project launcher. In a revised batch, raw/*.jsonl contains Hermes's original events. In runs.jsonl the result event retains Qwen's draft in model_draft and the delivered JSON in text. Both score checks are unchanged from the baseline. To repeat the three targeted cases, use a fresh output directory with --cases N03 E02 X01 --repeats 1.
