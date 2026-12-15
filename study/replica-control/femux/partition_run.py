"""Partial Figure 11 right reproduction, plus independently trained causal routing."""
import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import psutil
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from author_archive import FrameReader, REVISION, verified_file
from partition_models import (ARMS, BLOCK, FEATURES, SEED, ConcurrencyTransformer,
                              block_features, build_forecasts, gen_results, train_only_schedule)
from clustering import kmeans, post_processing
from clustering.utils import objective_function
from results.utils import gen_static_keepalive


def prepare(app, days, source, out):
    from preprocess_data import reformat_data

    pieces = []
    mem = []
    for day in range(1, days + 1):
        suffix = f".anon.d{day:02}.csv"
        inv = pd.read_csv(source / ("invocations_per_function_md" + suffix))
        durations = pd.read_csv(source / ("function_durations_percentiles" + suffix))
        ram = pd.read_csv(source / ("app_memory_percentiles" + suffix))
        mem.append(float(ram.loc[ram.HashApp.eq(app), "AverageAllocatedMb"].iloc[0]))
        inv = inv.loc[inv.HashApp.eq(app)].drop(columns=["HashOwner", "Trigger", "HashApp"])
        durations = durations.loc[durations.HashApp.eq(app), ["HashFunction", "Average"]]
        dayframe = inv.merge(durations, on="HashFunction", how="left", validate="one_to_one")
        if dayframe.isna().any().any() or dayframe.Average.le(0).any():
            raise ValueError(f"Source-corrupt selected app {app}, day {day}")
        pieces.append(dayframe.set_index("HashFunction").add_prefix(f"d{day}."))
    stitched = pd.concat(pieces, axis=1).fillna(0).reset_index()
    stitched.insert(0, "HashApp", app)
    frame = reformat_data(stitched, days)
    raw_counts = np.stack(frame.InvocationsPerMin).sum(axis=0).astype(int)
    durations = np.stack(frame.ExecDurations)
    exec_ms = (durations.sum(axis=0) / np.maximum(1, (durations > 0).sum(axis=0))).astype(int)
    tfm = ConcurrencyTransformer()
    event = tfm.transform_concurrency_events(frame.copy(), days * 1440, False)
    transformed = tfm.transform(event.copy(), days * 1440 * 60).iloc[0]
    np.savez_compressed(out / f"{app}.trace.npz", trace=transformed.TransformedValues,
                        inv=transformed.ContainerInvocationsPerMin, raw_counts=raw_counts,
                        memory=mem, exec_ms=exec_ms)
    return transformed.TransformedValues, transformed.ContainerInvocationsPerMin, raw_counts, mem, exec_ms


def costs(name, predictions, trace, inv, mem, offset):
    cs, container = gen_results.gen_cold_starts(name, predictions, trace, inv, offset, 1, BLOCK)
    alloc, used = gen_results.gen_mem_usage(name, predictions, trace, mem, inv, offset, 1, BLOCK)
    return cs, container, alloc, used


def component_stage(item, source, out):
    app = item["app"]
    days = 8 if item["role"] == "train" else 12
    trace, inv, raw_counts, mem, exec_ms = prepare(app, days, source, out)
    forecasts = build_forecasts(trace, mem, inv, exec_ms)
    np.savez_compressed(out / f"{app}.forecasts.npz", **forecasts)
    nblocks = len(trace) // BLOCK
    data = pd.DataFrame([block_features(trace[(i-1)*BLOCK:i*BLOCK]) for i in range(1, nblocks)], columns=FEATURES)
    data.insert(0, "BlockIndex", np.arange(1, nblocks))
    data.insert(0, "HashApp", app)
    gen_results.NUM_DAYS = days
    for name, values in forecasts.items():
        # Match gen_results.py's FFT warm-up (60), although forecast.py actually starts FFT at 120.
        offset = 60 if name == "FFT_10" else 120
        source_values = values[120:-1, None]
        if offset < 120:
            # Source score loops over an unreturned partial block. Its final 60 ticks
            # have no effect on any emitted complete block in the 8- or 12-day slice.
            if len(trace) % BLOCK <= 120-offset:
                raise ValueError("FFT tail padding intersects a scored block")
            source_values = np.pad(source_values, ((0, 120-offset), (0, 0)))
        cs, _, alloc, used = costs(name, source_values, trace, inv, mem, offset)
        objective = objective_function(cs, alloc-used, exec_ms, raw_counts, "default", BLOCK, 1, 1/99.69)
        data[name+"_Metrics"] = objective[1:nblocks]
    data.to_csv(out / f"{app}.blocks.tsv", sep="\t", index=False)
    return data


def fit_router(train):
    metrics = [a + "_Metrics" for a in ARMS]
    active = train.loc[train[metrics].sum(axis=1) > 0]
    even = active.iloc[::2]
    if len(even) < 10:
        raise ValueError("Insufficient training blocks for the smallest author k")
    scaler = StandardScaler().fit(even[FEATURES])
    model = KMeans(n_clusters=10, random_state=SEED, n_init=10).fit(scaler.transform(even[FEATURES]))
    cluster = model.predict(scaler.transform(active[FEATURES]))
    arms = []
    for idx in range(10):
        costs_by_arm = active.loc[cluster == idx, metrics].sum()
        arms.append(costs_by_arm.idxmin().removesuffix("_Metrics"))
    route = {"revision": REVISION, "features": FEATURES, "scaler_mean": scaler.mean_.tolist(),
             "scaler_scale": scaler.scale_.tolist(), "centers": model.cluster_centers_.tolist(),
             "arms": arms, "seed": SEED, "training_apps": sorted(active.HashApp.unique().tolist()),
             "training_closed_before_minute": 8*1440, "active_blocks": len(active),
             "cluster_center_fit_blocks": len(even), "k": 10, "n_init": 10}
    return route, scaler, model


def evaluate(item, out, offline, router):
    app = item["app"]
    gen_results.NUM_DAYS = 12
    trace_data = np.load(out / f"{app}.trace.npz")
    trace, inv, raw, mem = [trace_data[k] for k in ("trace", "inv", "raw_counts", "memory")]
    fc = dict(np.load(out / f"{app}.forecasts.npz"))
    schedule = train_only_schedule(trace, router)
    ticks = np.arange(len(trace))
    served = np.array([fc[schedule[t//BLOCK]][t] for t in ticks])
    to_ticks = lambda arr: np.where(arr < gen_results.MIN_FORECAST, 0, np.ceil(arr)).astype(int)
    np.savez_compressed(out / f"{app}.train-only-actions.npz", tick=ticks, requested=to_ticks(served),
                        forecast=served, block_arm=np.array(schedule))
    sel = offline.loc[offline.HashApp.eq(app)]
    fc_original = {k: v[120:-1, None] for k, v in fc.items()}
    stitched = post_processing.gen_femux_forecasted_vals("10_min_keepalive", list(sel.BlockIndex),
                list(sel.Cluster_Forecaster), fc_original, BLOCK, 120, 1)
    stitched = np.array(stitched).reshape(-1, 1)
    full = np.append(gen_static_keepalive(trace[:120]).ravel(), stitched.ravel())
    np.savez_compressed(out / f"{app}.offline-actions.npz", tick=np.arange(len(full)), requested=to_ticks(full),
                        block_index=sel.BlockIndex.to_numpy(dtype=int), block_arm=np.array(list(sel.Cluster_Forecaster), dtype=str))
    result = []
    for name, prediction in (("offline_k10_femux", stitched), ("10_min_keepalive", fc_original["10_min_keepalive"])):
        cs, container, alloc, used = costs(name, prediction, trace, inv, mem, 120)
        for i in range(len(cs)):
            result.append([app, name, i, cs[i], container[i], raw[i*BLOCK:(i+1)*BLOCK].sum(), alloc[i], used[i]])
    return result


def run(source, out, resume_train=None):
    from zipfile import ZipFile
    start = time.perf_counter()
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    out.mkdir(parents=True, exist_ok=False)
    workspace = out / "work" / "code" / "preprocess"
    workspace.mkdir(parents=True)
    os.chdir(workspace)
    selection = json.loads((source / "selection.json").read_text())
    raw_receipt = json.loads((source / "receipt.json").read_text())
    for name, expected in raw_receipt["selected_files"].items():
        if digest(source / name) != expected:
            raise ValueError(f"Changed partition input {name}")
    frames = {}
    timings = {}
    resumed_hashes = {}
    for role in ("train", "dev"):
        group = []
        for item in selection:
            if item["role"] == role:
                print("Processing", role, item["app"], flush=True)
                stamp = time.perf_counter()
                if role == "train" and resume_train is not None:
                    path = resume_train / f"{item['app']}.blocks.tsv"
                    group.append(pd.read_csv(path, sep="\t", float_precision="round_trip"))
                    resumed_hashes[path.name] = digest(path)
                else:
                    group.append(component_stage(item, source, out))
                timings[item["app"]] = time.perf_counter()-stamp
        frames[role] = pd.concat(group, ignore_index=True)
        if role == "train":
            router, scaler, model = fit_router(frames["train"])
            (out / "router.json").write_text(json.dumps(router, indent=2), encoding="utf-8")
            if resume_train is not None and digest(out / "router.json") != digest(resume_train / "router.json"):
                raise ValueError("Resumed router differs from original training fit")
            print("Locked router", digest(out / "router.json"), flush=True)
    metrics = [a + "_Metrics" for a in ARMS]
    eligible = frames["dev"].loc[frames["dev"][metrics].sum(axis=1) > 0].copy()
    offline = kmeans.test_kmeans(model, scaler, eligible, dict(enumerate(metrics)), FEATURES)
    rows = []
    for item in selection:
        if item["role"] == "dev":
            rows.extend(evaluate(item, out, offline, router))
    blocks = pd.DataFrame(rows, columns=["app", "policy", "block", "cs", "container_inv", "raw_inv", "alloc", "used"])
    blocks.to_csv(out / "scored-blocks.tsv", sep="\t", index=False)
    points = {}
    dev_ids = {item["app"] for item in selection if item["role"] == "dev"}
    den = blocks.loc[(blocks.policy == "10_min_keepalive") & (blocks.block >= 21)]
    def point(cs, waste, alloc):
        return {"cold_starts": int(cs), "wasted_GB_seconds": waste, "allocated_GB_seconds": alloc,
                "RUM": .808 * cs + waste/99.69, "cold_pct": 100*cs/den.raw_inv.sum(),
                "allocated_pct_of_ka": 100*alloc/den.alloc.sum()}
    for name, group in blocks[blocks.block.ge(21)].groupby("policy"):
        points[name] = point(group.cs.sum(), (group.alloc-group.used).sum(), group.alloc.sum())
    with ZipFile(verified_file("plots/data/504_test.zip")) as z:
        for name in ("10_min_keepalive", "default_StandardScaler_femux_Density_Linearity_Stationarity_Harmonics"):
            with z.open(f"504_100_percent_test/{name}_cold_starts_wasted_mem.pickle") as f:
                df = FrameReader(f).load()
            subset = df[df.HashApp.isin(dev_ids)]
            if set(subset.HashApp) != dev_ids:
                raise ValueError("A selected app is absent from the public panel")
            total = lambda field: sum(np.asarray(x)[21:].sum() for x in subset[field])
            cs, alloc, use = [total(f) for f in ("NumColdStarts", "MemAllocated", "MemoryUsed")]
            points["archive_" + name] = point(cs, alloc-use, alloc)
            points["archive_" + name]["blocks_per_app"] = sorted({len(x) for x in subset.NumColdStarts})
    archive_ka = points["archive_10_min_keepalive"]["allocated_GB_seconds"]
    for name, measure in points.items():
        if name.startswith("archive_"):
            measure["allocated_pct_of_ka"] = 100 * measure["allocated_GB_seconds"] / archive_ka
    report = {"revision": REVISION, "seed": SEED, "scope": "CPU dev partition, fixed k=10, five enabled forecasters, 12 days",
              "apps": len(dev_ids), "panel_label_denominator": int(den.raw_inv.sum()),
              "source_receipt_sha256": digest(source/"receipt.json"), "selection_sha256": digest(source/"selection.json"),
              "points": points, "seconds": time.perf_counter()-start, "peak_working_set_bytes": psutil.Process().memory_info().peak_wset,
              "per_app_wall_seconds": timings, "resumed_train_file_hashes": resumed_hashes}
    report["artifact_hashes"] = {p.name: digest(p) for p in sorted(out.iterdir()) if p.is_file()}
    (out/"receipt.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(points, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--resume-train", type=Path)
    args = parser.parse_args()
    run(args.source.resolve(), args.out.resolve(), args.resume_train.resolve() if args.resume_train else None)
