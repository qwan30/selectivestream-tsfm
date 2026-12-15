"""Verify the paired training data, budgets and weights against the fit receipt."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

import numpy as np


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def require(check, message):
    if not check:
        raise ValueError(message)


def verify(fit, root):
    def load(path):
        return json.loads(path.read_text(encoding="utf-8-sig"))

    receipt = load(fit / "receipt.json")
    spec = load(fit / "spec.json")
    hashes = {p.relative_to(fit).as_posix(): digest(p) for p in fit.rglob("*")
              if p.is_file() and p != fit / "receipt.json"}
    require(hashes == receipt["files_sha256"], "Fitted artifacts differ from their receipt")
    for name, sha in spec["source_sha256"].items():
        require(digest(root / "colab" / name) == sha, f"Training source mismatch: {name}")
    require(spec["blocks_start_count"] == {"aligned": [3110000, 320], "phase_jitter": [3120000, 320]},
            "Unexpected training splits")
    seeds = list(range(401, 406))
    require(spec["student_seeds"] == seeds and spec["teacher_seed"] == 173, "Unexpected fitted seeds")
    require(receipt["protected_path_attempts"] == [], "Unexpected protected access")
    expected = {(shape, i) for shape, (start, count) in spec["blocks_start_count"].items()
                for i in range(start, start + count)}
    with (fit / "train_lineage.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    require(len(rows) == 640 and {(r["regime"], int(r["pair_id"])) for r in rows if r["split"]=="train"} == expected,
            "Training pair mismatch")
    with np.load(fit / "short/training.npz") as short, np.load(fit / "long/training.npz") as long:
        require(set(short.files) == set(long.files), "Different training cache fields")
        for key in set(short.files) - {"kd_long", "kd_recent"}:
            require(np.array_equal(short[key], long[key]), f"Different training order or data: {key}")
        for k in ("kd_long", "kd_recent"):
            require(all(np.isfinite(a[k]).all() and a[k].shape==(5120,) for a in (short,long)),
                    f"Invalid teacher predictions for {k}")
    for arm, steps, epochs in (("short", 200, 12), ("long", 800, 80)):
        result = receipt["arms"][arm]
        args = result["teacher"]
        require(args["actual_steps"] == steps and args["max_steps"] == steps and result["student_epochs"] == epochs,
                f"Actual training differed in {arm}")
        require(args["seed"] == args["data_seed"] == 173 and not any(args[k] for k in ("fp16","bf16","tf32")),
                f"Trainer settings changed in {arm}")
        require(result["train_rows_sha256"] == spec["train_rows_sha256"] == receipt["train_rows_sha256"],
                "Training row hashes differ")
        require(len(list((fit / arm / "teacher").rglob("adapter_model.safetensors")))>=1,
                f"Missing {arm} adapter")
        require({p.name for p in (fit / arm / "students").glob("*.pt")} == {f"kd-{s}.pt" for s in seeds},
                f"Unexpected student ensemble in {arm}")
    a,b = (receipt["arms"][x]["teacher"] for x in ("short","long"))
    fixed = ["adapter_initial_sha256","per_device_train_batch_size","gradient_accumulation_steps",
             "learning_rate","lr_scheduler_type"]
    require(all(a[k] == b[k] for k in fixed), "Paired teacher initialization or settings differ")
    return {"fit_files_checked": len(hashes), "student_checkpoints": 10, "source_pairs": len(expected),
            "paired_train_arrays_and_order_identical": True, "adapter_initial_sha256": a["adapter_initial_sha256"],
            "training_receipt_sha256": digest(fit/"receipt.json"), "teacher_actual_steps": [200,800],
            "student_epochs": [12,80]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fit", type=Path)
    opts = parser.parse_args()
    print(json.dumps(verify(opts.fit, Path(__file__).resolve().parents[2]), indent=2))
