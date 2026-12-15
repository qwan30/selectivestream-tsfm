"""Streaming student. Batched prefix encoding and one-observation updates share weights."""

import torch
from torch import nn

HIDDEN = 24
STRIDE = 12
CENTER = 8.0
SCALE = 4.0


def features(y, tag):
    return torch.stack(
        [(y - CENTER) / SCALE, (tag == 1).to(y.dtype), (tag == 2).to(y.dtype)], dim=-1
    )


class Student(nn.Module):
    def __init__(self):
        super().__init__()
        self.fast = nn.GRU(3, HIDDEN, batch_first=True)
        self.slow = nn.GRU(HIDDEN, HIDDEN, batch_first=True)
        with torch.no_grad():
            self.slow.bias_ih_l0[HIDDEN : 2 * HIDDEN].fill_(2.0)
        self.fast_head = nn.Linear(HIDDEN + 2, 1)
        self.memory_head = nn.Sequential(
            nn.Linear(HIDDEN + 2, HIDDEN), nn.Tanh(), nn.Linear(HIDDEN, 1)
        )
        self.gate = nn.Linear(2 * HIDDEN + 2, 1)

    def encode(self, x, length):
        sequence, _ = self.fast(x)
        ticks = sequence[:, STRIDE - 1 :: STRIDE]
        slow = x.new_zeros(len(x), 1, HIDDEN)
        if ticks.shape[1]:
            outputs, _ = self.slow(ticks.contiguous())
            slow = torch.cat((slow, outputs), dim=1)
        idx = torch.arange(len(x), device=x.device)
        return sequence[idx, length - 1], slow[idx, length // STRIDE]

    def read(self, fast, slow, next_tag):
        cue = torch.stack((next_tag == 1, next_tag == 2), dim=-1).to(fast.dtype)
        gate = self.gate(torch.cat((fast, slow, cue), dim=-1)).squeeze(-1)
        local = self.fast_head(torch.cat((fast, cue), dim=-1)).squeeze(-1)
        memory = self.memory_head(torch.cat((slow, cue), dim=-1)).squeeze(-1)
        return CENTER + SCALE * (local + gate.sigmoid() * memory), gate

    def initial(self):
        weight = self.fast.weight_ih_l0
        return (weight.new_zeros(1, 1, HIDDEN), weight.new_zeros(1, 1, HIDDEN), 0)

    def step(self, observation, state):
        fast, slow, phase = state
        _, fast = self.fast(observation.reshape(1, 1, 3), fast)
        phase = (phase + 1) % STRIDE
        if phase == 0:
            _, slow = self.slow(fast.transpose(0, 1), slow)
        return fast, slow, phase
