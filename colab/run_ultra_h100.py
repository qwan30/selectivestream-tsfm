"""Self-contained Google AI Ultra H100 runner:
1. `tirex`: Pinned TiRex-2-Zeroshot GIFT-Eval Bitbrains fastStorage/H/short (batch_size=512).
2. `lora_distill`: Causal LoRA fine-tuning of Chronos-2 + 10-seed Decoupled-Shift-GRU
   distillation (STRIDE=12 and STRIDE=4, matched 6,439 params / 196 state bytes) on
   strictly disjoint seeds (train 510000..510639, cal 520000..520191, eval 610000..611023).
"""

import argparse
import csv
import hashlib
import importlib.metadata as metadata
import json
import math
import os
import platform
import random
import struct
import subprocess
import sys
import time
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import fmean, stdev

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

CHRONOS_REPO = "amazon/chronos-2"
CHRONOS_REV = "29ec3766d36d6f73f0696f85560a422f50e8498c"
CHRONOS_WEIGHT_SHA = "ddcda3c7508bf2528087723e98a20707cc04b7f370ae275a9fd88078ddba4f42"

TIREX_MODEL = "TiRex-2-Zeroshot"
GIFT_CONFIG = "bitbrains_fast_storage/H/short"
GIFT_ORIGINS = (625, 673)
GIFT_HORIZON = 48
TIREX_REPO_URL = "https://github.com/NX-AI/tirex-2.git"
TIREX_REPO_REV = "2148b8921dad1f11e98be47fffb501bff13cb6c6"
TIREX_WEIGHTS_REPO = "NX-AI/TiRex-2-gifteval-zs"
TIREX_WEIGHTS_REV = "c94872d1c8caacbe7755cbfa01bc5c4c5c5ddb7f"
GIFT_DATASET_REV = "30841734ac5cfddbd0c3bad6d09d2b6b32becbb0"
GIFT_RESULTS_REV = "1b520f911c24e3f45d990a6dc966fadab2ba475b"
EXPECTED_ARROW_SHA = "e8dfb7ba774a767e6b5d97ac4a1522d5367de6601f584adabf4877dca395b75e"

HIDDEN, CENTER, SCALE, BASE = 24, 8.0, 4.0, 8.0
MAX_HIST_LEN = 207
PADDED_TOTAL_LEN = 208
REGIMES = ("aligned", "phase_jitter")
ENDS = ("first_ABA", "first_ABC")
ALL_ENDS = ("during_B", "first_ABA", "first_ABC", "after_A3", "after_C3")
FULL_RANGES = {"train": (510000, 640), "cal": (520000, 192), "eval": (610000, 1024)}
SMOKE_RANGES = {"train": (510000, 4), "cal": (520000, 4), "eval": (610000, 8)}
RESERVED_PRIOR = (11000, 411024)
SCALE_GRID = [round(i / 40, 5) for i in range(1, 81)]
FIXED_LOOKUP_BETA = 0.10


def install_guard():
    blocked = []

    def check(event, args):
        if event in {"open", "os.listdir", "os.scandir"} and args and isinstance(args[0], (str, bytes, os.PathLike)):
            parts = os.fsdecode(args[0]).replace("\\", "/").lower().split("/")
            if any(s in {"golden", "sealed_heldout", "calibration", "calibration_val"} for s in parts):
                blocked.append(str(args[0]))
                raise PermissionError(f"Blocked protected path: {args[0]}")

    sys.addaudithook(check)
    return blocked


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, allow_nan=False)
        f.write("\n")


def download(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return
    tmp = dest.with_suffix(dest.suffix + ".part")
    urllib.request.urlretrieve(url, tmp)
    tmp.replace(dest)


def wave(amp: float, i: int) -> float:
    return amp * (1.0 + math.cos(math.tau * i / 12.0)) / 2.0


def opaque(label: str) -> str:
    return hashlib.sha256(label.encode()).hexdigest()[:24]


BASIS = tuple(wave(1.0, i) for i in range(48))
NORMALIZER = sum(w * w for w in BASIS)
LOOKUP_LAYOUT = struct.Struct("<dddii")


class LookupState:
    __slots__ = ("numerators", "last", "count", "last_tag")

    def __init__(self):
        self.numerators = [0.0, 0.0]
        self.last = 0.0
        self.count = 0
        self.last_tag = 0

    def observe(self, value: float, tag: int) -> None:
        if self.count < 96:
            if tag not in (1, 2):
                raise ValueError("Expected labeled regime in first 96 steps")
            self.numerators[tag - 1] += (value - BASE) * BASIS[self.count % 48]
            self.count += 1
        self.last, self.last_tag = value, tag

    def forecast(self, next_tag: int) -> float:
        if self.last_tag == 0 and next_tag in (1, 2):
            return BASE + self.numerators[next_tag - 1] / NORMALIZER
        return self.last


def features(y: torch.Tensor, tag: torch.Tensor) -> torch.Tensor:
    return torch.stack([(y - CENTER) / SCALE, (tag == 1).to(y.dtype), (tag == 2).to(y.dtype)], dim=-1)


class Student(nn.Module):
    def __init__(self, stride: int = 12):
        super().__init__()
        self.stride = stride
        self.fast = nn.GRU(3, HIDDEN, batch_first=True)
        self.slow = nn.GRU(HIDDEN, HIDDEN, batch_first=True)
        with torch.no_grad():
            self.slow.bias_ih_l0[HIDDEN : 2 * HIDDEN].fill_(2.0)
        self.fast_head = nn.Linear(HIDDEN + 2, 1)
        self.memory_head = nn.Sequential(nn.Linear(HIDDEN + 2, HIDDEN), nn.Tanh(), nn.Linear(HIDDEN, 1))
        self.gate = nn.Linear(2 * HIDDEN + 2, 1)

    def encode(self, x: torch.Tensor, length: torch.Tensor):
        sequence, _ = self.fast(x)
        ticks = sequence[:, self.stride - 1 :: self.stride]
        slow = x.new_zeros(len(x), 1, HIDDEN)
        if ticks.shape[1]:
            outputs, _ = self.slow(ticks.contiguous())
            slow = torch.cat((slow, outputs), dim=1)
        idx = torch.arange(len(x), device=x.device)
        return sequence[idx, length - 1], slow[idx, length // self.stride]

    def read(self, fast: torch.Tensor, slow: torch.Tensor, next_tag: torch.Tensor):
        cue = torch.stack((next_tag == 1, next_tag == 2), dim=-1).to(fast.dtype)
        gate = self.gate(torch.cat((fast, slow, cue), dim=-1)).squeeze(-1)
        local = self.fast_head(torch.cat((fast, cue), dim=-1)).squeeze(-1)
        memory = self.memory_head(torch.cat((slow, cue), dim=-1)).squeeze(-1)
        return CENTER + SCALE * (local + gate.sigmoid() * memory), gate

    def initial(self):
        w = self.fast.weight_ih_l0
        return (w.new_zeros(1, 1, HIDDEN), w.new_zeros(1, 1, HIDDEN), 0)

    def step(self, observation: torch.Tensor, state):
        fast, slow, phase = state
        _, fast = self.fast(observation.reshape(1, 1, 3), fast)
        phase = (phase + 1) % self.stride
        if phase == 0:
            _, slow = self.slow(fast.transpose(0, 1), slow)
        return fast, slow, phase


def run_tirex_stage(out_dir: Path, cache_dir: Path, device: str, batch_size: int = 512):
    import pandas as pd
    import pyarrow.ipc as ipc
    from gluonts.dataset.split import split
    from gluonts.ev.metrics import MASE
    from gluonts.model import evaluate_forecasts
    from gluonts.model.forecast import QuantileForecast

    os.environ.setdefault("TORCH_COMPILE_DISABLE", "1")
    arrow = cache_dir / "bitbrains_fast_storage_H.arrow"
    download(
        f"https://huggingface.co/datasets/Salesforce/GiftEval/resolve/{GIFT_DATASET_REV}/bitbrains_fast_storage/H/data-00000-of-00001.arrow",
        arrow,
    )
    if digest(arrow) != EXPECTED_ARROW_SHA:
        raise ValueError("Bitbrains arrow SHA-256 mismatch")
    weights = cache_dir / "tirex2_gifteval_zs"
    for fn in ("config.json", "model.safetensors"):
        download(f"https://huggingface.co/{TIREX_WEIGHTS_REPO}/resolve/{TIREX_WEIGHTS_REV}/{fn}", weights / fn)
    ref_csv = cache_dir / "TiRex-2-Zeroshot.csv"
    download(
        f"https://raw.githubusercontent.com/SalesforceAIResearch/gift-eval/{GIFT_RESULTS_REV}/results/TiRex-2-Zeroshot/all_results.csv",
        ref_csv,
    )
    repo_dir = cache_dir / "tirex-2"
    if not (repo_dir / ".git").exists():
        subprocess.run(["git", "clone", TIREX_REPO_URL, str(repo_dir)], check=True)
    subprocess.run(["git", "-C", str(repo_dir), "checkout", "--detach", TIREX_REPO_REV], check=True)
    if str(repo_dir / "src") not in sys.path:
        sys.path.insert(0, str(repo_dir / "src"))
    from tirex2 import load_model

    tbl = ipc.open_stream(str(arrow)).read_all()
    ids = np.asarray(tbl["item_id"].to_pylist())
    target = np.asarray(tbl["target"].to_pylist(), dtype=np.float32)
    cov = np.asarray(tbl["past_feat_dynamic_real"].to_pylist(), dtype=np.float32)
    periods = [pd.Period(str(s), freq="h") for s in tbl["start"].to_pylist()]
    keys = [(k, i, ch) for i in range(len(target)) for ch in range(2) for k in range(len(GIFT_ORIGINS))]
    entries = [
        {
            "target": target[i, ch, : GIFT_ORIGINS[k]].copy(),
            "past_feat_dynamic_real": cov[i, :, : GIFT_ORIGINS[k]].copy(),
            "item_id": f"{ids[i]}_dim{ch}",
            "start": periods[i],
        }
        for k, i, ch in keys
    ]
    torch.manual_seed(101)
    if device == "cuda":
        torch.cuda.reset_peak_memory_stats()
    t0 = time.perf_counter()
    model = load_model(weights, device=device, cuda_graphs=False)
    pred = np.full((2, 1250, 2, GIFT_HORIZON), np.nan, dtype=np.float32)
    offset = 0
    for batch in model.forecast_gluon(entries, prediction_length=GIFT_HORIZON, output_type="gluonts", batch_size=batch_size, yield_per_batch=True):
        for fc in batch:
            k, i, ch = keys[offset]
            pred[k, i, ch] = fc.quantile(0.5)
            offset += 1
    if device == "cuda":
        torch.cuda.synchronize()
    elapsed = time.perf_counter() - t0
    if offset != len(keys) or not np.isfinite(pred).all():
        raise ValueError("Incomplete TiRex-2 predictions")

    gdir = out_dir / "gift"
    gdir.mkdir(parents=True, exist_ok=True)
    npz_path = gdir / f"{TIREX_MODEL}.npz"
    np.savez_compressed(npz_path, ids=ids, origins=np.asarray(GIFT_ORIGINS), median=pred)
    pkgs = {}
    for p in ("torch", "numpy", "pyarrow", "transformers", "chronos-forecasting", "gluonts", "pandas", "narwhals"):
        try:
            pkgs[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            pkgs[p] = None
    run = dict(
        model=TIREX_MODEL,
        config=GIFT_CONFIG,
        python=platform.python_version(),
        platform=platform.platform(),
        device=device,
        hardware=torch.cuda.get_device_name() if device == "cuda" else platform.processor(),
        peak_allocated_gpu_bytes=torch.cuda.max_memory_allocated() if device == "cuda" else None,
        elapsed_seconds_load_and_inference=elapsed,
        origins=list(GIFT_ORIGINS),
        batch_size=batch_size,
        prediction_sha256=digest(npz_path),
        arrow_sha256=digest(arrow),
        runner_sha256=digest(Path(__file__)),
        checkpoint={f: digest(weights / f) for f in ("config.json", "model.safetensors")},
        packages=pkgs,
    )
    write_json(gdir / f"{TIREX_MODEL}.run.json", run)

    by_origin = []
    for k, origin in enumerate(GIFT_ORIGINS):
        hist = target[:, :, :origin].astype(np.float64)
        scale = np.ma.masked_invalid(np.abs(hist[:, :, 24:] - hist[:, :, :-24])).mean(axis=2, keepdims=True).filled(np.nan)
        tr = target[:, :, origin : origin + GIFT_HORIZON].astype(np.float64)
        elig = np.isfinite(tr) & np.isfinite(scale) & (scale > 0)
        err = np.divide(np.abs(tr - pred[k]), scale, where=elig, out=np.zeros_like(tr))
        by_origin.append(dict(origin=origin, offered=int(tr.size), eligible=int(elig.sum()), finite_truth=int(np.isfinite(tr).sum()), scaled_error_sum=float(err.sum()), mase=float(err.sum() / elig.sum())))
    mase = sum(r["scaled_error_sum"] for r in by_origin) / sum(r["eligible"] for r in by_origin)

    ev_entries, ev_fc = [], []
    for i, item_id in enumerate(ids):
        for ch in (0, 1):
            ev_entries.append({"item_id": f"{item_id}_dim{ch}", "start": periods[i], "target": target[i, ch]})
            for k, origin in enumerate(GIFT_ORIGINS):
                ev_fc.append(QuantileForecast(forecast_arrays=pred[k, i, ch][None], start_date=periods[i] + origin, forecast_keys=["0.5"]))
    _, tmpl = split(ev_entries, offset=-2 * GIFT_HORIZON)
    official = evaluate_forecasts(ev_fc, test_data=tmpl.generate_instances(prediction_length=GIFT_HORIZON, windows=2, distance=GIFT_HORIZON), metrics=[MASE()], axis=None, batch_size=1024, mask_invalid_label=True, allow_nan_forecast=False, seasonality=24)
    official_mase = float(official["MASE[0.5]"].iloc[0])
    with ref_csv.open(encoding="utf-8") as f:
        [ref_row] = [r for r in csv.DictReader(f) if r["dataset"] == GIFT_CONFIG]
    pub_mase = float(ref_row["eval_metrics/MASE[0.5]"])
    if abs(mase - official_mase) > 1e-5 or sum(r["eligible"] for r in by_origin) != 228002:
        raise ValueError(f"Scorer disagreement: {mase} vs {official_mase}")
    scores = dict(model=TIREX_MODEL, official_gluonts_mase=official_mase, published_mase=pub_mase, signed_difference=official_mase - pub_mase, independent_float64_mase=mase, offered=int(pred.size), eligible_scored=228002, by_origin=by_origin, prediction_sha256=digest(npz_path), public_reference_sha256=digest(ref_csv))
    write_json(gdir / f"{TIREX_MODEL}.scores.json", scores)
    print(f"[TiRex-2] MASE={official_mase:.6f} (diff={official_mase - pub_mase:+.2e}) in {elapsed:.1f}s", flush=True)


def build_split(start: int, count: int, regime: str):
    inputs, labels = {}, []
    for seed in range(start, start + count):
        rng = random.Random(seed)
        phi_rng = random.Random(seed + 10_000_000)
        group = f"two-{seed}"
        order = rng.sample([1, 2], 2)
        recall = rng.choice(order)
        b = [round(BASE + rng.gauss(0, 0.25), 6) for _ in range(rng.choice([60, 84, 108]))]
        signs = {k: rng.choice([-1, 1]) for k in order}
        new = rng.uniform(-6, 6)
        phis = {k: 0 if regime == "aligned" else phi_rng.randrange(12) for k in order}
        for member in range(2):
            amps = {k: (1 - 2 * member) * signs[k] * rng.uniform(2, 6) for k in order}
            past = [round(BASE + wave(amps[k], i + phis[k]) + rng.gauss(0, 0.15), 6) for k in order for i in range(48)]
            tags = [k for k in order for _ in range(48)]
            noise = rng.gauss(0, 0.15)
            ret, nov = [[round(BASE + wave(amp, i) + noise, 6) for i in range(4)] for amp in (amps[recall], new)]
            for end, hist, ids, ftag, y in [
                ("during_B", b[:-1], [0] * (len(b) - 1), 0, b[-1]),
                ("first_ABA", b, [0] * len(b), recall, ret[0]),
                ("first_ABC", b, [0] * len(b), recall, nov[0]),
                ("after_A3", b + ret[:3], [0] * len(b) + [recall] * 3, recall, ret[3]),
                ("after_C3", b + nov[:3], [0] * len(b) + [recall] * 3, recall, nov[3]),
            ]:
                origin = "return" if end.startswith("first") else end
                fid = opaque(f"u/{regime}/{seed}/{member}/{origin}")
                inputs[fid] = {"id": fid, "history": past + hist, "tags": tags + ids, "next_tag": ftag}
                labels.append({"id": opaque(f"ul/{regime}/{seed}/{member}/{end}"), "group": group, "endpoint": end, "y": y, "forecast_id": fid})
    rows = sorted(inputs.values(), key=lambda r: r["id"])
    return rows, sorted(labels, key=lambda r: r["id"])


def chronos_predict_split(pipe, rows: list[dict], batch_size: int = 64):
    def make_item(r, w):
        t = np.asarray(r["tags"][-w:])
        return {
            "target": np.asarray(r["history"][-w:], np.float32),
            "past_covariates": {f"key{k}": (t == k).astype(np.float32) for k in (1, 2)},
            "future_covariates": {f"key{k}": np.array([r["next_tag"] == k], np.float32) for k in (1, 2)},
        }

    long_map, rec_map = {}, {}
    with torch.inference_mode():
        for i in range(0, len(rows), batch_size):
            chunk = rows[i : i + batch_size]
            for w, dst in ((8192, long_map), (48, rec_map)):
                q, _ = pipe.predict_quantiles([make_item(r, w) for r in chunk], prediction_length=1, quantile_levels=[0.5], batch_size=2 * len(chunk), cross_learning=False)
                for r, val in zip(chunk, q, strict=True):
                    dst[r["id"]] = float(val.item())
    return long_map, rec_map


def finetune_chronos_lora(zs_pipe, rows: list[dict], labels: list[dict], out_dir: Path, num_steps: int, batch_size: int = 128):
    from chronos.chronos2.preprocess import from_list_of_dicts
    from peft import PeftModel

    by_id = {r["id"]: r for r in rows}
    lora_dicts = []
    for lab in labels:
        r = by_id[lab["forecast_id"]]
        h = np.asarray(r["history"], dtype=np.float32)
        t = np.asarray(r["tags"], dtype=np.int64)
        pad = MAX_HIST_LEN - len(h)
        if pad < 0:
            raise ValueError("History exceeds MAX_HIST_LEN=207")
        tgt = np.full(PADDED_TOTAL_LEN, np.nan, dtype=np.float32)
        tgt[pad:MAX_HIST_LEN] = h
        tgt[MAX_HIST_LEN] = float(lab["y"])
        covs = {}
        for k in (1, 2):
            arr = np.zeros(PADDED_TOTAL_LEN, dtype=np.float32)
            arr[pad:MAX_HIST_LEN] = (t == k).astype(np.float32)
            arr[MAX_HIST_LEN] = float(r["next_tag"] == k)
            covs[f"key{k}"] = arr
        lora_dicts.append({"target": tgt, "past_covariates": covs})

    prepared = from_list_of_dicts(lora_dicts, prediction_length=1, known_covariates_names=["key1", "key2"])
    t0 = time.perf_counter()
    lora_pipe = None
    for bs, grad_accum in ((batch_size, 1), (max(8, batch_size // 2), 2), (max(8, batch_size // 4), 4)):
        try:
            lora_pipe = zs_pipe.fit(
                inputs=prepared,
                prediction_length=1,
                finetune_mode="lora",
                context_length=256,
                min_past=MAX_HIST_LEN,
                learning_rate=1e-4,
                num_steps=num_steps,
                batch_size=bs,
                gradient_accumulation_steps=grad_accum,
                output_dir=out_dir,
                remove_printer_callback=True,
                disable_tqdm=True,
                tf32=False,
            )
            break
        except torch.cuda.OutOfMemoryError:
            torch.cuda.empty_cache()
            if grad_accum == 4:
                raise
    if not isinstance(lora_pipe.model, PeftModel):
        raise RuntimeError("Chronos-2 fit did not return a PeftModel (peft missing?)")
    lora_pipe.model.eval()
    return lora_pipe, time.perf_counter() - t0, len(lora_dicts)


def evaluate_teacher_on_cal(long_map: dict, rec_map: dict, labels: list[dict], start: int, count: int):
    by_grp = defaultdict(lambda: defaultdict(list))
    aba_err, abc_err, shifts, amps = [], [], [], []
    for lab in labels:
        fid, y, end = lab["forecast_id"], float(lab["y"]), lab["endpoint"]
        if end == "first_ABA":
            aba_err.append(abs(y - long_map[fid]))
            by_grp[lab["group"]]["aba"].append((y, long_map[fid]))
            shifts.append(long_map[fid] - rec_map[fid])
            amps.append(y - BASE)
        elif end == "first_ABC":
            abc_err.append(abs(y - long_map[fid]))
    gaps = [sorted(v)[1][1] - sorted(v)[0][1] for v in (by_grp[f"two-{s}"]["aba"] for s in range(start, start + count))]
    return {
        "first_ABA_long_mae": fmean(aba_err),
        "first_ABC_long_mae": fmean(abc_err),
        "mean_pair_gap": fmean(gaps),
        "pair_order_accuracy": fmean(float(g > 0) for g in gaps),
        "mean_abs_shift": float(np.abs(shifts).mean()),
        "shift_signed_amplitude_corr": float(np.corrcoef(shifts, amps)[0, 1]),
    }


def make_prefix_tensors(rows: list[dict], device: str):
    lengths = [len(r["history"]) for r in rows]
    v = np.zeros((len(rows), max(lengths)), np.float32)
    tags = np.zeros_like(v)
    for i, r in enumerate(rows):
        v[i, : lengths[i]] = r["history"]
        tags[i, : lengths[i]] = r["tags"]
    x = features(torch.from_numpy(v).to(device), torch.from_numpy(tags).to(device))
    len_t = torch.tensor(lengths, device=device)
    cue_t = torch.tensor([r["next_tag"] for r in rows], device=device)
    boundary_t = torch.tensor([r["tags"][-1] == 0 and r["next_tag"] in (1, 2) for r in rows], device=device, dtype=torch.bool)
    return x, len_t, cue_t, boundary_t


def train_student(rows, labels, long_map, rec_map, seed: int, stride: int, mode: str, device: str, epochs: int):
    torch.manual_seed(seed)
    if device == "cuda":
        torch.cuda.manual_seed_all(seed)
    model = Student(stride=stride).to(device)
    n_params = sum(p.numel() for p in model.parameters())
    st = model.initial()
    s_bytes = sum(t.numel() * t.element_size() for t in st[:2]) + 4
    if n_params != 6439 or s_bytes != 196:
        raise ValueError(f"Expected 6439 params & 196 bytes, got {n_params} & {s_bytes}")

    x, len_t, cue_t, bmask_all = make_prefix_tensors(rows, device)
    lab_by_fid = defaultdict(list)
    for lab in labels:
        lab_by_fid[lab["forecast_id"]].append(float(lab["y"]))
    y = torch.tensor([[lab_by_fid[r["id"]][0], lab_by_fid[r["id"]][-1]] for r in rows], device=device, dtype=torch.float32)
    t_long = torch.tensor([long_map[r["id"]] for r in rows], device=device, dtype=torch.float32)
    t_rec = torch.tensor([rec_map[r["id"]] for r in rows], device=device, dtype=torch.float32)
    shift_tgt = t_long - t_rec
    opt = torch.optim.AdamW(model.parameters(), lr=0.003)

    for _ in range(epochs):
        for idx in torch.randperm(len(rows), device=device).split(128):
            fast, slow = model.encode(x[idx], len_t[idx])
            cue_oh = torch.stack((cue_t[idx] == 1, cue_t[idx] == 2), dim=-1).to(fast.dtype)
            local = CENTER + SCALE * model.fast_head(torch.cat((fast, cue_oh), dim=-1)).squeeze(-1)
            mem = SCALE * model.memory_head(torch.cat((slow, cue_oh), dim=-1)).squeeze(-1)
            if mode == "ordinary_kd":
                g = model.gate(torch.cat((fast, slow, cue_oh), dim=-1)).squeeze(-1)
                pred = local + g.sigmoid() * mem
                loss = (pred[:, None] - y[idx]).abs().mean() + 0.25 * (pred - t_long[idx]).abs().mean()
            else:
                g = model.gate(torch.cat((fast.detach(), slow.detach(), cue_oh), dim=-1)).squeeze(-1)
                bm = bmask_all[idx]
                l_loc = (local[:, None] - y[idx]).abs().mean() + 0.25 * (local - t_rec[idx]).abs().mean()
                l_mem = F.smooth_l1_loss(mem[bm], shift_tgt[idx][bm], beta=0.5) if bm.any() else mem.sum() * 0.0
                l_gate = 0.5 * F.binary_cross_entropy_with_logits(g, bm.float())
                loss = l_loc + l_mem + l_gate
            opt.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
    return model.eval()


@torch.inference_mode()
def infer_student(model: Student, rows: list[dict], device: str):
    x, len_t, cue_t, bmask = make_prefix_tensors(rows, device)
    fast, slow = [], []
    for idx in torch.arange(len(rows), device=device).split(256):
        a, b = model.encode(x[idx], len_t[idx])
        fast.append(a)
        slow.append(b)
    fast, slow = torch.cat(fast), torch.cat(slow)
    pred, _ = model.read(fast, slow, cue_t)
    cue_oh = torch.stack((cue_t == 1, cue_t == 2), dim=-1).to(fast.dtype)
    local = CENTER + SCALE * model.fast_head(torch.cat((fast, cue_oh), dim=-1)).squeeze(-1)
    mem = torch.where(bmask, SCALE * model.memory_head(torch.cat((slow, cue_oh), dim=-1)).squeeze(-1), 0.0)
    return pred.cpu().numpy().astype(np.float64), local.cpu().numpy().astype(np.float64), mem.cpu().numpy().astype(np.float64)


def return_pair_order(rows: list[dict], labels: list[dict], start: int, count: int):
    idx_map = {r["id"]: i for i, r in enumerate(rows)}
    groups = defaultdict(lambda: defaultdict(dict))
    for lab in labels:
        if lab["endpoint"] in ENDS:
            groups[lab["group"]][lab["endpoint"]][lab["forecast_id"]] = float(lab["y"])
    order, truth = [], {e: [] for e in ENDS}
    for s in range(start, start + count):
        g = f"two-{s}"
        pair = sorted(groups[g]["first_ABA"])
        order.extend(idx_map[k] for k in pair)
        for e in ENDS:
            truth[e].append([groups[g][e][k] for k in pair])
    return np.asarray(order, dtype=np.int64), {k: np.asarray(v, dtype=np.float64) for k, v in truth.items()}


def paired_stats(pred: np.ndarray, base: np.ndarray, y: np.ndarray, boot_idx: np.ndarray):
    loss = np.abs(pred - y)
    delta = (loss - np.abs(base - y)).mean(axis=2)
    pair = delta.mean(axis=0)
    boot = pair[boot_idx].mean(axis=1)
    by_seed = delta.mean(axis=1).tolist()
    seed_mae = loss.mean(axis=(1, 2)).tolist()
    return {
        "mae": float(loss.mean()),
        "delta": float(pair.mean()),
        "ci95": np.percentile(boot, [2.5, 97.5]).tolist(),
        "by_seed_delta": by_seed,
        "seed_mae_mean": fmean(seed_mae),
        "seed_mae_sd": stdev(seed_mae) if len(seed_mae) > 1 else 0.0,
        "seed_mae_min": min(seed_mae),
        "seed_mae_max": max(seed_mae),
        "all_seeds_negative_delta": max(by_seed) < 0.0,
    }


def select_alpha(base_ret, anchor_ret, delta_ret, truth, boot_idx):
    sweep = []
    for a in SCALE_GRID:
        p = anchor_ret + a * delta_ret
        ret = paired_stats(p, base_ret, truth["first_ABA"], boot_idx)
        nov = paired_stats(p, base_ret, truth["first_ABC"], boot_idx)
        sweep.append((a, ret["delta"], nov["ci95"][1], nov["delta"]))
    feasible = [r for r in sweep if r[2] <= 0.05]
    chosen = min(feasible, key=lambda r: (r[1], r[0]))[0] if feasible else SCALE_GRID[0]
    return chosen, sweep


def run_lora_distill_stage(out_dir: Path, ckpt_dir: Path, chronos_dir: Path | None, device: str, smoke: bool, blocked: list):
    from chronos import Chronos2Pipeline

    ranges = SMOKE_RANGES if smoke else FULL_RANGES
    seeds = (101, 102) if smoke else tuple(range(101, 111))
    num_steps = 2 if smoke else 400
    epochs = 4 if smoke else 80

    used = set(range(*RESERVED_PRIOR))
    seen = set()
    for name, (st, cnt) in ranges.items():
        sp = set(range(st, st + cnt))
        if sp.intersection(used) or sp.intersection(seen):
            raise ValueError(f"Seed overlap in {name}")
        seen.update(sp)

    # Verify streaming step() == batched encode() for both stride=12 and stride=4
    for st_val in (12, 4):
        m_chk = Student(stride=st_val).eval()
        obs = features(torch.linspace(5.0, 11.0, 27), torch.tensor([1]*12 + [0]*12 + [2]*3))
        with torch.inference_mode():
            f_b, s_b = m_chk.encode(obs.unsqueeze(0), torch.tensor([27]))
            state = m_chk.initial()
            for t in range(27):
                state = m_chk.step(obs[t], state)
            torch.testing.assert_close(f_b[0], state[0][0, 0], atol=1e-5, rtol=1e-5)
            torch.testing.assert_close(s_b[0], state[1][0, 0], atol=1e-5, rtol=1e-5)

    ldir = out_dir / "lora-h100-v1"
    if (ldir / "receipt.json").exists():
        raise FileExistsError(ldir / "receipt.json")
    ldir.mkdir(parents=True, exist_ok=True)
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    if chronos_dir is not None:
        if digest(chronos_dir / "model.safetensors") != CHRONOS_WEIGHT_SHA:
            raise ValueError("Local Chronos-2 weight SHA mismatch")
        zs_pipe = Chronos2Pipeline.from_pretrained(str(chronos_dir), device_map=device, dtype=torch.float32, local_files_only=True)
    else:
        zs_pipe = Chronos2Pipeline.from_pretrained(CHRONOS_REPO, revision=CHRONOS_REV, device_map=device, dtype=torch.float32)
    zs_pipe.model.eval()

    teacher_comp, locked_regimes, ckpt_hashes = {}, {}, {}
    prepared_cache = {}

    for regime in REGIMES:
        tr_rows, tr_labels = build_split(*ranges["train"], regime)
        cal_rows, cal_labels = build_split(*ranges["cal"], regime)

        tcache_path = ckpt_dir / regime / "teacher_cache.json"
        lora_out = ckpt_dir / regime / "chronos2_lora"
        if tcache_path.exists():
            tc_obj = json.loads(tcache_path.read_text(encoding="utf-8"))
            zs_tr_long, zs_tr_rec = tc_obj["zs_tr_long"], tc_obj["zs_tr_rec"]
            zs_cal_long, zs_cal_rec = tc_obj["zs_cal_long"], tc_obj["zs_cal_rec"]
            lo_tr_long, lo_tr_rec = tc_obj["lo_tr_long"], tc_obj["lo_tr_rec"]
            lo_cal_long, lo_cal_rec = tc_obj["lo_cal_long"], tc_obj["lo_cal_rec"]
            lora_sec, n_traj = tc_obj["lora_sec"], tc_obj["n_traj"]
        else:
            zs_tr_long, zs_tr_rec = chronos_predict_split(zs_pipe, tr_rows)
            zs_cal_long, zs_cal_rec = chronos_predict_split(zs_pipe, cal_rows)
            saved_adapter = lora_out / "finetuned-ckpt" / "adapter_model.safetensors"
            if saved_adapter.exists():
                t0_load = time.perf_counter()
                lora_pipe = Chronos2Pipeline.from_pretrained(
                    str(lora_out / "finetuned-ckpt"), device_map=device, dtype=torch.float32, local_files_only=True
                )
                lora_pipe.model.eval()
                lora_sec, n_traj = time.perf_counter() - t0_load, len(tr_labels)
            else:
                lora_pipe, lora_sec, n_traj = finetune_chronos_lora(
                    zs_pipe, tr_rows, tr_labels, lora_out, num_steps=num_steps
                )
            lo_tr_long, lo_tr_rec = chronos_predict_split(lora_pipe, tr_rows)
            lo_cal_long, lo_cal_rec = chronos_predict_split(lora_pipe, cal_rows)
            del lora_pipe
            if device == "cuda":
                torch.cuda.empty_cache()
            tmp_tc = tcache_path.with_suffix(".json.tmp")
            write_json(
                tmp_tc,
                {
                    "zs_tr_long": zs_tr_long,
                    "zs_tr_rec": zs_tr_rec,
                    "zs_cal_long": zs_cal_long,
                    "zs_cal_rec": zs_cal_rec,
                    "lo_tr_long": lo_tr_long,
                    "lo_tr_rec": lo_tr_rec,
                    "lo_cal_long": lo_cal_long,
                    "lo_cal_rec": lo_cal_rec,
                    "lora_sec": lora_sec,
                    "n_traj": n_traj,
                },
            )
            tmp_tc.replace(tcache_path)

        teacher_comp[regime] = {
            "lora_steps": num_steps,
            "lora_trajectories": n_traj,
            "lora_seconds": lora_sec,
            "cal_zeroshot": evaluate_teacher_on_cal(zs_cal_long, zs_cal_rec, cal_labels, *ranges["cal"]),
            "cal_lora": evaluate_teacher_on_cal(lo_cal_long, lo_cal_rec, cal_labels, *ranges["cal"]),
        }
        print(f"[{regime}] Teacher cal ABA MAE: ZS={teacher_comp[regime]['cal_zeroshot']['first_ABA_long_mae']:.3f} -> LoRA={teacher_comp[regime]['cal_lora']['first_ABA_long_mae']:.3f}", flush=True)

        models_regime = defaultdict(list)
        specs = [
            ("ordinary_kd_s12", 12, "ordinary_kd", zs_tr_long, zs_tr_rec),
            ("zs_decoupled_shift_s12", 12, "decoupled", zs_tr_long, zs_tr_rec),
            ("lora_decoupled_shift_s12", 12, "decoupled", lo_tr_long, lo_tr_rec),
            ("lora_decoupled_shift_s4", 4, "decoupled", lo_tr_long, lo_tr_rec),
        ]
        s_ckpt_dir = ckpt_dir / regime / "students"
        s_ckpt_dir.mkdir(parents=True, exist_ok=True)
        for name, st_val, mode, tl, trc in specs:
            done_cnt = 0
            for s in seeds:
                p = s_ckpt_dir / f"{s}_{name}.pt"
                if p.exists():
                    m = Student(stride=st_val).to(device)
                    m.load_state_dict(torch.load(p, map_location=device, weights_only=True))
                    m.eval()
                else:
                    m = train_student(tr_rows, tr_labels, tl, trc, s, st_val, mode, device, epochs)
                    p_tmp = p.with_suffix(".pt.tmp")
                    torch.save(m.state_dict(), p_tmp)
                    p_tmp.replace(p)
                ckpt_hashes[f"{regime}/students/{p.name}"] = digest(p)
                models_regime[name].append(m)
                done_cnt += 1
            print(f"[{regime}] Ready {name} ({done_cnt}/{len(seeds)} seeds)", flush=True)

        cal_ord, cal_truth = return_pair_order(cal_rows, cal_labels, *ranges["cal"])
        cal_n = ranges["cal"][1]
        boot_cal = np.random.default_rng(43121).integers(cal_n, size=(10000, cal_n), dtype=np.int32)

        cal_preds = {}
        for name, mlist in models_regime.items():
            pr, loc, mem = zip(*(infer_student(m, cal_rows, device) for m in mlist))
            cal_preds[name] = (
                np.stack(pr)[:, cal_ord].reshape(len(seeds), cal_n, 2),
                np.stack(loc)[:, cal_ord].reshape(len(seeds), cal_n, 2),
                np.stack(mem)[:, cal_ord].reshape(len(seeds), cal_n, 2),
            )

        local_ref_cal = cal_preds["lora_decoupled_shift_s12"][1]
        lk_last_c, lk_full_c = [], []
        for r in cal_rows:
            st = LookupState()
            for val, tg in zip(r["history"], r["tags"], strict=True):
                st.observe(val, tg)
            lk_last_c.append(st.last)
            lk_full_c.append(st.forecast(r["next_tag"]))
        lk_last_ret = np.broadcast_to(np.asarray(lk_last_c)[cal_ord].reshape(1, cal_n, 2), local_ref_cal.shape)
        lk_diff_ret = np.broadcast_to((np.asarray(lk_full_c) - np.asarray(lk_last_c))[cal_ord].reshape(1, cal_n, 2), local_ref_cal.shape)

        scales = {"two_slot_lookup_fixed": FIXED_LOOKUP_BETA}
        for key in ("zs_decoupled_shift_s12", "lora_decoupled_shift_s12", "lora_decoupled_shift_s4"):
            _, loc_r, mem_r = cal_preds[key]
            scales[key], _ = select_alpha(local_ref_cal, loc_r, mem_r, cal_truth, boot_cal)
        scales["two_slot_lookup_cal"], _ = select_alpha(local_ref_cal, lk_last_ret, lk_diff_ret, cal_truth, boot_cal)
        locked_regimes[regime] = {"scales": scales}
        prepared_cache[regime] = models_regime
        print(f"[{regime}] Cal-locked scales: {scales}", flush=True)

    del zs_pipe
    if device == "cuda":
        torch.cuda.empty_cache()

    write_json(ldir / "teacher_comparison.json", teacher_comp)
    lock_obj = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "smoke": smoke,
        "device": device,
        "hardware": torch.cuda.get_device_name() if device == "cuda" else "cpu",
        "ranges": {k: list(v) for k, v in ranges.items()},
        "seeds": list(seeds),
        "epochs": epochs,
        "lora_steps": num_steps,
        "parameters": 6439,
        "student_state_bytes": 196,
        "lookup_state_bytes": LOOKUP_LAYOUT.size,
        "locked_regimes": locked_regimes,
        "script_sha256": digest(Path(__file__)),
        "checkpoint_sha256": ckpt_hashes,
        "protected_path_attempts": blocked,
    }
    write_json(ldir / "lock.json", lock_obj)

    # Single-shot evaluation on eval (610000..611023)
    eval_start, eval_n = ranges["eval"]
    boot_eval = np.random.default_rng(43121).integers(eval_n, size=(10000, eval_n), dtype=np.int32)
    eval_results = {}

    for regime in REGIMES:
        ev_rows, ev_labels = build_split(eval_start, eval_n, regime)
        ev_ord, ev_truth = return_pair_order(ev_rows, ev_labels, eval_start, eval_n)
        scales = locked_regimes[regime]["scales"]
        models_regime = prepared_cache[regime]

        full_arrays, ret_arrays = {}, {}
        kd_pr, _, _ = zip(*(infer_student(m, ev_rows, device) for m in models_regime["ordinary_kd_s12"]))
        full_arrays["ordinary_kd_s12"] = np.stack(kd_pr)

        for key in ("zs_decoupled_shift_s12", "lora_decoupled_shift_s12", "lora_decoupled_shift_s4"):
            _, loc, mem = zip(*(infer_student(m, ev_rows, device) for m in models_regime[key]))
            loc_s, mem_s = np.stack(loc), np.stack(mem)
            full_arrays[key] = loc_s + scales[key] * mem_s
            if key == "lora_decoupled_shift_s12":
                full_arrays["local_only"] = loc_s

        lk_l, lk_f = [], []
        for r in ev_rows:
            st = LookupState()
            for val, tg in zip(r["history"], r["tags"], strict=True):
                st.observe(val, tg)
            lk_l.append(st.last)
            lk_f.append(st.forecast(r["next_tag"]))
        lk_l, lk_f = np.asarray(lk_l, dtype=np.float64), np.asarray(lk_f, dtype=np.float64)
        n_s = len(seeds)
        full_arrays["two_slot_lookup_fixed"] = np.broadcast_to(lk_l + FIXED_LOOKUP_BETA * (lk_f - lk_l), (n_s, len(ev_rows)))
        full_arrays["two_slot_lookup_cal"] = np.broadcast_to(lk_l + scales["two_slot_lookup_cal"] * (lk_f - lk_l), (n_s, len(ev_rows)))
        full_arrays["two_slot_lookup_full"] = np.broadcast_to(lk_f, (n_s, len(ev_rows)))

        for k, arr in full_arrays.items():
            ret_arrays[k] = arr[:, ev_ord].reshape(n_s, eval_n, 2)

        vs_local = {k: {e: paired_stats(arr, ret_arrays["local_only"], ev_truth[e], boot_eval) for e in ENDS} for k, arr in ret_arrays.items()}
        vs_kd = {k: {e: paired_stats(arr, ret_arrays["ordinary_kd_s12"], ev_truth[e], boot_eval) for e in ENDS} for k, arr in ret_arrays.items()}

        gates_vs_local = {}
        for k in ("ordinary_kd_s12", "zs_decoupled_shift_s12", "lora_decoupled_shift_s12", "lora_decoupled_shift_s4", "two_slot_lookup_fixed", "two_slot_lookup_cal"):
            a, b = vs_local[k]["first_ABA"], vs_local[k]["first_ABC"]
            gain = a["delta"] <= -0.20 and a["ci95"][1] < 0 and a["all_seeds_negative_delta"]
            margin = b["ci95"][1] <= 0.05
            gates_vs_local[k] = {"first_return_pass": gain, "novel_margin_pass": margin, "joint_pass": gain and margin}

        contrasts = {}
        for left, right in [
            ("lora_decoupled_shift_s4", "lora_decoupled_shift_s12"),
            ("lora_decoupled_shift_s4", "zs_decoupled_shift_s12"),
            ("lora_decoupled_shift_s4", "two_slot_lookup_fixed"),
            ("lora_decoupled_shift_s4", "two_slot_lookup_cal"),
            ("lora_decoupled_shift_s12", "zs_decoupled_shift_s12"),
            ("lora_decoupled_shift_s12", "two_slot_lookup_fixed"),
            ("lora_decoupled_shift_s12", "two_slot_lookup_cal"),
        ]:
            contrasts[f"{left}_minus_{right}"] = {e: paired_stats(ret_arrays[left], ret_arrays[right], ev_truth[e], boot_eval) for e in ENDS}

        idx_map = {r["id"]: i for i, r in enumerate(ev_rows)}
        end_mae = {}
        for k, arr in full_arrays.items():
            by_e = defaultdict(list)
            for lab in ev_labels:
                i = idx_map[lab["forecast_id"]]
                by_e[lab["endpoint"]].append(float(np.abs(arr[:, i] - float(lab["y"])).mean()))
            end_mae[k] = {e: fmean(by_e[e]) for e in ALL_ENDS}

        y_aba = ev_truth["first_ABA"]
        hi = (y_aba[:, 1] > y_aba[:, 0]).astype(int)
        gaps = {}
        for k, arr in ret_arrays.items():
            g = np.where(hi[None, :] == 1, arr[:, :, 1] - arr[:, :, 0], arr[:, :, 0] - arr[:, :, 1])
            gaps[k] = {"mean_gap": float(g.mean()), "order_accuracy": float((g > 0).mean())}

        eval_results[regime] = {
            "pairs": eval_n,
            "locked_scales": scales,
            "scores_vs_local_only": vs_local,
            "scores_vs_ordinary_kd_s12": vs_kd,
            "gates_vs_local_only": gates_vs_local,
            "head_to_head": contrasts,
            "all_endpoint_mae": end_mae,
            "first_ABA_pair_gaps": gaps,
        }

    result_obj = {
        "study": "lora-h100-v1",
        "smoke": smoke,
        "eval_range": list(ranges["eval"]),
        "seeds": list(seeds),
        "bootstrap": {"draws": 10000, "seed": 43121, "unit": "source pair"},
        "regimes": eval_results,
    }
    write_json(ldir / "result.json", result_obj)

    lines = ["# Ultra H100 LoRA Teacher & 10-Seed Decoupled Shift Report (`lora-h100-v1`)\n"]
    for regime in REGIMES:
        tc = teacher_comp[regime]
        lines.append(f"## Regime: `{regime}`")
        lines.append(f"- Teacher `cal` `first_ABA` MAE: Zero-Shot `{tc['cal_zeroshot']['first_ABA_long_mae']:.3f}` (gap `{tc['cal_zeroshot']['mean_pair_gap']:.3f}`) -> LoRA `{tc['cal_lora']['first_ABA_long_mae']:.3f}` (gap `{tc['cal_lora']['mean_pair_gap']:.3f}`)\n")
        lines.append("| Method | Scale | `first_ABA` MAE (SD) | $\\Delta$ vs `local_only` [95% CI] | `first_ABC` MAE | $\\Delta$ vs `local_only` [95% CI] | Pair Gap (Order) | Joint Pass |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|---|")
        er = eval_results[regime]
        for m in ("local_only", "ordinary_kd_s12", "zs_decoupled_shift_s12", "lora_decoupled_shift_s12", "lora_decoupled_shift_s4", "two_slot_lookup_fixed", "two_slot_lookup_cal"):
            sc = er["locked_scales"].get(m, 0.0 if m == "local_only" else 1.0)
            aba, abc = er["scores_vs_local_only"][m]["first_ABA"], er["scores_vs_local_only"][m]["first_ABC"]
            gp = er["first_ABA_pair_gaps"][m]
            jp = er["gates_vs_local_only"].get(m, {}).get("joint_pass", "baseline")
            lines.append(f"| `{m}` | {sc:.3f} | {aba['mae']:.3f} ({aba['seed_mae_sd']:.3f}) | {aba['delta']:+.3f} [{aba['ci95'][0]:+.3f}, {aba['ci95'][1]:+.3f}] | {abc['mae']:.3f} | {abc['delta']:+.3f} [{abc['ci95'][0]:+.3f}, {abc['ci95'][1]:+.3f}] | {gp['mean_gap']:.3f} ({gp['order_accuracy']:.1%}) | {jp} |")
        lines.append("")
    (ldir / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    receipt = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "script_sha256": digest(Path(__file__)),
        "protected_path_attempts": blocked,
        "files": {f: digest(ldir / f) for f in ("lock.json", "teacher_comparison.json", "result.json", "REPORT.md")},
        "checkpoint_dir": str(ckpt_dir),
        "checkpoint_count": len(ckpt_hashes),
    }
    write_json(ldir / "receipt.json", receipt)
    print(f"[lora_distill] Completed -> {ldir} (checkpoints={len(ckpt_hashes)} in {ckpt_dir})", flush=True)


def main():
    blocked = install_guard()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["all", "tirex", "lora_distill"])
    p.add_argument("--out", type=Path, default=Path("/content/ultra_out"))
    p.add_argument("--ckpt-dir", type=Path, default=Path("/content/checkpoints_30tb"))
    p.add_argument("--cache", type=Path, default=Path("/content/rp2_cache"))
    p.add_argument("--chronos-dir", type=Path, default=None)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu", choices=["cuda", "cpu"])
    p.add_argument("--smoke", action="store_true")
    args = p.parse_args()

    if args.stage in ("all", "tirex"):
        run_tirex_stage(args.out, args.cache, args.device)
    if args.stage in ("all", "lora_distill"):
        run_lora_distill_stage(args.out, args.ckpt_dir, args.chronos_dir, args.device, args.smoke, blocked)


if __name__ == "__main__":
    main()
