"""Check live author warm-up actions against their recorded tape on exposed OpenDC data."""

import argparse
import csv
import hashlib
import io
import json
import platform
import subprocess
import sys
import time
import zipfile
from collections import deque
from dataclasses import asdict
from datetime import datetime, timezone
from itertools import islice
from pathlib import Path

from engine import MINUTE, Config, Request, episode, from_tape, replica_target

HERE = Path(__file__).resolve().parent
STUDY = HERE.parents[1]
UPSTREAM = HERE.parent / "femux/upstream"
PIN = "5c5909b7d1ec92a98c792fef1be4d1b4ed15cea6"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(destination):
    revision = subprocess.check_output(["git", "-C", UPSTREAM, "rev-parse", "HEAD"], text=True).strip()
    utils = "code/results/utils.py"
    expected = subprocess.check_output(["git", "-C", UPSTREAM, "show", f"{PIN}:{utils}"])
    if revision != PIN or expected.splitlines() != (UPSTREAM / utils).read_bytes().splitlines():
        raise ValueError("warm-up source differs from pinned commit")
    sys.path.insert(0, str(UPSTREAM / "code"))
    from results.utils import gen_static_keepalive

    source = STUDY / "feasibility-2026-12-02/opendc-azure-dev.zip"
    manifest = json.loads(source.with_suffix(".json").read_text(encoding="utf-8"))
    timestamp = datetime.now(timezone.utc).isoformat()
    start = time.perf_counter()
    rows = []
    tapes = []
    with zipfile.ZipFile(source) as z:
        for member in manifest["files"]:
            raw = z.read(member["file"])
            if sha(raw) != member["sha256"]:
                raise ValueError("development member checksum mismatch")
            trace = list(islice(csv.DictReader(io.StringIO(raw.decode("utf-8"))), 120))
            memory = {int(row["Provisioned Memory [mb]"]) for row in trace}
            if len(trace) != 120 or len(memory) != 1:
                raise ValueError("warm-up expects 120 rows and a fixed pod size")
            for i, row in enumerate(trace):
                if int(row["Timestamp [ms]"]) != (i + 1) * MINUTE:
                    raise ValueError("unexpected OpenDC minute coordinate")
            config = Config(memory_mb=memory.pop())
            for schedule in ("midpoint", "simultaneous"):
                history = deque(maxlen=10)

                def policy(obs):
                    if obs.state_version:
                        history.append(obs.previous_busy_pod_ms / MINUTE)
                    prefix = [*history, 0.0]  # gen_static_keepalive reads only prefix[:-1] for its last output
                    return replica_target(gen_static_keepalive(prefix, 10)[-1, 0])

                def arrivals(i):
                    n = int(trace[i]["Invocations"])
                    duration = int(trace[i][" Avg Exec time per Invocation"])
                    if n < 0 or (n and duration <= 0):
                        raise ValueError("invalid request count or service duration")
                    for j in range(n):
                        offset = MINUTE * (2 * j + 1) // (2 * n) if schedule == "midpoint" else MINUTE // 2
                        yield Request(i * MINUTE + offset, duration)

                live = episode(120, arrivals, policy, config)
                replayed = episode(120, arrivals, from_tape([t.requested for t in live.ticks]), config)
                if live != replayed:
                    raise RuntimeError("action tape failed to reproduce every output")
                for t in live.ticks:
                    tapes.append(dict(member=member["file"], schedule=schedule, **asdict(t.observation),
                                      requested=t.requested, applied=t.applied))
                rows.append(dict(member=member["file"], csv_sha256=member["sha256"], schedule=schedule,
                                 minutes=120, requests=live.requests, completed=len(live.latencies_ms),
                                 cold_starts=live.cold_starts, wasted_gb_seconds=live.wasted_gb_seconds,
                                 busy_pod_ms=live.busy_pod_ms, startup_pod_ms=live.startup_pod_ms,
                                 terminal_ms=live.terminal_ms, rum=live.rum, config=asdict(config),
                                 exact_tape_parity=True))
    destination.mkdir(parents=True, exist_ok=False)
    tape_path = destination / "actions.tsv"
    with tape_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=tapes[0], delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(tapes)
    record = dict(run_id=destination.name, scope="FeMux initialization only; OpenDC exposed development sample",
                  revision=PIN, author_module_sha256=sha((UPSTREAM / utils).read_bytes()),
                  source_zip_sha256=sha(source.read_bytes()), action_tsv_sha256=sha(tape_path.read_bytes()),
                  code_sha256={p.name: sha(p.read_bytes()) for p in (HERE / "engine.py", Path(__file__))},
                  started_at=timestamp, elapsed_seconds=time.perf_counter() - start, seed="deterministic",
                  python=sys.version.split()[0], os=platform.platform(), cpu=platform.processor(),
                  command=subprocess.list2cmdline(sys.argv), rows=rows)
    (destination / "receipt.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    record = run(parser.parse_args().destination)
    print(f'{len(record["rows"])} paired episodes, all action tapes agree exactly.')
