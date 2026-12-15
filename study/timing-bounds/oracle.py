"""Exhaustive offset checks against independent pod-lifetime accounting."""

import argparse
from collections import deque
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
from itertools import combinations_with_replacement
import json
import math
import os
from pathlib import Path
import platform
import time

from common import Case, COLD_UNIT, DEN, ENGINE_SHA, MINUTE, WASTE_UNIT, check_schedule, components, uniform


@dataclass
class Pod:
    born: int
    phase: str
    transition: int | None


def independent_components(case, schedule):
    """Explicit pod identities; total lifetime minus useful service gives exact wasted ms."""
    check_schedule(case, schedule)
    pods = []
    fifo = deque()
    retention = cold = lifetime = completed = 0

    def assign_and_retire(now):
        nonlocal lifetime
        survivors = []
        excess = max(0, len(pods) - retention)
        for pod in pods:
            if pod.phase == "idle":
                if fifo:
                    pod.phase, pod.transition = "busy", now + fifo.popleft()
                elif excess:
                    excess -= 1
                    lifetime += now - pod.born
                    continue
            survivors.append(pod)
        pods[:] = survivors

    def settle(boundary, include):
        nonlocal completed
        while True:
            first = min((p.transition for p in pods if p.transition is not None), default=None)
            if first is None or first > boundary or (first == boundary and not include):
                return
            for pod in pods:
                if pod.transition == first:
                    completed += int(pod.phase == "busy")
                    pod.phase, pod.transition = "idle", None
            assign_and_retire(first)

    for minute, (offsets, marks, target) in enumerate(zip(schedule, case.marks, case.targets)):
        tick = minute * MINUTE
        settle(tick, False)
        retention = min(target, case.cap)
        pods.extend(Pod(tick, "starting", tick + case.startup) for _ in range(max(0, retention-len(pods))))
        assign_and_retire(tick)
        for offset, mark in zip(offsets, marks):
            now = tick + offset
            settle(now, True)
            fifo.append(mark)
            assign_and_retire(now)
            if len(pods) < case.cap and len(fifo) > sum(p.phase == "starting" for p in pods):
                pods.append(Pod(now, "starting", now + case.startup))
                cold += 1
                retention = max(retention, len(pods))
    end = len(case.targets) * MINUTE
    settle(end, False)
    retention = 0
    assign_and_retire(end)
    settle(math.inf, True)
    if pods or fifo or completed != sum(map(len, case.marks)):
        raise AssertionError("independent lifetime simulation did not drain")
    wasted = lifetime - sum(map(sum, case.marks))
    if wasted < 0:
        raise AssertionError("negative waste")
    return cold, wasted


def schedules(case, grids):
    def visit(prefix):
        minute = len(prefix)
        if minute == len(grids):
            yield prefix
            return
        for arrivals in combinations_with_replacement(grids[minute], len(case.marks[minute])):
            yield from visit((*prefix, arrivals))
    yield from visit(())


def enumerate_case(case, grids):
    mid = uniform(case)
    if len(grids) != len(case.marks):
        raise ValueError("need one ordered finite grid per minute")
    for grid, middle in zip(grids, mid):
        if (not grid or grid[0] < 0 or grid[-1] >= MINUTE
                or any(a >= b for a, b in zip(grid, grid[1:])) or any(t not in grid for t in middle)):
            raise ValueError("grids must have distinct ordered offsets and contain the midpoint reference")
    expected = math.prod(math.comb(len(g)+len(m)-1, len(m)) for g, m in zip(grids, case.marks))
    count = 0
    low = high = center = arglow = arghigh = None
    for placement in schedules(case, grids):
        cold, waste = components(case, placement)
        if (cold, waste) != independent_components(case, placement):
            raise AssertionError(f"pod counters disagree for {case.name} {placement}")
        value = COLD_UNIT * cold + WASTE_UNIT * waste
        if placement == mid:
            center = value
        if low is None or value < low:
            low, arglow = value, placement
        if high is None or value > high:
            high, arghigh = value, placement
        count += 1
    if count != expected or center is None:
        raise AssertionError("incomplete enumeration")
    error = max(center-low, high-center)
    return dict(count=count, minimum=low, maximum=high, argmin=arglow, argmax=arghigh,
                midpoint_score=center, max_abs_error=error, within=10*error <= max(center, DEN))


def controls():
    full = (range(MINUTE),)
    yield Case("cold_single_all_ms", ((1000,),), (0,), cap=1), full
    yield Case("reserved_single_all_ms", ((1,),), (1,), cap=1), full
    yield from finite_controls()


def finite_controls():
    cases = (
        Case("cap_one_same_ms_queue", ((40000, 40000, 1),), (1,), cap=1, startup=0),
        Case("change_at_tick", ((60000,), (5,)), (1, 0), cap=1, startup=0),
        Case("ready_tie_and_scale_out", ((808, 1400, 17),), (1,), cap=2),
        Case("cross_tick_fifo", ((60003, 2000), (1, 70)), (2, 0), cap=2),
        Case("drain_long_setup", ((4, 7),), (1,), cap=2, startup=60010),
        Case("idle_then_burst", ((), (30, 40), (3,)), (0, 3, 1), cap=2),
        Case("empty", ((), ()), (1, 0), cap=2),
    )
    fixed = {0, 1, 807, 808, 809, 30000, 59998, 59999}
    for case in cases:
        yield case, tuple(tuple(sorted(fixed.union(m))) for m in uniform(case))


def run(destination):
    import psutil

    start, cpu = time.perf_counter(), time.process_time()
    rows = []
    for case, grids in controls():
        result = enumerate_case(case, grids)
        domain = ["0..59999" if isinstance(g, range) else list(g) for g in grids]
        rows.append(dict(case=asdict(case), grids=domain, **result))
    digest = {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
              for name in ("common.py", "oracle.py", "test_oracle.py")}
    profile = dict(wall_seconds=time.perf_counter()-start, process_cpu_seconds=time.process_time()-cpu,
                   peak_working_set_bytes=getattr(psutil.Process().memory_info(), "peak_wset", None),
                   ended_utc=datetime.now(timezone.utc).isoformat(), cpu=platform.processor(),
                   logical_cpus=os.cpu_count(), python=platform.python_version(), psutil=psutil.__version__)
    destination.mkdir(parents=True, exist_ok=True)
    for name, data in (("oracle-results.json", dict(denominator=DEN, cases=rows, engine_sha256=ENGINE_SHA)),
                       ("oracle-profile.json", dict(source_sha256=digest, **profile))):
        with (destination / name).open("x", encoding="utf8") as file:
            json.dump(data, file, indent=2)
            file.write("\n")
    print(f"{len(rows)} cases, {sum(r['count'] for r in rows):,} schedules with exact counter checks.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    run(cli.parse_args().destination)
