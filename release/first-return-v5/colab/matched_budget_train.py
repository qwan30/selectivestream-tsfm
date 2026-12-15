"""Fit the two predeclared KD budgets on the same source-only training stream."""
import argparse
import hashlib
import importlib.metadata as metadata
import json
import platform
import time
from datetime import datetime, timezone
from functools import partial
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import torch

import first_return_pilot as pilot
import run_colab_ultra_v1 as legacy


TRAIN_BLOCKS = {"aligned": (3110000, 320), "phase_jitter": (3120000, 320)}
ARMS = {"short": (200, 12), "long": (800, 80)}
STUDENT_SEEDS = (401, 402, 403, 404, 405)


def training_data():
    rows, labels = [], []
    for regime, (start, count) in TRAIN_BLOCKS.items():
        inputs, outcomes = legacy.build_split(start, count, regime)
        rows.extend(inputs)
        labels.extend(outcomes)
    if len(rows) != 5120 or len(labels) != 6400 or len({r["id"] for r in rows}) != len(rows):
        raise ValueError("Expected 640 opposite-sign training pairs, 5,120 origins and 6,400 labels")
    return rows, labels


def data_digest(rows, labels):
    digest = hashlib.sha256()
    for row in (*rows, *labels):
        digest.update(json.dumps(row, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())
        digest.update(b"\n")
    return digest.hexdigest()


def fit_arm(folder, rows, labels, shared_arrays, steps, epochs):
    from chronos import Chronos2Pipeline
    from transformers import TrainerCallback, set_seed

    set_seed(pilot.TEACHER_SEED)
    torch.cuda.reset_peak_memory_stats()
    pipe = Chronos2Pipeline.from_pretrained(legacy.CHRONOS_REPO, revision=legacy.CHRONOS_REV,
                                            device_map="cuda", dtype=torch.float32)
    pipe.model.eval()
    trainer = {}

    class CaptureConfig(TrainerCallback):
        def on_train_begin(self, args, state, control, model, **kwargs):
            for name in ("seed", "data_seed", "max_steps", "learning_rate", "lr_scheduler_type", "fp16",
                         "bf16", "tf32", "per_device_train_batch_size", "gradient_accumulation_steps"):
                trainer[name] = getattr(args, name)
            initial = hashlib.sha256()
            for name, param in sorted(model.named_parameters(), key=lambda item: item[0]):
                if param.requires_grad:
                    initial.update(name.encode())
                    initial.update(param.detach().cpu().contiguous().numpy().tobytes())
            trainer["adapter_initial_sha256"] = initial.hexdigest()

        def on_train_end(self, args, state, control, **kwargs):
            trainer["actual_steps"] = state.global_step

    fit = partial(pipe.fit, seed=pilot.TEACHER_SEED, data_seed=pilot.TEACHER_SEED, fp16=False, bf16=False,
                  callbacks=[CaptureConfig()])
    teacher, fit_seconds, samples = legacy.finetune_chronos_lora(
        SimpleNamespace(fit=fit), rows, labels, folder / "teacher", steps, batch_size=64)
    if trainer["actual_steps"] != steps or samples != len(labels):
        raise RuntimeError("Teacher did not complete the requested training budget")
    before = time.perf_counter()
    long_targets, recent_targets = legacy.chronos_predict_split(teacher, rows, batch_size=64)
    distill_seconds = time.perf_counter() - before
    teacher_peak = torch.cuda.max_memory_allocated()
    del teacher, fit, pipe
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    bundle = folder / "training.npz"
    np.savez_compressed(bundle, **shared_arrays,
                        kd_long=np.asarray([long_targets[r["id"]] for r in rows], np.float32),
                        kd_recent=np.asarray([recent_targets[r["id"]] for r in rows], np.float32))
    student_seconds = {}
    for seed in STUDENT_SEEDS:
        print(f"{folder.name}: KD seed {seed}, {epochs} epochs", flush=True)
        before = time.perf_counter()
        checkpoint = folder / "students" / f"kd-{seed}.pt"
        legacy._worker_train_one((str(checkpoint), str(bundle), seed, pilot.STRIDE, "decoupled",
                                  "kd_long", "kd_recent", "cuda", epochs))
        student_seconds[str(seed)] = time.perf_counter() - before
    return {"teacher": trainer, "teacher_fit_seconds": fit_seconds, "teacher_targets_seconds": distill_seconds,
            "teacher_peak_gpu_bytes": teacher_peak, "student_peak_gpu_bytes": torch.cuda.max_memory_allocated(),
            "student_epochs": epochs, "student_fit_seconds": student_seconds, "train_rows_sha256": data_digest(rows, labels)}


def run(out):
    blocked = legacy.install_guard()
    versions = {name: metadata.version(name) for name in (*pilot.PINS, "torch", "numpy", "accelerate")}
    if any(versions[name] != value for name, value in pilot.PINS.items()):
        raise RuntimeError(f"Unexpected training packages: {versions}")
    if not torch.cuda.is_available():
        raise RuntimeError("Colab training requires a CUDA GPU")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise FileExistsError(f"Output directory must be empty: {out}")
    started = time.perf_counter()
    torch.set_num_threads(1)
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    rows, labels = training_data()
    fingerprint = data_digest(rows, labels)
    pilot.write_csv(out / "train_lineage.csv", [
        {"split": "train", "regime": regime, "pair_id": pair}
        for regime, (start, count) in TRAIN_BLOCKS.items() for pair in range(start, start + count)])
    v, tags, lengths, cues, mask = legacy.make_prefix_arrays(rows)
    y, _ = pilot.targets(rows, labels)
    shared = dict(forecast_id=np.asarray([r["id"] for r in rows]), v=v, tags=tags, lengths=lengths,
                  cues=cues, bmask=mask, y=y)
    source = [Path(__file__), Path(pilot.__file__), Path(legacy.__file__)]
    legacy.write_json(out / "spec.json", {
        "started_utc": datetime.now(timezone.utc).isoformat(), "training_pairs": 640,
        "blocks_start_count": TRAIN_BLOCKS, "student_seeds": STUDENT_SEEDS, "teacher_seed": pilot.TEACHER_SEED,
        "budgets_steps_epochs": ARMS, "student_stride": pilot.STRIDE, "student_batch": 128,
        "train_rows_sha256": fingerprint, "chronos_revision": legacy.CHRONOS_REV, "model_id": legacy.CHRONOS_REPO,
        "packages": versions, "python": platform.python_version(), "gpu": torch.cuda.get_device_name(),
        "cuda": torch.version.cuda, "capability": torch.cuda.get_device_capability(), "student_precision": "float32",
        "source_sha256": {p.name: legacy.digest(p) for p in source}})
    arms = {}
    for name, (steps, epochs) in ARMS.items():
        folder = out / name
        folder.mkdir()
        print(f"{name}: start teacher fit over {len(labels)} labels, {steps} steps", flush=True)
        arms[name] = fit_arm(folder, rows, labels, shared, steps, epochs)
        legacy.write_json(folder / "fit.json", arms[name])
    for arm in arms.values():
        if arm["train_rows_sha256"] != fingerprint:
            raise RuntimeError("Training inputs changed during fitting")
    for field in ("adapter_initial_sha256", "per_device_train_batch_size", "gradient_accumulation_steps"):
        if arms["short"]["teacher"][field] != arms["long"]["teacher"][field]:
            raise RuntimeError(f"Paired teacher setup mismatch: {field}")
    if blocked:
        raise RuntimeError("Training attempted to access a protected path")
    for name in ARMS:
        if not list((out / name / "teacher").rglob("adapter_model.safetensors")):
            raise RuntimeError(f"Missing {name} teacher adapter")
    legacy.write_json(out / "receipt.json", {
        "completed_utc": datetime.now(timezone.utc).isoformat(), "elapsed_seconds": time.perf_counter()-started,
        "train_rows_sha256": fingerprint, "arms": arms, "protected_path_attempts": blocked,
        "files_sha256": {p.relative_to(out).as_posix(): legacy.digest(p)
                         for p in sorted(out.rglob("*")) if p.is_file()}})
    print(f"Both arms complete; training receipt written to {out}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path, help="fresh training-artifact directory")
    run(parser.parse_args().out)
