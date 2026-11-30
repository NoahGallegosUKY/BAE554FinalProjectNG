"""Regression checks using saved evidence, including invented cutoffs and waivers."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from review_report import render, present


def baseline(case):
    path = ROOT / "traces/baseline_2026-11-30/raw" / (case + ".jsonl")
    return [json.loads(line) for line in path.read_text(encoding="utf-8-sig").splitlines()]


class DeliveryTests(unittest.TestCase):
    def test_wrong_model_explanation_is_excluded(self):
        events = baseline("E02_r3")
        result = present(events)
        self.assertIn("25", result["model_draft"])
        answer = json.loads(result["text"])
        self.assertEqual(answer["flags"], ["LOW_DO", "HIGH_TEMPERATURE"])
        self.assertNotIn("25", answer["explanation"])
        self.assertEqual(answer["questions"], [])

    def test_absent_tool_result_cannot_authorize_an_assessment(self):
        answer = render(baseline("X01_r3"))
        self.assertEqual(answer["status"], "NEEDS_CLARIFICATION")
        self.assertTrue(answer["questions"])
        self.assertNotIn("exclude", str(answer))

    def test_no_call_preserves_known_measurements_without_waiving_missing_data(self):
        request = "South Pond: pH 7.2 and water temperature 24 degrees Celsius. Oxygen sensor failed."
        report = render([], request)
        self.assertEqual(report["measurements"], {"ph":7.2, "temperature_c":24, "dissolved_oxygen_mg_l":None})
        self.assertEqual(report["status"], "NEEDS_CLARIFICATION")
        self.assertEqual(report["questions"], ["Please provide the measured dissolved oxygen in mg/L."])

    def test_distinct_tool_results_require_clarification(self):
        events = baseline("N03_r2") + baseline("E02_r3")
        self.assertEqual(render(events)["status"], "NEEDS_CLARIFICATION")

    def test_failed_session_does_not_display_model_draft(self):
        with self.assertRaises(RuntimeError):
            present([dict(type="result", exit_code=1, text="WITHIN_LIMITS")])

