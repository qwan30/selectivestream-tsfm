"""Development-only synthetic repeat and phase-shift controls for frozen readouts."""
import argparse
import csv
import json
import tempfile
from pathlib import Path

import numpy as np

from engine import Config, episode
from pilot_data import DAY, Library, load
from score_b2 import table_policy


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("run",type=Path)
    cli.add_argument("out",type=Path)
    args = cli.parse_args()
    with np.load(args.run / "train.npz") as train:
        library = Library(train["x"],train["y"])
    k = json.loads((args.run/"calibration.json").read_text())["neighbors"]
    output = []
    for pattern,shift in (("repeats",0),("phase_shift_30min",30)):
        trace = np.zeros((12,DAY),dtype=int)
        base = np.arange(DAY)%60 < 15
        trace[:10] = 6 * base
        trace[10:] = 6 * np.roll(base,shift)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            np.savez(root/"wave.npz",days=np.arange(1,13),invocations=trace,duration_ms=np.full(12,1000))
            meta = root/"metadata.tsv"
            meta.write_text("app_id\towner_id\tsplit\tmemory_mb\tnpz\nwave\tsynthetic\tdev\t512\twave.npz\n")
            app = load(meta)[0]
        # The first shifted day tests a stale prior day. The second already contains adaptation.
        origin = 10*DAY
        tables = library.predict(app.features[origin:origin+DAY])
        for mode in ("recent","history"):
            r = episode(DAY,app.arrivals(origin,"midpoint"),table_policy(tables,mode,k),Config(memory_mb=512))
            output.append([pattern,mode,r.requests,r.cold_starts,r.wasted_gb_seconds,r.rum])
    with args.out.open("x",encoding="utf-8",newline="") as f:
        w=csv.writer(f,delimiter="\t",lineterminator="\n")
        w.writerow("pattern policy requests cold_starts wasted_gb_seconds rum".split())
        w.writerows(output)


if __name__ == "__main__":
    main()
