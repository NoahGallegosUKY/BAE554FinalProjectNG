"""Project command-line entry point for the self-contained skill tool."""

import runpy
from pathlib import Path


if __name__ == "__main__":
    script = Path(__file__).resolve().parents[1] / "skill" / "scripts" / "check_water.py"
    runpy.run_path(str(script), run_name="__main__")
