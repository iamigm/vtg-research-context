"""Compatibility command for the common result server. No separate catalog or listener."""
import runpy
import sys
from pathlib import Path

if __name__ == "__main__":
    launcher = Path(__file__).resolve().parents[2] / "_lib/refresh_result_servers.py"
    sys.argv = [str(launcher)]
    runpy.run_path(str(launcher), run_name="__main__")
