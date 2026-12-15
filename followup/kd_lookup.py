"""Paired fresh-dev comparison of locked KD and streaming lookup corrections."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import numpy as np

from evaluation.score import digest, load_rows
from evaluation.stream_lookup import LookupState
from followup.scale_run import PREV, guard
from followup.scale_score import (
    ENDS,
    SEEDS,
    choose,
    draws,
    joint_decision,
    keys,
    stats,
    verify_files,
)
from pilot.data import ROOT, RANGES, episodes, json_file, load_inputs
from scripts.build_gold import SPLITS, emit, write_csv

START, COUNT = 105000, 1024
KD_SCALE, LOOKUP_SCALE = 0.475, 0.10
KD_RUN = ROOT / "results/kd-scale-v1"


def recommendation(kd_pass, lookup_pass, direct):
    if kd_pass and lookup_pass:
        return "kd" if direct["delta"] <= -0.20 and direct["ci95"][1] < 0 else "lookup"
    if kd_pass:
        return "kd"
    return "lookup" if lookup_pass else "neither"


def register(out, blocked):
    out.mkdir(parents=True, exist_ok=False)
    parent = json.loads((KD_RUN / "lock.json").read_text())
    verify_files(
        KD_RUN,
        {
            "lock.json": json.loads((KD_RUN / "receipt.json").read_text())["files"][
                "lock.json"
            ]
        },
    )
    verify_files(ROOT, parent["sources"])
    old = json.loads((PREV / "lock.json").read_text())
    start, n = old["fresh_pair_start"], old["fresh_pair_count"]
    ranges = [
        *RANGES.values(),
        *SPLITS.values(),
        (start, n),
        (parent["start"], parent["count"]),
    ]
    if (
        any(START < a + b and a < START + COUNT for a, b in ranges)
        or parent["scale"] != KD_SCALE
    ):
        raise ValueError("Invalid study range or locked KD scale")
    old_hashes = json.loads((PREV / "receipt.json").read_text())["artifact_sha256"]
    old_names = ["recent", "lookup", *[f"{s}_kd_native" for s in SEEDS]]
    paths = [f"predictions/{name}.csv" for name in old_names]
    verify_files(PREV, {p: old_hashes[p] for p in paths})
    ids, y = keys(PREV / "fresh_dev", start, n)

    def cached(name):
        preds = load_rows(PREV / "predictions" / f"{name}.csv", "prediction")
        return np.array([preds[k][1] for k in ids]).reshape(n, 2)

    recent, full = cached("recent"), cached("lookup")
    base = np.stack([cached(f"{s}_kd_native") for s in SEEDS])
    idx = draws(n)
    sweep = []
    for i in range(1, 41):
        a = i / 40
        pred = np.broadcast_to(recent + a * (full - recent), base.shape)
        ret, nov = [stats(pred, base, y[e], idx) for e in ENDS]
        sweep.append((a, ret["delta"], nov["ci95"][1], nov["delta"]))
    if choose([r[:3] for r in sweep]) != LOOKUP_SCALE:
        raise ValueError("Original lookup selection did not reproduce")
    write_csv(
        out / "lookup_selection.csv",
        ["scale", "return_delta", "novel_upper", "novel_delta"],
        sweep,
    )
    sources = dict(parent["sources"])
    for path in [
        Path(__file__),
        ROOT / "evaluation/stream_lookup.py",
        ROOT / "study/KD_LOOKUP_PROTOCOL.md",
        KD_RUN / "lock.json",
        KD_RUN / "receipt.json",
        *(PREV / p for p in paths),
    ]:
        sources[path.resolve().relative_to(ROOT).as_posix()] = digest(path)
    json_file(
        out / "lock.json",
        {
            "utc": datetime.now(timezone.utc).isoformat(),
            "range": [START, COUNT],
            "kd_scale": KD_SCALE,
            "lookup_scale": LOOKUP_SCALE,
            "sources": sources,
            "selection_sha256": digest(out / "lookup_selection.csv"),
            "protected_path_attempts": blocked,
        },
    )


def evaluate(out, blocked):
    import torch
    from followup.diagnose import encode
    from followup.run import boundary_inputs
    from followup.signed import adjust
    from pilot.student import Prefixes
    from pilot.diagnostics import load_model

    lock = json.loads((out / "lock.json").read_text())
    verify_files(ROOT, lock["sources"])
    verify_files(out, {"lookup_selection.csv": lock["selection_sha256"]})
    if (lock["kd_scale"], lock["lookup_scale"], *lock["range"]) != (
        KD_SCALE,
        LOOKUP_SCALE,
        START,
        COUNT,
    ):
        raise ValueError("Run differs from lock")
    folder = out / "fresh_dev"
    folder.mkdir(exist_ok=False)
    with patch.dict(RANGES, {"lookup_comparison": (START, COUNT)}):
        records = (r for r in episodes("lookup_comparison") if r[1][2] in ENDS)
        emit(folder, records, [], [])
    values = []
    for row in load_inputs(folder):
        state = LookupState()
        for val, tag in zip(row["history"], row["tags"], strict=True):
            state.observe(val, tag)
        value = state.last + LOOKUP_SCALE * (
            state.forecast(row["next_tag"]) - state.last
        )
        values.append((row["id"], value))
    write_csv(out / "lookup.csv", ["id", "prediction"], values)
    heads = json.loads((PREV / "heads.json").read_text())
    torch.set_num_threads(2)
    data = Prefixes(folder, "cpu")
    cue, mask = boundary_inputs(folder)
    if len(data.ids) != 2 * COUNT or not mask.all():
        raise ValueError("Incomplete boundary inputs")
    with torch.inference_mode():
        for s in SEEDS:
            model = load_model(ROOT / f"results/pilot-v1/final/{s}/kd/model.pt", "cpu")
            fast, slow = encode(model, data)
            base = model.read(fast, slow, data.cue)[0].numpy().astype(float)
            head = {int(k): v for k, v in heads[f"{s}_kd_signed"].items()}
            kd = base + KD_SCALE * adjust(slow.numpy(), cue, mask, head)
            write_csv(
                out / f"kd_{s}.csv",
                ["id", "native", "scaled"],
                zip(data.ids, base, kd, strict=True),
            )
    names = [
        "lock.json",
        "lookup_selection.csv",
        "fresh_dev/inputs.jsonl",
        "fresh_dev/targets.csv",
        "lookup.csv",
        *[f"kd_{s}.csv" for s in SEEDS],
    ]
    json_file(
        out / "receipt.json",
        {
            "utc": datetime.now(timezone.utc).isoformat(),
            "files": {k: digest(out / k) for k in names},
            "protected_path_attempts": blocked,
        },
    )


def score(out):
    receipt = json.loads((out / "receipt.json").read_text())
    verify_files(out, receipt["files"])
    lock = json.loads((out / "lock.json").read_text())
    for name in (
        "followup/kd_lookup.py",
        "followup/scale_score.py",
        "evaluation/score.py",
    ):
        verify_files(ROOT, {name: lock["sources"][name]})
    ids, y = keys(out / "fresh_dev", START, COUNT)

    def ordered(mapping, field):
        if set(mapping) != set(ids):
            raise ValueError("Prediction IDs differ")
        return np.array(
            [
                mapping[k][1] if field is None else float(mapping[k][0][field])
                for k in ids
            ]
        ).reshape(COUNT, 2)

    ls = ordered(load_rows(out / "lookup.csv", "prediction"), None)
    base, kd = [], []
    for s in SEEDS:
        r = load_rows(out / f"kd_{s}.csv", "scaled")
        kd.append(ordered(r, None))
        base.append(ordered(r, "native"))
    base, kd = np.stack(base), np.stack(kd)
    lookup = np.broadcast_to(ls, base.shape)
    if not all(np.isfinite(v).all() for v in [base, kd, lookup]):
        raise ValueError("Invalid forecast")
    idx = draws(COUNT)
    scores = {
        name: {e: stats(v, base, y[e], idx) for e in ENDS}
        for name, v in [("native", base), ("kd", kd), ("lookup", lookup)]
    }
    direct = {e: stats(kd, lookup, y[e], idx) for e in ENDS}
    gates = {
        name: joint_decision(*(scores[name][e] for e in ENDS))
        for name in ("kd", "lookup")
    }
    return {
        "pairs": COUNT,
        "streams": len(ids),
        "seeds": list(SEEDS),
        "scores_vs_native": scores,
        "kd_minus_lookup": direct,
        "gates": gates,
        "decision": recommendation(
            gates["kd"]["joint_pass"], gates["lookup"]["joint_pass"], direct[ENDS[0]]
        ),
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["lock", "evaluate", "score", "verify"])
    p.add_argument("out", type=Path)
    args = p.parse_args()
    blocked = guard()
    if args.stage == "lock":
        register(args.out, blocked)
    elif args.stage == "evaluate":
        evaluate(args.out, blocked)
    else:
        result = score(args.out)
        dest = args.out / "result.json"
        if args.stage == "score":
            json_file(dest, result)
        elif result != json.loads(dest.read_text()):
            raise ValueError("Replay differs")
        print(args.stage, result["decision"], result["kd_minus_lookup"])
