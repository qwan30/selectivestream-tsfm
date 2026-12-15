"""Independent, exhaustive oracle for the restricted relevance-edit pilot."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal, localcontext
from fractions import Fraction
from functools import cache
from hashlib import sha256
from itertools import product
import json
from math import gcd, prod
from pathlib import Path
import random
import time


ROOT = Path(__file__).resolve().parent
SEED = 20261203
ZERO = (0,) * 10


def _basis(vec):
    """Integer coefficients after factoring a common 1/6 out of all weights."""
    return (6*vec[0] + 3*vec[2] + 2*vec[6], 6*vec[1] + 3*vec[7],
            6*vec[3], 6*vec[4], 6*vec[5], 6*vec[8], 6*vec[9])


@cache
def weights(precision):
    scale = 10**precision
    with localcontext() as ctx:
        ctx.prec = precision + 25
        ln2 = Decimal(2).ln()
        # Decimal.ln is correctly rounded to nearest. Adjacent values enclose it.
        num_lo, num_hi = Fraction(ln2.next_minus()), Fraction(ln2.next_plus())
        bounds = []
        for n in range(2, 12):
            if n in (2, 4, 8):
                lo = hi = Fraction(1, n.bit_length() - 1)
            else:
                denom = Decimal(n).ln()
                lo = num_lo / Fraction(denom.next_plus())
                hi = num_hi / Fraction(denom.next_minus())
            bounds.append((lo.numerator*scale//lo.denominator,
                           -(-hi.numerator*scale//hi.denominator)))
    return bounds


def signatures(topic, changes):
    g = topic["grades"].copy()
    for doc, grade in changes:
        if grade not in topic["alts"].get(doc, []) or doc not in g:
            raise ValueError(f"unsupported assessor grade for {topic['qid']}/{doc}")
        g[doc] = grade
    a = [g.get(d, 0) for d in topic["a"][:10]]
    b = [g.get(d, 0) for d in topic["b"][:10]]
    a += [0] * (10 - len(a))
    b += [0] * (10 - len(b))
    ideal = sorted(g.values(), reverse=True)[:10]
    ideal += [0] * (10 - len(ideal))
    return tuple(x-y for x, y in zip(a, b)), tuple(ideal)


@cache
def interval(pair, precision):
    num, den = pair
    if den == ZERO or num == ZERO:
        return 0, 0
    bands = weights(precision)
    nlo = sum(v*(lo if v >= 0 else hi) for v, (lo, hi) in zip(num, bands))
    nhi = sum(v*(hi if v >= 0 else lo) for v, (lo, hi) in zip(num, bands))
    dlo = sum(v*lo for v, (lo, _) in zip(den, bands))
    dhi = sum(v*hi for v, (_, hi) in zip(den, bands))
    if dlo <= 0:
        raise ArithmeticError("positive ideal has no positive lower bound")
    scale = 10**precision
    return (nlo*scale // (dlo if nlo < 0 else dhi),
            -(-nhi*scale // (dhi if nhi < 0 else dlo)))


@cache
def literal_zero(pairs):
    """Cancel rational constants and terms with proportional ideal denominators."""
    constants = Fraction()
    combined = defaultdict(lambda: [Fraction()] * 7)
    for num, den in pairs:
        if den == ZERO or num == ZERO:
            continue
        n, d = _basis(num), _basis(den)
        pivot = next(i for i, v in enumerate(d) if v)
        if all(v*d[pivot] == n[pivot]*w for v, w in zip(n, d)):
            constants += Fraction(n[pivot], d[pivot])
        else:
            factor = gcd(*d)
            group = combined[tuple(x//factor for x in d)]
            for i, x in enumerate(n):
                group[i] += Fraction(x, factor)
    return not constants and all(not any(group) for group in combined.values())


def signed(pairs):
    for precision in (52, 104, 208):
        bounds = [interval(pair, precision) for pair in pairs]
        if sum(b[0] for b in bounds) > 0:
            return 1
        if sum(b[1] for b in bounds) < 0:
            return -1
        if literal_zero(tuple(pairs)):
            return 0
    raise ArithmeticError("ambiguous sign after refinement")


def _apply(topics, edits):
    if not topics:
        raise ValueError("empty topic frame")
    allowed = {t["qid"] for t in topics}
    chosen = defaultdict(dict)
    for qid, doc, value in edits:
        if qid not in allowed or doc in chosen[qid]:
            raise ValueError("unknown topic or repeated cell in witness")
        chosen[qid][doc] = value
    return tuple(signatures(t, chosen[t["qid"]].items()) for t in topics)


def certified_sign(topics, edits=()):
    return signed(_apply(topics, edits))


def score(topics, edits=()):
    """Macro nDCG@10 difference A-B, as high precision Decimal."""
    pairs = _apply(topics, edits)
    if signed(pairs) == 0:
        return Decimal(0)
    bounds = [interval(pair, 88) for pair in pairs]
    with localcontext() as ctx:
        ctx.prec = 80
        return Decimal(sum(a+b for a, b in bounds))/(2 * len(pairs) * 10**88)


def exhaustive(case):
    topics = case["topics"]
    direction = certified_sign(topics)
    cells_by_topic = [[(t["qid"], d, vs) for d, vs in t["alts"].items()] for t in topics]
    options = []
    for t, cells in zip(topics, cells_by_topic):
        local = []
        for values in product(*[(None, *vs) for _, _, vs in cells]):
            moves = [(qid, doc, v) for (qid, doc, _), v in zip(cells, values) if v is not None]
            key = signatures(t, [(d,v) for _,d,v in moves])
            local.append((moves, key))
        options.append(local)
    minimum, witness = None, []
    counts = Counter()
    sizes = Counter()
    for picks in product(*options):
        s = signed(tuple(key for _, key in picks))
        cost = sum(len(moves) for moves, _ in picks)
        counts[s] += 1
        sizes[cost] += 1
        if s*direction < 0 and (minimum is None or cost < minimum):
            minimum = cost
            witness = [move for moves, _ in picks for move in moves]
    expected = prod(len(vs)+1 for cells in cells_by_topic for _, _, vs in cells)
    assert sum(counts.values()) == expected
    if minimum is not None:
        assert certified_sign(topics, witness) == -direction and len(witness) == minimum
    status = "tie" if direction == 0 else f"r={minimum}" if minimum is not None and minimum <= 5 else "r>5"
    return dict(status=status, full_min_radius=minimum, witness=witness, initial_sign=direction,
                original_gap=str(score(topics)), assignments=expected, count_by_cost=dict(sizes),
                signs={"minus":counts[-1],"zero":counts[0],"plus":counts[1]})


def topic(q, grades, alts, a, b):
    return dict(qid=str(q), grades=grades, alts=alts, a=a, b=b)


def threshold(n):
    topics = [topic(i, {"x":1}, {"x":[0]}, ["x"], []) for i in range(n)]
    topics.append(topic("fixed", {"y":1}, {}, [], ["u","v","y"]))
    return topics


def named_controls():
    changed = topic("q", {"x":2,"y":0,"outside":0}, {"outside":[3]}, ["x"], ["y"])
    fixed = topic("p", {"x":1,"y":3}, {}, ["x"], ["y"])
    tie = topic("q", {"x":3,"y":1}, {"x":[1,2]}, ["x"], ["y"])
    return [
        dict(name="outside_top10_changes_macro_winner",topics=[changed,fixed], expected="r=1"),
        dict(name="exact_two_edits",topics=threshold(2), expected="r=2"),
        dict(name="cannot_stack_two_grades_on_one_cell",topics=[tie],expected="r>5"),
        dict(name="zero_ideal_and_tied_order",topics=[topic("q",{"x":0},{"x":[3]},["x"],[])],expected="tie"),
        dict(name="same_ranking",topics=[topic("q",{"x":1},{"x":[2]},["x"],["x"])],expected="tie"),
        dict(name="after_edit_only_tie",topics=[topic("q",{"x":1,"y":1},{"x":[0]},["x"],[])],expected="r>5"),
        dict(name="budget_six_not_five",topics=threshold(6),expected="r>5"),
        dict(name="same_document_id_different_topics",topics=[
            topic("1",{"d":2},{"d":[0]},["d"],[]),
            topic("2",{"d":1,"f":1},{"d":[2]},[],["null","d"])],expected="r=1"),
        dict(name="mirrored_topic_exact_cancellation",topics=[
            topic("1",{"d":3,"f":2},{},["d"],["f"]),
            topic("2",{"d":3,"f":2},{},["f"],["d"])],expected="tie"),
        dict(name="negative_initial_gap",topics=[topic("q",{"d":0,"y":2},{"d":[3]},["d"],["y"])],expected="r=1")
    ]


def fixtures():
    rng = random.Random(SEED)
    result = []
    for i in range(120):
        cell_count = i % 9
        if i % 10 == 0 and cell_count:
            topics = threshold(cell_count)
        else:
            topics = []
            for j in range(1 + i % 3):
                docs = [f"d{k}" for k in range(rng.randint(9, 15))]
                g = {d:rng.randrange(4) for d in docs}
                if i % 19 == 0:
                    g = dict.fromkeys(docs,0)
                pool = [*docs, "unjudged"]
                a = rng.sample(pool, rng.randint(1,10))
                b = a[:] if i % 17 == 0 else rng.sample(pool, rng.randint(1,10))
                topics.append(topic(j, g, {}, a, b))
            cells = [(t, doc) for t in topics for doc in t["grades"]]
            for t, doc in rng.sample(cells, cell_count):
                possible = [n for n in range(4) if n != t["grades"][doc]]
                t["alts"][doc] = sorted(rng.sample(possible, rng.randint(1,2)))
        result.append(dict(name=f"case-{i:03}",topics=topics))
    return result


def json_bytes(obj):
    return (json.dumps(obj, ensure_ascii=True, separators=(",",":"))+"\n").encode("utf8")


def digest(data):
    return sha256(data).hexdigest()


def freeze():
    for filename, rows in (("fixtures-120.json", fixtures()), ("controls.json", named_controls())):
        raw = json_bytes(rows)
        path = ROOT/filename
        if path.exists():
            assert path.read_bytes() == raw, f"existing freeze differs: {filename}"
        else:
            path.write_bytes(raw)
        print(filename, len(rows), digest(raw))


def run():
    clock, cpu = time.perf_counter(), time.process_time()
    hashes, tables = {}, {}
    for label, filename in (("cases","fixtures-120.json"),("controls","controls.json")):
        raw = (ROOT/filename).read_bytes()
        rows = json.loads(raw)
        hashes[filename] = digest(raw)
        reference = fixtures() if label == "cases" else named_controls()
        if json_bytes(reference) != raw:
            raise ValueError(f"{filename} does not match seeded generator")
        tables[label] = {}
        for case in rows:
            result = exhaustive(case)
            if "expected" in case and result["status"] != case["expected"]:
                raise ValueError(f"control failure {case['name']}: {result}")
            tables[label][case["name"]] = result
    hashes["oracle.py"] = digest(Path(__file__).read_bytes())
    resource = {"wall_seconds":time.perf_counter()-clock, "cpu_seconds":time.process_time()-cpu}
    try:
        import psutil
        resource["peak_working_set_bytes"] = getattr(psutil.Process().memory_info(),"peak_wset",None)
    except ImportError:
        pass
    summary = {label:{"cases":len(data),
                      "assignments":sum(r["assignments"] for r in data.values()),
                      "status_counts":dict(Counter(r["status"] for r in data.values()))}
               for label,data in tables.items()}
    out = dict(seed=SEED,sha256=hashes,ended_utc=datetime.now(timezone.utc).isoformat(),
               resources=resource,summary=summary,**tables)
    print(json.dumps(summary))
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("freeze","run"))
    parser.add_argument("--out",type=Path,default=ROOT/"oracle-results.json")
    args = parser.parse_args()
    if args.mode == "freeze":
        freeze()
    else:
        data = run()
        with args.out.open("x",encoding="utf8") as output:
            json.dump(data,output,indent=2)
            output.write("\n")
