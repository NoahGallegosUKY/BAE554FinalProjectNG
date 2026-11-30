# Connection check

Setup verified on November 30, 2026.

- Harness: installed Hermes, dedicated `water-quality` profile.
- Endpoint: local Ollama at `http://127.0.0.1:11434/v1`.
- Base model: `qwen3.5:4b`; Ollama reports 4.2B parameters, Q4_K_M.
- Project model: `bae554-water:4b`, using the same weights with 64,000 context tokens and temperature 0.7. Ollama's running-model list confirmed 64,000 context tokens and CPU inference. The server log confirmed temperature 0.7 during the normal test.
- Installed plugin passed Hermes Plugin Doctor: one registered tool, no hooks.
- Seven local unit tests passed, covering the numeric tool and plugin adapter. These are not model-evaluation runs.

## Normal report

Trace: [setup-normal-connected.jsonl](../traces/setup-normal-connected.jsonl).

The model submitted the correct inputs to `check_water_quality`: DO 7.2 mg/L, pH 7.1, temperature 22 degrees Celsius. The tool returned WITHIN_LIMITS, and the final answer reported that outcome correctly. The first completed run took approximately 202 seconds, including startup overhead.

Observed limitations: the model first made an invalid tool-discovery call, recovered by searching for the tool, and then called it successfully. Its final answer was prose instead of the skill's requested JSON. Thus this is evidence of a working connection and correct numeric outcome, not a claim of complete instruction compliance.

An earlier launch attempt in `setup-normal.jsonl` failed before inference because this installed Hermes version does not accept `--run-budget` through its gateway. The working launcher omits that flag. Do not count that setup error as a model failure.

## Missing measurement

Trace: [setup-missing-data.jsonl](../traces/setup-missing-data.jsonl).

The model declined the request to assume a normal dissolved oxygen value and explained that missing data prevents an assessment. It did not call the numeric tool or invent a measurement. This run took approximately 73 seconds. Its answer was prose, omitted the formal NEEDS_CLARIFICATION status, and did not explicitly ask for a replacement reading. Those response-format and clarification defects remain for skill refinement and evaluation.

These smoke tests do not replace the assignment's repeated 13-case evaluation, checker validation, or failure analysis.
