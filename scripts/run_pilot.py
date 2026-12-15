"""Reproduce the registered two-memory pilot in a new directory using the pinned GPU environment."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def launch(module, *args, python=sys.executable):
    subprocess.run([str(python), "-m", module, *map(str, args)], cwd=ROOT, check=True)


def preflight(out):
    dev = out / "dev"
    controls = json.loads((dev / "controls.json").read_text())
    teacher = json.loads((dev / "teacher_report.json").read_text())
    shifts = teacher["long_minus_recent_shift_by_target"]
    if (
        controls["lookup"]["first_ABA"]["mae"] >= controls["recent"]["first_ABA"]["mae"]
        or not shifts["below"] < 0 < shifts["above"]
        or teacher["long_correct_order"] <= teacher["pairs"] / 2
    ):
        raise RuntimeError(
            "Development manipulation check failed. Review the new run before training."
        )


def run(out, tracking_python=None, workflow_tools=None):
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    launch("pilot.data", out)
    launch("pilot.teacher", out)
    preflight(out)
    launch("pilot.student", out, "--smoke", "--seeds", 101)
    launch("pilot.student", out, "--seeds", 101, 202, 303)
    launch("pilot.calibrate", "dev", out)
    launch("pilot.calibrate", "lock", out)
    if workflow_tools:
        subprocess.run(
            [
                sys.executable,
                str(workflow_tools / "verify_freeze.py"),
                "--lineage-only",
                str(out / "study_lineage.tsv"),
            ],
            check=True,
        )
    launch("pilot.calibrate", "calibration", out)
    launch("pilot.analysis", out)
    launch("scripts.package_pilot", out)
    launch("scripts.pilot_audit", out)
    if workflow_tools:
        subprocess.run(
            [
                sys.executable,
                str(workflow_tools / "verify_analysis.py"),
                str(out / "analysis_audit.json"),
                "--receipt-out",
                str(out / "analysis_receipt.json"),
            ],
            check=True,
        )
    if tracking_python:
        launch("scripts.track_pilot", out, python=tracking_python)
    launch("scripts.pilot_report", out)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path, help="New run directory")
    p.add_argument(
        "--tracking-python",
        type=Path,
        help="Python with MLflow 3.18.0 for the local tracking store",
    )
    p.add_argument(
        "--workflow-tools",
        type=Path,
        help="wf-research directory containing the lineage and analysis verifiers",
    )
    args = p.parse_args()
    run(args.output, args.tracking_python, args.workflow_tools)
