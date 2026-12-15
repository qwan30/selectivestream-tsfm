"""Full-millisecond cost certificates for fixed-action FeMux replay episodes."""

from itertools import product

from common import COLD_UNIT, MINUTE, WASTE_UNIT, score, uniform

VERTEX_LIMIT = 12_000


def trial_schedules(case):
    early = tuple((0,) * len(row) for row in case.marks)
    late = tuple((MINUTE - 1,) * len(row) for row in case.marks)
    mixed = tuple((0,) + last[1:] if last else () for last in late)
    center = tuple((MINUTE // 2,) * len(row) for row in case.marks)
    return tuple(dict.fromkeys((uniform(case), early, late, mixed, center)))


def base_bound(case, reference):
    count = sum(map(len, case.marks))
    horizon = len(case.targets) * MINUTE
    ceiling = count * COLD_UNIT + case.cap * (horizon + case.startup) * WASTE_UNIT
    return max(reference, ceiling - reference)


def _no_responsive_start(case, reserved):
    # If every possible job interval overlaps at most K intervals, no job
    # waits behind another after the synchronized initial startup.
    changes = []
    for i, row in enumerate(case.marks):
        left = i * MINUTE
        for duration in row:
            right = max(left + MINUTE - 1, case.startup) + duration
            changes.extend(((left, 1), (right, -1)))
    count = 0
    for _, delta in sorted(changes):
        count += delta
        if count > reserved:
            return False
    return True


def _isolated_batches(case):
    active = [(i, marks) for i, marks in enumerate(case.marks) if marks]
    return all((i + 1) * MINUTE - 1 + case.startup + sum(marks) <= j * MINUTE
               for (i, marks), (j, _) in zip(active, active[1:]))


def _vertices(case, limit=VERTEX_LIMIT):
    """Integer vertices of the timing comparison arrangement for 1 or 2 jobs."""
    jobs = [(i, d) for i, row in enumerate(case.marks) for d in row]
    if len(jobs) not in (1, 2):
        return None
    shifts = {0, case.startup}
    for _, d in jobs:
        shifts |= {z + d for z in shifts}
    differences = {v - w + k for v in shifts for w in shifts for k in (-1, 0, 1)}
    fixed = [i * MINUTE for i in range(len(case.targets) + 1)]
    def anchors(i):
        low = i * MINUTE
        high = low + MINUTE - 1
        return {low, high} | {t + d for t in fixed for d in differences if low <= t+d <= high}

    i = jobs[0][0]
    xs = anchors(i)
    if len(jobs) == 1:
        vertices = [(x,) for x in sorted(xs)]
    else:
        j = jobs[1][0]
        ys = anchors(j)
        points = set(product(xs, ys))
        for d in differences:
            points.update((x, x + d) for x in xs if j * MINUTE <= x + d < (j+1) * MINUTE)
            points.update((y - d, y) for y in ys if i * MINUTE <= y - d < (i+1) * MINUTE)
        vertices = sorted((x, y) for x, y in points if x <= y)
    if len(vertices) > limit:
        return None
    return [tuple(tuple(t % MINUTE for t in v if t // MINUTE == k)
                  for k in range(len(case.targets))) for v in vertices]


def certify(case):
    basic = trial_schedules(case)
    reference = score(case, basic[0])
    count = sum(map(len, case.marks))
    targets = tuple(min(k, case.cap) for k in case.targets)
    horizon = MINUTE * len(targets)
    constant = min(targets) == max(targets)
    schedules = basic
    if count == 0:
        rule = "empty"
    elif case.startup >= horizon:
        rule = "all-starts-pending"
    elif constant and targets[0] > 0 and (
            targets[0] == case.cap or _no_responsive_start(case, targets[0])):
        rule = "reserved-fifo"
    elif max(targets) == 0 and case.cap == 1 and _isolated_batches(case):
        rule = "isolated-reactive-fifo"
    elif constant and all(i * MINUTE + d >= horizon for i, row in enumerate(case.marks) for d in row):
        rule = "no-completion-before-drain"
    else:
        vertices = _vertices(case)
        rule = "capacity-envelope" if vertices is None else "integer-order-cells"
        if vertices is not None:
            schedules = vertices
    best = 0
    witness = basic[0]
    for schedule in schedules:
        delta = abs(score(case, schedule) - reference)
        if delta > best:
            best, witness = delta, schedule
    upper = base_bound(case, reference) if rule == "capacity-envelope" else best
    return dict(rule=rule, reference=reference, lower=best, upper=upper, witness=witness)
