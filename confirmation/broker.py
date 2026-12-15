"""Predict without reading keys. Each stripped prefix receives a stateless response."""

import csv
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEEDS = (101, 202, 303)
COLUMNS = [
    "last",
    "lag24",
    "lookup",
    "full",
    *(f"{m}_{s}" for s in SEEDS for m in ("native", "signed")),
]
FIELDS = {
    "two": ["history", "tags", "next_tag"],
    "one": ["history", "cue_at"],
    "robot": ["history"],
}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.write("\n")


def forecast(kind, inputs, output):
    seen = set()
    with tempfile.TemporaryDirectory() as dirname:
        temp = Path(dirname)
        for name in (
            "worker.py",
            "model.py",
            "lookup.py",
            "heads.json",
            *(f"kd_{s}.pt" for s in SEEDS),
        ):
            shutil.copyfile(ROOT / name, temp / name)
        startup = "import sys,os;sys.path.insert(0,os.getcwd());from worker import main;main()"
        env = {
            key: os.environ[key]
            for key in ("SystemRoot", "TEMP", "TMP", "PATH")
            if key in os.environ
        }
        with subprocess.Popen(
            [sys.executable, "-I", "-B", "-c", startup],
            cwd=temp,
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        ) as proc:
            try:
                if proc.stdout.readline().strip() != "DENIED_FILE_READ":
                    raise RuntimeError("Inference isolation failed")
                with (
                    inputs.open(encoding="utf-8") as source,
                    output.open("x", newline="") as dst,
                ):
                    writer = csv.DictWriter(dst, ["id", *COLUMNS], lineterminator="\n")
                    writer.writeheader()
                    for line in source:
                        row = json.loads(line)
                        if row["id"] in seen:
                            raise ValueError("Duplicate input")
                        seen.add(row["id"])
                        payload = {field: row[field] for field in FIELDS[kind]}
                        proc.stdin.write(
                            json.dumps([kind, payload], allow_nan=False) + "\n"
                        )
                        proc.stdin.flush()
                        result = json.loads(proc.stdout.readline())
                        if set(result) != set(COLUMNS) or not all(
                            map(math.isfinite, result.values())
                        ):
                            raise ValueError("Invalid forecast")
                        writer.writerow({"id": row["id"], **result})
                proc.stdin.close()
                if proc.wait() or not seen:
                    raise RuntimeError("Incomplete inference")
            finally:
                if proc.poll() is None:
                    proc.kill()
    return len(seen)
