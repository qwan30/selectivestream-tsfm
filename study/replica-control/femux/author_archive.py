"""Read pinned author tables and expose only aggregate Figure 11 left costs."""
import hashlib
import json
import pickle
import subprocess
import time
from pathlib import Path
from zipfile import ZipFile

import psutil


ROOT = Path(__file__).resolve().parent
UPSTREAM = ROOT / "upstream"
REVISION = "5c5909b7d1ec92a98c792fef1be4d1b4ed15cea6"
REFERENCE = ROOT.parents[1] / "feasibility-2026-12-02" / "femux-reference.json"


class FrameReader(pickle.Unpickler):
    _types = {
        "pandas.core.frame": {"DataFrame"},
        "pandas.core.internals.managers": {"BlockManager"},
        "pandas._libs.internals": {"_unpickle_block"},
        "pandas.core.indexes.base": {"_new_Index", "Index"},
        "pandas.core.indexes.range": {"RangeIndex"},
        "numpy": {"dtype", "ndarray"},
        "numpy.core.multiarray": {"_reconstruct", "scalar"},
        "numpy.core.numeric": {"_frombuffer"},
        "builtins": {"slice"},
    }

    def find_class(self, module, name):
        if name not in self._types.get(module, set()):
            raise pickle.UnpicklingError(f"Unsupported dataframe type {module}.{name}")
        return super().find_class(module, name)


def verified_file(relative):
    path = UPSTREAM / relative
    head = subprocess.check_output(["git", "-C", str(UPSTREAM), "rev-parse", "HEAD"], text=True).strip()
    if head != REVISION:
        raise ValueError(f"Unexpected revision {head}")
    blob = subprocess.check_output(["git", "-C", str(UPSTREAM), "rev-parse", f"HEAD:{relative}"], text=True).strip()
    payload = path.read_bytes()
    if hashlib.sha1(f"blob {len(payload)}\0".encode() + payload).hexdigest() != blob:
        raise ValueError(f"Unverified Git blob {relative}")
    return path


def aggregate():
    start = time.perf_counter()
    prior = json.loads(REFERENCE.read_text(encoding="utf-8"))
    path = verified_file(prior["path"])
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != prior["sha256"]:
        raise ValueError("Reference archive check failed")
    scores = {}
    ids = {}
    with ZipFile(path) as archive:
        for member in archive.namelist():
            with archive.open(member) as stream:
                frame = FrameReader(stream).load()
            name = member.removesuffix("_results.pickle")
            if name == "faascache":
                for _, row in frame.iterrows():
                    label = f"FaasCache_{int(row['Cache Size']/1000)}GB"
                    scores[label] = (int(row["Misses"] + row["Dropped"]), float(row["Wasted Mem"]))
            else:
                scores[name] = (int(frame.NumColdStarts.sum()), float(frame.MemAllocated.sum() - frame.MemoryUsed.sum()))
                ids[name] = set(frame.HashApp)
                if len(ids[name]) != len(frame):
                    raise ValueError(f"Duplicate IDs in {member}")
    points = {}
    for name, (cs, waste) in scores.items():
        rum = 0.808 * cs + waste / 99.69
        reference = prior["results"][name]
        if cs != reference["cold_starts"] or abs(waste - reference["wasted_GB_seconds"]) > 1e-5 or abs(rum - reference["default_RUM"]) > 1e-6:
            raise ValueError(f"Reference mismatch in {name}")
        points[name] = {"cold_starts": cs, "wasted_GB_seconds": waste, "RUM": rum}
    if set(points) != set(prior["results"]):
        raise ValueError("Missing reference policy")
    report = {
        "revision": REVISION, "sha256": digest, "panel": "11 left",
        "run_id": "b1-author-archive-v1", "seed": None,
        "comparison_absolute_tolerance": {"cold_starts": 0, "wasted_GB_seconds": 1e-5, "RUM": 1e-6},
        "application_count": {key: len(value) for key, value in ids.items()},
        "intersection_count": len(set.intersection(*ids.values())), "points": points,
        "duration_seconds": time.perf_counter() - start,
        "peak_process_working_set_bytes": psutil.Process().memory_info().peak_wset,
    }
    return report


if __name__ == "__main__":
    print(json.dumps(aggregate(), indent=2))
