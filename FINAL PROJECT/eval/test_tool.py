"""Tool unit tests, NOT an evaluation of a language-model agent."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("water_tool", ROOT / "skill/scripts/check_water.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
check_sample = MODULE.check_sample
CASES = json.loads((ROOT / "eval/cases.json").read_text(encoding="utf-8"))


class ToolTests(unittest.TestCase):
    def test_planned_cases_using_pre_extracted_inputs(self):
        # This bypasses language understanding; it does not test the agent.
        for case in CASES:
            with self.subTest(case=case["id"]):
                result = check_sample(**case["inputs"])
                self.assertEqual(result["status"], case["expected_status"])
                self.assertEqual(set(result["flags"]), set(case["expected_flags"]))

    def test_invalid_inputs_never_produce_completed_assessment(self):
        for field in ("dissolved_oxygen_mg_l", "ph", "temperature_c"):
            for invalid in (None, True, "bad", "NaN", "Infinity", "-Infinity", -1, 100):
                with self.subTest(field=field, invalid=invalid):
                    inputs = dict(dissolved_oxygen_mg_l=4, ph=9, temperature_c=32)
                    inputs[field] = invalid
                    result = check_sample(**inputs)
                    self.assertEqual(result["status"], "NEEDS_CLARIFICATION")
                    self.assertEqual(result["flags"], [])
                    self.assertEqual(result["issues"][0]["field"], field)
                    json.dumps(result, allow_nan=False)

    def test_valid_input_range_endpoints(self):
        for inputs in ((0, 0, 0), (20, 14, 40)):
            self.assertEqual(check_sample(*inputs)["status"], "REVIEW_REQUIRED")

    def test_upper_ph_boundary(self):
        self.assertEqual(check_sample(5, "8.50", 30)["status"], "WITHIN_LIMITS")
        self.assertEqual(check_sample(5, "8.51", 30)["flags"], ["HIGH_PH"])

    def test_cli_from_another_working_directory(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools/check_water.py"), "--do", "4.99", "--ph", "8.5", "--temp", "30.01"],
            cwd=ROOT.parent, capture_output=True, text=True, check=True,
        )
        self.assertEqual(json.loads(result.stdout)["flags"], ["LOW_DO", "HIGH_TEMPERATURE"])

    def test_missing_cli_argument(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools/check_water.py"), "--ph", "7.2", "--temp", "24"],
            capture_output=True, text=True, check=True,
        )
        self.assertEqual(json.loads(result.stdout)["status"], "NEEDS_CLARIFICATION")


if __name__ == "__main__":
    unittest.main(verbosity=2)
