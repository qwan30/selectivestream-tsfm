import math
import struct

BASE = 8.0


def wave(amplitude, i):
    return amplitude * (1 + math.cos(math.tau * i / 12)) / 2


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
