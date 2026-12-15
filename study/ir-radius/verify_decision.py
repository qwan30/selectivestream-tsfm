"""Verify every archived dev radius with fresh lower bounds and a witness replay."""
import csv
import itertools
import json
from fractions import Fraction
from pathlib import Path

import oracle
from inputs import ROOT, SYSTEMS, dev_ids, sha


def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf8"))


def table(name):
    with (ROOT/name).open(encoding="utf8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def local_lower_bounds(topic, direction, budget):
    """Relax the numerator and each positive-grade count separately at each cost."""
    weights = oracle.weights(44)
    at = [{doc: weights[i] for i, doc in enumerate(topic[key])} for key in ("a","b")]
    left, right = at if direction == 1 else at[::-1]
    grades, alternatives = topic["grades"], topic["alts"]
    base, impacts = 0, []
    for doc in left.keys() | right.keys():
        a, b = left.get(doc,(0,0)), right.get(doc,(0,0))
        low, high = a[0]-b[1], a[1]-b[0]
        old = grades.get(doc,0)
        base += old*low
        impacts.append(min([0]+[(g-old)*(low if g>=old else high) for g in alternatives.get(doc,[])]))
    impacts.sort()
    thresholds = []
    for cutoff in (1,2,3):
        count = sum(g>=cutoff for g in grades.values())
        can_drop = sum(grades[d]>=cutoff>min(vals) for d,vals in alternatives.items())
        can_rise = sum(grades[d]<cutoff<=max(vals) for d,vals in alternatives.items())
        thresholds.append((count,can_drop,can_rise))
    result = []
    for k in range(budget+1):
        num = base + sum(impacts[:k])
        den_min = den_max = 0
        for n,drop,rise in thresholds:
            den_min += sum(w[0] for w in weights[:max(0,n-min(k,drop))])
            den_max += sum(w[1] for w in weights[:n+min(k,rise)])
        denom = den_min if num<0 else den_max
        result.append(max(Fraction(-1),Fraction(num,denom)) if denom else Fraction(-1 if num<0 else 0))
    return result


def verify():
    eligible=set(dev_ids())
    frozen=read("dev-freeze.json")["sha256"]
    assert all(sha((ROOT/name).read_bytes())==h for name,h in frozen.items())
    for source in table("manifest.tsv"):
        raw=(ROOT/"dev-input"/source["dev_filename"]).read_bytes()
        assert sha(raw)==source["dev_sha256"] and len(raw.splitlines())==int(source["dev_rows"])
        assert {line.split(None,1)[0].decode() for line in raw.splitlines()}<=eligible
    bundle=read("dev-input.json")
    assert set(bundle)==eligible
    pairs=table("pairs.tsv")
    assert [(row["a"],row["b"]) for row in pairs]==list(itertools.combinations(SYSTEMS,2))
    certs=read("certificates.json")
    records=[]
    for row in pairs:
        topics=[dict(qid=q,grades=t["grades"],alts=t["alts"],a=t["runs"][row["a"]],b=t["runs"][row["b"]]) for q,t in bundle.items()]
        direction=oracle.certified_sign(topics)
        assert direction and row["original_winner"]==(row["a"] if direction>0 else row["b"])
        status=row["baseline"]
        radius=int(status[2:]) if status.startswith("r=") else None
        assert radius or status=="r>5"
        k=radius-1 if radius else 5
        bound=[Fraction(0)]*(k+1)
        for topic in topics:
            local=local_lower_bounds(topic,direction,k)
            bound=[min(old+local[j] for j,old in enumerate(bound[b::-1])) for b in range(k+1)]
        assert bound[k]>=0, (row["pair"],k,float(bound[k]))
        witness=certs[row["pair"]]["baseline"]["witness"]
        after=None
        if radius:
            assert len(witness)==radius and oracle.certified_sign(topics,witness)==-direction
            after=float(oracle.score(topics,witness))*direction
        else:
            assert not witness
        records.append(dict(pair=row["pair"],status=status,certified_nonreversal_through=k,
            lower_bound_mean=str(bound[k]/len(topics)),original_winner_margin_after_edits=after))
    assert len(records)==read("decision.json")["baseline_count"]==15 and not read("decision.json")["go"]
    return dict(verified_pairs=len(records),checked_dev_topics=len(eligible),verified_hashes=len(frozen),
                candidate_executed_in_this_audit=False,records=records)


if __name__=="__main__":
    print(json.dumps(verify(),indent=2))
