"""Read one anonymous prefix at a time after dropping Windows filesystem access."""

import ctypes
import json
import math
import os
import sys
from ctypes import wintypes
from pathlib import Path

import numpy as np
import torch

from lookup import BASIS, NORMALIZER, LookupState
from model import Student, features

ROOT = Path(__file__).resolve().parent
SEEDS = (101, 202, 303)


def lock_process():
    # A restricting null SID must independently pass every Windows object DACL.
    if os.name != "nt":
        raise OSError("This inference sandbox requires Windows")
    api = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)

    class RestrictedSID(ctypes.Structure):
        _fields_ = [("sid", ctypes.c_void_p), ("attributes", wintypes.DWORD)]

    def checked(result):
        if not result:
            raise ctypes.WinError(ctypes.get_last_error())

    token, restricted, sid = wintypes.HANDLE(), wintypes.HANDLE(), ctypes.c_void_p()
    checked(
        api.OpenProcessToken(
            wintypes.HANDLE(-1), 0x0002 | 0x0008 | 0x0004, ctypes.byref(token)
        )
    )
    checked(api.ConvertStringSidToSidW("S-1-0-0", ctypes.byref(sid)))
    restricting = RestrictedSID(sid, 0)
    checked(
        api.CreateRestrictedToken(
            token,
            1,
            0,
            None,
            0,
            None,
            1,
            ctypes.byref(restricting),
            ctypes.byref(restricted),
        )
    )
    checked(api.ImpersonateLoggedOnUser(restricted))
    for handle in (token, restricted):
        checked(kernel.CloseHandle(handle))
    kernel.LocalFree(sid)
    try:
        with open(__file__, "rb"):
            raise RuntimeError("OS still allows a new file read")
    except PermissionError:
        pass

    def audit(event, args):
        if event in {
            "open",
            "os.listdir",
            "os.scandir",
            "os.system",
            "os.spawn",
            "subprocess.Popen",
        } or event.startswith(("socket.", "ctypes.")):
            raise PermissionError(event)

    sys.addaudithook(audit)


class Predictor:
    def __init__(self):
        self.heads = json.loads((ROOT / "heads.json").read_text())
        self.models = {}
        for seed in SEEDS:
            model = Student()
            model.load_state_dict(
                torch.load(
                    ROOT / f"kd_{seed}.pt", map_location="cpu", weights_only=True
                )
            )
            self.models[seed] = model.eval()

    @torch.inference_mode()
    def forecast(self, kind, row):
        values = row["history"]
        size = len(values)
        if not values or not all(map(math.isfinite, values)):
            raise ValueError("Invalid prefix values")
        last, full = values[-1], values[-1]
        offset, factor = 0.0, 1.0
        if kind == "two":
            tags, cue = row["tags"], row["next_tag"]
            state = LookupState()
            for value, tag in zip(values, tags, strict=True):
                state.observe(value, tag)
            full = state.forecast(cue)
        elif kind == "one":
            cue_at = row["cue_at"]
            tags = [
                int(i < 48 or (cue_at is not None and i >= cue_at)) for i in range(size)
            ]
            cue = int(cue_at is not None and size >= cue_at)
            if cue and tags[-1] == 0:
                full = (
                    sum(v * w for v, w in zip(values[:48], BASIS, strict=True))
                    / NORMALIZER
                )
        elif kind == "robot":
            tags, cue = [0] * size, 0
            center, sd = np.mean(values), np.std(values)
            if sd:
                factor = float(sd / 4)
                offset = float(center - 8 * factor)
                values = [(y - offset) / factor for y in values]
            else:
                offset, factor, values = last, 0.0, [8.0] * size
        else:
            raise ValueError(kind)
        x = features(torch.tensor([values], dtype=torch.float32), torch.tensor([tags]))
        out = {
            "last": last,
            "lag24": row["history"][-24],
            "lookup": last + 0.1 * (full - last),
            "full": full,
        }
        for seed, model in self.models.items():
            fast, slow = model.encode(x, torch.tensor([size]))
            base = model.read(fast, slow, torch.tensor([cue]))[0].item()
            correction = 0.0
            if cue and tags[-1] == 0:
                head = self.heads[f"{seed}_kd_signed"][str(cue)]
                correction = float(
                    slow[0].numpy() @ head["weights"] + head["intercept"]
                )
            out[f"native_{seed}"] = offset + factor * base
            out[f"signed_{seed}"] = offset + factor * (base + 0.475 * correction)
        return out


def main():
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    predictor = Predictor()
    predictor.forecast("one", {"history": [1.0] * 96, "cue_at": 96})
    lock_process()
    print("DENIED_FILE_READ", flush=True)
    for line in sys.stdin:
        kind, prefix = json.loads(line)
        print(json.dumps(predictor.forecast(kind, prefix), allow_nan=False), flush=True)


if __name__ == "__main__":
    main()
