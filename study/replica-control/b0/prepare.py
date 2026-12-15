"""Index identifiers before projecting selected development workloads from D01."""
import argparse
import csv
import hashlib
import json
import math
import pickletools
import re
import tarfile
import time
import zipfile
from collections import Counter, defaultdict
from functools import cache
from pathlib import Path

import numpy as np
import pandas as pd
import psutil

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
DATA = STUDY.parents[1] / "data/public/replica-control"
AZURE = DATA / "azurefunctions-2019.tar.xz"
IBM = DATA / "app_configs.pickle"
ARCHIVE = STUDY / "femux/upstream/plots/data/faascache_data/faascache_results.zip"
OPENDC = STUDY.parent / "feasibility-2026-12-02/opendc-azure-collection.json"
PINS = {
    AZURE: "aff8b3ca7240a41a109e4ee598e0a96e45fcb92e7b8395ac19cb3748cd260d89",
    IBM: "242a5e7d15cb3a729060d27e293a8fb652aee31be9a6412174afd9d677f6b724",
    ARCHIVE: "c701fecb41a7379934e75e951cbfe3c877f35cc23296e51f2d267f7a5f03433d",
    OPENDC: "1d3043142bdc663938ffc2b6af6885a81ce08d7607283a052f5729541580eaac",
}
WINDOW = {"train": (1, 8), "calibration": (9, 10), "dev": (11, 12), "test": (13, 14)}
HEX64 = re.compile(r"[0-9a-f]{64}")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


@cache
def bucket(source, owner):
    h = hashlib.sha256(f"replica-v1|{source}|{owner}".encode()).hexdigest()
    return int(h[:8], 16) % 100


def role(owner):
    b = bucket("D01", owner)
    return "train" if b < 60 else "calibration" if b < 70 else "dev" if b < 85 else "test"


def tsv(path, columns, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(columns.split())
        w.writerows(rows)


def members():
    with tarfile.open(AZURE, "r|xz") as archive:
        for info in archive:
            match = re.fullmatch(r"(app_memory_percentiles|function_durations_percentiles|invocations_per_function_md)\.anon\.d(\d\d)\.csv", info.name)
            if match:
                f = archive.extractfile(info)
                header = f.readline().decode("utf-8-sig").strip().split(",")
                if header[:2] != ["HashOwner", "HashApp"]:
                    raise ValueError(info.name)
                yield match[1], int(match[2]), header, f


def minutes(payload):
    vals = np.fromstring(payload.strip(), dtype=np.int64, sep=",")
    if vals.shape != (1440,) or (vals < 0).any():
        raise ValueError("Expected 1,440 nonnegative invocation counts")
    return vals


def make_frame(out):
    opendc = {r["function_id"]: r["file"] for r in json.loads(OPENDC.read_text())["files"]}
    with zipfile.ZipFile(ARCHIVE) as z:
        faas = {arg for op, arg, _ in pickletools.genops(z.read("10_min_keepalive_results.pickle"))
                if isinstance(arg, str) and HEX64.fullmatch(arg)}
    if len(faas) != 2517 or len(opendc) != 169:
        raise ValueError("Unexpected number of exposed identifiers")
    apps, linked, memory, counts, durs = {}, {}, {}, Counter(), Counter()
    for kind, day, header, f in members():
        inv = kind.startswith("invocations")
        if day != 1 and not inv:
            continue
        for row in f:
            owner_b, app_b, rest = row.split(b",", 2)
            app, owner = app_b.decode(), owner_b.decode()
            if inv:
                if apps.setdefault(app, owner) != owner:
                    raise ValueError("Azure app has multiple owners")
                func, _, payload = rest.split(b",", 2)
                key = func.decode()
                if key in opendc:
                    linked[key] = (owner, app)
                if day == 1 and role(owner) != "test":
                    counts[app] += int(minutes(payload).sum())
            elif role(owner) != "test":
                v = rest.split(b",", 4)
                if kind.startswith("app_memory"):
                    value = float(v[1] or b"nan")
                    if math.isfinite(value) and value > 0:
                        memory[app] = max(1, round(value))
                else:
                    mean, n = float(v[1] or b"nan"), int(v[2] or 0)
                    if math.isfinite(mean) and mean > 0 and n > 0:
                        durs[app] += n
    by_owner = defaultdict(set)
    exp = []
    for app in sorted(faas):
        owner = apps.get(app, "")
        exp.append(("FeMux-11L", app, owner, app, "archive diagnostics"))
        if owner:
            by_owner[owner].add("FeMux-11L")
    for key, filename in sorted(opendc.items()):
        owner, app = linked.get(key, ("", ""))
        exp.append(("D10", key, owner, app, filename))
        if owner:
            by_owner[owner].add("D10")
    tsv(out / "exposure.tsv", "source inspected_id mapped_owner mapped_app evidence", exp)
    frame, sizes = [], Counter()
    for app, owner in sorted(apps.items()):
        r = role(owner)
        lo, hi = WINDOW[r]
        exposure = "+".join(sorted(by_owner[owner]))
        why = "prior exposure within owner" if r == "test" and exposure else ""
        split = "excluded" if why else r
        frame.append(("D01", owner, app, split, lo, hi, exposure or "ID-only at registration", why))
        sizes["D01/" + split] += 1
    ibm = pd.read_pickle(IBM)[["NamespaceHash", "AppHash"]]
    if ibm.AppHash.nunique() != len(ibm) or ibm.isna().any().any():
        raise ValueError("IBM identity schema")
    for owner, app in sorted(ibm.itertuples(index=False, name=None)):
        r, lo, hi = ("calibration", 1, 28) if bucket("D03", owner) < 50 else ("test", 36, 62)
        frame.append(("D03", owner, app, r, lo, hi, "configuration IDs only", ""))
        sizes["D03/" + r] += 1
    tsv(out / "splits.tsv", "source_id source_group_id app_id split start end exposure exclusion_reason", frame)
    ranked = sorted((a for a in counts if a in memory and a in durs), key=lambda a: hashlib.sha256(("pilot-v1|" + a).encode()).digest())
    selection, population = {}, {}
    for r, quotas in (("train", [6,5,5]), ("calibration", [3,3,2]), ("dev", [4,4,4])):
        used = set()
        for (lo, hi), limit in zip(((1,100),(101,1000),(1001,14400)), quotas, strict=True):
            candidates = [a for a in ranked if role(apps[a]) == r and lo <= counts[a] <= hi]
            population[f"{r}/{lo}-{hi}"] = len(candidates)
            n = 0
            for app in candidates:
                owner = apps[app]
                if owner in used:
                    continue
                selection[app] = (owner, r, memory[app], lo, hi, counts[app])
                used.add(owner)
                n += 1
                if n == limit:
                    break
            if n != limit:
                raise ValueError(f"Insufficient {r}/{lo}-{hi} owners")
    return selection, dict(sizes), population, len(linked), len(faas.intersection(apps))


def project(out, selection):
    out.mkdir(exist_ok=True)
    horizon = {a: WINDOW[row[1]][1] for a, row in selection.items()}
    cnt = {a: np.zeros((d,1440), dtype=np.int64) for a,d in horizon.items()}
    duration_stats = {a: np.zeros((d,2)) for a,d in horizon.items()}
    for kind, day, _, f in members():
        if kind.startswith("app_memory") or day > 12:
            continue
        for row in f:
            _, app_b, rest = row.split(b",",2)
            app = app_b.decode()
            if day > horizon.get(app, 0):
                continue
            if kind.startswith("invocations"):
                cnt[app][day-1] += minutes(rest.split(b",",2)[-1])
            else:
                _, mean, n, _ = rest.split(b",",3)
                mean, n = float(mean or b"nan"), int(n or 0)
                if math.isfinite(mean) and mean > 0 and n > 0:
                    duration_stats[app][day-1] += [mean*n, n]
    meta = []
    for app, (owner,r,memory,lo,hi,first_n) in selection.items():
        avg, last = [], 1000
        for total, n in duration_stats[app]:
            if n:
                last = max(1, round(total/n))
            avg.append(last)
        if int(cnt[app][0].sum()) != first_n:
            raise ValueError("Projection lost requests")
        dest = out / f"{app}.npz"
        np.savez_compressed(dest, invocations=cnt[app], duration_ms=np.array(avg), days=np.arange(1,horizon[app]+1))
        meta.append((app,owner,r,memory,dest.name,lo,hi,first_n,digest(dest)))
    tsv(out / "metadata.tsv","app_id owner_id split memory_mb npz day1_stratum_lo day1_stratum_hi day1_requests sha256",meta)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    out = parser.parse_args().output
    start = time.perf_counter()
    for path, pin in PINS.items():
        if digest(path) != pin:
            raise ValueError(f"Wrong input hash: {path.name}")
    selection, sizes, population, mapped_d10, mapped_femux = make_frame(out)
    project(out / "b0/pilot", selection)
    files = [out / "splits.tsv",out / "exposure.tsv",out / "b0/pilot/metadata.tsv"]
    result = dict(source_sha256={p.name:h for p,h in PINS.items()}, apps=sizes, pilot_frame=population,
                  matched_opendc=mapped_d10, matched_femux=mapped_femux,
                  result_sha256={p.name:digest(p) for p in files}, wall_seconds=time.perf_counter()-start,
                  process_cpu_s=sum(psutil.Process().cpu_times()[:2]), peak_rss_bytes=psutil.Process().memory_info().peak_wset,
                  pilot_bytes=sum(p.stat().st_size for p in (out / "b0/pilot").iterdir()))
    (out / "b0/receipt.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
