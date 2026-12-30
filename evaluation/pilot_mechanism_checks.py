"""Secondary source-only diagnostics with locked pilot scales and archived students."""
import argparse
import csv
import json
import sys
from pathlib import Path
from time import perf_counter_ns

import numpy as np
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "colab"))
import first_return_pilot as pilot
import run_colab_ultra_v1 as legacy


LEGACY = legacy


def ordering(forecast, target):
    """Return directional agreement with half credit for ties."""
    forecast = np.asarray(forecast, dtype=float)
    target = np.asarray(target, dtype=float)
    if forecast.shape != target.shape or forecast.ndim != 1 or len(forecast) < 2:
        raise ValueError("ordering expects equal one-dimensional sequences of length at least two")
    forecast_delta = np.diff(forecast)
    target_delta = np.diff(target)
    return float(np.mean((forecast_delta * target_delta > 0) + 0.5 * (forecast_delta == 0)))


def scenario(pair, shape, independent=False):
    """Build shared and optional independent-noise source interventions."""
    rows, labels = legacy.build_split(pair, 1, shape)
    by_id = {row["id"]: row for row in rows}
    targets = {(label["forecast_id"], label["endpoint"]): label["y"] for label in labels}
    result = {}
    for member in (0, 1):
        def source(endpoint):
            origin = "return" if endpoint.startswith("first") else endpoint
            return legacy.opaque(f"cu/{shape}/{pair}/{member}/{origin}")

        for endpoint in ("first_ABA", "first_ABC", "after_A3", "after_C3"):
            fid = source(endpoint)
            result[("shared", member, endpoint)] = (by_id[fid], targets[fid, endpoint])
        if not independent:
            continue
        for branch, end in (("first_ABA", "after_A3"), ("first_ABC", "after_C3")):
            first_id = source(branch)
            end_id = source(end)
            y0 = targets[first_id, branch]
            y3 = targets[end_id, end]
            epsilon = 2 * y3 - y0 - 8
            rng = np.random.default_rng([pair, member, int(end == "after_C3"), 701])
            epsilon_new = rng.normal(0, 0.15, size=3)
            history = by_id[end_id]["history"]
            independent_row = dict(
                by_id[end_id],
                history=history[:-2]
                + [value - epsilon + noise for value, noise in zip(history[-2:], epsilon_new[:2], strict=True)],
            )
            result[("independent", member, branch)] = (by_id[first_id], y0)
            result[("independent", member, end)] = (
                independent_row,
                y3 - epsilon + epsilon_new[2],
            )
    return result


def bench(history, tags, cue, model, scale, neural):
    """Time each state update, including one readout at the final return, in microseconds."""
    features = legacy.features(torch.tensor(history), torch.tensor(tags))
    ticks = []
    with torch.inference_mode():
        for rep in range(9):
            state = model.initial()
            ring = np.zeros(12, dtype=np.float64)
            sums = np.zeros(2)
            total = 0.0
            for i, (value, tag) in enumerate(zip(history, tags, strict=True)):
                prior = perf_counter_ns()
                slot = i % 12
                total += value - ring[slot]
                ring[slot] = value
                anchor = total / min(12, i + 1)
                if neural:
                    state = model.step(features[i], state)
                elif tag:
                    sums[tag-1] += value - 8
                if i == len(history)-1:
                    if neural:
                        onehot = state[1].new_tensor([float(cue == 1), float(cue == 2)])
                        shift = float(legacy.SCALE * model.memory_head(torch.cat([state[1][0, 0], onehot])).item())
                    else:
                        shift = float(np.sign(sums[cue-1]))
                    anchor += scale * shift
                elapsed = (perf_counter_ns() - prior) / 1000
                if rep >= 2:
                    ticks.append(elapsed)
    return {"median_us": float(np.median(ticks)), "p95_us": float(np.quantile(ticks, .95)),
            "steps": len(ticks), "last_prediction": float(anchor)}


def run(root):
    torch.set_num_threads(1)
    scale = json.loads((root / "metrics.json").read_text())["scales"]
    prefix, keys, post, noise_keys = [], [], [], []
    for shape, start in [("aligned", 2050000), ("phase_jitter", 2060000)]:
        rows, labs = legacy.build_split(start, 128, shape)
        byid = {r["id"]: r for r in rows}
        y = {(lab["forecast_id"], lab["endpoint"]): lab["y"] for lab in labs}
        for pair in range(start, start + 128):
            for member in (0, 1):
                def fid(label):
                    return legacy.opaque(f"cu/{shape}/{pair}/{member}/{label}")
                raw = byid[fid("return")]
                aba = y[fid("return"), "first_ABA"]
                amp = 2 * (aba - y[fid("after_A3"), "after_A3"])
                reflected = dict(raw)
                if member:
                    reflected["history"] = [16 - v if t else v for t, v in zip(raw["tags"], raw["history"], strict=True)]
                prefix.append(reflected)
                true_amp = -amp if member else amp
                keys.append(dict(shape=shape, pair=pair, member=member, amp=true_amp,
                                 aba=(aba - 2 * amp if member else aba), abc=y[fid("return"), "first_ABC"]))
                for branch, end in [("first_ABA", "after_A3"), ("first_ABC", "after_C3")]:
                    y0, y3 = y[fid("return"), branch], y[fid(end), end]
                    eps = 2 * y3 - y0 - 8
                    rng = np.random.default_rng([pair, member, int(end == "after_C3"), 701])
                    eps_new = rng.normal(0, .15, size=3)
                    hist = byid[fid(end)]
                    independent = dict(hist, history=hist["history"][:-2] +
                                       [v - eps + e for v, e in zip(hist["history"][-2:], eps_new[:2], strict=True)])
                    post.extend([hist, independent])
                    noise_keys.extend([(end, "shared", y3), (end, "independent", y3 - eps + eps_new[2])])
    rules = [pilot.rule_components(r) for r in prefix]
    anchor = np.array([r["anchor"] for r in rules])
    pred = {name: [anchor + scale[name] * np.array([r[name + "_shift"] for r in rules])]
            for name in ["sign", "mean", "matched"]}
    post_errors = {}
    for name in ("kd", "direct"):
        pred[name] = []
        for seed in pilot.SEEDS:
            path = root / "cloud" / "students" / f"{name}-{seed}.pt"
            _, shift = pilot.predict_student(path, prefix, "cpu")
            pred[name].append(anchor + scale[name] * shift)
            local, _ = pilot.predict_student(path, post, "cpu")
            for (end, noise, target), forecast in zip(noise_keys, local, strict=True):
                post_errors.setdefault(f"{name}_{end}_{noise}", []).append(abs(forecast-target))
    folder = root / "mechanism"
    folder.mkdir(exist_ok=True)
    fields = ["shape", "pair", "member", "amp", "aba", "abc", "method", "seed", "forecast"]
    stats = {}
    target = np.array([r["amp"] for r in keys]).reshape(-1, 2)
    with (folder / "same-sign.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for name, series in pred.items():
            hit, aba_loss = [], []
            for idx, forecast in enumerate(series):
                diff = np.diff(forecast.reshape(-1, 2), axis=1).ravel()
                direction = np.diff(target, axis=1).ravel()
                hit.append(np.mean((diff * direction > 0) + .5 * (diff == 0)))
                aba_loss.append(np.mean(np.abs(forecast - [r["aba"] for r in keys])))
                writer.writerows(dict(**r, method=name, seed=pilot.SEEDS[idx] if len(series) > 1 else "",
                                      forecast=f) for r, f in zip(keys, forecast, strict=True))
            stats[name] = {"order_half_credit_ties": float(np.mean(hit)), "aba_mae": float(np.mean(aba_loss))}
    model = legacy.Student(4)
    model.load_state_dict(torch.load(root / "cloud/students/kd-401.pt", weights_only=True))
    r = prefix[0]
    timing = {name: bench(r["history"], r["tags"], r["next_tag"], model.eval(), scale[name], name=="kd")
              for name in ["sign", "kd"]}
    output = dict(dev_source_pairs=256, same_sign=stats, after_three_mae={k:float(np.mean(v)) for k,v in post_errors.items()},
                  one_thread_timing=timing, shared_ring_bytes=96, ring_sum_bytes=8, ring_index_uint32_bytes=4,
                  sign_running_sums_bytes=16, student_state_bytes=196,
                  timing_scope="Python steady-state per step on one source prefix, includes rolling anchor; input feature encoding prepared before timing.")
    (folder / "metrics.json").write_text(json.dumps(output, indent=2, allow_nan=False)+"\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    run(parser.parse_args().root)
