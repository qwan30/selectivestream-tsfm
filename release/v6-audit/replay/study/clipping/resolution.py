"""CPU resolution study. Arrays are ordered by pair, then member, within each block."""
import argparse
import io
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy.optimize import bisect

import run_study as base

ROOT = base.ROOT
RUN = ROOT / "results/resolution"
PROTOCOL = base.HERE / "RESOLUTION.md"
LOCK = ROOT / "resolution-freeze.json"
REVIEW = RUN / "method-review.json"
BLOCKS = {81: 32768, 82: 16384, 83: 32768, 84: 16384, 85: 65536, 86: 65536,
          87: 32768, 88: 32768, 89: 32768, 90: 32768, 91: 32768}
PROBS = {83: .5, 84: .5, 86: .5, 87: .25, 88: .60, 89: .75}
CELLS = tuple(range(85, 92))
NAMES = ("anchor", "sign", "two", "clip", "fixed")
RUN_ID = "resolution-v1"


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path, record):
    base.write_once(path, base.json_bytes(record))


def rng(block, channel):
    return np.random.default_rng([860601, block, channel])


def design(block):
    n = BLOCKS[block]
    sign = rng(block, 1).choice([-1, 1], size=(n, 1)) * np.array([1, -1])
    u = rng(block, 2).random((n, 2))
    magnitude = np.where(u < PROBS[block], 2., .1) if block in PROBS else 1.5 * u
    return sign * magnitude


def features(block):
    n = BLOCKS[block]
    b = rng(block, 3).normal(8, .25, (n, 12)).round(6).mean(1)
    phase = np.zeros(n, dtype=int)
    phase[n//2:] = rng(block, 4).integers(0, 12, n//2)
    w = (1 + np.cos((phase[:, None] + np.arange(48)) * (np.pi / 6))) / 2
    history = 8 + design(block)[:, :, None] * w[:, None, :]
    history += rng(block, 5).normal(0, .15, history.shape)
    x = 2 * (history.round(6).mean(2) - (8.15 if block == 90 else 8))
    return b.repeat(2), x.ravel()


def targets(block):
    n = BLOCKS[block]
    width = 4 if block == 91 else 6
    noise = rng(block, 6).normal(0, .15, (n, 2))
    novel = rng(block, 7).uniform(-width, width, (n, 1))
    return np.column_stack(((8 + design(block) + noise).ravel(), (8 + novel + noise).ravel())).round(6)


def steps(x, policy):
    a = abs(x)
    return (np.full_like(a, policy["sign"]), np.where(a < policy["threshold"], policy["low"], policy["high"]),
            np.minimum(a, policy["cap"]), np.where(a < .5, .1, np.sqrt(.83)))


def predict(block, policy):
    b, x = features(block)
    sizes = steps(x, policy)
    count = 4 if block in PROBS else 3
    return np.column_stack([b, *(b + np.sign(x)*s for s in sizes[:count]), x])


def fit(block):
    b, x = features(block)
    a, direction = abs(x), np.sign(x)
    offset = (b - 8) * direction
    def high(weight):
        v = np.mean((direction * weight)**2)
        if v == 0:
            return np.inf
        u = np.mean(offset * weight)
        return (np.sqrt(u*u + .42*v) - u) / v

    def difference(c):
        shift = direction * np.minimum(a, c)
        return np.mean(shift**2 + 2*(b-8)*shift) - .42

    candidates = []
    for t in np.arange(1, 61) / 40:
        small = a < t
        if small.all() or not small.any():
            continue
        for r in np.arange(41) / 40:
            w = np.where(small, r, 1.)
            h = high(w)
            if h <= 2:
                candidates.append((abs(w*h - a).mean(), t, r, h))
    loss, threshold, ratio, h = min(candidates)
    policy = dict(sign=high(1.), threshold=threshold, low=ratio*h, high=h,
                  cap=bisect(difference, 0, 2), proxy_mae=loss)
    costs = base.integrated_cost(predict(block, policy)[:, :4]).mean(0)
    if np.max(abs(costs - .035)) > 1e-10:
        raise ValueError("Calibration mismatch")
    return policy


def ci(loss, level=.95):
    return base.interval(base.pair_values(loss), level)


def verify(block, policy):
    h = base.integrated_cost(predict(block, policy)[:, :4])
    harms = [ci(k, .99) for k in h.T]
    diffs = [ci(h[:, 2]-k, .99) for k in h.T[:2]]
    if max(v["upper"] for v in harms) >= .045 or any(
            v["lower"] <= -.0025 or v["upper"] >= .0025 for v in diffs):
        raise ValueError("Verification failed")
    return dict(harms=harms, differences=diffs)


def score(block, matrix, truth, policy):
    p, x = matrix[:, :-1], matrix[:, -1]
    if not (len(p) == 2*BLOCKS[block] and np.isfinite(p).all() and np.isfinite(truth).all()):
        raise ValueError("Incomplete sample")
    aba = abs(p - truth[:, :1])
    abc = abs(p - truth[:, 1:])
    harm = abc - abc[:, :1]
    names = NAMES[:p.shape[1]]
    means = {k: dict(aba=aba[:, i].mean(), abc=abc[:, i].mean(), harm=ci(harm[:, i]))
             for i, k in enumerate(names)}
    contrasts = {}
    for i in (1, 2):
        contrasts[names[i]] = dict(aba=ci(aba[:, 3]-aba[:, i]), abc=ci(abc[:, 3]-abc[:, i]))
    saturated = abs(x) >= policy["cap"]
    groups = {}
    for label, keep in (("below", ~saturated), ("at", saturated)):
        groups[label] = dict(members=int(keep.sum()), harm=dict(zip(names, harm[keep].mean(0).tolist())),
                             aba=dict(zip(names, aba[keep].mean(0).tolist())))
    out = dict(pairs=len(p)//2, methods=means, clip_minus=contrasts, groups=groups)
    if block == 85:
        test = base.equivalence(base.pair_values(abc[:, 3]-abc[:, 2]))
        upper = contrasts["two"]["aba"]["upper"]
        checks = dict(aba=upper < 0, abc=test["p_tost"] < .05,
                      clip=means["clip"]["harm"]["upper"] < .05,
                      two=means["two"]["harm"]["upper"] < .05)
        out.update(tost=test, checks=checks, joint=all(checks.values()), size_reference=upper < -.01)
    return out


def hashes(files):
    return {p.relative_to(ROOT).as_posix(): base.digest(p) for p in files}


def register():
    RUN.mkdir(exist_ok=True)
    code = [PROTOCOL, Path(__file__).resolve(), base.HERE/"run_study.py", base.HERE/"simulator.py"]
    ledger = ["split\tblock_id\tsource_group_id\tusage_role\n"]
    for block, size in BLOCKS.items():
        split = "sealed_heldout" if block >= 85 else ("train_dev" if block%2 == 0 else "calibration_val")
        start = block*1000000
        ledger.extend(f"{split}\t{j}\t{j}\tunit\n" for j in range(start, start+size))
    base.write_once(RUN/"lineage.tsv", "".join(ledger).encode())
    registration = RUN/"registration.json"
    if not registration.exists():
        save(registration, dict(utc=now(), files=hashes(code+[RUN/"lineage.tsv"]),
                                runtime=base.runtime(), blocks=BLOCKS, seed=860601))
    print(base.digest(registration))


def check(files):
    for rel, expected in files.items():
        if base.digest(ROOT/rel) != expected:
            raise ValueError(rel)


def prepare():
    reg = base.read_json(RUN/"registration.json")
    check(reg["files"])
    if reg["runtime"] != base.runtime():
        raise ValueError("Runtime mismatch")
    pilot = base.controls()
    fixture = steps(np.array([.1, .5, 2.]), dict(sign=.4, threshold=.5, low=.1, high=.8, cap=.7))
    np.testing.assert_array_equal(fixture[1], [.1, .8, .8])
    np.testing.assert_array_equal(fixture[2], [.1, .5, .7])
    pilot["binary_boundary"] = "pass"
    save(RUN/"controls.json", pilot)
    plans = {key: fit(block) for key, block in (("continuous",81),("binary",83))}
    save(RUN/"policies.json", plans)
    save(RUN/"verification.json", {k:verify(i,plans[k]) for k,i in (("continuous",82),("binary",84))})
    protocol = PROTOCOL.relative_to(ROOT).as_posix()
    attempts = ["quadrature", "imbalance"]
    receipts = [dict(attempt_id=a, run_id=RUN_ID, status="completed", source_kind="measurement",
                     backend="NumPy and SciPy CPU", backend_version=base.runtime()["scipy"],
                     input=protocol, output="results/resolution/controls.json", outcome_class=c)
                for a,c in zip(attempts, ["positive_control","negative_control"])]
    base.write_once(RUN/"pilot.jsonl", "".join(json.dumps(r)+"\n" for r in receipts).encode())
    frozen = {**reg["files"], **hashes([RUN/n for n in
              ("registration.json","controls.json","policies.json","verification.json","pilot.jsonl")])}
    save(LOCK,dict(run_id=RUN_ID, executor_session="resolution-cpu", protocol=protocol,
         analysis=protocol, rubric=protocol, lineage="results/resolution/lineage.tsv",
         pilot_receipts="results/resolution/pilot.jsonl", expected_attempt_ids=attempts,
         require_pilot_controls=True, frozen_files=frozen))
    print(plans,base.digest(LOCK))


def binary(data):
    stream = io.BytesIO()
    np.save(stream, data, allow_pickle=False)
    return stream.getvalue()


def run(action):
    check(base.read_json(LOCK)["frozen_files"])
    if base.runtime() != base.read_json(RUN/"registration.json")["runtime"]:
        raise ValueError("Runtime mismatch")
    review = base.read_json(REVIEW)
    if (review["manifest_sha256"] != base.digest(LOCK) or review["run_id"] != RUN_ID
            or review["reviewer_session"] == "resolution-cpu" or review["verdict"] != "pass"):
        raise ValueError("Review required")
    plans = base.read_json(RUN/"policies.json")
    policies = {i:plans["binary" if i in PROBS else "continuous"] for i in CELLS}
    pred = {i:RUN/f"forecast-{i}.npy" for i in CELLS}
    truth = {i:RUN/f"targets-{i}.npy" for i in CELLS}
    receipt = RUN/"commit.json"
    if action == "commit":
        if any(p.exists() for p in truth.values()):
            raise ValueError("Already scored")
        for i in CELLS:
            base.write_once(pred[i],binary(predict(i,policies[i])))
        save(receipt,dict(utc=now(),files=hashes([LOCK,REVIEW,*pred.values()])))
        print(base.digest(receipt))
        return
    if hashes([LOCK,REVIEW,*pred.values()]) != base.read_json(receipt)["files"]:
        raise ValueError("Forecast commitment broken")
    if action == "score" and any(p.exists() for p in truth.values()):
        raise ValueError("Use replay")
    results = {}
    for i in CELLS:
        if action == "replay":
            if (pred[i].read_bytes() != binary(predict(i,policies[i])) or
                    truth[i].read_bytes() != binary(targets(i))):
                raise ValueError("Regeneration mismatch")
        else:
            base.write_once(truth[i],binary(targets(i)))
        results[i] = score(i,np.load(pred[i]),np.load(truth[i]),policies[i])
    data = base.json_bytes(dict(cells=results, files=hashes([receipt,*truth.values()])))
    if action == "replay":
        if data != (RUN/"metrics.json").read_bytes():
            raise ValueError("Score mismatch")
    else:
        base.write_once(RUN/"metrics.json",data)
    print(action,base.digest(RUN/"metrics.json"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["register","prepare","commit","score","replay"])
    cmd = parser.parse_args().action
    if cmd in ("register","prepare"):
        {"register":register,"prepare":prepare}[cmd]()
    else:
        run(cmd)
