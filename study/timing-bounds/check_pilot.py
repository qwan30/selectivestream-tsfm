"""Adversarial validation using explicit pod lifetimes and full-domain solver queries."""

import hashlib
import json
import random
import sys
import time
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from bounds import certify
from common import COLD_UNIT, DEN, MINUTE, WASTE_UNIT, Case, uniform
from exact import threshold_solver
from oracle import independent_components

HERE = Path(__file__).resolve().parent


def independent_cost(case: Case, schedule: tuple) -> int:
    cold, wasted = independent_components(case, schedule)
    return COLD_UNIT * cold + WASTE_UNIT * wasted


def checked_lower(case: Case, cert: dict) -> int:
    reference = independent_cost(case, uniform(case))
    attained = abs(independent_cost(case, cert["witness"]) - reference)
    if cert["reference"] != reference or cert["lower"] != attained or not 0 <= attained <= cert["upper"]:
        raise AssertionError(f"Invalid certificate witness for {case.name}")
    return reference


def check_upper(case: Case, schedule: tuple, reference: int, upper: int) -> None:
    if abs(independent_cost(case, schedule) - reference) > upper:
        raise AssertionError(f"Upper bound excludes feasible cost for {case.name}")


def probe_cases() -> tuple[Case, ...]:
    return (
        Case("empty", ((), ()), (1, 0), 2, 808),
        Case("invariant_nonempty", ((1,),), (1,), 1, 808),
        Case("strict_nonempty", ((1000,),), (0,), 1, 808),
        Case("partialwarm", ((20,), (), (9,)), (1, 1, 1), 2, 808),
        Case("switch_ready_ties", ((807,), (60001,)), (1, 0), 2, 808),
        Case("long_before_drain", ((60000, 65000, 82800),), (1,), 3, 808),
        Case("long_across_action", ((120001, 180000), (60000,)), (1, 1), 2, 808),
        Case("all_pending_boundary", ((9, 1), (2,)), (2, 1), 3, 120000),
        Case("reactive_gaps", ((1600, 800), (), (3,)), (0, 0, 0), 1, 808),
        Case("ordinary_envelope", ((200, 800), (19,)), (0, 2), 2, 808),
    )


def run_audit() -> dict:
    start, cpu = time.perf_counter(), time.process_time()
    rng = random.Random(100827)
    counts = Counter()
    probes = []
    for case in probe_cases():
        cert = certify(case)
        ref = checked_lower(case, cert)
        result = threshold_solver(case, 1.5, error_limit=cert["upper"])
        if result["status"] == "above":
            check_upper(case, result["witness"], ref, cert["upper"])
            raise AssertionError("SMT disagrees with the independent scorer")
        probes.append(dict(case=asdict(case), **cert, query_status=result["status"],
                           paths=result["paths"], within=10*cert["upper"] <= max(ref, DEN),
                           above=10*cert["lower"] > max(ref, DEN)))

    # Independent direct evaluation gives coverage of ties, long marks, and
    # switch cases even if exhaustive symbolic path search times out.
    for i in range(150):
        bins = rng.randint(1, 4)
        cap = rng.randint(1, 3)
        start_ms = rng.choice((0, 1, 808, 59999, bins*MINUTE, 90444))
        marks = tuple(tuple(rng.choice((1, 2, 808, 40005, 60000, 85001, bins*MINUTE+3))
                            for _ in range(rng.randrange(4))) for _ in range(bins))
        targets = tuple(rng.randrange(cap+2) for _ in marks)
        if i % 3 == 0:
            targets = (targets[0],)*bins
        case = Case(f"stress_{i}", marks, targets, cap, start_ms)
        cert = certify(case)
        ref = checked_lower(case, cert)
        for attempt in range(42):
            possible = (0, 1, 807, 808, 809, 30000, 59998, 59999, rng.randrange(MINUTE))
            placement = tuple(tuple(sorted(rng.choice(possible) for _ in row)) for row in marks)
            check_upper(case, placement, ref, cert["upper"])
            counts[cert["rule"]] += 1

    # This forgery has a consistent, valid lower witness, allowing the check
    # to fail specifically by replaying a different feasible schedule.
    case = probe_cases()[2]
    actual = certify(case)
    forged = dict(actual, upper=actual["upper"]-1, lower=0, witness=uniform(case))
    checked_lower(case, forged)
    try:
        check_upper(case, actual["witness"], actual["reference"], forged["upper"])
    except AssertionError:
        corruption_detected = True
    else:
        raise AssertionError("Failed to reject intentionally false upper bound")

    names = ("common.py", "bounds.py", "proof.md", "oracle.py", "exact.py", "check_pilot.py")
    return dict(denominator=DEN, probes=probes, checked_stress_cases=150,
                schedule_checks_by_rule=dict(counts), corruption_detected=corruption_detected,
                corrupted_upper=forged["upper"], violating_cost_gap=actual["upper"],
                elapsed_s=time.perf_counter()-start, process_cpu_s=time.process_time()-cpu,
                source_sha256={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in names})


if __name__ == "__main__":
    record = run_audit()
    with Path(sys.argv[1]).open("x", encoding="utf8") as handle:
        json.dump(record, handle, indent=2)
        handle.write("\n")
    print(f"{sum(record['schedule_checks_by_rule'].values())} schedule checks; "
          f"full-domain checks {[r['query_status'] for r in record['probes']]}")
