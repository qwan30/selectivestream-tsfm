"""Audit the fixed D02 cohort and apply the registered app-deletion decision rule."""

import argparse
import csv
import hashlib
import io
import json
import math
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path

DAYS = ("day2", "day3")
SCHEDULES = ("inferred", "uniform", "simultaneous")
STARTUPS = (808, 5000)
POLICIES = ("femux_port", "quantile60")
METRICS = ("requests", "completed", "busy_pod_ms", "wasted_pod_ms", "cold_starts")
# At 1000 MB, RUM = 101/125 per cold start + 1/99690 per wasted pod-ms.
DENOMINATOR = 125 * 99690
REFERENCE = Path(__file__).resolve().parents[1] / "d02-sensitivity-001"


def numerator(metrics):
    return 101 * 99690 * metrics["cold_starts"] + 125 * metrics["wasted_pod_ms"]


def pinned_rows(name, digest):
    path = REFERENCE / name
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"pinned D02 input digest mismatch: {path}")
    return csv.DictReader(io.StringIO(raw.decode("utf-8-sig")), delimiter="\t")


def old_workloads():
    cohort = {(r["app"], r["func"]) for r in pinned_rows(
        "cohort.tsv", "71dc4178815747db6b108395dc46619b69b9bf08346aaf301a3014bfe283be95")}
    if len(cohort) != 115:
        raise ValueError("D02 cohort size mismatch")
    workloads = {}
    for row in pinned_rows("by-function.tsv", "23be41c865fb15d5b15aecc1e977ff3949c0ce5c23c339183d4566413da4c642"):
        if (row["schedule"], row["startup_ms"], row["policy"]) != ("inferred", "808", "zero"):
            continue
        key = row["app"], row["func"], row["window"]
        if key in workloads:
            raise ValueError(f"duplicate D02 reference row: {key}")
        workloads[key] = int(row["requests"]), int(row["busy_pod_ms"])
    if set(workloads) != {(a, f, d) for a, f in cohort for d in DAYS}:
        raise ValueError("D02 reference differs from the registered cohort")
    return workloads


def gather(rows, reference):
    totals = defaultdict(Counter)
    app_costs = Counter()
    expected = {(*key, sch, s, p) for key in reference for sch, s, p in product(SCHEDULES, STARTUPS, POLICIES)}
    seen = set()
    for row in rows:
        app, func, day = row["app"], row["func"], row["window"]
        schedule, startup, policy = row["schedule"], int(row["startup_ms"]), row["policy"]
        key = app, func, day, schedule, startup, policy
        if key not in expected or key in seen:
            raise ValueError(f"unknown or duplicate score row: {key}")
        seen.add(key)
        metrics = {m: int(row[m]) for m in METRICS}
        if min(metrics.values()) < 0 or metrics["cold_starts"] > metrics["requests"]:
            raise ValueError(f"invalid event or time counts: {key}")
        if ((metrics["requests"], metrics["busy_pod_ms"]) != reference[app, func, day]
                or metrics["completed"] != metrics["requests"]):
            raise ValueError(f"request or service conservation failed: {key}")
        units = numerator(metrics)
        if not math.isclose(float(row["rum"]), units / DENOMINATOR, abs_tol=1e-9, rel_tol=1e-12):
            raise ValueError(f"policy RUM does not match cost components: {key}")
        totals[day, schedule, startup, policy].update(metrics)
        app_costs[app, day, schedule, startup, policy] += units
    if seen != expected:
        raise ValueError(f"missing {len(expected - seen)} score rows")
    return totals, app_costs


def sign(value):
    return (value > 0) - (value < 0)


def evaluate(rows, reference):
    totals, costs = gather(rows, reference)
    apps = sorted({a for a, _, _ in reference})
    totals_rows = [dict(window=d, schedule=s, startup_ms=t, policy=p, **metrics,
                        rum_numerator=numerator(metrics), rum=numerator(metrics) / DENOMINATOR)
                   for (d, s, t, p), metrics in sorted(totals.items())]
    contrasts, omissions = [], []
    passed = {t: [] for t in STARTUPS}
    for startup, schedule in product(STARTUPS, SCHEDULES[1:]):
        days_passed = []
        for day in DAYS:
            def deltas(place):
                return {a: costs[a, day, place, startup, "quantile60"] - costs[a, day, place, startup, "femux_port"]
                        for a in apps}

            base, rebuilt = deltas("inferred"), deltas(schedule)
            left, right = sum(base.values()), sum(rebuilt.values())
            original = sign(left), sign(right)
            flip = original[0] * original[1] == -1
            impact = {a: rebuilt[a] - base[a] for a in apps}
            influential = min(apps, key=lambda a: (-abs(impact[a]), a))
            common = dict(window=day, schedule=schedule, startup_ms=startup)
            app_rows = []
            for app in apps:
                l_omit, r_omit = left - base[app], right - rebuilt[app]
                preserved = flip and (sign(l_omit), sign(r_omit)) == original
                app_rows.append(dict(**common, omitted_app=app, influence_rum=abs(impact[app]) / DENOMINATOR,
                                     omitted_inferred_delta=l_omit / DENOMINATOR, omitted_placement_delta=r_omit / DENOMINATOR,
                                     omitted_strict_flip=l_omit * r_omit < 0, survives_omission=preserved))
            omissions.extend(app_rows)
            top = next(r for r in app_rows if r["omitted_app"] == influential)
            contrasts.append(dict(**common, inferred_delta_rum=left / DENOMINATOR,
                                  placement_delta_rum=right / DENOMINATOR, strict_flip=flip,
                                  most_influential_app=influential, influence_rum=top["influence_rum"],
                                  omitted_inferred_delta=top["omitted_inferred_delta"],
                                  omitted_placement_delta=top["omitted_placement_delta"],
                                  survives_omission=top["survives_omission"],
                                  app_deletions_preserving_flip=sum(r["survives_omission"] for r in app_rows),
                                  app_deletions=len(apps)))
            if top["survives_omission"]:
                days_passed.append(original)
        if len(days_passed) == len(DAYS) and len(set(days_passed)) == 1:
            passed[startup].append(schedule)
    result = dict(primary_pass=bool(passed[808]), primary_startup_ms=808,
                  primary_pass_placements=passed[808], sensitivity_startup_ms=5000,
                  sensitivity_pass_placements=passed[5000], apps=len(apps),
                  function_windows=len(reference), audited_score_rows=len(reference) * 12,
                  rum_denominator=DENOMINATOR, delta="quantile60 RUM minus femux_port RUM")
    return totals_rows, contrasts, omissions, result


def table(rows):
    text = io.StringIO()
    writer = csv.DictWriter(text, fieldnames=rows[0], delimiter="\t", lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return text.getvalue()


def run(run_dir):
    score = run_dir / "by-function.tsv"
    with score.open(encoding="utf-8-sig", newline="") as stream:
        totals, contrasts, omissions, result = evaluate(csv.DictReader(stream, delimiter="\t"), old_workloads())
    result["by_function_sha256"] = hashlib.sha256(score.read_bytes()).hexdigest()
    outputs = {name: table(rows) for name, rows in (
        ("totals.tsv", totals), ("contrasts.tsv", contrasts), ("leave-one-app-out.tsv", omissions))}
    outputs["decision.json"] = json.dumps(result, indent=2) + "\n"
    for name, content in outputs.items():
        path = run_dir / name
        if path.exists() and path.read_bytes() != content.encode("utf-8"):
            raise FileExistsError(f"existing output disagrees with recomputation: {path}")
    for name, content in outputs.items():
        path = run_dir / name
        if not path.exists():
            with path.open("x", encoding="utf-8", newline="") as stream:
                stream.write(content)
    print(outputs["decision.json"], end="")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run_dir", type=Path)
    run(parser.parse_args().run_dir)
