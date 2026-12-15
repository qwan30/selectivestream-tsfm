"""Pre-registered optimization root-cause ablation (Exp A) and decoupled shift-distilled
streaming student evaluation under aligned and phase-jittered regimes (Exp B).

All new splits use strictly disjoint seeds (train: 310000..310319, cal: 320000..320095,
eval: 410000..411023) with a runtime audit hook blocking protected study paths.
"""

import argparse
import csv
import hashlib
import json
import math
import os
import random
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import fmean

import numpy as np
import torch
from torch.nn import functional as F

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from evaluation.score import digest, load_rows
from evaluation.stream_lookup import LAYOUT as LOOKUP_LAYOUT, LookupState
from followup.scale_score import ENDS, SEEDS, choose, draws, joint_decision, stats, verify_files
from followup.signed import adjust, fit_head
from pilot.data import BASE, RANGES, json_file, load_inputs, load_targets
from pilot.diagnostics import load_model
from pilot.model import CENTER, HIDDEN, SCALE, STRIDE, Student, features
from pilot.student import BATCH, EPOCHS, Prefixes
from pilot.teacher import item as chronos_item
from scripts.build_gold import SPLITS, emit, opaque, wave, write_csv
from scripts.profile_chronos_dev import REVISION, WEIGHT_SHA, median

REGIMES = ("aligned", "phase_jitter")
NEW_RANGES = {
    "train": (310000, 320),
    "cal": (320000, 96),
    "eval": (410000, 1024),
}
RESERVED_ENVELOPE = (11000, 202001)
PRIOR_RANGES = [
    *RANGES.values(),
    *SPLITS.values(),
    (82000, 128),
    (93000, 1024),
    (105000, 1024),
]
FIXED_LOOKUP_BETA = 0.10
SCALE_GRID = [i / 40 for i in range(1, 41)]
PILOT_V1 = ROOT / "results/pilot-v1"
DIAGNOSIS_REF = ROOT / "results/gate-followup-v1/diagnosis.json"
ALL_ENDS = ("during_B", "first_ABA", "first_ABC", "after_A3", "after_C3")


def install_guard():
    blocked = []

    def check(event, args):
        if (
            event in {"open", "os.listdir", "os.scandir"}
            and args
            and isinstance(args[0], (str, bytes, os.PathLike))
        ):
            parts = os.fsdecode(args[0]).replace("\\", "/").lower().split("/")
            if any(
                s in {"golden", "sealed_heldout", "calibration", "calibration_val"}
                for s in parts
            ):
                blocked.append(str(args[0]))
                raise PermissionError(f"Blocked access to protected study path: {args[0]}")

    sys.addaudithook(check)
    return blocked


def assert_disjoint_seeds():
    used = set(range(*RESERVED_ENVELOPE))
    for start, count in PRIOR_RANGES:
        used.update(range(start, start + count))
    seen_new = set()
    for name, (start, count) in NEW_RANGES.items():
        span = set(range(start, start + count))
        overlap_prior = span.intersection(used)
        if overlap_prior:
            raise ValueError(f"Split {name} overlaps prior seeds: {min(overlap_prior)}")
        overlap_new = span.intersection(seen_new)
        if overlap_new:
            raise ValueError(f"Split {name} overlaps another new split: {min(overlap_new)}")
        seen_new.update(span)


def generate_episodes(start, count, regime):
    if regime not in REGIMES:
        raise ValueError(f"Unknown regime: {regime}")
    for seed in range(start, start + count):
        rng = random.Random(seed)
        phi_rng = random.Random(seed + 10_000_000)
        group = f"two-{seed}"
        order = rng.sample([1, 2], 2)
        recall = rng.choice(order)
        b = [
            round(BASE + rng.gauss(0, 0.25), 6)
            for _ in range(rng.choice([60, 84, 108]))
        ]
        signs = {key: rng.choice([-1, 1]) for key in order}
        new = rng.uniform(-6, 6)
        phis = {k: 0 if regime == "aligned" else phi_rng.randrange(12) for k in order}
        for member in range(2):
            amps = {k: (1 - 2 * member) * signs[k] * rng.uniform(2, 6) for k in order}
            past = [
                round(BASE + wave(amps[k], i + phis[k]) + rng.gauss(0, 0.15), 6)
                for k in order
                for i in range(48)
            ]
            tags = [k for k in order for _ in range(48)]
            noise = rng.gauss(0, 0.15)
            returning, novel = [
                [round(BASE + wave(amp, i) + noise, 6) for i in range(4)]
                for amp in (amps[recall], new)
            ]
            for end, hist, ids, future_tag, y in [
                ("during_B", b[:-1], [0] * (len(b) - 1), 0, b[-1]),
                ("first_ABA", b, [0] * len(b), recall, returning[0]),
                ("first_ABC", b, [0] * len(b), recall, novel[0]),
                (
                    "after_A3",
                    b + returning[:3],
                    [0] * len(b) + [recall] * 3,
                    recall,
                    returning[3],
                ),
                (
                    "after_C3",
                    b + novel[:3],
                    [0] * len(b) + [recall] * 3,
                    recall,
                    novel[3],
                ),
            ]:
                origin = "return" if end.startswith("first") else end
                key = opaque(f"ds/{regime}/{seed}/{member}/{origin}")
                label = [
                    opaque(f"ds-label/{regime}/{seed}/{member}/{end}"),
                    group,
                    end,
                    y,
                    key,
                ]
                yield (
                    {
                        "id": key,
                        "history": past + hist,
                        "tags": tags + ids,
                        "next_tag": future_tag,
                    },
                    label,
                    [f"decoupled_shift_{regime}", label[0], group, "unit"],
                )


def boundary_flags(folder):
    rows = load_inputs(folder)
    cues = np.array([r["next_tag"] for r in rows], dtype=np.int64)
    mask = np.array(
        [r["tags"][-1] == 0 and r["next_tag"] in (1, 2) for r in rows], dtype=bool
    )
    return cues, mask


def decompose_student(model, folder, device):
    data = Prefixes(folder, device)
    model = model.to(device).eval()
    with torch.inference_mode():
        fast, slow = [], []
        for idx in torch.arange(len(data.ids), device=device).split(BATCH):
            a, b = model.encode(data.x[idx], data.length[idx])
            fast.append(a)
            slow.append(b)
        fast, slow = torch.cat(fast), torch.cat(slow)
        pred, logit = model.read(fast, slow, data.cue)
        cue_oh = torch.stack((data.cue == 1, data.cue == 2), dim=-1).to(fast.dtype)
        local = CENTER + SCALE * model.fast_head(torch.cat([fast, cue_oh], dim=-1)).flatten()
        mem = SCALE * model.memory_head(torch.cat([slow, cue_oh], dim=-1)).flatten()
        gate = logit.sigmoid()
        torch.testing.assert_close(pred, local + gate * mem)
    return (
        data,
        pred.cpu().numpy().astype(np.float64),
        local.cpu().numpy().astype(np.float64),
        mem.cpu().numpy().astype(np.float64),
        gate.cpu().numpy().astype(np.float64),
        slow.cpu().numpy().astype(np.float64),
    )


def load_teacher_supervision(folder, data):
    labels = defaultdict(list)
    for row in load_targets(folder):
        labels[row["forecast_id"]].append(float(row["y"]))
    with (folder / "teacher.csv").open(encoding="utf-8") as src:
        cache = {r["id"]: r for r in csv.DictReader(src)}
    if labels.keys() != data.index.keys() or cache.keys() != data.index.keys():
        raise ValueError("Supervision and input ID sets differ")
    device = data.x.device
    y = torch.tensor(
        [[labels[k][0], labels[k][-1]] for k in data.ids],
        device=device,
        dtype=torch.float32,
    )
    t_long = torch.tensor(
        [float(cache[k]["long"]) for k in data.ids], device=device, dtype=torch.float32
    )
    t_recent = torch.tensor(
        [float(cache[k]["recent"]) for k in data.ids], device=device, dtype=torch.float32
    )
    utility = torch.tensor(
        [float(cache[k]["utility"]) for k in data.ids], device=device, dtype=torch.float32
    )
    _, boundary_np = boundary_flags(folder)
    boundary = torch.from_numpy(boundary_np).to(device)
    return y, t_long, t_recent, utility, boundary


def train_variant(folder, seed, variant, device, epochs=EPOCHS):
    torch.manual_seed(seed)
    if device == "cuda":
        torch.cuda.manual_seed_all(seed)
    model = Student().to(device)
    n_params = sum(p.numel() for p in model.parameters())
    state = model.initial()
    state_bytes = sum(t.numel() * t.element_size() for t in state[:2]) + 4
    if n_params != 6439 or state_bytes != 196:
        raise ValueError(f"Architecture mismatch: params={n_params}, state_bytes={state_bytes}")

    data = Prefixes(folder, device)
    y, t_long, t_recent, utility, boundary = load_teacher_supervision(folder, data)
    shift_target = t_long - t_recent
    optimizer = torch.optim.AdamW(model.parameters(), lr=0.003)

    if device == "cuda":
        torch.cuda.synchronize()
        torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    losses = []
    for _ in range(epochs):
        order = torch.randperm(len(y), device=device)
        epoch_losses = []
        for idx in order.split(BATCH):
            fast, slow = model.encode(data.x[idx], data.length[idx])
            cue_oh = torch.stack((data.cue[idx] == 1, data.cue[idx] == 2), dim=-1).to(
                fast.dtype
            )
            local = CENTER + SCALE * model.fast_head(torch.cat((fast, cue_oh), dim=-1)).squeeze(-1)
            mem = SCALE * model.memory_head(torch.cat((slow, cue_oh), dim=-1)).squeeze(-1)
            if variant in {"utility_gate_decoupled_mem", "decoupled_shift"}:
                gate_logit = model.gate(
                    torch.cat((fast.detach(), slow.detach(), cue_oh), dim=-1)
                ).squeeze(-1)
            else:
                gate_logit = model.gate(
                    torch.cat((fast, slow, cue_oh), dim=-1)
                ).squeeze(-1)

            if variant == "ordinary_kd":
                pred = local + gate_logit.sigmoid() * mem
                loss = (pred[:, None] - y[idx]).abs().mean() + 0.25 * (
                    pred - t_long[idx]
                ).abs().mean()
            elif variant == "utility_detached_pred":
                pred = local + gate_logit.detach().sigmoid() * mem
                loss = (
                    (pred[:, None] - y[idx]).abs().mean()
                    + 0.25 * (pred - t_long[idx]).abs().mean()
                    + 0.5 * F.binary_cross_entropy_with_logits(gate_logit, utility[idx].sigmoid())
                )
            elif variant == "utility_gate_decoupled_mem":
                loss_local = (local[:, None] - y[idx]).abs().mean() + 0.25 * (
                    local - t_recent[idx]
                ).abs().mean()
                bmask = boundary[idx]
                loss_mem = (
                    F.smooth_l1_loss(mem[bmask], shift_target[idx][bmask], beta=0.5)
                    if bmask.any()
                    else mem.sum() * 0.0
                )
                loss_gate = 0.5 * F.binary_cross_entropy_with_logits(
                    gate_logit, utility[idx].sigmoid()
                )
                loss = loss_local + loss_mem + loss_gate
            elif variant == "decoupled_shift":
                loss_local = (local[:, None] - y[idx]).abs().mean() + 0.25 * (
                    local - t_recent[idx]
                ).abs().mean()
                bmask = boundary[idx]
                loss_mem = (
                    F.smooth_l1_loss(mem[bmask], shift_target[idx][bmask], beta=0.5)
                    if bmask.any()
                    else mem.sum() * 0.0
                )
                loss_gate = 0.5 * F.binary_cross_entropy_with_logits(
                    gate_logit, bmask.float()
                )
                loss = loss_local + loss_mem + loss_gate
            else:
                raise ValueError(f"Unknown training variant: {variant}")

            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            epoch_losses.append(loss.detach())
        losses.append(torch.stack(epoch_losses).mean().item())
    if device == "cuda":
        torch.cuda.synchronize()
    elapsed = time.perf_counter() - started
    meta = {
        "variant": variant,
        "seed": seed,
        "epochs": epochs,
        "batch": BATCH,
        "learning_rate": 0.003,
        "parameters": n_params,
        "state_bytes": state_bytes,
        "seconds": elapsed,
        "final_loss": losses[-1],
        "peak_gpu_bytes": torch.cuda.max_memory_allocated() if device == "cuda" else None,
    }
    return model.eval(), meta


def evaluate_pilot_dev_decomposition(model, dev_folder, device):
    data, pred, local, mem, gate, _ = decompose_student(model, dev_folder, device)
    targets = load_targets(dev_folder)
    pairs_aba = defaultdict(list)
    pairs_abc = defaultdict(list)
    by_endpoint = defaultdict(list)
    by_id_endpoints = defaultdict(list)
    for r in targets:
        i = data.index[r["forecast_id"]]
        y = float(r["y"])
        end = r["endpoint"]
        by_endpoint[end].append((i, y))
        by_id_endpoints[i].append(end)
        if end == "first_ABA":
            pairs_aba[r["group"]].append((y, i))
        elif end == "first_ABC":
            pairs_abc[r["group"]].append((y, i))

    rows = []
    mem_vals, true_amps = [], []
    for group, members in sorted(pairs_aba.items()):
        (yl, i), (yh, j) = sorted(members)
        w = 0.5 * (gate[i] + gate[j])
        m = 0.5 * (mem[i] + mem[j])
        rows.append(
            dict(
                native_gap=float(pred[j] - pred[i]),
                open_gap=float((local[j] + mem[j]) - (local[i] + mem[i])),
                local_gap=float(local[j] - local[i]),
                memory_value_term=float(w * (mem[j] - mem[i])),
                gate_weight_term=float(m * (gate[j] - gate[i])),
                mean_gate=float(w),
                open_mae=float(
                    0.5 * (abs(local[i] + mem[i] - yl) + abs(local[j] + mem[j] - yh))
                ),
                native_mae=float(0.5 * (abs(pred[i] - yl) + abs(pred[j] - yh))),
                true_gap=float(yh - yl),
            )
        )
        mem_vals.extend([mem[i], mem[j]])
        true_amps.extend([yl - CENTER, yh - CENTER])

    abc_native = fmean(abs(pred[i] - y) for i, y in by_endpoint["first_ABC"])
    abc_open = fmean(abs(local[i] + mem[i] - y) for i, y in by_endpoint["first_ABC"])
    during_b_native = fmean(abs(pred[i] - y) for i, y in by_endpoint["during_B"])
    after_a3_native = fmean(abs(pred[i] - y) for i, y in by_endpoint["after_A3"])
    after_c3_native = fmean(abs(pred[i] - y) for i, y in by_endpoint["after_C3"])

    gate_by_origin = defaultdict(list)
    for i in range(len(data.ids)):
        ends = by_id_endpoints[i]
        ot = "return" if len(ends) == 2 else ends[0]
        gate_by_origin[ot].append(float(gate[i]))

    corr = float(np.corrcoef(mem_vals, true_amps)[0, 1]) if np.std(mem_vals) > 1e-12 else 0.0
    summary = {k: fmean(r[k] for r in rows) for k in rows[0]}
    summary.update(
        first_ABC_native_mae=abc_native,
        first_ABC_open_mae=abc_open,
        during_B_native_mae=during_b_native,
        after_A3_native_mae=after_a3_native,
        after_C3_native_mae=after_c3_native,
        memory_signed_amplitude_corr=corr,
        mean_gate_by_origin={k: fmean(v) for k, v in sorted(gate_by_origin.items())},
    )
    return summary


def run_exp_a(out: Path, device: str, blocked: list):
    out.mkdir(parents=True, exist_ok=True)
    exp_dir = out / "exp_a"
    exp_dir.mkdir(parents=True, exist_ok=False)

    dev_folder = PILOT_V1 / "dev"
    train_folder = PILOT_V1 / "train"
    ref_diag = json.loads(DIAGNOSIS_REF.read_text(encoding="utf-8"))

    seed_results = {}
    training_meta = {}

    for name in ("kd", "utility", "shuffled"):
        for seed in SEEDS:
            ckpt = PILOT_V1 / "final" / str(seed) / name / "model.pt"
            model = load_model(ckpt, device)
            res = evaluate_pilot_dev_decomposition(model, dev_folder, device)
            ref = ref_diag["seed_results"][f"{seed}_{name}"]
            for field in ("native_gap", "open_gap", "mean_gate", "native_mae", "open_mae"):
                if abs(res[field] - ref[field]) > 1e-4:
                    raise ValueError(
                        f"Frozen baseline mismatch {seed}_{name}.{field}: {res[field]} vs {ref[field]}"
                    )
            seed_results[f"{seed}_{name}_frozen"] = res

    new_variants = (
        "utility_detached_pred",
        "utility_gate_decoupled_mem",
        "decoupled_shift",
    )
    for variant in new_variants:
        for seed in SEEDS:
            model, meta = train_variant(train_folder, seed, variant, device, epochs=EPOCHS)
            ckpt_path = exp_dir / f"{seed}_{variant}.pt"
            torch.save(model.state_dict(), ckpt_path)
            meta["checkpoint_sha256"] = digest(ckpt_path)
            training_meta[f"{seed}_{variant}"] = meta
            res = evaluate_pilot_dev_decomposition(model, dev_folder, device)
            seed_results[f"{seed}_{variant}"] = res
            print(
                f"[Exp A] seed={seed} {variant:28s} gate={res['mean_gate']:.3f} "
                f"native_gap={res['native_gap']:.3f} open_gap={res['open_gap']:.3f} "
                f"ABA_native={res['native_mae']:.3f} ABA_open={res['open_mae']:.3f} "
                f"corr={res['memory_signed_amplitude_corr']:.3f}",
                flush=True,
            )

    all_methods = (
        "kd_frozen",
        "utility_frozen",
        "shuffled_frozen",
        *new_variants,
    )
    scalar_keys = [
        "mean_gate",
        "native_gap",
        "open_gap",
        "local_gap",
        "memory_value_term",
        "gate_weight_term",
        "native_mae",
        "open_mae",
        "first_ABC_native_mae",
        "first_ABC_open_mae",
        "during_B_native_mae",
        "after_A3_native_mae",
        "after_C3_native_mae",
        "memory_signed_amplitude_corr",
    ]
    mean_by_method = {}
    for m in all_methods:
        entries = [seed_results[f"{s}_{m}"] for s in SEEDS]
        agg = {k: fmean(e[k] for e in entries) for k in scalar_keys}
        agg["mean_gate_by_origin"] = {
            ot: fmean(e["mean_gate_by_origin"][ot] for e in entries)
            for ot in sorted(entries[0]["mean_gate_by_origin"])
        }
        mean_by_method[m] = agg

    report = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "device": device,
        "hardware": torch.cuda.get_device_name() if device == "cuda" else "cpu",
        "train_folder": "results/pilot-v1/train",
        "dev_folder": "results/pilot-v1/dev",
        "train_files_sha256": {
            p: digest(train_folder / p) for p in ("inputs.jsonl", "targets.csv", "teacher.csv")
        },
        "dev_files_sha256": {
            p: digest(dev_folder / p) for p in ("inputs.jsonl", "targets.csv")
        },
        "diagnosis_reference_sha256": digest(DIAGNOSIS_REF),
        "seeds": list(SEEDS),
        "epochs": EPOCHS,
        "batch": BATCH,
        "learning_rate": 0.003,
        "parameters": 6439,
        "state_bytes": 196,
        "mean_by_method": mean_by_method,
        "seed_results": seed_results,
        "training_meta": training_meta,
        "protected_path_attempts": blocked,
    }
    json_file(out / "ablation_gate.json", report)
    print("Wrote", out / "ablation_gate.json", flush=True)


def cache_chronos_teacher(folder: Path, pipe, batch_size=24):
    tic = time.perf_counter()
    rows = load_inputs(folder)
    values = {}
    with torch.inference_mode():
        for i in range(0, len(rows), batch_size):
            batch = rows[i : i + batch_size]
            long_p, recent_p = [
                median(pipe, [chronos_item(r, w) for r in batch]) for w in (8192, 48)
            ]
            values.update(
                (r["id"], (a, b)) for r, a, b in zip(batch, long_p, recent_p, strict=True)
            )
    truth = defaultdict(list)
    pairs = defaultdict(list)
    for r in load_targets(folder):
        key, end, y = r["forecast_id"], r["endpoint"], float(r["y"])
        truth[key].append((end, y))
        if end == "first_ABA":
            a, b = values[key]
            pairs[r["group"]].append((y, a, b))

    utility, strata = {}, {}
    for row in rows:
        key = row["id"]
        a, b = values[key]
        targets = truth[key]
        utility[key] = fmean(abs(y - b) - abs(y - a) for _, y in targets)
        strata[key] = (
            "return" if len(targets) == 2 else targets[0][0],
            row["next_tag"],
            len(row["tags"]),
        )
    write_csv(
        folder / "teacher.csv",
        ["id", "long", "recent", "utility", "origin", "next_tag", "length"],
        [(k, *values[k], utility[k], *strata[k]) for k in sorted(values)],
    )
    shifts, amps = [], []
    for members in pairs.values():
        for y, a, b in members:
            shifts.append(a - b)
            amps.append(y - BASE)
    corr = float(np.corrcoef(shifts, amps)[0, 1])
    report = {
        "origins": len(rows),
        "pairs": len(pairs),
        "seconds": time.perf_counter() - tic,
        "revision": REVISION,
        "weight_sha256": WEIGHT_SHA,
        "return_shift_signed_amplitude_corr": corr,
        "mean_abs_return_shift": float(np.abs(shifts).mean()),
        "cache_sha256": digest(folder / "teacher.csv"),
    }
    json_file(folder / "teacher_report.json", report)
    return report


def pair_keys_and_truth(folder: Path, start: int, count: int):
    groups = defaultdict(lambda: defaultdict(dict))
    for row, y in load_rows(folder / "targets.csv", "y").values():
        end = row["endpoint"]
        if end in ENDS:
            members = groups[row["group"]][end]
            if row["forecast_id"] in members:
                raise ValueError("Repeated forecast within branch")
            members[row["forecast_id"]] = y
    groupids = [f"two-{i}" for i in range(start, start + count)]
    if set(groups) != set(groupids):
        raise ValueError("Unexpected pair membership")
    ids = []
    truth = {e: [] for e in ENDS}
    for g in groupids:
        a, b = (groups[g][e] for e in ENDS)
        if len(a) != 2 or a.keys() != b.keys():
            raise ValueError("Branches must share both forecast IDs")
        pair = sorted(a)
        ids.extend(pair)
        for end in ENDS:
            truth[end].append([groups[g][end][k] for k in pair])
    if len(set(ids)) != len(ids):
        raise ValueError("Forecast ID reused across independent pairs")
    return ids, {k: np.asarray(v, dtype=np.float64) for k, v in truth.items()}


def run_two_slot_lookup(folder: Path):
    rows = load_inputs(folder)
    last_map, full_map = {}, {}
    for row in rows:
        state = LookupState()
        for val, tag in zip(row["history"], row["tags"], strict=True):
            state.observe(val, tag)
        last_map[row["id"]] = float(state.last)
        full_map[row["id"]] = float(state.forecast(row["next_tag"]))
    return last_map, full_map


def predict_split_arrays(folder: Path, start: int, count: int, models_dir: Path, heads: dict, device: str):
    data = Prefixes(folder, device)
    cues, boundary = boundary_flags(folder)
    ids, truth = pair_keys_and_truth(folder, start, count)
    order = np.array([data.index[k] for k in ids], dtype=np.int64)
    if not boundary[order].all():
        raise ValueError("Return evaluation IDs must all lie on observable return boundaries")

    last_map, full_map = run_two_slot_lookup(folder)
    lookup_last_all = np.array([last_map[k] for k in data.ids], dtype=np.float64)
    lookup_full_all = np.array([full_map[k] for k in data.ids], dtype=np.float64)

    kd_native_all, kd_shift_all = [], []
    ds_local_all, ds_mem_all, ds_native_all = [], [], []

    for s in SEEDS:
        kd_model = load_model(models_dir / f"{s}_ordinary_kd.pt", device)
        _, pred_kd, _, _, _, slow_kd = decompose_student(kd_model, folder, device)
        head = {int(k): v for k, v in heads[str(s)].items()}
        shift_kd = adjust(slow_kd, cues, boundary, head)
        kd_native_all.append(pred_kd)
        kd_shift_all.append(shift_kd)

        ds_model = load_model(models_dir / f"{s}_decoupled_shift_gru.pt", device)
        _, pred_ds, local_ds, mem_ds, _, _ = decompose_student(ds_model, folder, device)
        mem_boundary = np.where(boundary, mem_ds, 0.0)
        ds_local_all.append(local_ds)
        ds_mem_all.append(mem_boundary)
        ds_native_all.append(pred_ds)

    return {
        "data_ids": data.ids,
        "return_ids": ids,
        "return_order": order,
        "truth": truth,
        "lookup_last_all": lookup_last_all,
        "lookup_full_all": lookup_full_all,
        "kd_native_all": np.stack(kd_native_all),
        "kd_shift_all": np.stack(kd_shift_all),
        "ds_local_all": np.stack(ds_local_all),
        "ds_mem_all": np.stack(ds_mem_all),
        "ds_native_all": np.stack(ds_native_all),
    }


def select_scale_on_cal(base_ret, anchor_ret, delta_ret, truth, idx):
    rows = []
    for alpha in SCALE_GRID:
        pred = anchor_ret + alpha * delta_ret
        ret, nov = [stats(pred, base_ret, truth[e], idx) for e in ENDS]
        rows.append(
            (
                alpha,
                ret["delta"],
                nov["ci95"][1],
                nov["delta"],
                ret["ci95"][0],
                ret["ci95"][1],
                nov["ci95"][0],
            )
        )
    selected = choose([r[:3] for r in rows])
    return selected, rows


def prepare_and_lock(out: Path, device: str, blocked: list):
    assert_disjoint_seeds()
    if (out / "lock.json").exists():
        raise FileExistsError(out / "lock.json")
    for regime in REGIMES:
        if (out / regime / "eval").exists():
            raise ValueError(f"Eval split already exists for {regime}")
    out.mkdir(parents=True, exist_ok=True)

    from chronos import Chronos2Pipeline

    model_path = ROOT / "models/chronos-2" / REVISION
    if digest(model_path / "model.safetensors") != WEIGHT_SHA:
        raise ValueError("Chronos-2 checkpoint SHA-256 mismatch")
    pipe = Chronos2Pipeline.from_pretrained(
        str(model_path), device_map=device, dtype=torch.float32, local_files_only=True
    )
    pipe.model.eval()

    locked_regimes = {}
    tracked_files = {}

    for regime in REGIMES:
        rdir = out / regime
        rdir.mkdir(parents=True, exist_ok=False)
        for split in ("train", "cal"):
            start, count = NEW_RANGES[split]
            sdir = rdir / split
            emit(sdir, generate_episodes(start, count, regime), [], [])
            tracked_files[f"{regime}/{split}/inputs.jsonl"] = digest(sdir / "inputs.jsonl")
            tracked_files[f"{regime}/{split}/targets.csv"] = digest(sdir / "targets.csv")

        t_report = cache_chronos_teacher(rdir / "train", pipe)
        tracked_files[f"{regime}/train/teacher.csv"] = digest(rdir / "train/teacher.csv")
        tracked_files[f"{regime}/train/teacher_report.json"] = digest(
            rdir / "train/teacher_report.json"
        )
        print(
            f"[Exp B][{regime}] Cached Chronos-2 train teacher in {t_report['seconds']:.1f}s "
            f"(shift-amp corr={t_report['return_shift_signed_amplitude_corr']:.3f}, "
            f"mean|shift|={t_report['mean_abs_return_shift']:.3f})",
            flush=True,
        )

    del pipe
    if device == "cuda":
        torch.cuda.empty_cache()

    for regime in REGIMES:
        rdir = out / regime
        mdir = rdir / "models"
        mdir.mkdir(parents=True, exist_ok=False)
        train_dir = rdir / "train"
        cal_dir = rdir / "cal"

        train_meta = {}
        for variant, save_name in (
            ("ordinary_kd", "ordinary_kd"),
            ("decoupled_shift", "decoupled_shift_gru"),
        ):
            for seed in SEEDS:
                model, meta = train_variant(train_dir, seed, variant, device, epochs=EPOCHS)
                ckpt = mdir / f"{seed}_{save_name}.pt"
                torch.save(model.state_dict(), ckpt)
                meta["checkpoint_sha256"] = digest(ckpt)
                train_meta[f"{seed}_{save_name}"] = meta
                tracked_files[f"{regime}/models/{ckpt.name}"] = meta["checkpoint_sha256"]
                print(
                    f"[Exp B][{regime}] Trained {save_name:20s} seed={seed} "
                    f"({meta['seconds']:.1f}s, loss={meta['final_loss']:.4f})",
                    flush=True,
                )

        # Fit post-hoc cue-specific signed ridge probe strictly on train slow states
        train_data = Prefixes(train_dir, device)
        cues_tr, boundary_tr = boundary_flags(train_dir)
        with (train_dir / "teacher.csv").open(encoding="utf-8") as f:
            teacher_tr = {r["id"]: r for r in csv.DictReader(f)}
        ret_ids_tr = [k for k, m in zip(train_data.ids, boundary_tr, strict=True) if m]
        y_shift_tr = np.array(
            [float(teacher_tr[k]["long"]) - float(teacher_tr[k]["recent"]) for k in ret_ids_tr],
            dtype=np.float64,
        )
        heads = {}
        for seed in SEEDS:
            kd_model = load_model(mdir / f"{seed}_ordinary_kd.pt", device)
            _, _, _, _, _, slow_tr = decompose_student(kd_model, train_dir, device)
            x_tr = slow_tr[boundary_tr]
            c_tr = cues_tr[boundary_tr]
            heads[str(seed)] = {
                str(c): fit_head(x_tr[c_tr == c], y_shift_tr[c_tr == c]) for c in (1, 2)
            }
        json_file(rdir / "posthoc_heads.json", heads)
        tracked_files[f"{regime}/posthoc_heads.json"] = digest(rdir / "posthoc_heads.json")

        # Select readout scales strictly on cal (320000..320095)
        cal_start, cal_count = NEW_RANGES["cal"]
        cal_pack = predict_split_arrays(cal_dir, cal_start, cal_count, mdir, heads, device)
        order = cal_pack["return_order"]
        base_ret = cal_pack["kd_native_all"][:, order].reshape(len(SEEDS), cal_count, 2)
        kd_shift_ret = cal_pack["kd_shift_all"][:, order].reshape(len(SEEDS), cal_count, 2)
        ds_local_ret = cal_pack["ds_local_all"][:, order].reshape(len(SEEDS), cal_count, 2)
        ds_mem_ret = cal_pack["ds_mem_all"][:, order].reshape(len(SEEDS), cal_count, 2)
        lk_last_ret = np.broadcast_to(
            cal_pack["lookup_last_all"][order].reshape(1, cal_count, 2), base_ret.shape
        )
        lk_diff_ret = np.broadcast_to(
            (cal_pack["lookup_full_all"] - cal_pack["lookup_last_all"])[order].reshape(
                1, cal_count, 2
            ),
            base_ret.shape,
        )
        idx_cal = draws(cal_count)

        scales = {}
        for key, anchor, delta in [
            ("posthoc_signed_kd", base_ret, kd_shift_ret),
            ("decoupled_shift_gru", ds_local_ret, ds_mem_ret),
            ("two_slot_lookup_cal", lk_last_ret, lk_diff_ret),
        ]:
            selected, sweep = select_scale_on_cal(
                base_ret, anchor, delta, cal_pack["truth"], idx_cal
            )
            scales[key] = selected
            sweep_path = rdir / f"cal_sweep_{key}.csv"
            write_csv(
                sweep_path,
                [
                    "scale",
                    "return_delta",
                    "novel_upper",
                    "novel_delta",
                    "return_lower",
                    "return_upper",
                    "novel_lower",
                ],
                sweep,
            )
            tracked_files[f"{regime}/{sweep_path.name}"] = digest(sweep_path)
            sel_row = next(r for r in sweep if r[0] == selected)
            print(
                f"[Exp B][{regime}] cal-locked {key:22s}: scale={selected:.3f} "
                f"(ret_delta={sel_row[1]:+.3f}, nov_upper={sel_row[2]:+.3f})",
                flush=True,
            )

        scales["two_slot_lookup_fixed"] = FIXED_LOOKUP_BETA
        locked_regimes[regime] = {
            "scales": scales,
            "training_meta": train_meta,
        }

    source_files = [
        Path(__file__),
        ROOT / "pilot/model.py",
        ROOT / "pilot/student.py",
        ROOT / "pilot/teacher.py",
        ROOT / "pilot/data.py",
        ROOT / "followup/signed.py",
        ROOT / "followup/scale_score.py",
        ROOT / "evaluation/score.py",
        ROOT / "evaluation/stream_lookup.py",
        ROOT / "scripts/build_gold.py",
        ROOT / "models/chronos-2" / REVISION / "config.json",
        ROOT / "models/chronos-2" / REVISION / "model.safetensors",
    ]
    lock = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "study": "decoupled-shift-v1",
        "device": device,
        "hardware": torch.cuda.get_device_name() if device == "cuda" else "cpu",
        "architecture": {
            "hidden": HIDDEN,
            "stride": STRIDE,
            "center": CENTER,
            "scale": SCALE,
            "parameters": 6439,
            "student_state_bytes": 196,
            "lookup_state_bytes": LOOKUP_LAYOUT.size,
        },
        "ranges": {k: list(v) for k, v in NEW_RANGES.items()},
        "reserved_prior_envelope": list(RESERVED_ENVELOPE),
        "disjoint_from_prior_seeds": True,
        "regimes": {
            "aligned": "Historical slots use phase offset phi_k = 0 (matching original pilot generator); return starts at i = 0.",
            "phase_jitter": "Each historical slot k receives an independent uniform integer phase offset phi_k in {0..11} drawn from Random(seed + 10_000_000) applied to wave(amp_k, i + phi_k) for i=0..47, while return starts at i = 0 so target distribution is identical to aligned.",
        },
        "seeds": list(SEEDS),
        "epochs": EPOCHS,
        "batch": BATCH,
        "learning_rate": 0.003,
        "scale_grid": [SCALE_GRID[0], SCALE_GRID[-1], len(SCALE_GRID)],
        "novel_margin_cap": 0.05,
        "return_gain_threshold": -0.20,
        "bootstrap": {"draws": 10000, "seed": 43121, "unit": "source pair"},
        "locked_regimes": locked_regimes,
        "sources_sha256": {
            p.resolve().relative_to(ROOT).as_posix(): digest(p) for p in source_files
        },
        "artifacts_sha256": tracked_files,
        "protected_path_attempts": blocked,
    }
    json_file(out / "lock.json", lock)
    print("Wrote immutable", out / "lock.json", flush=True)


def score_eval_from_disk(out: Path):
    lock = json.loads((out / "lock.json").read_text(encoding="utf-8"))
    verify_files(ROOT, lock["sources_sha256"])
    verify_files(out, lock["artifacts_sha256"])

    eval_start, eval_count = lock["ranges"]["eval"]
    idx = draws(eval_count)

    results = {}
    for regime in REGIMES:
        rdir = out / regime
        edir = rdir / "eval"
        ids, truth = pair_keys_and_truth(edir, eval_start, eval_count)
        scales = lock["locked_regimes"][regime]["scales"]

        def load_pred_matrix(csv_path: Path, col: str):
            rows = load_rows(csv_path, col)
            if not set(ids).issubset(rows):
                raise ValueError(f"Incomplete eval predictions in {csv_path}")
            return np.array([rows[k][1] for k in ids], dtype=np.float64).reshape(
                eval_count, 2
            )

        # Also score all 5 endpoints (absolute MAE across entire eval split)
        all_targets = load_targets(edir)

        def endpoint_maes_multi(csv_paths, col):
            by_seed = []
            for p in csv_paths:
                rows = load_rows(p, col)
                by_end = defaultdict(lambda: defaultdict(list))
                for r in all_targets:
                    by_end[r["endpoint"]][r["group"]].append(
                        abs(float(r["y"]) - rows[r["forecast_id"]][1])
                    )
                by_seed.append(
                    {e: fmean(map(fmean, g.values())) for e, g in sorted(by_end.items())}
                )
            return {e: fmean(s[e] for s in by_seed) for e in sorted(by_seed[0])}

        eval_pred_dir = rdir / "eval_predictions"
        base_seeds, posthoc_seeds, ds_cal_seeds, ds_full_seeds, ds_local_seeds = [], [], [], [], []
        for s in SEEDS:
            kd_csv = eval_pred_dir / f"kd_{s}.csv"
            ds_csv = eval_pred_dir / f"ds_{s}.csv"
            base_seeds.append(load_pred_matrix(kd_csv, "native"))
            posthoc_seeds.append(load_pred_matrix(kd_csv, "posthoc_signed"))
            ds_cal_seeds.append(load_pred_matrix(ds_csv, "decoupled_cal"))
            ds_full_seeds.append(load_pred_matrix(ds_csv, "decoupled_full"))
            ds_local_seeds.append(load_pred_matrix(ds_csv, "local_only"))

        lk_csv = eval_pred_dir / "lookup.csv"
        lk_fixed_mat = load_pred_matrix(lk_csv, "fixed_010")
        lk_cal_mat = load_pred_matrix(lk_csv, "cal_selected")
        lk_full_mat = load_pred_matrix(lk_csv, "full_100")

        base = np.stack(base_seeds)
        candidates = {
            "ordinary_kd": base,
            "posthoc_signed_kd": np.stack(posthoc_seeds),
            "decoupled_shift_gru": np.stack(ds_cal_seeds),
            "decoupled_shift_gru_full": np.stack(ds_full_seeds),
            "decoupled_shift_local_only": np.stack(ds_local_seeds),
            "two_slot_lookup_fixed": np.broadcast_to(lk_fixed_mat, base.shape),
            "two_slot_lookup_cal": np.broadcast_to(lk_cal_mat, base.shape),
            "two_slot_lookup_full": np.broadcast_to(lk_full_mat, base.shape),
        }
        for name, arr in candidates.items():
            if not np.isfinite(arr).all():
                raise ValueError(f"Nonfinite forecast in {regime}/{name}")

        vs_native = {
            name: {e: stats(arr, base, truth[e], idx) for e in ENDS}
            for name, arr in candidates.items()
        }
        gates = {
            name: joint_decision(vs_native[name]["first_ABA"], vs_native[name]["first_ABC"])
            for name in (
                "posthoc_signed_kd",
                "decoupled_shift_gru",
                "decoupled_shift_gru_full",
                "two_slot_lookup_fixed",
                "two_slot_lookup_cal",
            )
        }
        head_to_head = {}
        for left, right in [
            ("decoupled_shift_gru", "posthoc_signed_kd"),
            ("decoupled_shift_gru", "two_slot_lookup_fixed"),
            ("decoupled_shift_gru", "two_slot_lookup_cal"),
            ("posthoc_signed_kd", "two_slot_lookup_fixed"),
            ("posthoc_signed_kd", "two_slot_lookup_cal"),
        ]:
            head_to_head[f"{left}_minus_{right}"] = {
                e: stats(candidates[left], candidates[right], truth[e], idx) for e in ENDS
            }

        kd_paths = [eval_pred_dir / f"kd_{s}.csv" for s in SEEDS]
        ds_paths = [eval_pred_dir / f"ds_{s}.csv" for s in SEEDS]
        all_endpoint_mae = {
            "ordinary_kd": endpoint_maes_multi(kd_paths, "native"),
            "posthoc_signed_kd": endpoint_maes_multi(kd_paths, "posthoc_signed"),
            "decoupled_shift_gru": endpoint_maes_multi(ds_paths, "decoupled_cal"),
            "decoupled_shift_gru_full": endpoint_maes_multi(ds_paths, "decoupled_full"),
            "two_slot_lookup_fixed": endpoint_maes_multi([lk_csv], "fixed_010"),
            "two_slot_lookup_cal": endpoint_maes_multi([lk_csv], "cal_selected"),
        }

        # Paired high-minus-low separation gap on first_ABA
        y_aba = truth["first_ABA"]
        hi_idx = (y_aba[:, 1] > y_aba[:, 0]).astype(int)
        pair_gaps = {}
        for name, arr in candidates.items():
            # arr shape (3, count, 2)
            gaps = np.where(hi_idx[None, :] == 1, arr[:, :, 1] - arr[:, :, 0], arr[:, :, 0] - arr[:, :, 1])
            pair_gaps[name] = {
                "mean_gap": float(gaps.mean()),
                "correct_order_rate": float((gaps > 0).mean()),
            }

        results[regime] = {
            "pairs": eval_count,
            "unique_return_prefixes": len(ids),
            "locked_scales": scales,
            "scores_vs_ordinary_kd": vs_native,
            "gates": gates,
            "head_to_head": head_to_head,
            "all_endpoint_mae": all_endpoint_mae,
            "first_ABA_pair_gaps": pair_gaps,
        }

    return {
        "study": "decoupled-shift-v1",
        "eval_range": [eval_start, eval_count],
        "seeds": list(SEEDS),
        "bootstrap": {"draws": 10000, "seed": 43121, "unit": "source pair"},
        "regimes": results,
    }


def evaluate_once(out: Path, device: str, blocked: list):
    assert_disjoint_seeds()
    lock = json.loads((out / "lock.json").read_text(encoding="utf-8"))
    verify_files(ROOT, lock["sources_sha256"])
    verify_files(out, lock["artifacts_sha256"])

    eval_start, eval_count = lock["ranges"]["eval"]
    receipt_files = {"lock.json": digest(out / "lock.json")}
    if (out / "ablation_gate.json").exists():
        receipt_files["ablation_gate.json"] = digest(out / "ablation_gate.json")
    if (out / "exp_a").exists():
        for ckpt in sorted((out / "exp_a").glob("*.pt")):
            receipt_files[f"exp_a/{ckpt.name}"] = digest(ckpt)
    receipt_files.update(lock["artifacts_sha256"])

    for regime in REGIMES:
        rdir = out / regime
        edir = rdir / "eval"
        edir.mkdir(parents=True, exist_ok=False)
        emit(edir, generate_episodes(eval_start, eval_count, regime), [], [])
        receipt_files[f"{regime}/eval/inputs.jsonl"] = digest(edir / "inputs.jsonl")
        receipt_files[f"{regime}/eval/targets.csv"] = digest(edir / "targets.csv")

        mdir = rdir / "models"
        heads = json.loads((rdir / "posthoc_heads.json").read_text(encoding="utf-8"))
        scales = lock["locked_regimes"][regime]["scales"]
        pack = predict_split_arrays(edir, eval_start, eval_count, mdir, heads, device)

        pdir = rdir / "eval_predictions"
        pdir.mkdir(parents=True, exist_ok=False)
        data_ids = pack["data_ids"]

        lk_last = pack["lookup_last_all"]
        lk_full = pack["lookup_full_all"]
        lk_diff = lk_full - lk_last
        lk_path = pdir / "lookup.csv"
        write_csv(
            lk_path,
            ["id", "last", "fixed_010", "cal_selected", "full_100"],
            zip(
                data_ids,
                lk_last,
                lk_last + scales["two_slot_lookup_fixed"] * lk_diff,
                lk_last + scales["two_slot_lookup_cal"] * lk_diff,
                lk_full,
                strict=True,
            ),
        )
        receipt_files[f"{regime}/eval_predictions/lookup.csv"] = digest(lk_path)

        for idx_s, s in enumerate(SEEDS):
            kd_nat = pack["kd_native_all"][idx_s]
            kd_sh = pack["kd_shift_all"][idx_s]
            kd_path = pdir / f"kd_{s}.csv"
            write_csv(
                kd_path,
                ["id", "native", "posthoc_signed", "posthoc_full"],
                zip(
                    data_ids,
                    kd_nat,
                    kd_nat + scales["posthoc_signed_kd"] * kd_sh,
                    kd_nat + kd_sh,
                    strict=True,
                ),
            )
            receipt_files[f"{regime}/eval_predictions/kd_{s}.csv"] = digest(kd_path)

            ds_loc = pack["ds_local_all"][idx_s]
            ds_mem = pack["ds_mem_all"][idx_s]
            ds_nat = pack["ds_native_all"][idx_s]
            ds_path = pdir / f"ds_{s}.csv"
            write_csv(
                ds_path,
                ["id", "local_only", "decoupled_cal", "decoupled_full", "native_gated"],
                zip(
                    data_ids,
                    ds_loc,
                    ds_loc + scales["decoupled_shift_gru"] * ds_mem,
                    ds_loc + ds_mem,
                    ds_nat,
                    strict=True,
                ),
            )
            receipt_files[f"{regime}/eval_predictions/ds_{s}.csv"] = digest(ds_path)

    result = score_eval_from_disk(out)
    json_file(out / "result.json", result)
    receipt_files["result.json"] = digest(out / "result.json")
    json_file(
        out / "receipt.json",
        {
            "utc": datetime.now(timezone.utc).isoformat(),
            "script_sha256": digest(Path(__file__)),
            "protected_path_attempts": blocked,
            "files": receipt_files,
        },
    )
    print("Wrote", out / "result.json", "and", out / "receipt.json", flush=True)


def verify_all(out: Path):
    receipt = json.loads((out / "receipt.json").read_text(encoding="utf-8"))
    if receipt["protected_path_attempts"]:
        raise ValueError(f"Protected path access attempted: {receipt['protected_path_attempts']}")
    verify_files(out, receipt["files"])
    replayed = score_eval_from_disk(out)
    stored = json.loads((out / "result.json").read_text(encoding="utf-8"))
    if replayed != stored:
        raise ValueError("Replayed result.json differs from stored artifact")
    print("PASS exact hash and metric replay for", out, flush=True)


def main():
    blocked = install_guard()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "stage", choices=["exp_a", "lock", "evaluate", "verify", "all"]
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "results/decoupled-shift-v1",
    )
    parser.add_argument(
        "--device",
        default="cuda" if torch.cuda.is_available() else "cpu",
        choices=["cuda", "cpu"],
    )
    args = parser.parse_args()
    if args.stage == "exp_a":
        run_exp_a(args.out, args.device, blocked)
    elif args.stage == "lock":
        prepare_and_lock(args.out, args.device, blocked)
    elif args.stage == "evaluate":
        evaluate_once(args.out, args.device, blocked)
    elif args.stage == "verify":
        verify_all(args.out)
    elif args.stage == "all":
        run_exp_a(args.out, args.device, blocked)
        prepare_and_lock(args.out, args.device, blocked)
        evaluate_once(args.out, args.device, blocked)
        verify_all(args.out)


if __name__ == "__main__":
    main()
