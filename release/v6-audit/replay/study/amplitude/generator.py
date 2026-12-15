"""Paired noisy cosine simulator and prefix-only forecast components."""
import hashlib
import random
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
FIT = ROOT / "results/matched-budget-v1/fit/long/students"
sys.path.insert(0, str(ROOT / "colab"))
from first_return_pilot import predict_student, rule_components
from run_colab_ultra_v1 import BASE, wave_cos

REGIMES = ("aligned", "phase_jitter")
SEEDS = tuple(range(401, 406))


def stream(pair_id, name):
    return random.Random(hashlib.sha256(f"amplitude-v1/{pair_id}/{name}".encode()).digest())


def amplitude(small, condition):
    if condition not in ("near", "control"):
        raise ValueError(f"Unknown condition {condition!r}")
    return (0.1 if condition == "near" else 3.0) if small else 2.0


def prefix_design(pair_id, regime):
    rng = stream(pair_id, "prefix")
    order = rng.sample([1, 2], 2)
    cue = rng.choice(order)
    maintenance = [round(BASE + rng.gauss(0, 0.25), 6) for _ in range(rng.choice((60, 84, 108)))]
    signs = {tag: rng.choice((-1, 1)) for tag in order}
    phase = {tag: rng.randrange(12) if regime == "phase_jitter" else 0 for tag in order}
    return order, cue, maintenance, signs, phase


def categories(pair_id, member, order):
    rng = stream(pair_id, f"category/{member}")
    return {tag: bool(rng.getrandbits(1)) for tag in order}


def prefix(pair_id, regime, member, condition):
    order, cue, maintenance, signs, phase = prefix_design(pair_id, regime)
    small = categories(pair_id, member, order)
    rng = stream(pair_id, f"past-noise/{member}")
    values = [
        round(BASE + wave_cos((1 - 2 * member) * signs[tag] * amplitude(small[tag], condition),
                              step + phase[tag]) + rng.gauss(0, 0.15), 6)
        for tag in order for step in range(48)
    ]
    return dict(history=values + maintenance,
                tags=[tag for tag in order for _ in range(48)] + [0] * len(maintenance),
                next_tag=cue)


def future(pair_id, regime, member, condition):
    order, cue, _, signs, _ = prefix_design(pair_id, regime)
    small = categories(pair_id, member, order)
    old = (1 - 2 * member) * signs[cue] * amplitude(small[cue], condition)
    new = stream(pair_id, "novel-amplitude").uniform(-6, 6)
    noise = stream(pair_id, f"future-noise/{member}").gauss(0, 0.15)
    return dict(y_aba=round(BASE + old + noise, 6), y_abc=round(BASE + new + noise, 6))


def generate(starts, per_regime, *, mode, conditions=("near", "control")):
    if mode not in ("features", "labels"):
        raise ValueError(f"Unknown mode {mode!r}")
    if mode == "features":
        import torch

        torch.set_num_threads(1)
    frames = []
    for regime, start in zip(REGIMES, starts, strict=True):
        for first in range(start, start + per_regime, 128):
            records, histories = [], []
            for pair_id in range(first, min(first + 128, start + per_regime)):
                for member in (0, 1):
                    for condition in conditions:
                        record = dict(regime=regime, pair_id=pair_id, member=member, condition=condition)
                        if mode == "labels":
                            record.update(future(pair_id, regime, member, condition))
                        else:
                            row = prefix(pair_id, regime, member, condition)
                            components = rule_components(row)
                            record.update(anchor=components["anchor"], sign=components["sign_shift"],
                                          mean=components["mean_shift"], lookup=components["matched_shift"])
                            histories.append(row)
                        records.append(record)
            frame = pd.DataFrame(records)
            if mode == "features":
                for seed in SEEDS:
                    _, shift = predict_student(FIT / f"kd-{seed}.pt", histories, "cpu")
                    frame[f"long_{seed}"] = shift
            frames.append(frame)
    return pd.concat(frames, ignore_index=True)

