"""Budgeted baseline for strict reversals of mean linear-gain nDCG@10."""

import itertools
import time
from collections import Counter
from dataclasses import dataclass

from numeric import scale_weights, sign


class Expired(Exception):
    pass


def check_time(deadline):
    if time.process_time() >= deadline:
        raise Expired


@dataclass(frozen=True, slots=True)
class Move:
    doc: str
    grade: int
    gain: int
    counts: tuple


def add_counts(counts, delta):
    return (counts[0] + delta[0], counts[1] + delta[1], counts[2] + delta[2])


class LocalSearch:
    def __init__(self, topic, direction, cap, scale, weights, deadline):
        self.qid = topic["qid"]
        self.scale = scale
        self.cap = cap
        self.weights = (0, *itertools.accumulate(weights))
        coeff = Counter()
        for key, multiplier in (("a", direction), ("b", -direction)):
            for doc, weight in zip(topic[key], weights):
                coeff[doc] += multiplier * weight
        grades = topic["grades"]
        self.base = sum(coeff[doc] * grade for doc, grade in grades.items())
        self.counts = tuple(sum(grade >= t for grade in grades.values()) for t in (1, 2, 3))
        self.cells = []
        for doc, alternatives in topic["alts"].items():
            old = grades[doc]
            moves = tuple(Move(doc, new, (new-old)*coeff[doc],
                               tuple(int(new >= t)-int(old >= t) for t in (1, 2, 3)))
                          for new in sorted(set(alternatives)) if new != old)
            if moves:
                self.cells.append(moves)
        self.cells.sort(key=lambda group: (min(x.gain for x in group), group[0].doc))
        self.suffix = [None] * (len(self.cells) + 1)
        self.suffix[-1] = ((), (0, 0, 0), (0, 0, 0))
        for i in range(len(self.cells)-1, -1, -1):
            best, drops, rises = self.suffix[i+1]
            group = self.cells[i]
            cheap = min(group, key=lambda m: m.gain)
            keep = (*best, cheap) if cheap.gain < 0 else best
            self.suffix[i] = (
                tuple(sorted(keep, key=lambda m: m.gain)[:cap]),
                tuple(n + any(m.counts[t] < 0 for m in group) for t, n in enumerate(drops)),
                tuple(n + any(m.counts[t] > 0 for m in group) for t, n in enumerate(rises)),
            )
        self.visits = 0
        self.exact = set()
        self.lower = [self.relax(0, k, self.base, self.counts)[0] for k in range(cap+1)]
        base_value = self.value(self.base, self.counts)
        self.seen = [(base_value, ()) for _ in range(cap+1)]
        self.offers = 0
        self.greedy(deadline)
        for k in range(cap+1):
            lower, fixed, cheap = self.relax(0, k, self.base, self.counts)
            if fixed:
                self.offer(cheap, lower)
                self.exact.add(k)

    def value(self, numerator, counts):
        denominator = sum(self.weights[min(n, 10)] for n in counts)
        return numerator * self.scale // denominator if denominator else 0

    def relax(self, i, k, numerator, counts):
        cheap, drops, rises = self.suffix[i]
        cheap = cheap[:k]
        nmin = numerator + sum(m.gain for m in cheap)
        low = sum(self.weights[min(n-min(d,k),10)] for n,d in zip(counts,drops))
        high = sum(self.weights[min(n+min(u,k),10)] for n,u in zip(counts,rises))
        denominator = low if nmin < 0 else high
        # Each feasible surrogate nDCG difference belongs to [-1, 1].
        if not denominator:
            lower = -self.scale if nmin < 0 and high else 0
        else:
            lower = max(-self.scale, nmin*self.scale//denominator)
        return lower, low == high, cheap

    def offer(self, moves, value):
        cost = len(moves)
        for k in range(cost, self.cap+1):
            if value < self.seen[k][0]:
                self.seen[k] = (value, tuple(moves))

    def greedy(self, deadline):
        path = ()
        used = set()
        numerator = self.base
        counts = self.counts
        for _ in range(min(self.cap, len(self.cells))):
            check_time(deadline)
            best = None
            for group in self.cells:
                if group[0].doc in used:
                    continue
                for m in group:
                    new_counts = add_counts(counts, m.counts)
                    value = self.value(numerator + m.gain, new_counts)
                    if best is None or value < best[0]:
                        best = value, m, new_counts
            value, m, counts = best
            used.add(m.doc)
            numerator += m.gain
            path += (m,)
            self.offer(path, value)

    def tighten(self, limit, deadline):
        def visit(start, remain, n, counts, moves):
            self.visits += 1
            if self.visits % 64 == 0:
                check_time(deadline)
            bound, fixed, cheap = self.relax(start, remain, n, counts)
            if bound >= self.seen[limit][0]:
                return
            if fixed:
                self.offer(moves + cheap, bound)
                return
            self.offer(moves, self.value(n, counts))
            if remain:
                for i in range(start, len(self.cells)):
                    for m in self.cells[i]:
                        visit(i+1, remain-1, n+m.gain, add_counts(counts,m.counts), moves+(m,))
        check_time(deadline)
        if limit not in self.exact and self.lower[limit] < self.seen[limit][0]:
            visit(0, limit, self.base, self.counts, ())
        self.lower[limit] = self.seen[limit][0]
        self.exact.add(limit)


def combine(locals_, cap):
    """Min-plus knapsack for a budget of at most k over all topics."""
    lower = [0] * (cap+1)
    best = [(0, ()) for _ in range(cap+1)]
    for local in locals_:
        next_lower, next_best = [], []
        for k in range(cap+1):
            next_lower.append(min(lower[k-j] + local.lower[j] for j in range(k+1)))
            j = min(range(k+1), key=lambda j: best[k-j][0] + local.seen[j][0])
            val, record = local.seen[j]
            edits = tuple((local.qid, m.doc, m.grade) for m in record)
            next_best.append((best[k-j][0] + val, best[k-j][1] + edits))
        lower, best = next_lower, next_best
    return lower, best


def exact_boundary(topics, direction, cap, deadline):
    cells = [(t["qid"], doc, sorted(set(opts)-{t["grades"][doc]}))
             for t in topics for doc, opts in t["alts"].items()
             if set(opts)-{t["grades"][doc]}]
    if len(cells) > 8:
        return None
    checked = 0
    for k in range(1, min(cap, len(cells))+1):
        for subset in itertools.combinations(cells, k):
            for values in itertools.product(*(opts for _, _, opts in subset)):
                check_time(deadline)
                edits = [[q, d, v] for (q, d, _), v in zip(subset,values)]
                polarity = sign(topics, edits)
                checked += 1
                if polarity is None:
                    return None
                if polarity*direction < 0:
                    return f"r={k}", edits, checked
    return f"r>{cap}", [], checked


def solve(topics, budget=5, seconds=60):
    start = time.process_time()
    deadline = start + seconds
    cert = {"algorithm":"separable-greedy-relax-enumerate",
            "lower_units_by_budget":[], "scale":None, "topic_count":len(topics)}
    status, witness = "unknown", []
    try:
        scale, weights = scale_weights()
        cert["scale"] = str(scale)
        direction = sign(topics)
        cert["initial_sign"] = direction
        if direction == 0:
            status = "tie"
        elif direction is not None:
            locals_ = [LocalSearch(t, direction, budget, scale, weights, deadline) for t in topics]

            def decide():
                lower, best = combine(locals_, budget)
                guarded = [v - 100*len(topics) for v in lower]
                cert["lower_units_by_budget"] = [str(v) for v in guarded]
                cert["topic_nodes"] = {t.qid:t.visits for t in locals_}
                if guarded[-1] >= 0:
                    return f"r>{budget}", []
                for k in range(1, budget+1):
                    if k > 1 and guarded[k-1] < 0:
                        continue
                    value, edits = best[k]
                    if value <= 100*len(topics) and len(edits) == k:
                        result = sign(topics, edits)
                        if result is not None and result*direction < 0:
                            return f"r={k}", [list(e) for e in edits]
                return None

            answer = decide()
            for k in range(1, budget+1):
                if answer:
                    break
                for topic in sorted(locals_, key=lambda t: t.lower[k]-t.seen[k][0]):
                    topic.tighten(k, deadline)
                answer = decide()
            if not answer:
                boundary = exact_boundary(topics, direction, budget, deadline)
                if boundary:
                    answer = boundary[:2]
                    cert["directed_boundary_scores"] = boundary[2]
            if answer:
                status, witness = answer
        check_time(deadline)
    except Expired:
        status, witness = "unknown", []
        cert["timeout"] = True
    return {"status":status, "witness":witness, "certificate":cert,
            "cpu_s":time.process_time()-start}
