"""
check.py: run the same gates as CI on a local machine.

    python check.py            lint, rebuild, test
    python check.py --sync     also fail if the rebuild changed a committed output

The sync check is opt-in because a working tree may hold deliberate edits while a
change is being written. CI always runs it.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Generated files that carry no chart bytes. PNGs are excluded because font
# rendering can differ between machines while the data behind the chart is the same.
GENERATED = [
    "note/EV_Note_v1.md",
    "data/metrics.json",
    "data/tco_results.csv",
    "data/tco_results.json",
    "data/clean",
]


def run(label: str, command: list[str]) -> bool:
    print(f"\n=== {label} ===")
    result = subprocess.run(command, cwd=ROOT)
    if result.returncode != 0:
        print(f"\nFAILED: {label}")
        return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the tracker's checks.")
    parser.add_argument(
        "--sync",
        action="store_true",
        help="fail if the pipeline changed a committed generated file",
    )
    args = parser.parse_args()

    steps = [
        ("lint", [sys.executable, "-m", "ruff", "check", "."]),
        ("pipeline", [sys.executable, "run_all.py"]),
        ("tests", [sys.executable, "-m", "pytest", "-q"]),
    ]
    for label, command in steps:
        if not run(label, command):
            return 1

    if args.sync and not run(
        "generated files in sync", ["git", "diff", "--exit-code", "--", *GENERATED]
    ):
        return 1

    print("\nAll checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
