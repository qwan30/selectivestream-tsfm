"""Build and verify the standalone, standard-library-only pilot scoring archive."""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from evaluation.score import digest

ROOT = Path(__file__).resolve().parents[1]
ENTRY = """from pathlib import Path
import json
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from pilot.analysis import analyze
from evaluation.score import digest

for name, sha in json.loads((root/"manifest.json").read_text()).items():
    if digest(root/name) != sha:
        raise ValueError(f"Archive hash mismatch: {name}")
result = analyze(root)
if result != json.loads((root/"decision.json").read_text()):
    raise ValueError("Decision replay differs")
print("PASS all calibration scores, intervals, interventions and decision:", result["decision"])
"""


def package(out):
    receipt = json.loads((out / "calibration_receipt.json").read_text())
    evidence = {
        name: out / name
        for name in [
            *receipt["raw_sha256"],
            "decision.json",
            "pilot_lock.json",
            "calibration_receipt.json",
        ]
    }
    for name in (
        "pilot/analysis.py",
        "evaluation/score.py",
        "study/TWO_MEMORY_PILOT.md",
        "study/PILOT_OPERATING_POINTS.md",
    ):
        evidence[name] = ROOT / name
    archive = out / "pilot-replay.zip"
    with ZipFile(archive, "x", ZIP_DEFLATED) as dst:
        for name, source in sorted(evidence.items()):
            dst.write(source, name)
        dst.writestr("replay.py", ENTRY)
        dst.writestr(
            "manifest.json",
            json.dumps({n: digest(p) for n, p in sorted(evidence.items())}, indent=2),
        )
    with tempfile.TemporaryDirectory() as d:
        clean = Path(d)
        with ZipFile(archive) as z:
            z.extractall(clean)
        cmd = [sys.executable, "-I", "-S", str(clean / "replay.py")]
        good = subprocess.run(
            cmd, cwd=clean, capture_output=True, text=True, check=True
        )
        with (clean / "final/101/utility/calibration.csv").open("a") as f:
            f.write("\n")
        bad = subprocess.run(cmd, cwd=clean, capture_output=True, text=True)
        if not bad.returncode or "Archive hash mismatch" not in bad.stderr:
            raise RuntimeError("Tampered calibration CSV was not detected")
    with (out / "replay_receipt.json").open("x") as f:
        json.dump(
            {
                "archive_sha256": digest(archive),
                "verified_files": len(evidence),
                "isolated_python": sys.version,
                "site_packages": False,
                "stdout": good.stdout.strip(),
                "tamper_test": bad.stderr.splitlines()[-1],
            },
            f,
            indent=2,
        )
    print(good.stdout.strip())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    package(parser.parse_args().out)
