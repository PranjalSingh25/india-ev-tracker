"""
run_all.py — run the whole pipeline in order.

    python run_all.py

Stops at the first script that fails. 04_build_note.py is a gate, not a formality: if it
fails, the note was not published and the reason is printed.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STEPS = [
    ("01_clean_vahan.py", "raw VAHAN exports -> data/clean"),
    ("02_metrics.py", "clean data -> data/metrics.json + charts"),
    ("03_tco.py", "TCO model -> data/tco_results.csv"),
    ("04_build_note.py", "note generation with source gates"),
]


def main() -> int:
    for script, description in STEPS:
        print(f"\n=== {script} | {description} " + "=" * max(0, 46 - len(description)))
        result = subprocess.run([sys.executable, str(ROOT / "scripts" / script)], cwd=ROOT)
        if result.returncode != 0:
            print(f"\nPipeline stopped at {script} (exit {result.returncode}).")
            return result.returncode
    print("\nPipeline complete. Note: note/EV_Note_v1.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
