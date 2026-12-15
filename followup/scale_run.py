"""Select ordinary-KD readout strength on inspected dev, then forecast one new dev block."""

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import numpy as np

from evaluation.score import digest, load_rows
from followup.scale_score import (
    COUNT,
    ENDS,
    SEEDS,
    START,
    choose,
    draws,
    keys,
    stats,
    verify_files,
)
from pilot.data import ROOT, RANGES, episodes, json_file
from scripts.build_gold import SPLITS, emit, write_csv

PREV = ROOT / "results/gate-followup-v1"
PROTOCOL = ROOT / "study/KD_SCALE_PROTOCOL.md"


def guard():
    blocked = []

    def check(event, args):
        if (
            event in {"open", "os.listdir", "os.scandir"}
            and args
            and isinstance(args[0], (str, bytes, os.PathLike))
        ):
            parts = os.fsdecode(args[0]).replace(chr(92), "/").lower().split("/")
            if any(
                s in {"golden", "sealed_heldout", "calibration", "calibration_val"}
                for s in parts
            ):
                blocked.append(str(args[0]))
                raise PermissionError("Access to a protected study path")

    sys.addaudithook(check)
    return blocked


def select(out, blocked):
    out.mkdir(parents=True, exist_ok=False)
    old = json.loads((PREV / "lock.json").read_text())
    blocks = [
        *RANGES.values(),
        *SPLITS.values(),
        (old["fresh_pair_start"], old["fresh_pair_count"]),
    ]
    fresh = set(range(START, START + COUNT))
    if any(fresh.intersection(range(a, a + n)) for a, n in blocks):
        raise ValueError("Overlapping sample registration")
    receipt = json.loads((PREV / "receipt.json").read_text())["artifact_sha256"]
    paths = ["lock.json", "heads.json", "fresh_dev/targets.csv"] + [
        f"predictions/{s}_kd_{m}.csv" for s in SEEDS for m in ("native", "signed")
    ]
    verify_files(PREV, {p: receipt[p] for p in paths})
    sources = {
        name: sha
        for name, sha in old["sources"].items()
        if name.endswith(".py")
        or "/kd/model.pt" in name
        or name.endswith("requirements-pilot-windows.txt")
    }
    verify_files(ROOT, sources)
    ids, y = keys(PREV / "fresh_dev", old["fresh_pair_start"], old["fresh_pair_count"])

    def previous(name):
        forecasts = []
        for s in SEEDS:
            records = load_rows(PREV / f"predictions/{s}_kd_{name}.csv", "prediction")
            forecasts.append(np.array([records[k][1] for k in ids]).reshape(-1, 2))
        return np.stack(forecasts)

    base, full = previous("native"), previous("signed")
    idx = draws(base.shape[1])
    rows = []
    for i in range(1, 41):
        scale = i / 40
        pred = base + scale * (full - base)
        a, b = [stats(pred, base, y[e], idx) for e in ENDS]
        rows.append(
            (scale, a["delta"], b["ci95"][1], b["delta"], *a["ci95"], b["ci95"][0])
        )
    selected = choose([r[:3] for r in rows])
    write_csv(
        out / "selection.csv",
        [
            "scale",
            "return_delta",
            "novel_upper",
            "novel_delta",
            "return_lower",
            "return_upper",
            "novel_lower",
        ],
        rows,
    )
    for path in [
        Path(__file__),
        ROOT / "followup/run.py",
        ROOT / "followup/scale_score.py",
        PROTOCOL,
        PREV / "receipt.json",
        *(PREV / p for p in paths),
    ]:
        sources[path.resolve().relative_to(ROOT).as_posix()] = digest(path)
    json_file(
        out / "lock.json",
        {
            "utc": datetime.now(timezone.utc).isoformat(),
            "scale": selected,
            "start": START,
            "count": COUNT,
            "selection_sha256": digest(out / "selection.csv"),
            "sources": sources,
            "protected_path_attempts": blocked,
        },
    )
    print(
        "Locked", selected, next(row for row in rows if row[0] == selected), flush=True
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
    verify_files(out, {"selection.csv": lock["selection_sha256"]})
    if (START, COUNT) != (lock["start"], lock["count"]):
        raise ValueError("Unexpected evaluation range")
    folder = out / "fresh_dev"
    folder.mkdir(exist_ok=False)
    with patch.dict(RANGES, {"scale_dev": (START, COUNT)}):
        emit(folder, (r for r in episodes("scale_dev") if r[1][2] in ENDS), [], [])
    data = Prefixes(folder, "cpu")
    cues, mask = boundary_inputs(folder)
    if not mask.all() or len(data.ids) != 2 * COUNT:
        raise ValueError("Expected one boundary origin per stream")
    heads = json.loads((PREV / "heads.json").read_text())
    torch.set_num_threads(2)
    with torch.inference_mode():
        for s in SEEDS:
            model = load_model(ROOT / f"results/pilot-v1/final/{s}/kd/model.pt", "cpu")
            f, h = encode(model, data)
            native = model.read(f, h, data.cue)[0].numpy().astype(float)
            head = {int(k): v for k, v in heads[f"{s}_kd_signed"].items()}
            correction = adjust(h.numpy(), cues, mask, head)
            write_csv(
                out / f"pred_{s}.csv",
                ["id", "native", "selected", "full"],
                zip(
                    data.ids,
                    native,
                    native + lock["scale"] * correction,
                    native + correction,
                    strict=True,
                ),
            )
    files = [
        "lock.json",
        "selection.csv",
        "fresh_dev/targets.csv",
        "fresh_dev/inputs.jsonl",
        *[f"pred_{s}.csv" for s in SEEDS],
    ]
    json_file(
        out / "receipt.json",
        {
            "utc": datetime.now(timezone.utc).isoformat(),
            "files": {k: digest(out / k) for k in files},
            "protected_path_attempts": blocked,
        },
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["select", "evaluate"])
    p.add_argument("out", type=Path)
    args = p.parse_args()
    (select if args.stage == "select" else evaluate)(args.out, guard())
