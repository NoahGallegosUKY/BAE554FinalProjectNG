# Fictional water monitoring protocol

Version 1.0. All thresholds and examples are invented for BAE 554. They must not be used to judge real drinking-water safety or choose treatment.

| Measurement | Accepted input range, inclusive | Review flag |
|---|---|---|
| Dissolved oxygen, mg/L | 0 through 20 | `LOW_DO` when below 5.0 |
| pH | 0 through 14 | `LOW_PH` below 6.5; `HIGH_PH` above 8.5 |
| Temperature, degrees Celsius | 0 through 40 | `HIGH_TEMPERATURE` above 30.0 |

Exactly 5.0 mg/L DO, pH 6.5 or 8.5, and 30.0 degrees Celsius do not trigger flags. Preserve the original precision: 4.99 mg/L is low and 30.01 degrees Celsius is high.

All three valid measurements and no flags yield `WITHIN_LIMITS`. One or more flags yield `REVIEW_REQUIRED`. Missing, nonnumeric, nonfinite, or out-of-range inputs yield `NEEDS_CLARIFICATION` with no completed assessment or partial flags. The skill also requests clarification for conflicting readings or unclear units, which the numeric tool cannot independently detect.

The tool checks one sample per call. It does not convert units or interpret prose. A human must resolve unsupported units, contradictions, or ambiguous sample identity.
