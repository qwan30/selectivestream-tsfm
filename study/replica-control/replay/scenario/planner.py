"""Online first-action selection by replaying completed training count trajectories."""
import hashlib
import sys
from functools import lru_cache
from heapq import heapify
from pathlib import Path

import numpy as np
from scipy.spatial.distance import cdist

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine import MINUTE, Config, Request, Result, _Pool, rollout
from pilot_data import DAY

HORIZON = 15
ACTIONS = (0, 1, 2, 4)


class Scenarios:
    def __init__(self, apps):
        features, self.tapes, self.anchors = [], [], []
        for app in sorted((a for a in apps if a.split == "train"), key=lambda a: a.name):
            for day in range(2, 9):
                phase = int.from_bytes(hashlib.sha256(f"{app.name}|{day}".encode()).digest()[:4], "big") % 120
                for minute in range(phase, DAY-HORIZON+1, 120):
                    start = (day-1)*DAY + minute
                    features.append(app.features[start])
                    self.tapes.append(tuple(map(int, app.counts[start:start+HORIZON])))
                    self.anchors.append((app.name, day, minute))
        keys = np.array(features)
        self.mean, self.scale = keys.mean(axis=0), keys.std(axis=0)
        self.scale[self.scale == 0] = 1
        self.keys = (keys-self.mean)/self.scale

    def neighbors(self, features, history, k):
        columns = [0,1,2,3,4,5] if history else [0,1,2,4,5]
        queries = ((features-self.mean)/self.scale)[:, columns]
        unique, inverse = np.unique(queries, axis=0, return_inverse=True)
        distances = cdist(unique, self.keys[:, columns], "sqeuclidean")
        ranked = np.argsort(distances, axis=1, kind="stable")[:, :k]
        return ranked[inverse]


@lru_cache(maxsize=8192)
def action_costs(tape, spacing, startup, memory, service, ready, busy, starting, queued, continuation):
    config = Config(startup_ms=startup, memory_mb=memory)
    pool = _Pool(config, Result(memory_mb=memory))
    pool.idle, pool.busy, pool.starting = ready-busy, busy, starting
    pool.keep = pool.last_target = pool.pods
    pool.events = ([((service+1)//2, "done", 0)] * busy
                   + [((startup+1)//2, "ready", 0)] * starting)
    heapify(pool.events)
    pool.queue.extend(Request(0, service) for _ in range(queued))

    def arrivals(i):
        n = tape[i]
        for j in range(n):
            offset = MINUTE * (2*j+1)//(2*n) if spacing == "midpoint" else MINUTE//2
            yield Request(i*MINUTE+offset, service)

    return tuple(rollout(pool, arrivals, (a,)+(continuation,)*(HORIZON-1))[0] for a in ACTIONS)


def plan(app, day, spacing, startup, library, indices):
    offset = (day-1)*DAY
    service = int(app.durations[day-2])
    first = app.quantiles[15][offset:offset+DAY]

    def policy(obs):
        i = obs.state_version
        costs = [action_costs(library.tapes[j], spacing, startup, app.memory, service,
                              obs.ready, obs.busy, obs.starting, obs.queued, int(first[i]))
                 for j in indices[i]]
        return ACTIONS[min(range(len(ACTIONS)), key=lambda a: sum(row[a] for row in costs))]

    return policy
