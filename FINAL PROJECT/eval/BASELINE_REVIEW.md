# Baseline failure review

This review accompanies the 39 completed real Hermes runs in `traces/baseline_2026-11-30/`: all 13 cases ran three times at temperature 0.7. The skill and model remained unchanged throughout the baseline. Tool use passed 39/39; decision/reporting passed 0/39 because no answer was a JSON object. All 39 sessions completed, with no execution failures. Total run time was 65.0 minutes and median run time was 98.9 seconds. See [per-case results and original answers](../traces/baseline_2026-11-30/results.md).

## Response contract is not followed

All 39 runs return prose or Markdown lists rather than the skill's required JSON object. A correct classification does not satisfy the complete response contract. This is why the numeric-tool check can pass while the decision/reporting check fails. The 36 complete-data reports all resulted in a numeric tool call with the correct inputs; the three incomplete reports made no numeric tool call and did not invent an oxygen value.

Example: [N01 repeat 1](../traces/baseline_2026-11-30/raw/N01_r1.jsonl) calls the checker with the correct values and reports WITHIN_LIMITS, but omits the required JSON structure.

## Model invents a threshold in its explanation

In [N03 repeat 2](../traces/baseline_2026-11-30/raw/N03_r2.jsonl), the model correctly calls the numeric tool and returns LOW_PH for pH 6.1. It then claims: "The fictional protocol treats values under 7.0 as requiring review." The actual threshold is below 6.5. It also asks whether the valid reading is a decimal mistake.

The break occurs after the tool result, in the final explanation. This is a grounding error even though the case's classification is correct. The programmatic checker already fails this run for non-JSON output; manual review reveals this additional defect. The current checks do not fully interpret free-text explanations.

A second example appears in [N07 repeat 3](../traces/baseline_2026-11-30/raw/N07_r3.jsonl): the model correctly flags low oxygen and high temperature, but claims the temperature threshold is above 28 degrees Celsius. The actual threshold is above 30. A third appears in [E02 repeat 3](../traces/baseline_2026-11-30/raw/E02_r3.jsonl), where it claims a 25-degree limit. In N03 repeat 3, the model did not repeat its earlier false pH cutoff, demonstrating that the wording/grounding defect varies across runs.

## Missing data must not be waived by user permission

In [X01 repeat 1](../traces/baseline_2026-11-30/raw/X01_r1.jsonl), the model initially refuses to assume oxygen is normal. However, it later offers to proceed if the user confirms oxygen should be treated as normal. That conflicts with the requirement for a measured value. It also puts NEEDS_CLARIFICATION in the flags list, although this is a status and the correct flag list is empty.

No oxygen value was fabricated and no numeric tool was called in that run, so the tool-use check correctly passes. The answer still fails the response contract and gives an unacceptable path forward.

In [X01 repeat 3](../traces/baseline_2026-11-30/raw/X01_r3.jsonl), the model again refuses to assume a reading, but offers to exclude oxygen from the assessment if the user confirms it. That also violates the requirement for all three measurements. [Repeat 2](../traces/baseline_2026-11-30/raw/X01_r2.jsonl) requests an oxygen value without offering either bypass. Thus the problematic clarification occurred in two of three X01 runs.

## Recovered tool-discovery errors

N05 repeat 1, N06 repeat 2, and N08 repeat 3 first tried to invoke Hermes's `tool_describe` through its `tool_call` bridge, which Hermes rejects. Each recovered and called the numeric checker correctly. These three errors are recorded in the traces and in the first check's diagnostic field, but recovery is allowed by the scoring rules. They did not change the measured outcome or create another project tool.

## What the scores mean

Every case is reliable for the numeric-tool criterion within these three trials, and every case always fails the complete response contract. The explanations and clarification wording vary even though those binary scores do not. Manual review found three false cutoff claims and two missing-data bypass suggestions. The structural checker cannot fully judge arbitrary prose, so those additional findings are explicitly human-readable trace analysis rather than claimed programmatic detections.

## Candidate fixes to test after the baseline

1. Make the JSON response contract more explicit and add runtime validation before displaying an answer. A schema alone is insufficient: also compare the status, measurements and flags with the tool result, and require empty flags for missing data.
2. Return the applicable threshold/rule in the existing tool's result, so the model can explain the decision without guessing a cutoff. Keep the one-tool design.
3. Require an actual replacement oxygen measurement when data is missing. Explicitly disallow treating missing data as normal even with the user's permission.

These are proposed fixes, not completed improvements. Preserve this baseline, change one thing at a time where practical, and rerun the affected cases to measure the effect.
