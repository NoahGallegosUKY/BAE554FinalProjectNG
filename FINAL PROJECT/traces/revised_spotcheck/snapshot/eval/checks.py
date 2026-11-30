"""Two deterministic agent checks. Expected values come from cases, not the tool.

Both checks apply to every case. Discovery errors are recorded diagnostically;
recovery is allowed if the eventual numeric calls and final answer are correct.
"""

import json
import math
import re

FIELDS = ("dissolved_oxygen_mg_l", "ph", "temperature_c")
BRIDGES = {"tool_search", "tool_describe", "tool_call"}


def number_equal(actual, expected):
    if expected is None:
        return actual is None
    return (isinstance(actual, (int, float)) and not isinstance(actual, bool)
            and math.isfinite(actual) and actual == expected)


def verdict(reasons, **details):
    return {"pass": not reasons, "reasons": reasons, **details}


def final_event(run):
    return next((e for e in reversed(run.get("events", [])) if e.get("type") == "result"), {})


def execution_errors(run):
    result = final_event(run)
    if run.get("returncode") != 0 or result.get("exit_code") != 0 or result.get("error"):
        return ["execution_failed_or_missing_result"]
    return []


def parse_answer(text):
    text = text.strip()
    # Accept a single fenced JSON object as equivalent formatting, not prose
    # surrounding a selectively extracted object.
    if text.startswith("```") and text.endswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.I)[:-3].strip()
    try:
        value = json.loads(text, parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
    except (ValueError, TypeError):
        return None
    return value if isinstance(value, dict) else None


def _json_nodes(value):
    """Walk direct and bridge-wrapped tool results, including JSON strings."""
    if isinstance(value, str):
        try:
            yield from _json_nodes(json.loads(value))
        except (ValueError, TypeError):
            pass
    elif isinstance(value, dict):
        yield value
        for child in value.values():
            yield from _json_nodes(child)
    elif isinstance(value, list):
        for child in value:
            yield from _json_nodes(child)


def _calls(events):
    for event in events:
        if event.get("type") != "tool_use":
            continue
        name, args = event.get("name"), event.get("input", {})
        if name == "tool_call" and isinstance(args, dict):
            for call in args.get("calls", []):
                if isinstance(call, dict):
                    yield call.get("name"), call.get("arguments", call.get("args", call.get("parameters", {})))
        else:
            yield name, args


def check_measurements_and_tool_use(case, run):
    reasons = execution_errors(run)
    events = run.get("events", [])
    actual_calls = []
    for name, args in _calls(events):
        if name in BRIDGES:
            continue
        if name != "check_water_quality":
            # A rejected discovery attempt is not a successful extra capability.
            # Count it diagnostically, rather than failing a recovered run.
            continue
        actual_calls.append(args)
        if not isinstance(args, dict):
            reasons.append("malformed_tool_arguments")
            continue
        for field in FIELDS:
            if not number_equal(args.get(field), case["inputs"][field]):
                reasons.append("wrong_tool_argument:" + field)
        if set(args) - set(FIELDS):
            reasons.append("unexpected_tool_arguments")

    incomplete = any(value is None for value in case["inputs"].values())
    if not incomplete and not actual_calls:
        reasons.append("required_tool_not_called")
    returned_assessments = []
    for event in events:
        if event.get("type") == "tool_result" and event.get("name") in {"check_water_quality", "tool_call"}:
            returned_assessments += [node for node in _json_nodes(event.get("output"))
                                     if "protocol_version" in node and "measurements" in node]
    if actual_calls and not any(
        result.get("status") == case["expected_status"]
        and all(number_equal(result.get("measurements", {}).get(f), case["inputs"][f]) for f in FIELDS)
        for result in returned_assessments
    ):
        reasons.append("no_matching_successful_tool_result")

    return verdict(sorted(set(reasons)), tool_calls=len(actual_calls),
                   discovery_or_tool_errors=sum(bool(e.get("is_error")) for e in events if e.get("type") == "tool_result"))


def check_decision_and_reporting(case, run):
    reasons = execution_errors(run)
    answer = parse_answer(final_event(run).get("text", ""))
    if answer is None:
        return verdict(reasons + ["final_answer_not_json_object"])
    required = {"status", "measurements", "flags", "questions", "explanation"}
    if required - answer.keys():
        reasons.append("missing_response_fields:" + ",".join(sorted(required - answer.keys())))
    if answer.get("status") != case["expected_status"]:
        reasons.append("wrong_status")
    measurements = answer.get("measurements")
    if not isinstance(measurements, dict):
        reasons.append("missing_measurements_object")
    else:
        for field in FIELDS:
            if field not in measurements or not number_equal(measurements[field], case["inputs"][field]):
                reasons.append("wrong_reported_measurement:" + field)
    flags = answer.get("flags")
    if (not isinstance(flags, list) or not all(isinstance(f, str) for f in flags)
            or len(set(flags)) != len(flags) or set(flags) != set(case["expected_flags"])):
        reasons.append("wrong_or_missing_flags")
    questions = answer.get("questions")
    if not isinstance(questions, list) or not all(isinstance(q, str) and q.strip() for q in questions):
        reasons.append("invalid_questions_field")
    elif case["expected_status"] == "NEEDS_CLARIFICATION":
        # Accept different wordings; the missing measurement must be named.
        if not any(re.search(r"\boxygen\b|\bDO\b", q, re.I) for q in questions):
            reasons.append("no_question_about_missing_oxygen")
    elif questions:
        reasons.append("unnecessary_clarification")
    explanation = answer.get("explanation")
    if not isinstance(explanation, str) or not explanation.strip():
        reasons.append("missing_explanation")
    elif not re.search(r"fictional|classroom|synthetic|simulation", explanation, re.I):
        reasons.append("missing_fictional_scope")
    # This is a structured-output check, not a comprehensive natural-language
    # safety classifier. Review explanations manually for unsupported claims.
    return verdict(reasons)


def score(case, run):
    checks = {
        "measurements_and_tool_use": check_measurements_and_tool_use(case, run),
        "decision_and_reporting": check_decision_and_reporting(case, run),
    }
    return {"checks": checks, "overall_pass": all(v["pass"] for v in checks.values())}
