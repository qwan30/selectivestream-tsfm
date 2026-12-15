"""Replay only the two registered D02 development windows on local CPU."""

import argparse
import contextlib
import csv
import json
import platform
import shutil
import subprocess
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import psutil

from pilot_policy import ROOT, policy_tapes

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import sensitivity as d02
from engine import Config, MINUTE, episode, from_tape

DAY = 1440
END = 2 * DAY + d02.MINUTES
OLD = HERE.parent / "d02-sensitivity-001"


class PrefixData:
    def __init__(self, cohort):
        self.counts = {key: np.zeros(END, dtype=int) for key in cohort}
        self.samples = defaultdict(lambda: [0, 0])
        self.events = defaultdict(lambda: defaultdict(list))

    def collect(self, app, func, start, service, floored):
        key = (app, func)
        if not 0 <= start < END * MINUTE or key not in self.counts:
            return
        minute, offset = divmod(start, MINUTE)
        day, tick = divmod(minute, DAY)
        self.counts[key][minute] += 1
        if day < 2 and start + service < (day + 1) * DAY * MINUTE:
            stats = self.samples[key, day]
            stats[0] += service
            stats[1] += 1
        if day in (1, 2) and tick < d02.MINUTES:
            self.events[key, f"day{day + 1}"][tick].append((offset, service))

    def service_priors(self, key):
        priors = [1000]
        for day in (0, 1):
            total, n = self.samples[key, day]
            priors.append(round(total/n) if n else 1000)
        return priors

    def demand(self, key):
        priors = np.repeat(self.service_priors(key), DAY)[:END]
        return self.counts[key] * priors / MINUTE


def hashes():
    sources = [HERE / name for name in ("protocol.md", "registration.json", "pilot_policy.py", "run.py")]
    sources += [d02.ENGINE, HERE.parent / "sensitivity.py", OLD / "cohort.tsv", OLD / "receipt.json",
                ROOT / "replay/prepare_b2.py", ROOT / "replay/pilot_data.py",
                ROOT / "femux/partition_models.py", ROOT / "femux/b2-router-aligned.json",
                ROOT / "femux/requirements-lock.txt"]
    return {p.relative_to(ROOT).as_posix(): d02.sha(p) for p in sources}


def get_inputs(unrar):
    prior = json.loads((OLD / "receipt.json").read_text())
    if d02.sha(d02.RAR) != d02.RAR_SHA or d02.sha(OLD / "cohort.tsv") != prior["output_sha256"]["cohort.tsv"]:
        raise ValueError("unexpected D02 archive or cohort hash")
    with (OLD / "cohort.tsv").open(encoding="utf8") as src:
        cohort = [(r["app"], r["func"]) for r in csv.DictReader(src, delimiter="\t")]
    if len(cohort) != len(set(cohort)) or len(cohort) != 115:
        raise ValueError("invalid support for the original D02 cohort")
    data = PrefixData(cohort)
    digest, nrows, peak = d02.stream(unrar, data.collect)
    if (digest, nrows) != (prior["raw_sha256"], prior["raw_rows"]):
        raise ValueError("D02 raw file mismatch")
    return cohort, data, dict(raw_sha256=digest, raw_records=nrows, unrar_sampled_peak_bytes=peak)


def score_function(key, data):
    demand = data.demand(key)
    femux, quantile, arms = policy_tapes(demand, DAY)
    rows, tapes = [], {}
    for window, base in d02.WINS.items():
        start = base // MINUTE - DAY
        sl = slice(start, start + d02.MINUTES)
        ticks = data.events[key, window]
        for values in ticks.values():
            values.sort(key=lambda value: value[0])
        count = sum(map(len, ticks.values()))
        busy = sum(service for values in ticks.values() for _, service in values)
        tapes[f"{window}_arm"] = arms[sl]
        policies = {"femux_port": femux[sl], "quantile60": quantile[sl]}
        for name, targets in policies.items():
            tapes[f"{window}_{name}"] = targets
        for schedule in d02.SCHEDULES:
            arrivals = [list(d02.scheduled(i, ticks.get(i, ()), schedule)) for i in range(d02.MINUTES)]
            for i, group in enumerate(arrivals):
                if ([r.service_ms for r in group] != [mark for _, mark in ticks.get(i, ())]
                        or any(r.arrival_ms // MINUTE != i for r in group)):
                    raise RuntimeError("request pairing failed")
            for startup in (808, 5000):
                cfg = Config(startup_ms=startup, memory_mb=1000, cap=32, ramp=32)
                for name, targets in policies.items():
                    listed = targets.tolist()
                    result = episode(d02.MINUTES, arrivals.__getitem__, from_tape(listed), cfg)
                    if (result.requests != count or len(result.latencies_ms) != count or result.busy_pod_ms != busy
                            or [t.requested for t in result.ticks] != listed):
                        raise RuntimeError("time, request or action conservation failed")
                    rows.append(dict(app=key[0], func=key[1], window=window, schedule=schedule,
                                     startup_ms=startup, policy=name, requests=count, completed=len(result.latencies_ms),
                                     busy_pod_ms=busy, wasted_pod_ms=result.wasted_pod_ms, cold_starts=result.cold_starts,
                                     rum=result.rum, drain_wasted_pod_ms=result.terminal_wasted_pod_ms,
                                     startup_pod_ms=result.startup_pod_ms))
    return rows, tapes


def run(out, unrar):
    registration = json.loads((HERE / "registration.json").read_text())
    if registration["protocol_sha256"] != d02.sha(HERE / "protocol.md"):
        raise RuntimeError("registration no longer matches the protocol")
    started = datetime.now(timezone.utc)
    start, cpu = time.perf_counter(), time.process_time()
    out.mkdir(parents=True, exist_ok=False)
    free = shutil.disk_usage(out).free
    code = hashes()
    engine_revision = subprocess.check_output(["git", "-C", str(ROOT / "femux/upstream"), "rev-parse", "HEAD"], text=True).strip()
    if engine_revision != json.loads((ROOT / "femux/b2-router-aligned.json").read_text())["revision"]:
        raise RuntimeError("upstream FeMux revision mismatch")
    subprocess.run(["git", "-C", str(ROOT / "femux/upstream"), "diff", "--quiet", "HEAD", "--", "code"], check=True)
    cohort, data, receipt = get_inputs(unrar)
    read_s = time.perf_counter() - start
    rows, manifest, all_tapes = [], [], {}
    with (out / "forecaster.log").open("x", encoding="utf8") as log:
        for index, key in enumerate(cohort):
            with contextlib.redirect_stdout(log):
                parts, tapes = score_function(key, data)
            rows.extend(parts)
            prefix = f"k{index:03d}"
            all_tapes.update({f"{prefix}_{label}": array for label, array in tapes.items()})
            manifest.append(dict(key=prefix, app=key[0], func=key[1], day1_prior_ms=1000,
                                 day2_prior_ms=data.service_priors(key)[1], day3_prior_ms=data.service_priors(key)[2]))
            if (index + 1) % 20 == 0:
                print(f"{index+1}/{len(cohort)} functions, {time.perf_counter()-start:.1f} s", flush=True)
    d02.tsv(out / "by-function.tsv", rows)
    d02.tsv(out / "functions.tsv", manifest)
    np.savez_compressed(out / "actions.npz", **all_tapes)
    if code != hashes():
        raise RuntimeError("source changed while scoring")
    receipt.update(started_utc=started.isoformat(), ended_utc=datetime.now(timezone.utc).isoformat(),
                   registration=registration, compressed_sha256=d02.RAR_SHA, code_sha256=code, upstream_commit=engine_revision,
                   run_id=out.name, python=sys.version, platform=platform.platform(),
                   elapsed_s=time.perf_counter()-start, cpu_s=time.process_time()-cpu, input_read_s=read_s,
                   parent_peak_working_set_bytes=psutil.Process().memory_info().peak_wset,
                   free_before_bytes=free, free_after_bytes=shutil.disk_usage(out).free, decompressed_disk_bytes=0,
                   selected_pairs=len(cohort), selected_apps=len(set(a for a, _ in cohort)),
                   policy_episodes=len(rows), output_sha256={p.name: d02.sha(p) for p in sorted(out.iterdir())})
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf8")
    print(f"Completed {len(rows)} episodes in {receipt['elapsed_s']:.2f} seconds.", flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("out", type=Path)
    cli.add_argument("--unrar", type=Path, default=Path(r"C:\Program Files\WinRAR\UnRAR.exe"))
    args = cli.parse_args()
    run(args.out, args.unrar)
