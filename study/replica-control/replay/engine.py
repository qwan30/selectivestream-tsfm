"""Single-app, single-concurrency CPU replay with integer millisecond event time."""

from collections import deque
from dataclasses import dataclass, field
from heapq import heappop, heappush
from math import ceil, isfinite
from typing import Callable, Iterable, Sequence


MINUTE = 60_000


@dataclass(frozen=True)
class Request:
    arrival_ms: int
    service_ms: int


@dataclass(frozen=True)
class Config:
    cap: int = 32
    ramp: int = 32
    min_scale: int = 0
    initial_ready: int = 0
    startup_ms: int = 808
    memory_mb: int = 1000

    def __post_init__(self):
        if any(type(value) is not int for value in vars(self).values()):
            raise ValueError("replay config uses integers")
        if not (0 <= self.min_scale <= self.cap and 0 <= self.initial_ready <= self.cap):
            raise ValueError("invalid replica bounds")
        if min(self.ramp, self.memory_mb, self.cap) <= 0 or self.startup_ms < 0:
            raise ValueError("invalid ramp, pod size, cap or startup time")


@dataclass(frozen=True)
class Observation:
    observed_at_ms: int
    available_at_ms: int
    state_version: int
    ready: int
    busy: int
    starting: int
    queued: int
    previous_arrivals: int
    previous_busy_pod_ms: int


@dataclass(frozen=True)
class Tick:
    observation: Observation
    requested: int
    applied: int


@dataclass
class Result:
    requests: int = 0
    cold_starts: int = 0
    queued_ms: int = 0
    busy_pod_ms: int = 0
    wasted_pod_ms: int = 0
    startup_pod_ms: int = 0
    peak_pods: int = 0
    memory_mb: int = 1000
    terminal_ms: int = 0
    terminal_busy_pod_ms: int = 0
    terminal_wasted_pod_ms: int = 0
    latencies_ms: list = field(default_factory=list)
    ticks: list = field(default_factory=list)

    @property
    def wasted_gb_seconds(self) -> float:
        return self.wasted_pod_ms * self.memory_mb / 1_000_000

    @property
    def terminal_wasted_gb_seconds(self) -> float:
        return self.terminal_wasted_pod_ms * self.memory_mb / 1_000_000

    @property
    def rum(self) -> float:
        return 0.808 * self.cold_starts + self.wasted_gb_seconds / 99.69


def replica_target(forecast: float) -> int:
    if not isfinite(forecast):
        raise ValueError("non-finite forecast")
    return 0 if forecast < 0.000008 else ceil(forecast)


def from_tape(targets: Sequence[int]) -> Callable[[Observation], int]:
    return lambda obs: targets[obs.observed_at_ms // MINUTE]


class _Pool:
    def __init__(self, config, result):
        self.config = config
        self.result = result
        self.idle = config.initial_ready
        self.busy = self.starting = 0
        self.keep = self.last_target = config.initial_ready
        self.now = 0
        self.events = []
        self.queue = deque()

    @property
    def pods(self):
        return self.idle + self.busy + self.starting

    def elapse(self, t):
        dt = t - self.now
        self.result.busy_pod_ms += dt * self.busy
        self.result.startup_pod_ms += dt * self.starting
        self.result.wasted_pod_ms += dt * (self.idle + self.starting)
        self.now = t

    def start(self, count):
        self.starting += count
        self.result.peak_pods = max(self.result.peak_pods, self.pods)
        for _ in range(count):
            heappush(self.events, (self.now + self.config.startup_ms, "ready", 0))

    def dispatch(self):
        while self.queue and self.idle:
            request = self.queue.popleft()
            self.idle -= 1
            self.busy += 1
            self.result.queued_ms += self.now - request.arrival_ms
            heappush(self.events, (self.now + request.service_ms, "done", request.arrival_ms))
        self.idle -= min(self.idle, max(0, self.pods - self.keep))

    def advance(self, boundary, inclusive):
        while self.events and (
            self.events[0][0] < boundary or (inclusive and self.events[0][0] == boundary)
        ):
            t = self.events[0][0]
            self.elapse(t)
            while self.events and self.events[0][0] == t:
                _, kind, origin = heappop(self.events)
                self.idle += 1
                if kind == "ready":
                    self.starting -= 1
                else:
                    self.busy -= 1
                    self.result.latencies_ms.append(t - origin)
            self.dispatch()
        self.elapse(boundary)

    def arrival(self, request):
        self.advance(request.arrival_ms, inclusive=True)
        self.queue.append(request)
        self.result.requests += 1
        self.dispatch()
        if len(self.queue) > self.starting and self.pods < self.config.cap:
            self.start(1)
            self.keep = max(self.keep, self.pods)
            self.result.cold_starts += 1

    def action(self, requested):
        if type(requested) is not int or requested < 0:
            raise ValueError("policy must return a nonnegative integer replica target")
        c = self.config
        self.last_target = max(
            c.min_scale, self.last_target - c.ramp,
            min(requested, self.last_target + c.ramp, c.cap),
        )
        self.keep = self.last_target
        self.start(max(0, self.keep - self.pods))
        self.dispatch()
        return self.last_target

    def fork(self):
        other = _Pool(self.config, Result(memory_mb=self.config.memory_mb))
        other.idle, other.busy, other.starting = self.idle, self.busy, self.starting
        other.now, other.keep, other.last_target = self.now, self.keep, self.last_target
        other.events, other.queue = self.events.copy(), self.queue.copy()
        return other

    def drain(self, boundary):
        self.advance(boundary, inclusive=False)
        self.keep = 0
        self.dispatch()
        while self.events:
            self.advance(self.events[0][0], inclusive=True)


def rollout(pool, arrivals, targets):
    """Training and oracle kernel. Counterfactuals retain occupied pods and queued work."""
    fork = pool.fork()
    start = fork.now
    for i, target in enumerate(targets):
        fork.advance(start + MINUTE * i, inclusive=False)
        fork.action(int(target))
        for request in arrivals(i):
            fork.arrival(request)
    fork.drain(start + MINUTE * len(targets))
    return fork.result.rum, fork.now


def episode(
    minutes: int,
    arrivals: Callable[[int], Iterable[Request]],
    policy: Callable[[Observation], int],
    config: Config,
    training_snapshot=None,
) -> Result:
    if type(minutes) is not int or minutes < 1:
        raise ValueError("episode must contain a positive integer number of minutes")
    result = Result(memory_mb=config.memory_mb, peak_pods=config.initial_ready)
    pool = _Pool(config, result)
    previous_arrivals = 0
    last_busy_ms = 0
    for i in range(minutes):
        t = i * MINUTE
        pool.advance(t, inclusive=False)
        observation = Observation(t, t, i, pool.idle + pool.busy, pool.busy,
                                  pool.starting, len(pool.queue), previous_arrivals,
                                  result.busy_pod_ms - last_busy_ms)
        last_busy_ms = result.busy_pod_ms
        requested = policy(observation)
        if training_snapshot is not None:
            training_snapshot(i, pool, observation)
        result.ticks.append(Tick(observation, requested, pool.action(requested)))
        previous_arrivals = 0
        for request in arrivals(i):
            if (type(request.arrival_ms) is not int or type(request.service_ms) is not int
                    or request.service_ms <= 0 or not pool.now <= request.arrival_ms < t + MINUTE):
                raise ValueError("request needs ordered within-tick arrival and positive duration in ms")
            pool.arrival(request)
            previous_arrivals += 1
    boundary = minutes * MINUTE
    pool.advance(boundary, inclusive=False)
    busy, wasted = result.busy_pod_ms, result.wasted_pod_ms
    pool.keep = 0
    pool.dispatch()
    while pool.events:
        pool.advance(pool.events[0][0], inclusive=True)
    result.terminal_ms = pool.now - boundary
    result.terminal_busy_pod_ms = result.busy_pod_ms - busy
    result.terminal_wasted_pod_ms = result.wasted_pod_ms - wasted
    if result.requests != len(result.latencies_ms) or pool.queue or pool.pods != 0:
        raise RuntimeError("drain did not conserve requests and pods")
    return result
