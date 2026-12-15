"""Run the registered gates. All scored inputs must come from the dev-only export."""
import argparse
import csv
import itertools
import json
import subprocess
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import psutil

import baseline
import candidate
import oracle
from inputs import ROOT, SYSTEMS, dev_ids, sha, store


def load(name):
    return json.loads((ROOT/name).read_text(encoding="utf8"))


def digests(names):
    return {n:sha((ROOT/n).read_bytes()) for n in names}


def now():
    return datetime.now(timezone.utc).isoformat()


def resources(start):
    return dict(cpu_s=time.process_time()-start[0],wall_s=time.perf_counter()-start[1],
                peak_working_set_bytes=psutil.Process().memory_info().peak_wset,
                finished_utc=now())


def witness_check(topics,result):
    status, edits = result["status"], result["witness"]
    if status.startswith("r="):
        assert len(edits)==int(status[2:])
        assert oracle.certified_sign(topics,edits)*oracle.certified_sign(topics)==-1
    else:
        assert not edits


def small_gate():
    start = time.process_time(), time.perf_counter()
    dev_ids()
    truth = load("oracle-results.json")
    sources = ["registration.json","registration.md","split.tsv","inputs.py","pilot.py","oracle.py",
               "baseline.py","numeric.py","candidate.py","fixtures-120.json","controls.json"]
    frozen = digests(sources)
    assert all(truth["sha256"][key]==frozen[key] for key in ("oracle.py","fixtures-120.json","controls.json"))
    rows = []
    for group,file in (("cases","fixtures-120.json"),("controls","controls.json")):
        fixtures = load(file)
        assert len(fixtures)==len(truth[group]) and (group!="cases" or len(fixtures)==120)
        for case in fixtures:
            expected = truth[group][case["name"]]["status"]
            row = dict(group=group,name=case["name"],expected=expected)
            for name,solver in (("baseline",baseline),("candidate",candidate)):
                result = solver.solve(case["topics"])
                witness_check(case["topics"],result)
                row[name]=result["status"]
            rows.append(row)
    passed = all(r["baseline"]==r["candidate"]==r["expected"] for r in rows)
    store(ROOT/"synthetic-gate.json", dict(utc=now(),passed=passed,sha256=frozen,resources=resources(start),
          oracle_summary=truth["summary"],rows=rows))
    if not passed:
        raise ValueError([r for r in rows if r["baseline"]!=r["expected"] or r["candidate"]!=r["expected"]])
    print(truth["summary"])


def make_topics(bundle,a,b):
    return [dict(qid=q,grades=t["grades"],alts=t["alts"],a=t["runs"][a],b=t["runs"][b])
            for q,t in bundle.items()]


def scorer_check(bundle, exe):
    source=ROOT/"dev-input"
    rows=[]
    for a in SYSTEMS:
        data=subprocess.check_output([str(exe),"-q","-m","ndcg_cut.10",
                                      str(source/"2019qrels-pass.qrels"),str(source/(a+".run"))],text=True)
        ref={bits[1]:float(bits[2]) for bits in (line.split() for line in data.splitlines())}
        assert set(ref)==set(bundle)|{"all"}
        values=[]
        for q,t in bundle.items():
            topic=dict(qid=q,grades=t["grades"],alts=t["alts"],a=t["runs"][a],b=[])
            value=float(oracle.score([topic]))
            rows.append(dict(qid=q,run=a,independent=value,trec_eval=ref[q]))
            values.append(value)
        rows.append(dict(qid="all",run=a,independent=sum(values)/len(values),trec_eval=ref["all"]))
    error=max(abs(r["trec_eval"]-r["independent"]) for r in rows)
    if error>0.00005000001:
        raise ValueError(f"official scorer discrepancy: {error}")
    return dict(reference_commit="5a3423cf19024371c2ca8c666ac70d83b4a36b71",
                binary_sha256=sha(exe.read_bytes()), decimals_printed=4,max_abs_error=error,rows=rows)


def coherent(topics,bundle,direction):
    low=high=0.0
    for topic in topics:
        grades=topic["grades"]
        choices=[]
        for alt in bundle[topic["qid"]]["assessors"].values():
            moves=[(topic["qid"],d,g) for d,g in alt.items() if d in grades and g!=grades[d]]
            choices.append(float(oracle.score([topic],moves))*direction)
        low+=min(choices)
        high+=max(choices)
    return [low/len(topics),high/len(topics)]


def tsv(name,rows):
    with (ROOT/name).open("x",encoding="utf8",newline="") as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]),delimiter="\t",lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def development(exe):
    start=time.process_time(),time.perf_counter()
    gate=load("synthetic-gate.json")
    assert gate["passed"] and digests(gate["sha256"])==gate["sha256"]
    bundle=load("dev-input.json")
    assert list(bundle)==dev_ids()
    manifest=ROOT/"manifest.tsv"
    with manifest.open(encoding="utf8") as file:
        for row in csv.DictReader(file,delimiter="\t"):
            source=ROOT/"dev-input"/row["dev_filename"]
            assert sha(source.read_bytes())==row["dev_sha256"]
    store(ROOT/"dev-freeze.json",dict(utc=now(),sha256=digests([*gate["sha256"],"synthetic-gate.json",
          "manifest.tsv","dev-input.json","oracle-results.json"])))
    store(ROOT/"scorer-check.json",scorer_check(bundle,exe))
    coverage=[]
    for q,t in bundle.items():
        assessed=set().union(*(x.keys() for x in t["assessors"].values())) & t["grades"].keys()
        coverage.append(dict(qid=q,nist=len(t["grades"]),rejudged=len(assessed),editable=len(t["alts"])))
    tsv("topic-coverage.tsv",coverage)
    pair_rows, certificates, details=[],{},[]
    for a,b in itertools.combinations(SYSTEMS,2):
        topics=make_topics(bundle,a,b)
        pair=f"{a}__{b}"
        gap=float(oracle.score(topics))
        direction=oracle.certified_sign(topics)
        sign=direction or 1
        aux=coherent(topics,bundle,sign)
        for topic in topics:
            details.append(dict(pair=pair,qid=topic["qid"],gap_a_minus_b=float(oracle.score([topic]))))
        result=baseline.solve(topics)
        witness_check(topics,result)
        certificates[pair]=dict(baseline=result)
        pair_rows.append(dict(pair=pair,a=a,b=b,original_winner=a if direction>0 else b if direction<0 else "tie",
            abs_gap=abs(gap),baseline=result["status"],candidate="not_run",coherent_min=aux[0],coherent_max=aux[1]))
    resolved=lambda s:s.startswith("r")
    base_count=sum(resolved(r["baseline"]) for r in pair_rows)
    if base_count<13:
        for row in pair_rows:
            topics=make_topics(bundle,row["a"],row["b"])
            result=candidate.solve(topics)
            witness_check(topics,result)
            row["candidate"]=result["status"]
            certificates[row["pair"]]["candidate"]=result
            if resolved(row["baseline"]) and resolved(row["candidate"]):
                assert row["baseline"]==row["candidate"]
    admitted=base_count<13
    candidate_count=sum(resolved(r["candidate"]) for r in pair_rows) if admitted else None
    added=sum(resolved(r["candidate"]) and not resolved(r["baseline"]) for r in pair_rows) if admitted else None
    sensible=[r for r in pair_rows if r["abs_gap"]>=0.01 and
              (r["candidate"] if admitted else r["baseline"]).startswith("r=")]
    disjoint=any(not {x["a"],x["b"]}&{y["a"],y["b"]} for x,y in itertools.combinations(sensible,2))
    passing=admitted and added>=3 and candidate_count-base_count>=3 and disjoint
    tsv("pairs.tsv",pair_rows)
    tsv("per-topic-gaps.tsv",details)
    store(ROOT/"certificates.json",certificates)
    store(ROOT/"decision.json",dict(utc=now(),pairs=len(pair_rows),baseline_count=base_count,
          baseline_status=dict(Counter(r["baseline"] for r in pair_rows)),candidate_run=admitted,
          candidate_count=candidate_count,newly_certified=added,disjoint_material_examples=disjoint,
          material_pairs=[r["pair"] for r in sensible],go=passing,resources=resources(start)))
    print(load("decision.json"))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("stage",choices=["synthetic","dev"])
    parser.add_argument("--trec-eval",type=Path)
    args=parser.parse_args()
    if args.stage=="synthetic":
        small_gate()
    else:
        development(args.trec_eval)
