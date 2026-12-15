"""Exact combinatorial reduction for a bounded number of human regrades."""

from collections import defaultdict
from itertools import combinations_with_replacement
from time import process_time

import numeric


def check_time(deadline):
    if process_time() >= deadline:
        raise TimeoutError


def sections(topic, weights, direction):
    grades = topic["grades"]
    ranks_a = {doc: pos for pos, doc in enumerate(topic["a"][:10], 1)}
    ranks_b = {doc: pos for pos, doc in enumerate(topic["b"][:10], 1)}
    w = (0, *weights)
    numerator = sum(grades.get(doc, 0) * w[pos] for doc, pos in ranks_a.items())
    numerator -= sum(grades.get(doc, 0) * w[pos] for doc, pos in ranks_b.items())
    groups = defaultdict(list)
    for doc, alt in sorted(topic["alts"].items()):
        old = grades[doc]
        options = tuple(sorted(set(alt) - {old}))
        if options:
            ra, rb = ranks_a.get(doc, 0), ranks_b.get(doc, 0)
            ranks = (ra, rb) if ra != rb else (0, 0)
            groups[(old, options, ranks)].append(doc)
    counts = tuple(sum(g == grade for g in grades.values()) for grade in (1, 2, 3))
    groups_with_effect = [(old, opts, direction * (w[ra] - w[rb]), docs)
                          for (old, opts, (ra, rb)), docs in groups.items()]
    return counts, direction * numerator, groups_with_effect


def moves(qid, group, cap):
    old, options, coefficient, docs = group
    for cost in range(1, min(cap, len(docs)) + 1):
        for changes in combinations_with_replacement(options, cost):
            hist_delta = tuple(changes.count(g) - cost * (old == g) for g in (1, 2, 3))
            num_delta = coefficient * (sum(changes) - cost * old)
            path = tuple((qid, doc, new) for doc, new in zip(docs, changes))
            yield cost, hist_delta, num_delta, path


def ideal(counts, weights):
    total, rank = 0, 0
    for grade in (3, 2, 1):
        end = min(10, rank + counts[grade - 1])
        total += grade * sum(weights[rank:end])
        rank = end
    return total


def topic_minima(topic, cap, scale, weights, direction, deadline):
    hist, numerator, groups = sections(topic, weights, direction)
    states = [{hist: (numerator, ())}] + [{} for _ in range(cap)]
    transitions = 0
    for group in groups:
        check_time(deadline)
        options = list(moves(topic["qid"], group, cap))
        # Descending costs keep each source in its pre-group state.
        for used in range(cap - 1, -1, -1):
            for step, delta, gain, edits in options:
                if used + step > cap:
                    continue
                target = states[used + step]
                for (n1, n2, n3), (num, path) in states[used].items():
                    transitions += 1
                    if transitions % 1024 == 0:
                        check_time(deadline)
                    new_hist = (n1 + delta[0], n2 + delta[1], n3 + delta[2])
                    new_num = num + gain
                    if new_hist not in target or new_num < target[new_hist][0]:
                        target[new_hist] = (new_num, path + edits)
    values = []
    for layer in states:
        best = None
        for counts, (num, path) in layer.items():
            denominator = ideal(counts, weights)
            val = num * scale // denominator if denominator else 0
            if best is None or val < best[0]:
                best = (val, path)
        values.append(best)
    return values, transitions


def approximate_minima(topics, cap, scale, weights, direction, deadline):
    current = [(0, ())] + [None] * cap
    work = 0
    for topic in topics:
        check_time(deadline)
        values, transitions = topic_minima(topic, cap, scale, weights, direction, deadline)
        work += transitions
        following = [None] * (cap + 1)
        for spent, prior in enumerate(current):
            if prior is None:
                continue
            for cost, result in enumerate(values[:cap - spent + 1]):
                if result is None:
                    continue
                value = prior[0] + result[0]
                incumbent = following[spent + cost]
                if incumbent is None or value < incumbent[0]:
                    following[spent + cost] = (value, prior[1] + result[1])
        current = following
    best = current[0]
    for cost, item in enumerate(current):
        if item is not None and item[0] < best[0]:
            best = item
        current[cost] = best
    return current, work


def solve(topics, budget=5, seconds=60):
    started = process_time()
    deadline = started + seconds
    sign = numeric.sign(topics)
    certificate = {"method": "grouped-rank-and-grade-menu", "passes": []}

    def finish(status, witness=()):
        return dict(status=status, witness=[list(e) for e in witness],
                    certificate=certificate, cpu_s=process_time() - started)

    if sign == 0:
        return finish("tie")
    if sign is None:
        return finish("unknown")
    try:
        for precision in (40, 80, 160):
            check_time(deadline)
            scale, weights = numeric.scale_weights(precision)
            minima, work = approximate_minima(topics, budget, scale, weights, sign, deadline)
            # Each scaled topic value has absolute error below 100 integer units.
            pad = 100 * len(topics)
            bounds = [[str(value - pad), str(value + pad)] for value, _ in minima]
            certificate["passes"].append(dict(scale=str(scale), bounds_sum=bounds,
                                              transitions=work))
            ambiguous = False
            for cost, (value, path) in enumerate(minima[1:], 1):
                if value - pad >= 0:
                    continue
                if value + pad < 0 and numeric.sign(topics, path) == -sign:
                    return finish(f"r={cost}", path)
                ambiguous = True
                break
            if not ambiguous:
                return finish(f"r>{budget}")
            if sum(len(t["alts"]) for t in topics) <= 8:
                check_time(deadline)
                result = numeric.small_exact(topics, budget, deadline)
                certificate["boundary_check"] = result.get("certificate", result["status"])
                return finish(result["status"], result.get("witness", ()))
        return finish("unknown")
    except TimeoutError:
        certificate["timed_out"] = True
        return finish("unknown")
