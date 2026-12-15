"""Bounded streaming implementation of the registered two-slot synthetic lookup."""

import argparse
import json
import struct
from pathlib import Path

from evaluation.score import load_rows
from pilot.data import BASE, load_inputs
from scripts.build_gold import wave

BASIS = tuple(wave(1, i) for i in range(48))
NORMALIZER = sum(w * w for w in BASIS)
LAYOUT = struct.Struct("<dddii")


class LookupState:
    __slots__ = ("numerators", "last", "count", "last_tag")

    def __init__(self):
        self.numerators = [0.0, 0.0]
        self.last = 0.0
        self.count = 0
        self.last_tag = 0

    def observe(self, value, tag):
        if self.count < 96:
            if tag not in (1, 2):
                raise ValueError(
                    "Expected a labeled old regime in the first 96 observations"
                )
            self.numerators[tag - 1] += (value - BASE) * BASIS[self.count % 48]
            self.count += 1
        self.last, self.last_tag = value, tag

    def forecast(self, next_tag):
        if self.count == 0:
            raise ValueError("Empty prefix")
        if self.last_tag == 0 and next_tag in (1, 2):
            return BASE + self.numerators[next_tag - 1] / NORMALIZER
        return self.last

    def serialize(self):
        return LAYOUT.pack(*self.numerators, self.last, self.count, self.last_tag)


def verify(out):
    result = {}
    for split in ("train", "dev", "calibration"):
        folder = out / split
        expected = load_rows(folder / "lookup.csv", "prediction")
        rows = load_inputs(folder)
        if set(expected) != {r["id"] for r in rows}:
            raise ValueError("Incomplete lookup forecasts")
        errors = []
        for row in rows:
            state = LookupState()
            for value, tag in zip(row["history"], row["tags"], strict=True):
                state.observe(value, tag)
            errors.append(abs(state.forecast(row["next_tag"]) - expected[row["id"]][1]))
        if max(errors) > 1e-12:
            raise ValueError(
                "Streaming lookup disagrees with the registered prefix baseline"
            )
        result[split] = {
            "origins": len(errors),
            "maximum_forecast_difference": max(errors),
        }
    return {
        "scope": "algebraic replay of the registered synthetic rule",
        "serialized_state_bytes": LAYOUT.size,
        "splits": result,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    print(json.dumps(verify(args.out), indent=2))
