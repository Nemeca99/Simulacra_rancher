"""
ARIA PLAYS SIMULACRA RANCHER

This harness now drives everything through `game.py` by invoking the new
automation flag. No direct imports of the backend remain here.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulacra Rancher automation harness")
    parser.add_argument(
        "--mode",
        choices=["aria", "capture"],
        default="aria",
        help="Which automation scenario to run via game.py",
    )
    args = parser.parse_args()

    scenario = "aria" if args.mode == "aria" else "capture_demo"

    project_root = Path(__file__).resolve().parents[1]
    game_py = project_root / "game.py"
    cmd = [
        sys.executable,
        str(game_py),
        "--automation",
        scenario,
        "--no-interactive",
    ]

    try:
        completed = subprocess.run(cmd, check=True)
        if completed.returncode == 0:
            print(f"\n[SIMULATION] Completed '{args.mode}' scenario via game.py automation.")
    except subprocess.CalledProcessError as exc:
        print("\n[SIMULATION] Automation failed.")
        raise SystemExit(exc.returncode) from exc


if __name__ == "__main__":
    main()
