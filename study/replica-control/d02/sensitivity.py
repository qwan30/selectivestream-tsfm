"""Replay public Azure 2021 invocation times and two within-minute reconstructions."""

import argparse
import csv
import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal, ROUND_FLOOR, ROUND_HALF_UP
from itertools import combinations
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent
ENGINE = HERE.parent / "replay/engine.py"
sys.path.insert(0, str(ENGINE.parent))
from engine import Config, MINUTE, Request, episode

RAR = HERE / "AzureFunctionsInvocationTraceForTwoWeeksJan2021.rar"
RAR_SHA = "8bb5d1c82e89e467062b6582996232df24edfebadbaF3287A8C985CA178BA92D".lower()
REV = "77ed9f007086c68a9780a2091a1259523fef508d"
WINS = {"day2": 86400_000, "day3": 172800_000}
MINUTES = 360
POLICIES = {
    "zero": lambda obs: 0,
    "one": lambda obs: 1,
    "last_busy": lambda obs: (obs.previous_busy_pod_ms + MINUTE - 1) // MINUTE,
}
SCHEDULES = ("inferred", "uniform", "simultaneous")


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def decoded(line):
    app, func, end_text, duration_text = line.rstrip(b"\r\n").split(b",")
    end, duration = Decimal(end_text.decode("ascii")), Decimal(duration_text.decode("ascii"))
    if not end.is_finite() or not duration.is_finite() or duration < 0:
        raise ValueError("invalid end time or service duration")
    start = int(((end - duration) * 1000).to_integral_value(rounding=ROUND_FLOOR))
    service = int((duration * 1000).to_integral_value(rounding=ROUND_HALF_UP))
    return app.decode("ascii"), func.decode("ascii"), start, max(1, service), service == 0


def stream(unrar, visit):
    checksum = hashlib.sha256()
    nbytes = nrows = peak_child = 0
    with subprocess.Popen([str(unrar), "p", "-inul", str(RAR),
                           "AzureFunctionsInvocationTraceForTwoWeeksJan2021.txt"],
                          stdout=subprocess.PIPE, bufsize=1024 * 1024) as proc:
        child = psutil.Process(proc.pid)
        with proc.stdout as reader:
            header = reader.readline()
            if header.strip() != b"app,func,end_timestamp,duration":
                raise ValueError("unexpected schema")
            checksum.update(header)
            nbytes += len(header)
            for line in reader:
                checksum.update(line)
                nbytes += len(line)
                nrows += 1
                visit(*decoded(line))
                if nrows % 10000 == 0 and proc.poll() is None:
                    try:
                        peak_child = max(peak_child, child.memory_info().peak_wset)
                    except psutil.NoSuchProcess:
                        pass
        if proc.wait() != 0:
            raise RuntimeError("archive streaming failed")
    if nbytes != 305388316:
        raise ValueError(f"wrong decompressed length {nbytes}")
    return checksum.hexdigest(), nrows, peak_child


def scheduled(tick, values, schedule):
    for i, (original, service) in enumerate(values):
        if schedule == "uniform":
            offset = (2 * i + 1) * MINUTE // (2 * len(values))
        elif schedule == "simultaneous":
            offset = MINUTE // 2
        else:
            offset = original
        yield Request(tick * MINUTE + offset, service)


def tsv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, rows[0], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def group_hash(key):
    return hashlib.sha256(("replica-v1|D02|" + "|".join(key)).encode("ascii")).hexdigest()


def run(destination, unrar):
    destination.mkdir(parents=True, exist_ok=False)
    start = time.perf_counter()
    cpu_start = time.process_time()
    stamp = datetime.now(timezone.utc).isoformat()
    code_hashes = {p.name: sha(p) for p in (Path(__file__), ENGINE, HERE / "protocol.md")}
    if sha(RAR) != RAR_SHA:
        raise ValueError("pinned compressed trace hash mismatch")
    first_day = set()

    def register(app, func, start_ms, service_ms, floored):
        if 0 <= start_ms < 86400_000:
            first_day.add((app, func))

    first_sha, total, child_peak1 = stream(unrar, register)
    cohort = sorted(first_day, key=lambda pair: (group_hash(pair), pair))[:256]
    selected = set(cohort)
    tsv(destination / "cohort.tsv",
        [dict(app=a, func=f, selection_hash=group_hash((a, f))) for a, f in cohort])
    events = defaultdict(lambda: defaultdict(list))
    floors = Counter()

    def collect(app, func, start_ms, service_ms, floored):
        key = (app, func)
        if key not in selected:
            return
        for window, base in WINS.items():
            if base <= start_ms < base + MINUTES * MINUTE:
                tick, offset = divmod(start_ms - base, MINUTE)
                events[key, window][tick].append((offset, service_ms))
                floors[window] += int(floored)

    second_sha, second_total, child_peak2 = stream(unrar, collect)
    if (first_sha, total) != (second_sha, second_total):
        raise ValueError("trace differs across passes")
    print(f"Read {total:,} rows twice, selected {len(cohort)} of {len(first_day)} first-day pairs.", flush=True)
    rows = []
    totals = defaultdict(Counter)
    for (app, func) in cohort:
        for window in WINS:
            ticks = events[(app, func), window]
            for values in ticks.values():
                values.sort(key=lambda row: row[0])
            expected = sum(len(v) for v in ticks.values())
            busy = sum(duration for v in ticks.values() for _, duration in v)
            for schedule in SCHEDULES:
                def arrivals(tick):
                    return scheduled(tick, ticks.get(tick, ()), schedule)

                for startup in (808, 5000):
                    config = Config(startup_ms=startup, memory_mb=1000, cap=32, ramp=32)
                    for policy_name, policy in POLICIES.items():
                        result = episode(MINUTES, arrivals, policy, config)
                        if result.requests != expected or result.busy_pod_ms != busy:
                            raise RuntimeError("conservation of requests/service failed")
                        metrics = dict(requests=result.requests, completed=len(result.latencies_ms),
                                       represented_func_minutes=MINUTES, cold_starts=result.cold_starts,
                                       wasted_gb_seconds=result.wasted_gb_seconds,
                                       busy_pod_ms=result.busy_pod_ms,
                                       idle_ready_pod_ms=result.wasted_pod_ms-result.startup_pod_ms,
                                       starting_pod_ms=result.startup_pod_ms, queue_ms=result.queued_ms,
                                       drain_wasted_gb_seconds=result.terminal_wasted_gb_seconds,
                                       drain_busy_pod_ms=result.terminal_busy_pod_ms, rum=result.rum)
                        rows.append(dict(app=app, func=func, window=window, schedule=schedule,
                                         startup_ms=startup, policy=policy_name, **metrics))
                        totals[window, schedule, startup, policy_name].update(metrics)
    tsv(destination / "by-function.tsv", rows)
    agg = [dict(window=w, schedule=s, startup_ms=t, policy=p, **m)
           for (w, s, t, p), m in sorted(totals.items())]
    tsv(destination / "totals.tsv", agg)
    contrasts = []
    for window in WINS:
        for startup in (808, 5000):
            for left, right in combinations(POLICIES, 2):
                def difference(schedule):
                    return totals[window, schedule, startup, left]["rum"] - totals[window, schedule, startup, right]["rum"]

                inferred = difference("inferred")
                for schedule in ("uniform", "simultaneous"):
                    value = difference(schedule)
                    contrasts.append(dict(window=window, startup_ms=startup, left=left, right=right,
                                          schedule=schedule, inferred_delta=inferred, reconstructed_delta=value,
                                          sign_reversal=inferred*value < 0))
    tsv(destination / "contrasts.tsv", contrasts)
    if code_hashes["engine.py"] != sha(ENGINE):
        raise RuntimeError("shared engine changed during this run")
    output_hashes = {p.name: sha(p) for p in destination.glob("*.tsv")}
    elapsed = time.perf_counter() - start
    record = dict(run_id=destination.name, revision=REV, command=subprocess.list2cmdline(sys.argv),
                  started_utc=stamp, ended_utc=datetime.now(timezone.utc).isoformat(), elapsed_s=elapsed,
                  parent_cpu_s=time.process_time()-cpu_start, seed="deterministic", python=platform.python_version(),
                  platform=platform.platform(), cpu=platform.processor(), logical_cpus=os.cpu_count(),
                  parent_peak_rss_bytes=psutil.Process().memory_info().peak_wset,
                  child_peak_rss_bytes=max(child_peak1, child_peak2),
                  rss_definition="Windows peak working set; decompressor observed every 10000 records",
                  compressed_sha256=RAR_SHA, compressed_bytes=RAR.stat().st_size, raw_sha256=first_sha,
                  raw_bytes=305388316, raw_rows=total, rows_floored_to_1ms=dict(floors),
                  first_day_functions=len(first_day), selected_functions=len(cohort),
                  source_code_sha256=code_hashes, output_sha256=output_hashes,
                  output_tsv_bytes=sum(p.stat().st_size for p in destination.glob("*.tsv")),
                  decompressed_bytes_written_to_disk=0, strict_reversals=sum(c["sign_reversal"] for c in contrasts))
    (destination / "receipt.json").write_text(json.dumps(record, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(record, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--unrar", type=Path, default=Path(r"C:\Program Files\WinRAR\UnRAR.exe"))
    args = parser.parse_args()
    run(args.destination, args.unrar)
