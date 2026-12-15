"""Build the panel inventory from public release and immutable CPU-partition receipts."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from author_archive import ROOT, FrameReader, REVISION, verified_file


def write_panel_report(result):
    original = json.loads((ROOT / "archive-receipt.json").read_text())
    run = ROOT / "partition-run-v2"
    receipt = json.loads((run / "receipt.json").read_text())
    blocks_path = run / "scored-blocks.tsv"
    if hashlib.sha256(blocks_path.read_bytes()).hexdigest() != receipt["artifact_hashes"][blocks_path.name]:
        raise ValueError("Changed block scores")
    blocks = pd.read_csv(blocks_path, sep="\t", float_precision="round_trip")
    apps = set(blocks.app)
    if len(apps) != receipt["apps"]:
        raise ValueError("App count mismatch")
    cols = ["panel","condition","status","variant","apps","window","raw_requests",
            "cs","wasted_GB_s","allocated_GB_s","RUM","cold_pct","allocated_pct_of_own_KA",
            "delta_RUM_vs_source","receipt","revision"]
    points = original["points"]["default"]
    rows = [["11 left", "released totals", "chấm lại archive", "default FeMux", 2511,
             "author per-app totals", None, points["cold_starts"], points["wasted_GB_seconds"], None,
             points["RUM"], None, None, 0, "femux/archive-receipt.json", REVISION],
            ["11 middle", "IceBreaker", "chưa tái lập", None, None, None, None, None, None,
             None, None, None, None, None, "femux/upstream/README.md", REVISION]]
    policies = {"10_min_keepalive": "10_min_keepalive",
                "offline_k10_femux": "default_StandardScaler_femux_Density_Linearity_Stationarity_Harmonics"}
    tables = {}
    with ZipFile(verified_file("plots/data/504_test.zip")) as z:
        for local, public in policies.items():
            with z.open(f"504_100_percent_test/{public}_cold_starts_wasted_mem.pickle") as stream:
                frame = FrameReader(stream).load()
            frame = frame.loc[frame.HashApp.isin(apps)]
            if set(frame.HashApp) != apps or len(frame) != len(apps):
                raise ValueError("Published app identity mismatch")
            tables[local] = frame
    for end in (34, 33):
        window = "literal panel, blocks [21,34)" if end == 34 else "common window, blocks [21,33)"
        raw = blocks.query("policy=='10_min_keepalive' and block>=21 and block<@end").raw_inv.sum()
        public_totals, generated_totals = {}, {}
        for local, frame in tables.items():
            public_totals[local] = np.array([sum(np.asarray(x)[21:end].sum() for x in frame[col])
                                             for col in ("NumColdStarts","MemAllocated","MemoryUsed")])
            group = blocks.query("policy==@local and block>=21 and block<@end")
            generated_totals[local] = group[["cs","alloc","used"]].sum().to_numpy()
        for label, totals in (("chấm lại archive", public_totals), ("chạy một phân vùng", generated_totals)):
            for local, (cs, alloc, used) in totals.items():
                cs_ref, alloc_ref, use_ref = public_totals[local]
                rum = .808*cs + (alloc-used)/99.69
                gap = rum - (.808*cs_ref + (alloc_ref-use_ref)/99.69)
                suffix = "; FeMux emitted through block 32" if end==34 and local!="10_min_keepalive" else ""
                variant = policies[local] if label == "chấm lại archive" else local
                rows.append(["11 right", "Azure dev owner intersection", label, variant, len(apps),
                             window+suffix, int(raw), int(cs), alloc-used, alloc, rum, cs*100/raw,
                             100*alloc/totals["10_min_keepalive"][1], gap,
                             "femux/partition-run-v2/receipt.json + pinned 504_test.zip", REVISION])
    rows.append(["11 right", "Aquatope competitor and complete application panel", "chưa tái lập",
                 "Aquatope", None, None, None, None, None, None, None, None, None, None,
                 "femux/upstream/README.md", REVISION])
    result_df = pd.DataFrame(rows, columns=cols).astype({"apps": "Int64", "raw_requests": "Int64", "cs": "Int64"})
    result_df.to_csv(result, sep="\t", index=False, float_format="%.10f", na_rep="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    write_panel_report(parser.parse_args().output)
