"""Expose the existing numeric checker as a narrow Hermes tool.

setup_hermes.ps1 copies check_water.py into this plugin's installed directory.
The source-tree fallback permits testing before installation.
"""

import importlib.util
import json
from pathlib import Path


def register(ctx):
    local = Path(__file__).resolve().parent
    script = local / "check_water.py"
    if not script.is_file():
        script = local.parents[1] / "skill/scripts/check_water.py"
    spec = importlib.util.spec_from_file_location("bae554_water_checker", script)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    schema = {
        "name": "check_water_quality",
        "description": (
            "Check one synthetic water sample against the fictional classroom protocol. "
            "Pass measured dissolved oxygen in mg/L, unitless pH, and temperature in Celsius. "
            "Omit unresolved fields. Send the available measurements even for an incomplete report. Returns status, flags, and input issues; "
            "does not certify drinking-water safety or operate equipment."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "dissolved_oxygen_mg_l": {"type": "number", "description": "Measured DO in mg/L."},
                "ph": {"type": "number", "description": "Measured pH, unitless."},
                "temperature_c": {"type": "number", "description": "Measured water temperature in Celsius."},
            },
            "required": [],
            "additionalProperties": False,
        },
    }

    def handle(params, **kwargs):
        return json.dumps(module.check_sample(
            dissolved_oxygen_mg_l=params.get("dissolved_oxygen_mg_l"),
            ph=params.get("ph"),
            temperature_c=params.get("temperature_c"),
        ), allow_nan=False)

    ctx.register_tool(name="check_water_quality", toolset="water_quality", schema=schema, handler=handle)
