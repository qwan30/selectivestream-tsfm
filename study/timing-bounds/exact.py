"""Integer event-order path enumeration with Z3 threshold queries over the pinned pool."""

import operator
import time

import z3

from common import COLD_UNIT, DEN, MINUTE, WASTE_UNIT, engine, score, uniform


class EventTime:
    """A concrete replay value paired with its linear expression on the current path."""

    def __init__(self, actual, expr, path):
        self.actual, self.expr, self.path = actual, expr, path

    def arithmetic(self, other, op):
        value, expr = pair(other)
        return EventTime(op(self.actual, value), op(self.expr, expr), self.path)

    def compare(self, other, op):
        value, expr = pair(other)
        result = op(self.actual, value)
        pred = op(self.expr, expr)
        self.path.append(pred if result else z3.Not(pred))
        return result

    def __add__(self, other): return self.arithmetic(other, operator.add)
    __radd__ = __add__
    def __sub__(self, other): return self.arithmetic(other, operator.sub)
    def __rsub__(self, other): return (-1 * self) + other
    def __mul__(self, other): return self.arithmetic(other, operator.mul)
    __rmul__ = __mul__
    def __lt__(self, other): return self.compare(other, operator.lt)
    def __le__(self, other): return self.compare(other, operator.le)
    def __gt__(self, other): return self.compare(other, operator.gt)
    def __ge__(self, other): return self.compare(other, operator.ge)
    def __eq__(self, other): return self.compare(other, operator.eq)


def pair(value):
    if isinstance(value, EventTime):
        return value.actual, value.expr
    return value, z3.IntVal(value)


def symbols(case):
    return tuple(tuple(z3.Int(f"offset_{i}_{j}") for j in range(len(marks)))
                 for i, marks in enumerate(case.marks))


def symbolic_score(case, schedule):
    variables = symbols(case)
    path = []
    config = engine.Config(cap=case.cap, ramp=case.cap, startup_ms=case.startup, memory_mb=1000)
    result = engine.Result(memory_mb=1000)
    pool = engine._Pool(config, result)
    for i, marks in enumerate(case.marks):
        start = i * MINUTE
        pool.advance(start, inclusive=False)
        pool.action(case.targets[i])
        for mark, offset, expr in zip(marks, schedule[i], variables[i]):
            arrival = EventTime(start + offset, start + expr, path)
            pool.arrival(engine.Request(arrival, mark))
    pool.drain(len(case.marks) * MINUTE)
    if len(result.latencies_ms) != sum(map(len, case.marks)) or pool.pods or pool.queue:
        raise RuntimeError("incomplete symbolic execution")
    cost = COLD_UNIT * result.cold_starts + WASTE_UNIT * result.wasted_pod_ms
    concrete, expr = pair(cost)
    return concrete, z3.simplify(expr), z3.simplify(z3.And(*path)), variables


def threshold_solver(case, seconds, error_limit=None):
    """Exhaust feasible branch regions or return an explicit violating schedule."""
    deadline = time.perf_counter() + seconds
    reference = score(case, uniform(case))
    cutoff = max(reference, DEN) // 10 if error_limit is None else error_limit
    variables = symbols(case)
    space = z3.Solver()
    space.set(random_seed=0)
    for group in variables:
        space.add(*[z3.And(v >= 0, v < MINUTE) for v in group])
        space.add(*[left <= right for left, right in zip(group, group[1:])])
    paths = 0

    def check():
        left = int(1000 * (deadline - time.perf_counter()))
        if left <= 0:
            return z3.unknown
        space.set(timeout=left)
        return space.check()

    def schedule():
        model = space.model()
        return tuple(tuple(model.eval(v, model_completion=True).as_long() for v in group) for group in variables)

    while True:
        outcome = check()
        if outcome != z3.sat:
            return dict(status="within" if outcome == z3.unsat else "unknown", paths=paths)
        sample = schedule()
        concrete, expr, region, _ = symbolic_score(case, sample)
        if concrete != score(case, sample):
            raise ArithmeticError("symbolic execution disagrees with FeMux replay")
        paths += 1
        space.push()
        space.add(region, z3.Or(expr-reference > cutoff, reference-expr > cutoff))
        outcome = check()
        if outcome == z3.sat:
            witness = schedule()
            value = score(case, witness)
            if abs(value-reference) <= cutoff:
                raise ArithmeticError("invalid SMT witness")
            return dict(status="above", paths=paths, witness=witness, cost=value)
        space.pop()
        if outcome == z3.unknown:
            return dict(status="unknown", paths=paths)
        space.add(z3.Not(region))
