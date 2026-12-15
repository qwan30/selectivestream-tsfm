"""Score fixed-action episodes in the pinned FeMux pilot engine, using integer RUM units."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ENGINE_SHA = "0ca62b540649b3da77a8ec3298b33960604b3375ee23e0372910c1075c166db7"
ENGINE = HERE / "replay/engine.py"
if not ENGINE.is_file():
    ENGINE = HERE.parent / "replica-control/replay/engine.py"
if sha256(ENGINE.read_bytes()).hexdigest() != ENGINE_SHA:
    raise RuntimeError("Replay engine digest differs from the registered version.")
sys.path.insert(0, str(ENGINE.parent))
import engine

if Path(engine.__file__).resolve() != ENGINE.resolve():
    raise RuntimeError("Imported a different replay engine.")

MINUTE = engine.MINUTE
DEN = 125 * 99690
COLD_UNIT = 101 * 99690
WASTE_UNIT = 125


@dataclass(frozen=True)
class Case:
    name: str
    marks: tuple[tuple[int, ...], ...]
    targets: tuple[int, ...]
    cap: int = 2
    startup: int = 808

    def __post_init__(self):
        if (type(self.cap) is not int or self.cap < 1 or type(self.startup) is not int
                or self.startup < 0 or not self.targets or len(self.targets) != len(self.marks)):
            raise ValueError("invalid cap, startup or number of minutes")
        if any(type(t) is not int or t < 0 for t in self.targets):
            raise ValueError("targets must be nonnegative integer counts")
        if any(type(d) is not int or d <= 0 for minute in self.marks for d in minute):
            raise ValueError("service marks must be positive integer milliseconds")


def uniform(case):
    return tuple(tuple((2*j + 1) * MINUTE // (2*len(marks)) for j in range(len(marks)))
                 for marks in case.marks)


def check_schedule(case, schedule):
    if len(schedule) != len(case.marks):
        raise ValueError("schedule and case have different numbers of minutes")
    for times, durations in zip(schedule, case.marks):
        if (len(times) != len(durations) or any(type(t) is not int or not 0 <= t < MINUTE for t in times)
                or any(a > b for a, b in zip(times, times[1:]))):
            raise ValueError("each minute requires an ordered in-range offset for each service mark")


def components(case, schedule):
    check_schedule(case, schedule)
    def arrivals(minute):
        return (engine.Request(minute * MINUTE + t, d)
                for t, d in zip(schedule[minute], case.marks[minute]))

    cfg = engine.Config(cap=case.cap, ramp=case.cap, startup_ms=case.startup, memory_mb=1000)
    result = engine.episode(len(case.targets), arrivals, engine.from_tape(case.targets), cfg)
    if result.busy_pod_ms != sum(map(sum, case.marks)):
        raise RuntimeError("replay did not conserve service")
    return result.cold_starts, result.wasted_pod_ms


def score(case, schedule):
    cold, wasted = components(case, schedule)
    return COLD_UNIT * cold + WASTE_UNIT * wasted
