"""Noisy cosine simulator extracted from study/amplitude/generator.py for CPU-only scoring."""

import hashlib
import math
import random

BASE = 8.0
REGIMES = ("aligned", "phase_jitter")


def wave_cos(amp: float, i: int) -> float:
    return amp * (1.0 + math.cos(math.tau * i / 12.0)) / 2.0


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
