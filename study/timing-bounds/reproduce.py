"""Verify packaged evidence, reproduce the exhaustive pilot and optionally rerun development."""
import argparse
import csv
import hashlib
import io
import json
import math
import statistics
import sys
import time
from collections import Counter
from pathlib import Path

from common import ENGINE_SHA, Case, COLD_UNIT, DEN, WASTE_UNIT, uniform
from oracle import independent_components, run as run_oracle


HERE = Path(__file__).resolve().parent
METHODS = ("event_smt", "enumeration", "placements", "timing_rules_smt")
FAMILIES = ("sparse", "regular", "burst", "change_drain")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding="utf8"))


def disposition(lower, upper, limit):
    if not 0 <= lower <= upper:
        raise ValueError("invalid certificate interval")
    return "above" if lower > limit else "within" if upper <= limit else "unknown"


def audit_dev(directory):
    cases = {r["name"]: Case(**r) for r in read_json(directory / "cases.json")}
    original = read_json(directory / "decision.json")
    groups = Counter()
    classifications = {}
    with (directory / "dev.tsv").open(encoding="utf8", newline="") as file:
        for row in csv.DictReader(file, delimiter="\t"):
            family, rep, var, method = row["family"], int(row["replicate"]), int(row["variant"]), row["method"]
            key = f"{family}_{rep}_{var}"
            if row["name"] != key or method not in METHODS or family not in FAMILIES or rep not in (0,1) or var not in range(4):
                raise ValueError("unexpected development case or method")
            pair = f"{key}/{method}"
            if pair in classifications:
                raise ValueError("duplicate case and method")
            case = cases[key]
            def independent_score(placement):
                cold, waste = independent_components(case, placement)
                return COLD_UNIT*cold + WASTE_UNIT*waste
            reference = independent_score(uniform(case))
            lower = abs(independent_score(json.loads(row["witness"])) - reference)
            limit = max(DEN, reference)//10
            if (reference, lower, limit) != tuple(int(row[c]) for c in ("reference","lower","limit")):
                raise ValueError(f"independent score disagrees for {pair}")
            status = disposition(lower, int(row["upper"]), limit)
            if status != row["status"] or (status != "unknown" and float(row["decision_s"]) > 20):
                raise ValueError(f"decision inconsistent for {pair}")
            classifications[pair] = status
            groups[method,family,status] += 1
    if len(cases) != 32 or len(classifications) != 128:
        raise ValueError("incomplete development comparison")
    resolved = {}
    for method in METHODS:
        by_family = {f:groups[method,f,"within"]+groups[method,f,"above"] for f in FAMILIES}
        within = sum(groups[method,f,"within"] for f in FAMILIES)
        total = sum(by_family.values())
        entry = original["methods"][method]
        if (entry["by_family"],entry["resolved"],entry["within"],entry["above"]) != (by_family,total,within,total-within):
            raise ValueError(f"summary differs for {method}")
        resolved[method] = total
    best = max(METHODS[:-1], key=resolved.get)
    candidate = original["methods"]["timing_rules_smt"]["by_family"]
    baseline = original["methods"][best]["by_family"]
    gain = (resolved["timing_rules_smt"]-resolved[best])/32
    passing = gain >= .15 and sum(candidate[f]>baseline[f] for f in FAMILIES if f!="sparse") >= 2
    if (best, gain, passing) != (original["baseline"], original["absolute_coverage_gain"], original["numerical_gate"]):
        raise ValueError("recomputed gate differs")
    return dict(gate=passing, gain=gain, resolved=resolved, audited_rows=len(classifications),
                classifications=classifications)


def verify_sources():
    freeze = read_json(HERE/"dev-freeze.json")
    for path, expected in freeze["inputs"].items():
        if digest(HERE/path) != expected:
            raise ValueError(f"freeze mismatch for {path}")
    with (HERE/"evidence/manifest.tsv").open(encoding="utf8") as file:
        for row in csv.DictReader(file, delimiter="\t"):
            if row["packaged"] == "1" and digest(HERE/"evidence"/row["original_relative_to_study_replica_control"]) != row["sha256"]:
                raise ValueError("legacy evidence mismatch")
    manifest = HERE/"MANIFEST.json"
    if manifest.exists():
        for name, expected in read_json(manifest)["sha256"].items():
            if digest(HERE/name) != expected:
                raise ValueError(f"package mismatch for {name}")


def interval_summary(directory):
    with (directory / "dev.tsv").open(encoding="utf8", newline="") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter="\t", lineterminator="\n")
    writer.writerow(("method","family","cases","within","above","unknown","median_width_rum",
                     "p95_width_rum","p50_wall_s","p95_wall_s"))
    for method in METHODS:
        for family in ("all", *FAMILIES):
            subset = [r for r in rows if r["method"] == method and (family == "all" or r["family"] == family)]
            counts = Counter(r["status"] for r in subset)
            widths = sorted((int(r["upper"])-int(r["lower"]))/DEN for r in subset)
            times = sorted(float(r["wall_s"]) for r in subset)
            index = math.ceil(.95*len(subset))-1
            writer.writerow((method, family, len(subset), counts["within"], counts["above"], counts["unknown"],
                             statistics.median(widths), widths[index], statistics.median(times), times[index]))
    return buf.getvalue().encode("utf8")


def main(mode, out):
    verify_sources()
    out.mkdir(parents=True, exist_ok=False)
    clock, cpu = time.perf_counter(), time.process_time()
    run_oracle(out/"oracle")
    oracle_match = digest(out/"oracle/oracle-results.json") == digest(HERE/"pilot/oracle-results.json")
    if not oracle_match:
        raise ValueError("oracle extrema differ from the original file")
    audit = audit_dev(HERE/"dev")
    summary = interval_summary(HERE/"dev")
    if summary != (HERE/"dev/interval-summary.tsv").read_bytes():
        raise ValueError("interval and timing quantiles differ from the published summary")
    (out/"interval-summary.tsv").write_bytes(summary)
    classifications = audit.pop("classifications")
    result = dict(mode=mode, engine_sha256=ENGINE_SHA, oracle_byte_identical=oracle_match, prior_scores=audit)
    if mode == "full":
        import development
        development.run(out/"dev")
        repeat = audit_dev(out/"dev")
        replay_scores = repeat.pop("classifications")
        changed = {k:[v, replay_scores[k]] for k,v in classifications.items() if replay_scores[k] != v}
        result.update(replay=repeat, changed_status=changed)
    result.update(wall_s=time.perf_counter()-clock, cpu_s=time.process_time()-cpu, python=sys.version)
    (out/"verification.json").write_text(json.dumps(result, indent=2)+"\n",encoding="utf8")
    print(json.dumps(result, indent=2))
    if mode == "full" and (result["changed_status"] or repeat["gate"] != audit["gate"]):
        raise SystemExit("machine-dependent decision differences recorded in verification.json")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("quick","full"))
    cli.add_argument("out", type=Path)
    args = cli.parse_args()
    main(args.mode, args.out)
