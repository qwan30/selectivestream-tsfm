"""Standalone Google Colab Cloud GPU study runner (`colab-ultra-v1`):
20-seed, 3-regime (`aligned`, `phase_jitter`, `bursty_duty`) prospective evaluation of
800-step BF16 Chronos-2 LoRA teacher + Decoupled-Shift-GRU (`STRIDE=12` & `STRIDE=4`,
6,439 params, 196 serialized state bytes) with conservative LTT calibration (`cal` 99%
upper bound <= +0.045 on `first_ABC` vs `local_only`) on strictly disjoint fresh seeds:
  train: 710000..711279 (1,280 pairs)
  cal:   720000..721023 (1,024 pairs)
  eval:  810000..812047 (2,048 pairs)
Zero local repository imports; runtime `sys.addaudithook` blocks protected study paths.
"""

import argparse
import concurrent.futures as cf
import hashlib
import importlib.metadata as metadata
import json
import math
import multiprocessing as mp
import os
import platform
import random
import struct
import sys
import time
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

HIDDEN, CENTER, SCALE, BASE = 24, 8.0, 4.0, 8.0
MAX_HIST_LEN = 207
PADDED_TOTAL_LEN = 208
REGIMES = ("aligned", "phase_jitter", "bursty_duty")
ENDS = ("first_ABA", "first_ABC")
ALL_ENDS = ("during_B", "first_ABA", "first_ABC", "after_A3", "after_C3")

FULL_RANGES = {"train": (710000, 1280), "cal": (720000, 1024), "eval": (810000, 2048)}
SMOKE_RANGES = {"train": (710000, 4), "cal": (720000, 4), "eval": (810000, 8)}
RESERVED_PRIOR = (11000, 611024)

SCALE_GRID = [round(i / 40, 5) for i in range(1, 81)]
LTT_CAL_CI99_CAP = 0.045
EVAL_NOVEL_CI95_CAP = 0.050
RETURN_GAIN_THRESHOLD = -0.20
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
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, allow_nan=False)
        f.write("\n")
    tmp.replace(path)


def wave_cos(amp: float, i: int) -> float:
    return amp * (1.0 + math.cos(math.tau * i / 12.0)) / 2.0


def wave_regime(amp: float, i: int, regime: str) -> float:
    if regime in ("aligned", "phase_jitter"):
        return wave_cos(amp, i)
    if regime == "bursty_duty":
        c = max(0.0, math.cos(math.tau * i / 12.0))
        return amp * (c * c * c * c)
    raise ValueError(f"Unknown regime: {regime}")


def opaque(label: str) -> str:
    return hashlib.sha256(label.encode()).hexdigest()[:24]


BASIS = tuple(wave_cos(1.0, i) for i in range(48))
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
            past = [
                round(BASE + wave_regime(amps[k], i + phis[k], regime) + rng.gauss(0, 0.15), 6)
                for k in order
                for i in range(48)
            ]
            tags = [k for k in order for _ in range(48)]
            noise = rng.gauss(0, 0.15)
            ret, nov = [
                [round(BASE + wave_regime(amp, i, regime) + noise, 6) for i in range(4)]
                for amp in (amps[recall], new)
            ]
            for end, hist, ids, ftag, y in [
                ("during_B", b[:-1], [0] * (len(b) - 1), 0, b[-1]),
                ("first_ABA", b, [0] * len(b), recall, ret[0]),
                ("first_ABC", b, [0] * len(b), recall, nov[0]),
                ("after_A3", b + ret[:3], [0] * len(b) + [recall] * 3, recall, ret[3]),
                ("after_C3", b + nov[:3], [0] * len(b) + [recall] * 3, recall, nov[3]),
            ]:
                origin = "return" if end.startswith("first") else end
                fid = opaque(f"cu/{regime}/{seed}/{member}/{origin}")
                inputs[fid] = {"id": fid, "history": past + hist, "tags": tags + ids, "next_tag": ftag}
                labels.append(
                    {
                        "id": opaque(f"cul/{regime}/{seed}/{member}/{end}"),
                        "group": group,
                        "endpoint": end,
                        "y": y,
                        "forecast_id": fid,
                    }
                )
    rows = sorted(inputs.values(), key=lambda r: r["id"])
    return rows, sorted(labels, key=lambda r: r["id"])


def chronos_predict_split(pipe, rows: list[dict], batch_size: int = 256):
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
                q, _ = pipe.predict_quantiles(
                    [make_item(r, w) for r in chunk],
                    prediction_length=1,
                    quantile_levels=[0.5],
                    batch_size=2 * len(chunk),
                    cross_learning=False,
                )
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
        raise RuntimeError("Chronos-2 fit did not return a PeftModel")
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


def make_prefix_arrays(rows: list[dict]):
    lengths = np.asarray([len(r["history"]) for r in rows], dtype=np.int64)
    v = np.zeros((len(rows), int(lengths.max())), np.float32)
    tags = np.zeros_like(v)
    for i, r in enumerate(rows):
        n = lengths[i]
        v[i, :n] = r["history"]
        tags[i, :n] = r["tags"]
    cues = np.asarray([r["next_tag"] for r in rows], dtype=np.int64)
    bmask = np.asarray([r["tags"][-1] == 0 and r["next_tag"] in (1, 2) for r in rows], dtype=bool)
    return v, tags, lengths, cues, bmask


def _worker_train_one(task):
    ckpt_path_str, npz_path_str, seed, stride, mode, tl_key, tr_key, device, epochs = task
    ckpt_path = Path(ckpt_path_str)
    if ckpt_path.exists():
        return str(ckpt_path), digest(ckpt_path), True

    torch.set_num_threads(1)
    with np.load(npz_path_str) as bundle:
        v = torch.from_numpy(bundle["v"]).to(device)
        tags = torch.from_numpy(bundle["tags"]).to(device)
        len_t = torch.from_numpy(bundle["lengths"]).to(device)
        cue_t = torch.from_numpy(bundle["cues"]).to(device)
        bmask_all = torch.from_numpy(bundle["bmask"]).to(device)
        y = torch.from_numpy(bundle["y"]).to(device)
        t_long = torch.from_numpy(bundle[tl_key]).to(device)
        t_rec = torch.from_numpy(bundle[tr_key]).to(device)

    x = features(v, tags)
    shift_tgt = t_long - t_rec

    torch.manual_seed(seed)
    if device == "cuda":
        torch.cuda.manual_seed_all(seed)
    model = Student(stride=stride).to(device)
    n_params = sum(p.numel() for p in model.parameters())
    st = model.initial()
    s_bytes = sum(t.numel() * t.element_size() for t in st[:2]) + 4
    if n_params != 6439 or s_bytes != 196:
        raise ValueError(f"Expected 6439 params & 196 bytes, got {n_params} & {s_bytes}")

    opt = torch.optim.AdamW(model.parameters(), lr=0.003)
    n_rows = len(x)
    for _ in range(epochs):
        for idx in torch.randperm(n_rows, device=device).split(128):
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

    model.eval()
    ckpt_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = ckpt_path.with_suffix(".pt.tmp")
    torch.save({k: val.cpu() for k, val in model.state_dict().items()}, tmp)
    tmp.replace(ckpt_path)
    return str(ckpt_path), digest(ckpt_path), False


@torch.inference_mode()
def infer_student_tensors(model: Student, x: torch.Tensor, len_t: torch.Tensor, cue_t: torch.Tensor, bmask: torch.Tensor):
    fast, slow = [], []
    for idx in torch.arange(len(x), device=x.device).split(512):
        a, b = model.encode(x[idx], len_t[idx])
        fast.append(a)
        slow.append(b)
    fast, slow = torch.cat(fast), torch.cat(slow)
    pred, _ = model.read(fast, slow, cue_t)
    cue_oh = torch.stack((cue_t == 1, cue_t == 2), dim=-1).to(fast.dtype)
    local = CENTER + SCALE * model.fast_head(torch.cat((fast, cue_oh), dim=-1)).squeeze(-1)
    mem = torch.where(bmask, SCALE * model.memory_head(torch.cat((slow, cue_oh), dim=-1)).squeeze(-1), 0.0)
    return (
        pred.cpu().numpy().astype(np.float64),
        local.cpu().numpy().astype(np.float64),
        mem.cpu().numpy().astype(np.float64),
    )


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
        "ci99_upper": float(np.percentile(boot, 99.0)),
        "by_seed_delta": by_seed,
        "seed_mae_mean": fmean(seed_mae),
        "seed_mae_sd": stdev(seed_mae) if len(seed_mae) > 1 else 0.0,
        "seed_mae_min": min(seed_mae),
        "seed_mae_max": max(seed_mae),
        "all_seeds_negative_delta": max(by_seed) < 0.0,
    }


def select_alpha_ltt(base_ret, anchor_ret, delta_ret, truth, boot_idx):
    sweep = []
    for a in SCALE_GRID:
        p = anchor_ret + a * delta_ret
        ret = paired_stats(p, base_ret, truth["first_ABA"], boot_idx)
        nov = paired_stats(p, base_ret, truth["first_ABC"], boot_idx)
        sweep.append(
            {
                "scale": a,
                "ret_delta": ret["delta"],
                "nov_delta": nov["delta"],
                "nov_ci95_upper": nov["ci95"][1],
                "nov_ci99_upper": nov["ci99_upper"],
            }
        )
    feasible = [r for r in sweep if r["nov_ci99_upper"] <= LTT_CAL_CI99_CAP]
    if feasible:
        chosen = max(feasible, key=lambda r: r["scale"])["scale"]
    else:
        chosen = SCALE_GRID[0]
    return chosen, sweep


def run_study(out_dir: Path, ckpt_dir: Path, chronos_dir: Path | None, device: str, smoke: bool, workers: int, blocked: list):
    from chronos import Chronos2Pipeline

    ranges = SMOKE_RANGES if smoke else FULL_RANGES
    seeds = tuple(range(101, 103)) if smoke else tuple(range(101, 121))
    num_steps = 2 if smoke else 800
    epochs = 4 if smoke else 80

    used = set(range(*RESERVED_PRIOR))
    seen = set()
    for name, (st, cnt) in ranges.items():
        sp = set(range(st, st + cnt))
        if sp.intersection(used) or sp.intersection(seen):
            raise ValueError(f"Seed overlap in {name}")
        seen.update(sp)

    for st_val in (12, 4):
        m_chk = Student(stride=st_val).eval()
        obs = features(torch.linspace(5.0, 11.0, 27), torch.tensor([1] * 12 + [0] * 12 + [2] * 3))
        with torch.inference_mode():
            f_b, s_b = m_chk.encode(obs.unsqueeze(0), torch.tensor([27]))
            state = m_chk.initial()
            for t in range(27):
                state = m_chk.step(obs[t], state)
            torch.testing.assert_close(f_b[0], state[0][0, 0], atol=1e-5, rtol=1e-5)
            torch.testing.assert_close(s_b[0], state[1][0, 0], atol=1e-5, rtol=1e-5)

    out_dir.mkdir(parents=True, exist_ok=True)
    if (out_dir / "receipt.json").exists():
        raise FileExistsError(out_dir / "receipt.json")
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    t0_total = time.perf_counter()
    if chronos_dir is not None:
        zs_pipe = Chronos2Pipeline.from_pretrained(str(chronos_dir), device_map=device, dtype=torch.float32, local_files_only=True)
    else:
        zs_pipe = Chronos2Pipeline.from_pretrained(CHRONOS_REPO, revision=CHRONOS_REV, device_map=device, dtype=torch.float32)
    zs_pipe.model.eval()

    teacher_comp = {}
    regime_bundles = {}
    for regime in REGIMES:
        tr_rows, tr_labels = build_split(*ranges["train"], regime)
        cal_rows, cal_labels = build_split(*ranges["cal"], regime)
        tcache = ckpt_dir / regime / "teacher_cache.json"
        lora_out = ckpt_dir / regime / "chronos2_lora"
        if tcache.exists():
            tc_obj = json.loads(tcache.read_text(encoding="utf-8"))
            zs_tr_long, zs_tr_rec = tc_obj["zs_tr_long"], tc_obj["zs_tr_rec"]
            zs_cal_long, zs_cal_rec = tc_obj["zs_cal_long"], tc_obj["zs_cal_rec"]
            lo_tr_long, lo_tr_rec = tc_obj["lo_tr_long"], tc_obj["lo_tr_rec"]
            lo_cal_long, lo_cal_rec = tc_obj["lo_cal_long"], tc_obj["lo_cal_rec"]
            lora_sec, n_traj = tc_obj["lora_sec"], tc_obj["n_traj"]
        else:
            t_zs = time.perf_counter()
            zs_tr_long, zs_tr_rec = chronos_predict_split(zs_pipe, tr_rows)
            zs_cal_long, zs_cal_rec = chronos_predict_split(zs_pipe, cal_rows)
            print(f"[{regime}] Cached ZS teacher in {time.perf_counter() - t_zs:.1f}s", flush=True)
            lora_pipe, lora_sec, n_traj = finetune_chronos_lora(zs_pipe, tr_rows, tr_labels, lora_out, num_steps=num_steps)
            lo_tr_long, lo_tr_rec = chronos_predict_split(lora_pipe, tr_rows)
            lo_cal_long, lo_cal_rec = chronos_predict_split(lora_pipe, cal_rows)
            del lora_pipe
            if device == "cuda":
                torch.cuda.empty_cache()
            write_json(
                tcache,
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

        teacher_comp[regime] = {
            "lora_steps": num_steps,
            "lora_trajectories": n_traj,
            "lora_seconds": lora_sec,
            "cal_zeroshot": evaluate_teacher_on_cal(zs_cal_long, zs_cal_rec, cal_labels, *ranges["cal"]),
            "cal_lora": evaluate_teacher_on_cal(lo_cal_long, lo_cal_rec, cal_labels, *ranges["cal"]),
        }
        print(
            f"[{regime}] Teacher cal ABA MAE: ZS={teacher_comp[regime]['cal_zeroshot']['first_ABA_long_mae']:.3f} "
            f"(r={teacher_comp[regime]['cal_zeroshot']['shift_signed_amplitude_corr']:.3f}) -> "
            f"LoRA={teacher_comp[regime]['cal_lora']['first_ABA_long_mae']:.3f} "
            f"(r={teacher_comp[regime]['cal_lora']['shift_signed_amplitude_corr']:.3f}, {lora_sec:.1f}s)",
            flush=True,
        )

        # Pack train arrays into an uncompressed .npz for fast multi-worker GPU training
        v_tr, tags_tr, len_tr, cues_tr, bmask_tr = make_prefix_arrays(tr_rows)
        lab_by_fid = defaultdict(list)
        for lab in tr_labels:
            lab_by_fid[lab["forecast_id"]].append(float(lab["y"]))
        y_tr = np.asarray([[lab_by_fid[r["id"]][0], lab_by_fid[r["id"]][-1]] for r in tr_rows], dtype=np.float32)
        npz_path = ckpt_dir / regime / "train_bundle.npz"
        np.savez(
            npz_path,
            v=v_tr,
            tags=tags_tr,
            lengths=len_tr,
            cues=cues_tr,
            bmask=bmask_tr,
            y=y_tr,
            zs_long=np.asarray([zs_tr_long[r["id"]] for r in tr_rows], dtype=np.float32),
            zs_rec=np.asarray([zs_tr_rec[r["id"]] for r in tr_rows], dtype=np.float32),
            lo_long=np.asarray([lo_tr_long[r["id"]] for r in tr_rows], dtype=np.float32),
            lo_rec=np.asarray([lo_tr_rec[r["id"]] for r in tr_rows], dtype=np.float32),
        )
        regime_bundles[regime] = (npz_path, cal_rows, cal_labels)

    del zs_pipe
    if device == "cuda":
        torch.cuda.empty_cache()

    specs = [
        ("ordinary_kd_s12", 12, "ordinary_kd", "zs_long", "zs_rec"),
        ("zs_decoupled_shift_s12", 12, "decoupled", "zs_long", "zs_rec"),
        ("lora_decoupled_shift_s12", 12, "decoupled", "lo_long", "lo_rec"),
        ("lora_decoupled_shift_s4", 4, "decoupled", "lo_long", "lo_rec"),
    ]
    tasks = []
    for regime in REGIMES:
        npz_path = regime_bundles[regime][0]
        sdir = ckpt_dir / regime / "students"
        for name, st_val, mode, tl_k, tr_k in specs:
            for s in seeds:
                tasks.append((str(sdir / f"{s}_{name}.pt"), str(npz_path), s, st_val, mode, tl_k, tr_k, device, epochs))

    print(f"Training {len(tasks)} student checkpoints across {workers} parallel GPU worker(s)...", flush=True)
    t_stu = time.perf_counter()
    ckpt_hashes = {}
    if workers <= 1:
        for i, t in enumerate(tasks, 1):
            p_str, sha, _ = _worker_train_one(t)
            rel = Path(p_str).relative_to(ckpt_dir).as_posix()
            ckpt_hashes[rel] = sha
            if i % 20 == 0 or i == len(tasks):
                print(f"  completed {i}/{len(tasks)} ({time.perf_counter() - t_stu:.1f}s)", flush=True)
    else:
        ctx = mp.get_context("spawn")
        with cf.ProcessPoolExecutor(max_workers=workers, mp_context=ctx) as ex:
            futs = [ex.submit(_worker_train_one, t) for t in tasks]
            for i, fut in enumerate(cf.as_completed(futs), 1):
                p_str, sha, _ = fut.result()
                rel = Path(p_str).relative_to(ckpt_dir).as_posix()
                ckpt_hashes[rel] = sha
                if i % 20 == 0 or i == len(tasks):
                    print(f"  completed {i}/{len(tasks)} ({time.perf_counter() - t_stu:.1f}s)", flush=True)

    # Load trained models and calibrate via LTT 99% upper bound <= +0.045 on cal
    locked_regimes = {}
    models_by_regime = {}
    cal_n = ranges["cal"][1]
    boot_cal = np.random.default_rng(43121).integers(cal_n, size=(10000, cal_n), dtype=np.int32)

    for regime in REGIMES:
        _, cal_rows, cal_labels = regime_bundles[regime]
        v_c, tags_c, len_c, cues_c, bmask_c = make_prefix_arrays(cal_rows)
        x_c = features(torch.from_numpy(v_c).to(device), torch.from_numpy(tags_c).to(device))
        len_ct = torch.from_numpy(len_c).to(device)
        cues_ct = torch.from_numpy(cues_c).to(device)
        bmask_ct = torch.from_numpy(bmask_c).to(device)

        cal_ord, cal_truth = return_pair_order(cal_rows, cal_labels, *ranges["cal"])
        sdir = ckpt_dir / regime / "students"
        models_regime = defaultdict(list)
        cal_preds = {}
        for name, st_val, _, _, _ in specs:
            for s in seeds:
                m = Student(stride=st_val).to(device)
                m.load_state_dict(torch.load(sdir / f"{s}_{name}.pt", map_location=device, weights_only=True))
                m.eval()
                models_regime[name].append(m)
            pr, loc, mem = zip(*(infer_student_tensors(m, x_c, len_ct, cues_ct, bmask_ct) for m in models_regime[name]))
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
        lk_diff_ret = np.broadcast_to(
            (np.asarray(lk_full_c) - np.asarray(lk_last_c))[cal_ord].reshape(1, cal_n, 2), local_ref_cal.shape
        )

        scales = {"two_slot_lookup_fixed": FIXED_LOOKUP_BETA}
        cal_sweeps = {}
        for key in ("zs_decoupled_shift_s12", "lora_decoupled_shift_s12", "lora_decoupled_shift_s4"):
            _, loc_r, mem_r = cal_preds[key]
            scales[key], cal_sweeps[key] = select_alpha_ltt(local_ref_cal, loc_r, mem_r, cal_truth, boot_cal)
        scales["two_slot_lookup_cal"], cal_sweeps["two_slot_lookup_cal"] = select_alpha_ltt(
            local_ref_cal, lk_last_ret, lk_diff_ret, cal_truth, boot_cal
        )
        locked_regimes[regime] = {
            "scales": scales,
            "ltt_cal_rule": f"max scale in [0.025..2.000] with cal 99% upper bootstrap CI on first_ABC vs local_only <= +{LTT_CAL_CI99_CAP}",
            "selected_cal_diagnostics": {
                k: next(r for r in sw if r["scale"] == scales[k]) for k, sw in cal_sweeps.items()
            },
        }
        models_by_regime[regime] = models_regime
        print(f"[{regime}] LTT-locked scales: {scales}", flush=True)

    write_json(out_dir / "teacher_comparison.json", teacher_comp)
    pkgs = {}
    for p in ("torch", "numpy", "transformers", "chronos-forecasting", "peft", "accelerate"):
        try:
            pkgs[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            pkgs[p] = None

    lock_obj = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "study": "colab-ultra-v1",
        "smoke": smoke,
        "platform": platform.platform(),
        "python": platform.python_version(),
        "device": device,
        "hardware": torch.cuda.get_device_name() if device == "cuda" else "cpu",
        "packages": pkgs,
        "ranges": {k: list(v) for k, v in ranges.items()},
        "regimes": {
            "aligned": "Cosine period 12, historical slot phase phi_k = 0; return at i = 0.",
            "phase_jitter": "Cosine period 12, historical slot phase phi_k ~ Unif{0..11}; return at i = 0.",
            "bursty_duty": "Non-sinusoidal spike load max(0, cos(2*pi*t/12))**4 (period 12, range [0,1]), historical slot phase phi_k ~ Unif{0..11}; return at i = 0 (w_burst(0) = 1.0).",
        },
        "seeds": list(seeds),
        "epochs": epochs,
        "lora_steps": num_steps,
        "ltt_cal_ci99_cap": LTT_CAL_CI99_CAP,
        "eval_novel_ci95_cap": EVAL_NOVEL_CI95_CAP,
        "return_gain_threshold": RETURN_GAIN_THRESHOLD,
        "parameters": 6439,
        "student_state_bytes": 196,
        "lookup_state_bytes": LOOKUP_LAYOUT.size,
        "locked_regimes": locked_regimes,
        "script_sha256": digest(Path(__file__)),
        "checkpoint_sha256": dict(sorted(ckpt_hashes.items())),
        "protected_path_attempts": blocked,
    }
    write_json(out_dir / "lock.json", lock_obj)

    # Single-shot evaluation on unseen eval (810000..812047, 2,048 pairs)
    eval_start, eval_n = ranges["eval"]
    boot_eval = np.random.default_rng(43121).integers(eval_n, size=(10000, eval_n), dtype=np.int32)
    eval_results = {}

    for regime in REGIMES:
        ev_rows, ev_labels = build_split(eval_start, eval_n, regime)
        v_e, tags_e, len_e, cues_e, bmask_e = make_prefix_arrays(ev_rows)
        x_e = features(torch.from_numpy(v_e).to(device), torch.from_numpy(tags_e).to(device))
        len_et = torch.from_numpy(len_e).to(device)
        cues_et = torch.from_numpy(cues_e).to(device)
        bmask_et = torch.from_numpy(bmask_e).to(device)

        ev_ord, ev_truth = return_pair_order(ev_rows, ev_labels, eval_start, eval_n)
        scales = locked_regimes[regime]["scales"]
        models_regime = models_by_regime[regime]

        full_arrays, ret_arrays = {}, {}
        kd_pr, _, _ = zip(*(infer_student_tensors(m, x_e, len_et, cues_et, bmask_et) for m in models_regime["ordinary_kd_s12"]))
        full_arrays["ordinary_kd_s12"] = np.stack(kd_pr)

        for key in ("zs_decoupled_shift_s12", "lora_decoupled_shift_s12", "lora_decoupled_shift_s4"):
            _, loc, mem = zip(*(infer_student_tensors(m, x_e, len_et, cues_et, bmask_et) for m in models_regime[key]))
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
        for k in (
            "ordinary_kd_s12",
            "zs_decoupled_shift_s12",
            "lora_decoupled_shift_s12",
            "lora_decoupled_shift_s4",
            "two_slot_lookup_fixed",
            "two_slot_lookup_cal",
        ):
            a, b = vs_local[k]["first_ABA"], vs_local[k]["first_ABC"]
            gain = a["delta"] <= RETURN_GAIN_THRESHOLD and a["ci95"][1] < 0.0 and a["all_seeds_negative_delta"]
            margin = b["ci95"][1] <= EVAL_NOVEL_CI95_CAP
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
            contrasts[f"{left}_minus_{right}"] = {
                e: paired_stats(ret_arrays[left], ret_arrays[right], ev_truth[e], boot_eval) for e in ENDS
            }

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

    total_seconds = time.perf_counter() - t0_total
    result_obj = {
        "study": "colab-ultra-v1",
        "smoke": smoke,
        "hardware": torch.cuda.get_device_name() if device == "cuda" else "cpu",
        "elapsed_seconds": total_seconds,
        "eval_range": list(ranges["eval"]),
        "seeds": list(seeds),
        "bootstrap": {"draws": 10000, "seed": 43121, "unit": "source pair"},
        "regimes": eval_results,
    }
    write_json(out_dir / "result.json", result_obj)

    lines = [
        "# Prospective 20-Seed, 3-Regime Cloud GPU Study (`colab-ultra-v1`)\n",
        f"- **Hardware:** `{result_obj['hardware']}` ({total_seconds:.1f} s wall)",
        f"- **Seeds:** `{seeds[0]}..{seeds[-1]}` ({len(seeds)} seeds, `6,439` params, `196` state bytes)",
        f"- **Disjoint Splits:** `train={ranges['train']}`, `cal={ranges['cal']}` (LTT 99% upper bound <= +{LTT_CAL_CI99_CAP}), `eval={ranges['eval']}`\n",
    ]
    for regime in REGIMES:
        tc = teacher_comp[regime]
        er = eval_results[regime]
        lines.append(f"## Regime: `{regime}`")
        lines.append(
            f"- Teacher `cal` `first_ABA` MAE: Zero-Shot `{tc['cal_zeroshot']['first_ABA_long_mae']:.3f}` "
            f"(gap `{tc['cal_zeroshot']['mean_pair_gap']:.3f}`, r=`{tc['cal_zeroshot']['shift_signed_amplitude_corr']:.3f}`) -> "
            f"800-step BF16 LoRA `{tc['cal_lora']['first_ABA_long_mae']:.3f}` "
            f"(gap `{tc['cal_lora']['mean_pair_gap']:.3f}`, r=`{tc['cal_lora']['shift_signed_amplitude_corr']:.3f}`)\n"
        )
        lines.append(
            "| Method | Scale | `first_ABA` MAE (SD) | $\\Delta$ vs `local_only` [95% CI] | `first_ABC` MAE | $\\Delta$ vs `local_only` [95% CI] | Pair Gap (Order) | Joint Pass |"
        )
        lines.append("|---|---:|---:|---:|---:|---:|---:|---|")
        for m in (
            "local_only",
            "ordinary_kd_s12",
            "zs_decoupled_shift_s12",
            "lora_decoupled_shift_s12",
            "lora_decoupled_shift_s4",
            "two_slot_lookup_fixed",
            "two_slot_lookup_cal",
            "two_slot_lookup_full",
        ):
            sc = er["locked_scales"].get(m, 0.0 if m == "local_only" else 1.0)
            aba, abc = er["scores_vs_local_only"][m]["first_ABA"], er["scores_vs_local_only"][m]["first_ABC"]
            gp = er["first_ABA_pair_gaps"][m]
            jp = er["gates_vs_local_only"].get(m, {}).get("joint_pass", "baseline" if m == "local_only" else "reference")
            lines.append(
                f"| `{m}` | {sc:.3f} | {aba['mae']:.3f} ({aba['seed_mae_sd']:.3f}) | "
                f"{aba['delta']:+.3f} [{aba['ci95'][0]:+.3f}, {aba['ci95'][1]:+.3f}] | "
                f"{abc['mae']:.3f} | {abc['delta']:+.3f} [{abc['ci95'][0]:+.3f}, {abc['ci95'][1]:+.3f}] | "
                f"{gp['mean_gap']:.3f} ({gp['order_accuracy']:.1%}) | {jp} |"
            )
        lines.append("")
    (out_dir / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    receipt = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "hardware": result_obj["hardware"],
        "elapsed_seconds": total_seconds,
        "script_sha256": digest(Path(__file__)),
        "protected_path_attempts": blocked,
        "files": {f: digest(out_dir / f) for f in ("lock.json", "teacher_comparison.json", "result.json", "REPORT.md")},
        "checkpoint_dir": str(ckpt_dir),
        "checkpoint_count": len(ckpt_hashes),
    }
    write_json(out_dir / "receipt.json", receipt)
    print(f"[colab-ultra-v1] Completed in {total_seconds:.1f}s -> {out_dir} (checkpoints={len(ckpt_hashes)})", flush=True)


def main():
    blocked = install_guard()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=Path("/content/colab_ultra_out"))
    p.add_argument("--ckpt-dir", type=Path, default=Path("/content/colab_ultra_ckpt"))
    p.add_argument("--chronos-dir", type=Path, default=None)
    p.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu", choices=["cuda", "cpu"])
    p.add_argument("--workers", type=int, default=min(6, os.cpu_count() or 2))
    p.add_argument("--smoke", action="store_true")
    args = p.parse_args()
    run_study(args.out, args.ckpt_dir, args.chronos_dir, args.device, args.smoke, args.workers, blocked)


if __name__ == "__main__":
    main()
