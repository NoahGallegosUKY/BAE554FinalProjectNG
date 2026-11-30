"""Check one synthetic water sample against an invented classroom protocol.

Python 3.10+, standard library only. Reads numeric arguments and prints JSON.
No files are modified and no network or equipment actions are available.
"""

import argparse
import json
from decimal import Decimal, InvalidOperation


FIELDS = {
    "dissolved_oxygen_mg_l": (Decimal("0"), Decimal("20")),
    "ph": (Decimal("0"), Decimal("14")),
    "temperature_c": (Decimal("0"), Decimal("40")),
}


def check_sample(dissolved_oxygen_mg_l=None, ph=None, temperature_c=None):
    """Return a validated assessment; never guess a missing measurement."""
    supplied = dict(zip(FIELDS, (dissolved_oxygen_mg_l, ph, temperature_c)))
    values = {}
    issues = []
    for field, (minimum, maximum) in FIELDS.items():
        raw = supplied[field]
        if raw is None:
            issues.append({"field": field, "reason": "missing"})
            continue
        try:
            if isinstance(raw, bool):
                raise InvalidOperation
            value = Decimal(str(raw))
        except (InvalidOperation, ValueError):
            issues.append({"field": field, "reason": "not_numeric"})
            continue
        if not value.is_finite():
            issues.append({"field": field, "reason": "not_finite"})
        elif not minimum <= value <= maximum:
            issues.append({"field": field, "reason": "outside_input_range"})
        else:
            values[field] = value

    result = {
        "protocol_version": "1.0",
        "scope": "Fictional classroom assessment; not a drinking-water safety determination.",
        "status": "NEEDS_CLARIFICATION",
        "measurements": {key: float(values[key]) if key in values else None for key in FIELDS},
        "flags": [],
        "issues": issues,
    }
    if issues:
        return result

    flags = []
    if values["dissolved_oxygen_mg_l"] < Decimal("5.0"):
        flags.append("LOW_DO")
    if values["ph"] < Decimal("6.5"):
        flags.append("LOW_PH")
    elif values["ph"] > Decimal("8.5"):
        flags.append("HIGH_PH")
    if values["temperature_c"] > Decimal("30.0"):
        flags.append("HIGH_TEMPERATURE")
    result["flags"] = flags
    result["status"] = "REVIEW_REQUIRED" if flags else "WITHIN_LIMITS"
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--do", dest="oxygen", help="Dissolved oxygen in mg/L")
    parser.add_argument("--ph", help="pH, unitless")
    parser.add_argument("--temp", help="Water temperature in degrees Celsius")
    args = parser.parse_args()
    print(json.dumps(check_sample(args.oxygen, args.ph, args.temp), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
