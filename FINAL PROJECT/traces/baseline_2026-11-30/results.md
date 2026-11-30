# Baseline evaluation results

Completed: 2/39 planned runs. Batch state: running.

Native Hermes CLI with a new session per run; local `bae554-water:4b` (Qwen 3.5 4B, Q4_K_M), temperature 0.7, thinking off, up to six tool iterations. No fixed seed. Skill, tool and model were held constant.

Both checks must pass for an overall pass. A failed response-format check does not by itself mean the numeric classification was wrong.

| Case | Type | Measurements/tool | Decision/reporting | Overall | Reliability |
|---|---|---|---|---|---|
| N01 | normal | 1/1 | 0/1 | 0/1 | pending |
| N02 | normal | 1/1 | 0/1 | 0/1 | pending |
| N03 | normal | 0/0 | 0/0 | 0/0 | pending |
| N04 | normal | 0/0 | 0/0 | 0/0 | pending |
| N05 | normal | 0/0 | 0/0 | 0/0 | pending |
| N06 | normal | 0/0 | 0/0 | 0/0 | pending |
| N07 | normal | 0/0 | 0/0 | 0/0 | pending |
| N08 | normal | 0/0 | 0/0 | 0/0 | pending |
| N09 | normal | 0/0 | 0/0 | 0/0 | pending |
| N10 | normal | 0/0 | 0/0 | 0/0 | pending |
| E01 | edge | 0/0 | 0/0 | 0/0 | pending |
| E02 | edge | 0/0 | 0/0 | 0/0 | pending |
| X01 | escalation | 0/0 | 0/0 | 0/0 | pending |

## Overall counts

- measurements_and_tool_use: 2/2 (100.0%).
- decision_and_reporting: 0/2 (0.0%).
- Overall: 0/2 (0.0%).
- Median elapsed time: 112.5 seconds.
- Total elapsed run time: 3.8 minutes.

## Failure reasons

- `final_answer_not_json_object`: 2 runs.

## Final answers for manual review

These original answers are preserved for checking semantic claims that the structural checker does not fully assess.

### N01_r1

[Full trace](raw/N01_r1.jsonl)

```text
**Pond A: Within limits**

- **Status:** WITHIN_LIMITS (fictional classroom thresholds only)
- **Measurements:** DO 7.2 mg/L, pH 7.1, Temperature 22°C
- **Flags:** None — all readings pass protocol boundaries

This is a fictional classroom assessment and does not equate to safe drinking water or real environmental standards.
```

### N02_r1

[Full trace](raw/N02_r1.jsonl)

```text
**Status:** REVIEW_REQUIRED  
**Measurements:** Dissolved oxygen 4.2 mg/L, pH 7.2, water temperature 24.0°C  
**Flag:** LOW_DO (dissolved oxygen below threshold)  

**Explanation:** Pond B's dissolved oxygen reading is flagged as low under the fictional classroom protocol. The other measurements are within acceptable ranges. This is a simulated assessment only and does not reflect actual drinking-water safety standards.
```
