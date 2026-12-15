"""Inputs and prefix-only policies for the CPU development pilot."""

import csv
import hashlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.neighbors import KDTree
from sklearn.tree import DecisionTreeRegressor

from engine import MINUTE, Config, Request, episode, rollout

DAY = 1440
HORIZON = 15
GRID = np.array([0, 1, 2, 4], dtype=int)
HERE = Path(__file__).resolve().parent


@dataclass
class App:
    name: str
    owner: str
    split: str
    memory: int
    counts: np.ndarray
    durations: np.ndarray
    features: np.ndarray
    demand: np.ndarray
    quantiles: dict

    def arrivals(self, start, schedule):
        def get(i):
            tick = start + i
            n = int(self.counts[tick])
            service = int(self.durations[tick // DAY])
            for j in range(n):
                offset = MINUTE * (2 * j + 1) // (2 * n) if schedule == "midpoint" else MINUTE // 2
                yield Request(i * MINUTE + offset, service)
        return get


def load(metadata):
    apps = []
    with metadata.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            split = row["split"]
            if split not in {"train", "calibration", "dev"}:
                raise ValueError(f"unauthorized role {split}")
            with np.load(metadata.parent / row["npz"], allow_pickle=False) as data:
                days = data["days"]
                counts = data["invocations"]
                durations = np.asarray(np.maximum(np.rint(data["duration_ms"]), 1), dtype=int)
            if not np.array_equal(days, np.arange(1, {"train": 9, "calibration": 11, "dev": 13}[split])):
                raise ValueError(f"expected contiguous authorized prefix for {row['app_id']}")
            if counts.shape != (len(days), DAY) or np.any(counts < 0) or not np.issubdtype(counts.dtype, np.integer):
                raise ValueError("invalid per-minute invocation counts")
            if durations.shape != (len(days),) or np.any(durations <= 0):
                raise ValueError("invalid service durations")
            counts = counts.ravel()
            memory = int(round(float(row["memory_mb"])))
            prior_ms = np.repeat(np.r_[1000, durations[:-1]], DAY)
            demand = counts * prior_ms / MINUTE
            history = np.r_[np.zeros(DAY + 15), counts]
            endpoints = np.arange(len(counts)) + DAY + 15
            sums = np.r_[0, np.cumsum(history)]
            features = np.log1p(np.stack([
                history[endpoints - 1],
                (sums[endpoints] - sums[endpoints - 5]) / 5,
                (sums[endpoints] - sums[endpoints - 15]) / 15,
                (sums[endpoints-DAY] - sums[endpoints-DAY-15]) / 15,
                prior_ms / 1000,
                np.full(len(counts), memory / 1000),
            ], axis=1))
            quantiles = {}
            for width in (15, 60):
                window = np.lib.stride_tricks.sliding_window_view(np.r_[np.zeros(width), demand], width)[:-1]
                q = np.quantile(window, 0.9, axis=1, method="higher")
                quantiles[width] = np.where(q < 0.000008, 0, np.ceil(q)).astype(int)
            apps.append(App(row["app_id"], row["owner_id"], split, memory, counts,
                            durations, features, demand, quantiles))
    if len({a.owner for a in apps}) != len(apps):
        raise ValueError("pilot requires a distinct owner per app")
    return apps


def train_library(apps):
    inputs, costs, failures = [], [], 0
    for app in apps:
        if app.split != "train":
            continue
        for day in range(2, 9):
            offset = DAY * (day - 1)
            arrivals = app.arrivals(offset, "midpoint")
            continuation = app.quantiles[15][offset:offset+DAY]
            phase = int.from_bytes(hashlib.sha256(f"{app.name}|{day}".encode()).digest()[:4], "big") % 120

            def save(i, pool, obs):
                nonlocal failures
                if i % 120 != phase or i + HORIZON > DAY:
                    return
                y = []
                for action in GRID:
                    targets = continuation[i:i+HORIZON].copy()
                    targets[0] = action
                    cost, terminal = rollout(pool, lambda j: arrivals(i + j), targets)
                    if terminal > DAY * MINUTE:
                        failures += 1
                        return
                    y.append(cost)
                x = [*app.features[offset + i], int(obs.ready > 0)]
                inputs.append(x)
                costs.append(np.asarray(y) - y[0])

            episode(DAY, arrivals, lambda obs: int(continuation[obs.state_version]),
                    Config(memory_mb=app.memory), training_snapshot=save)
    return np.array(inputs), np.array(costs), failures


class Library:
    def __init__(self, inputs, costs):
        self.mean, self.scale = inputs.mean(axis=0), inputs.std(axis=0)
        self.scale[self.scale == 0] = 1
        x = (inputs - self.mean) / self.scale
        self.without_day = [0, 1, 2, 4, 5, 6]
        self.near = KDTree(x)
        self.near_recent = KDTree(x[:, self.without_day])
        self.tree = DecisionTreeRegressor(max_depth=5, min_samples_leaf=8, random_state=101).fit(x, costs)
        self.costs = costs

    def predict(self, features):
        tables = {}
        for ready in (0, 1):
            x = (np.c_[features, np.full(len(features), ready)] - self.mean) / self.scale
            for name, index, data in (("history", self.near, x), ("recent", self.near_recent, x[:, self.without_day])):
                neighbors = index.query(data, k=3, return_distance=False)
                for k in (1, 3):
                    costs = self.costs[neighbors[:, :k]].mean(axis=1)
                    tables[name, k, ready] = GRID[np.argmin(costs, axis=1)]
            tables["tree", 0, ready] = GRID[np.argmin(self.tree.predict(x), axis=1)]
        return tables
