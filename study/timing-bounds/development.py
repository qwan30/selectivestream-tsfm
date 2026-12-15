"""Fixed development frame and matched CPU confirmation of integer-RUM certificates."""
import argparse
import csv
import hashlib
import json
import random
import statistics
import sys
import time
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

import psutil
import z3

from bounds import base_bound, certify, trial_schedules
from common import Case, DEN, MINUTE, score, uniform
from exact import threshold_solver
from oracle import schedules

HERE = Path(__file__).resolve().parent
METHODS = ("placements", "enumeration", "event_smt", "timing_rules_smt")
FAMILIES = ("sparse", "regular", "burst", "change_drain")
SECONDS = 20


def development_cases():
    for family_index, family in enumerate(FAMILIES):
        for replicate in range(2):
            for variant in range(4):
                rng = random.Random(68571 + 100 * family_index + 10 * replicate + variant)
                n = 2 + (variant + replicate) % 3
                cap = 1 + (variant + 2*replicate) % 3
                if family == "sparse":
                    counts = [int(i == 0 or (replicate == 1 and i == n-1)) for i in range(n)]
                    durations = (1, 80, 1300, 7000)
                elif family == "regular":
                    counts = [1 + replicate] * n
                    durations = (750, 5000, 22000, 39000)
                elif family == "burst":
                    counts = [0] * n
                    counts[replicate % n] = cap + 2 + variant
                    durations = (50, 1010, 25001, 75000)
                else:
                    counts = [1] + [0] * (n-2) + [cap + 1]
                    durations = (1300, 41000, 60001, 80400)
                marks = tuple(tuple(rng.choice(durations) for _ in range(k)) for k in counts)
                tapes = ((0,)*n, (cap,)*n, (1,)*n, tuple((i+replicate) % (cap+1) for i in range(n)))
                yield family, replicate, variant, Case(f"{family}_{replicate}_{variant}", marks, tapes[variant],
                                                       cap, (808, 5000)[replicate])


def panel(case):
    yield from trial_schedules(case)
    rng = random.Random(20261203)
    for _ in range(64):
        yield tuple(tuple(sorted(rng.randrange(MINUTE) for _ in row)) for row in case.marks)


def assess(case, method, seconds=SECONDS):
    start = time.perf_counter()
    deadline = start + seconds
    reference = score(case, uniform(case))
    limit = max(reference, DEN) // 10
    witness = uniform(case)
    lower = 0
    upper = base_bound(case, reference)
    paths = visited = 0
    used = "shared-placements"

    def observe(placement):
        nonlocal lower, witness, visited
        visited += 1
        error = abs(score(case, placement)-reference)
        if error > lower:
            lower, witness = error, placement

    for placement in panel(case):
        observe(placement)
        if lower > limit:
            break
    if lower <= limit < upper and method != "placements":
        if method == "timing_rules_smt":
            result = certify(case)
            upper = result["upper"]
            observe(result["witness"])
            used = result["rule"]
        elif (all(t >= case.cap for t in case.targets)
              or (case.cap == 1 and not any(case.targets) and sum(bool(m) for m in case.marks) == 1)):
            # Both classical fixed-order FIFO specializations use extrema in the common panel.
            for placement in trial_schedules(case):
                observe(placement)
            upper = lower
            used = "known-fifo"
        if lower <= limit < upper and method == "enumeration":
            # Depth-first enumeration of ordered offsets, including aliases at coincident times.
            used = "ordered-enumeration"
            for placement in schedules(case, [range(MINUTE)] * len(case.marks)):
                if time.perf_counter() >= deadline - 0.01:
                    break
                observe(placement)
                if lower > limit:
                    break
            else:
                upper = lower
        if lower <= limit < upper and method in ("event_smt", "timing_rules_smt"):
            result = threshold_solver(case, max(0, deadline - time.perf_counter() - .025))
            used += "+event-smt"
            paths = result["paths"]
            if result["status"] == "within":
                upper = min(upper, limit)
            elif result["status"] == "above":
                observe(result["witness"])
    decision_s = time.perf_counter()-start
    if not 0 <= lower <= upper or abs(score(case, witness)-reference) != lower:
        raise RuntimeError(f"invalid certificate in {method} for {case.name}")
    elapsed = time.perf_counter()-start
    status = "above" if lower > limit else "within" if upper <= limit else "unknown"
    if decision_s > seconds:
        # Discard any post-deadline inference. The trivial interval with the uniform witness is unconditional.
        status, lower, upper, witness = "unknown", 0, base_bound(case, reference), uniform(case)
    return dict(status=status, rule=used, reference=reference, lower=lower, upper=upper, limit=limit,
                witness=json.dumps(witness, separators=(",",":")), replay_calls_in_panel_and_audit=visited,
                smt_regions=paths, decision_s=decision_s, wall_s=elapsed)


def stable_fields(row):
    return {k:v for k,v in row.items() if k in ("family", "replicate", "variant", "name", "method", "status")}


def run(out):
    frozen = json.loads((HERE/"dev-freeze.json").read_text())
    for name, digest in frozen["inputs"].items():
        if hashlib.sha256((HERE/name).read_bytes()).hexdigest() != digest:
            raise RuntimeError(f"development input changed: {name}")
    out.mkdir(exist_ok=False, parents=True)
    instances = list(development_cases())
    (out/"cases.json").write_text(json.dumps([asdict(c) for _,_,_,c in instances], indent=2)+"\n")
    started = datetime.now(timezone.utc)
    cpu, clock = time.process_time(), time.perf_counter()
    rows = []
    with (out/"dev.tsv").open("x", encoding="utf8", newline="") as file:
        for family, rep, var, case in instances:
            for method in METHODS:
                before = time.process_time()
                observation = assess(case, method)
                row = dict(family=family, replicate=rep, variant=var, name=case.name, method=method,
                           **observation, cpu_s=time.process_time()-before)
                if not rows:
                    writer = csv.DictWriter(file, fieldnames=row, delimiter="\t", lineterminator="\n")
                    writer.writeheader()
                writer.writerow(row)
                rows.append(row)
            file.flush()
            print(case.name, "/".join(r["status"] for r in rows[-4:]), flush=True)
    summaries = {}
    for method in METHODS:
        subset = [r for r in rows if r["method"] == method]
        times = sorted(r["wall_s"] for r in subset)
        summaries[method] = dict(
            resolved=sum(r["status"]!="unknown" for r in subset),
            within=sum(r["status"]=="within" for r in subset), above=sum(r["status"]=="above" for r in subset),
            p50_wall_s=statistics.median(times), p95_wall_s=times[30], cpu_s=sum(r["cpu_s"] for r in subset),
            by_family={f:sum(r["status"]!="unknown" for r in subset if r["family"]==f) for f in FAMILIES})
    # Freeze tie preference for the stronger exact comparator, then enumeration, then witness sampling.
    baseline = max(("event_smt", "enumeration", "placements"), key=lambda m:summaries[m]["resolved"])
    candidate = summaries["timing_rules_smt"]
    best = summaries[baseline]
    difference = (candidate["resolved"]-best["resolved"])/len(instances)
    positive = [f for f in FAMILIES if candidate["by_family"][f] > best["by_family"][f]]
    decision = dict(started_utc=started.isoformat(), elapsed_s=time.perf_counter()-clock, cpu_s=time.process_time()-cpu,
                    peak_working_set_bytes=getattr(psutil.Process().memory_info(),"peak_wset",None),
                    python=sys.version, z3=z3.get_version_string(), cases=len(instances), methods=summaries,
                    baseline=baseline, absolute_coverage_gain=difference, improved_families=positive,
                    numerical_gate=(difference >= .15 and len([f for f in positive if f!="sparse"])>=2),
                    classifications_sha256=hashlib.sha256(json.dumps([stable_fields(r) for r in rows],
                    sort_keys=True).encode()).hexdigest())
    (out/"decision.json").write_text(json.dumps(decision,indent=2)+"\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)
