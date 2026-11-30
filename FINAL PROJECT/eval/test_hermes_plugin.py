"""Verify the Hermes adapter exposes only the intended numeric checker."""

import importlib.util
import json
from pathlib import Path
import unittest


class PluginTests(unittest.TestCase):
    def test_registration_and_results(self):
        path = Path(__file__).resolve().parents[1] / "tools/hermes_plugin/__init__.py"
        spec = importlib.util.spec_from_file_location("water_plugin", path)
        plugin = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(plugin)

        class Context:
            def __init__(self):
                self.registrations = []

            def register_tool(self, **registration):
                self.registrations.append(registration)

        ctx = Context()
        plugin.register(ctx)
        self.assertEqual(len(ctx.registrations), 1)
        tool = ctx.registrations[0]
        self.assertEqual(tool['name'], 'check_water_quality')
        self.assertEqual(set(tool['schema']['parameters']['properties']),
                         {'dissolved_oxygen_mg_l', 'ph', 'temperature_c'})
        result = json.loads(tool['handler']({'dissolved_oxygen_mg_l': 4.99, 'ph': 8.5, 'temperature_c': 30.01}))
        self.assertEqual(result['flags'], ['LOW_DO', 'HIGH_TEMPERATURE'])
        incomplete = json.loads(tool['handler']({'ph': 7.2, 'temperature_c': 24}))
        self.assertEqual(incomplete['status'], 'NEEDS_CLARIFICATION')


if __name__ == '__main__':
    unittest.main()
