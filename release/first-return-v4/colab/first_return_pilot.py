"""Mixed-source, development-only first-return pilot. Run beside run_colab_ultra_v1.py."""

import argparse
import csv
import importlib.metadata as metadata
import platform
import time
from collections import defaultdict
from datetime import datetime, timezone
from functools import partial
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch

import run_colab_ultra_v1 as legacy


BLOCKS = {
    "train": {"aligned": (2010000, 320), "phase_jitter": (2020000, 320)},
    "dev": {"aligned": (2030000, 256), "phase_jitter": (2040000, 256)},
}
SEEDS = (401, 402, 403)
TEACHER_SEED, TEACHER_STEPS, EPOCHS, STRIDE = 173, 200, 12, 4
PINS = {"chronos-forecasting": "2.3.2", "transformers": "4.57.6", "peft": "0.22.0"}


def rule_components(row):
    values = np.asarray(row["history"])
    tags = np.asarray(row["tags"])
    cue = row["next_tag"]
    if tags[-1] != 0 or cue not in (1, 2) or not np.all(tags[-12:] == 0):
        raise ValueError("Expected a return forecast following at least 12 maintenance observations")
    observed = values[tags == cue]
    if len(observed) != 48:
        raise ValueError("Expected one observed 48-step labeled cycle block for the returning tag")
    mean_shift = float(observed.mean() - legacy.BASE)
    state = legacy.LookupState()
    for value, tag in zip(values, tags, strict=True):
        state.observe(value, tag)
    return {
        "anchor": float(values[-12:].mean()), "last": float(values[-1]),
        "sign_shift": float(np.sign(mean_shift)), "mean_shift": mean_shift,
        "matched_shift": float(state.forecast(cue) - legacy.BASE),
    }


def dev_inputs(rows, start, count, regime):
    by_id = {r["id"]: r for r in rows}
    records, histories = [], []
    for pair_id in range(start, start + count):
        for member in range(2):
            fid = legacy.opaque(f"cu/{regime}/{pair_id}/{member}/return")
            row = by_id[fid]
            records.append(dict(regime=regime, pair_id=pair_id, member=member, forecast_id=fid,
                                **rule_components(row)))
            histories.append(row)
    return records, histories


def outcomes(labels):
    ends = {"first_ABA": "y_aba", "first_ABC": "y_abc"}
    values = defaultdict(dict)
    for lab in labels:
        if lab["endpoint"] in ends:
            key = ends[lab["endpoint"]]
            pair = values[lab["forecast_id"]]
            if key in pair:
                raise ValueError("Duplicate target for forecast")
            pair[key] = float(lab["y"])
    if any(len(pair) != 2 for pair in values.values()):
        raise ValueError("Incomplete paired targets")
    return dict(values)


def targets(rows, labels):
    by_id = defaultdict(dict)
    for lab in labels:
        by_id[lab["forecast_id"]][lab["endpoint"]] = lab["y"]
    values, shifts = [], []
    for row in rows:
        endpoints = by_id[row["id"]]
        if "first_ABA" in endpoints:
            values.append([endpoints["first_ABA"], endpoints["first_ABC"]])
            shifts.append(endpoints["first_ABA"] - np.mean(row["history"][-12:]))
        else:
            (target,) = endpoints.values()
            values.append([target, target])
            shifts.append(0.)
    return np.asarray(values, np.float32), np.asarray(shifts, np.float32)


def write_csv(path, rows):
    with path.open("x", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def predict_student(checkpoint, histories, device):
    v, tags, lengths, cues, mask = legacy.make_prefix_arrays(histories)
    x = legacy.features(torch.from_numpy(v).to(device), torch.from_numpy(tags).to(device))
    student = legacy.Student(stride=STRIDE).to(device)
    student.load_state_dict(torch.load(checkpoint, map_location=device, weights_only=True))
    student.eval()
    _, local, shift = legacy.infer_student_tensors(
        student, x, *[torch.from_numpy(arr).to(device) for arr in (lengths, cues, mask)]
    )
    return local, shift


def run(out, student_device):
    from chronos import Chronos2Pipeline
    from transformers import TrainerCallback, set_seed

    blocked = legacy.install_guard()
    versions = {name: metadata.version(name) for name in (*PINS, "torch", "numpy", "accelerate")}
    for name, version in PINS.items():
        if versions[name] != version:
            raise RuntimeError(f"Expected {name}=={version}, found {versions[name]}")
    if not torch.cuda.is_available():
        raise RuntimeError("This pilot requires a CUDA teacher")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise FileExistsError(f"Pilot requires an empty output directory: {out}")
    started = time.perf_counter()
    source = Path(__file__).resolve()
    spec = {
        "role": "source development pilot", "started_utc": datetime.now(timezone.utc).isoformat(),
        "blocks_start_count": BLOCKS, "teacher_seed": TEACHER_SEED, "teacher_steps": TEACHER_STEPS,
        "teacher_batch_size": 64, "teacher_lr": 1e-4, "student_seeds": SEEDS,
        "student_epochs": EPOCHS, "student_batch_size": 128, "student_stride": STRIDE,
        "student_device": student_device, "teacher_device": "cuda", "packages": versions,
        "python": platform.python_version(), "gpu": torch.cuda.get_device_name(),
        "compute_capability": torch.cuda.get_device_capability(), "torch_cuda": torch.version.cuda,
        "chronos_revision": legacy.CHRONOS_REV, "chronos_repository": legacy.CHRONOS_REPO,
        "runner_sha256": legacy.digest(source), "generator_sha256": legacy.digest(Path(legacy.__file__)),
        "direct_control": "ABA target minus prefix mean over last 12 at return; same loss weights, "
                          "teacher-free local auxiliary target = mean of last 12 at every prefix.",
    }
    legacy.write_json(out / "spec.json", spec)
    lineage = []
    train, train_labels, dev, dev_labels, components = [], [], [], [], []
    for split, regimes in BLOCKS.items():
        for regime, (start, count) in regimes.items():
            rows, labels = legacy.build_split(start, count, regime)
            for pair_id in range(start, start + count):
                lineage.append(dict(split=split, regime=regime, pair_id=pair_id))
            if split == "train":
                train.extend(rows)
                train_labels.extend(labels)
            else:
                records, histories = dev_inputs(rows, start, count, regime)
                components.extend(records)
                dev.extend(histories)
                dev_labels.extend(labels)
    if len({r["pair_id"] for r in lineage}) != len(lineage):
        raise RuntimeError("Base seed reuse across blocks")
    write_csv(out / "lineage.csv", lineage)
    set_seed(TEACHER_SEED)
    torch.cuda.reset_peak_memory_stats()
    pipe = Chronos2Pipeline.from_pretrained(legacy.CHRONOS_REPO, revision=legacy.CHRONOS_REV,
                                            device_map="cuda", dtype=torch.float32)
    pipe.model.eval()
    trainer_config = {}

    class CaptureTrainer(TrainerCallback):
        def on_train_begin(self, args, state, control, **kwargs):
            for key in ("seed", "data_seed", "fp16", "bf16", "tf32", "per_device_train_batch_size",
                        "gradient_accumulation_steps", "max_steps", "learning_rate"):
                trainer_config[key] = getattr(args, key)

    fit = partial(pipe.fit, seed=TEACHER_SEED, data_seed=TEACHER_SEED, fp16=False, bf16=False,
                  callbacks=[CaptureTrainer()])
    print(f"Training one shared teacher on {len(train_labels)} mixed-source labels", flush=True)
    teacher, fit_seconds, _ = legacy.finetune_chronos_lora(
        SimpleNamespace(fit=fit), train, train_labels, out / "teacher", TEACHER_STEPS, batch_size=64)
    legacy.write_json(out / "teacher_config.json", trainer_config)
    print(f"Teacher fit finished after {fit_seconds:.1f}s; generating train targets", flush=True)
    teacher_start = time.perf_counter()
    train_long, train_recent = legacy.chronos_predict_split(teacher, train, batch_size=64)
    dev_long, dev_recent = legacy.chronos_predict_split(teacher, dev, batch_size=64)
    teacher_pred_seconds = time.perf_counter() - teacher_start
    write_csv(out / "teacher_dev.csv", [
        dict(forecast_id=row["id"], teacher_long=dev_long[row["id"]], teacher_recent=dev_recent[row["id"]])
        for row in dev])
    peak_teacher = torch.cuda.max_memory_allocated()
    del teacher, fit, pipe
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()

    v, tags, lengths, cues, mask = legacy.make_prefix_arrays(train)
    y, direct_shift = targets(train, train_labels)
    local_proxy = np.asarray([np.mean(r["history"][-12:]) for r in train], np.float32)
    bundle = out / "training.npz"
    np.savez_compressed(
        bundle, forecast_id=np.asarray([r["id"] for r in train]), v=v, tags=tags, lengths=lengths, cues=cues,
        bmask=mask, y=y, kd_long=np.asarray([train_long[r["id"]] for r in train], np.float32),
        kd_recent=np.asarray([train_recent[r["id"]] for r in train], np.float32),
        direct_long=local_proxy + direct_shift, direct_recent=local_proxy,
    )
    all_predictions, train_seconds = [], {}
    for seed in SEEDS:
        predictions = [dict(**row, student_seed=seed) for row in components]
        for name in ("kd", "direct"):
            print(f"Training {name} student seed {seed}", flush=True)
            checkpoint = out / "students" / f"{name}-{seed}.pt"
            before = time.perf_counter()
            legacy._worker_train_one((str(checkpoint), str(bundle), seed, STRIDE, "decoupled",
                                      f"{name}_long", f"{name}_recent", student_device, EPOCHS))
            train_seconds[checkpoint.stem] = time.perf_counter() - before
            local, shift = predict_student(checkpoint, dev, student_device)
            for row, local_value, shift_value in zip(predictions, local, shift, strict=True):
                row[f"{name}_local"], row[f"{name}_shift"] = float(local_value), float(shift_value)
        all_predictions.extend(predictions)
    pred_path = out / "forecast_components.csv"
    write_csv(pred_path, all_predictions)
    predictions_hash = legacy.digest(pred_path)
    gold = outcomes(dev_labels)
    if set(gold) != {r["forecast_id"] for r in all_predictions}:
        raise RuntimeError("Forecast ID and paired outcome mismatch")
    write_csv(out / "outcomes.csv", [dict(forecast_id=fid, **gold[fid]) for fid in sorted(gold)])
    write_csv(out / "predictions.csv", [dict(**row, **gold[row["forecast_id"]]) for row in all_predictions])
    receipt = {
        "completed_utc": datetime.now(timezone.utc).isoformat(), "elapsed_seconds": time.perf_counter() - started,
        "teacher_fit_seconds": fit_seconds, "teacher_predict_seconds": teacher_pred_seconds,
        "teacher_peak_gpu_bytes": peak_teacher, "student_peak_gpu_bytes": torch.cuda.max_memory_allocated(),
        "student_fit_seconds": train_seconds, "unique_dev_returns": len(components),
        "rows": len(all_predictions), "forecast_components_before_join_sha256": predictions_hash,
        "protected_path_attempts": blocked,
        "files_sha256": {p.relative_to(out).as_posix(): legacy.digest(p)
                         for p in sorted(out.rglob("*")) if p.is_file()},
    }
    legacy.write_json(out / "receipt.json", receipt)
    print(f"Completed {len(all_predictions)} seed-forecast rows in {receipt['elapsed_seconds']:.1f}s", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="fresh development-only output directory")
    parser.add_argument("--student-device", choices=["cuda", "cpu"], default="cuda")
    args = parser.parse_args()
    run(args.out, args.student_device)
