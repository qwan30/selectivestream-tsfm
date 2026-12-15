"""Verify the frozen scorer and reproduce the development decision in an isolated interpreter."""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from evaluation.score import digest

ROOT = Path(__file__).resolve().parents[1]


def verify(out):
    receipt = json.loads((out / "receipt.json").read_text())
    if digest(out / "lock.json") != receipt["artifact_sha256"]["lock.json"]:
        raise ValueError("Lock differs from the evaluation receipt")
    lock = json.loads((out / "lock.json").read_text())
    with tempfile.TemporaryDirectory() as temp:
        clean = Path(temp)
        for name in ("evaluation/score.py", "followup/score.py"):
            source = ROOT / name
            if digest(source) != lock["sources"][name]:
                raise ValueError(f"Scoring code changed: {name}")
            target = clean / name
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        data = clean / "run"
        for name in ["result.json", "receipt.json", *receipt["artifact_sha256"]]:
            target = (data / name).resolve()
            if not target.is_relative_to(data):
                raise ValueError("Invalid receipt path")
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(out / name, target)
        command = [
            sys.executable,
            "-I",
            "-S",
            "-c",
            "import sys,runpy;sys.path.insert(0,sys.argv.pop(1));runpy.run_module('followup.score',run_name='__main__')",
            str(clean),
            str(data),
            "--verify",
        ]
        ok = subprocess.run(
            command, cwd=clean, check=True, capture_output=True, text=True
        )
        with (data / "predictions/101_utility_signed.csv").open("a") as f:
            f.write("\n")
        bad = subprocess.run(command, cwd=clean, capture_output=True, text=True)
        if not bad.returncode or "Changed experiment evidence" not in bad.stderr:
            raise RuntimeError("Altered predictions passed verification")
    return {
        "stdout": ok.stdout.strip(),
        "altered_csv_detected": True,
        "result_sha256": digest(out / "result.json"),
        "lock_sha256": digest(out / "lock.json"),
        "receipt_sha256": digest(out / "receipt.json"),
        "files_checked": len(receipt["artifact_sha256"]),
        "python": sys.version,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    print(json.dumps(verify(p.parse_args().out), indent=2))
