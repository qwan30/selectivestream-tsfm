"""Stream day 1–12 CSVs by metadata-selected app without materializing the full Azure trace."""
import argparse
import csv
import hashlib
import io
import json
import re
import tarfile
import time
from pathlib import Path

import psutil

from author_archive import FrameReader, ROOT, UPSTREAM, verified_file


def bucket(owner):
    return int(hashlib.sha256(f"replica-v1|D01|{owner}".encode()).hexdigest()[:8], 16) % 100


def build(archive, out):
    start = time.perf_counter()
    out.mkdir(parents=True, exist_ok=False)
    with archive.open("rb") as f:
        raw_hash = hashlib.file_digest(f, "sha256").hexdigest()
    original_lists = {}
    hashes = {}
    for file in sorted((UPSTREAM / "plots/data/hashapps_by_size").glob("*.pickle")):
        p = verified_file(file.relative_to(UPSTREAM).as_posix())
        with p.open("rb") as f:
            original_lists[p.stem] = FrameReader(f).load()
        hashes[p.stem] = hashlib.sha256(p.read_bytes()).hexdigest()
    day_owners = {}
    selected = {}
    coverage = []
    with tarfile.open(archive, "r|xz") as tar:
        for member in tar:
            name = Path(member.name).name
            match = re.fullmatch(r"(app_memory_percentiles\.anon|invocations_per_function_md\.anon|function_durations_percentiles\.anon)\.d(\d+)\.csv", name)
            if not match or not 1 <= int(match[2]) <= 12:
                continue
            raw = tar.extractfile(member)
            header = raw.readline()
            fields = header.decode("utf-8-sig").strip().split(",")
            i_owner, i_app = fields.index("HashOwner"), fields.index("HashApp")
            if match[1] == "app_memory_percentiles.anon":
                rows = list(raw)
                day_owners[int(match[2])] = {
                    row.split(b",", 3)[i_app].decode(): row.split(b",", 3)[i_owner].decode() for row in rows
                }
                # The first 12 archive members are the memory metadata for days 1–12.
                if int(match[2]) < 12:
                    continue
                stable = set.intersection(*(set(d) for d in day_owners.values()))
                for role, source, limit in (("train", "small_train_apps", 3), ("dev", "small_test_apps", 2)):
                    choices = []
                    for app in sorted(stable.intersection(original_lists[source])):
                        owner = day_owners[1][app]
                        if any(d[app] != owner for d in day_owners.values()):
                            continue
                        b = bucket(owner)
                        if (role == "train" and b < 60) or (role == "dev" and 70 <= b < 85):
                            if owner not in {x["owner"] for x in choices}:
                                choices.append({"app": app, "owner": owner, "role": role, "bucket": b})
                        if len(choices) == limit:
                            break
                    if len(choices) != limit:
                        raise ValueError(role)
                    selected.update({x["app"].encode(): x for x in choices})
                (out / "selection.json").write_text(json.dumps(list(selected.values()), indent=2), encoding="utf-8")
                continue
            if not selected:
                raise ValueError("Unexpected upstream member order")
            count = 0
            with (out / name).open("wb") as dest:
                dest.write(header)
                for row in raw:
                    key = row.split(b",", 3)[i_app]
                    if key in selected:
                        dest.write(row)
                        count += 1
            coverage.append([name, count])
    # Revisit the small leading memory members only, with the locked IDs.
    with tarfile.open(archive, "r|xz") as tar:
        for day, member in enumerate(tar, 1):
            if day > 12:
                break
            name = f"app_memory_percentiles.anon.d{day:02d}.csv"
            if member.name != name:
                raise ValueError(member.name)
            raw = tar.extractfile(member)
            header = raw.readline()
            i_app = header.decode("utf-8-sig").strip().split(",").index("HashApp")
            rows = [row for row in raw if row.split(b",", 3)[i_app] in selected]
            (out / name).write_bytes(header + b"".join(rows))
            coverage.append([name, len(rows)])
    if len(coverage) != 36:
        raise ValueError("Expected three input tables on each of 12 days")
    receipt = {
        "scope": "First lexicographic small authored train (3) or test (2) apps with distinct eligible owners and day 1–12 memory metadata; only training prefixes through day 8 enter any training fit.",
        "archive_sha256": raw_hash, "published_split_sha256": hashes, "rows_per_file": coverage,
        "selected_files": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.glob("*.csv"))},
        "duration_seconds": time.perf_counter() - start, "peak_working_set_bytes": psutil.Process().memory_info().peak_wset,
    }
    (out / "receipt.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", type=Path)
    parser.add_argument("out", type=Path)
    options = parser.parse_args()
    build(options.archive, options.out)
