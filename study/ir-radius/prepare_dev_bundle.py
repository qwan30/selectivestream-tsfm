"""Prepare dev-only TREC DL'19 bundle with documented deviation from frozen inputs.py:110."""
import csv
import gzip
import hashlib
import io
import json
from datetime import datetime, timezone
from pathlib import Path

from inputs import GIT, NIST, REV, ROOT, SYSTEMS, dev_ids, fetch, sha, store


def prepare_amended():
    gate = json.loads((ROOT / "synthetic-gate.json").read_text(encoding="utf8"))
    if not gate["passed"]:
        raise ValueError("synthetic gate is closed")
    ids = dev_ids()
    allowed = {q.encode() for q in ids}
    tree = json.loads(fetch(f"https://api.github.com/repos/Parry-Parry/sigir25-annotation/git/trees/{REV}?recursive=1"))
    blobs = {r["path"]: r for r in tree["tree"] if r["type"] == "blob"}
    annotation = sorted(p for p in blobs if p.startswith("judgments/main/qrels/") and p.endswith(".txt"))
    assert len(annotation) == 8
    runs = [f"runs/trec-dl-2019/dl-19-official-input.{s}.gz" for s in SYSTEMS]
    bundle = {q: dict(grades={}, assessors={}, runs={}) for q in ids}
    manifest = []
    rawdev = ROOT / "dev-input"
    rawdev.mkdir(exist_ok=False)
    reg = json.loads((ROOT / "registration.json").read_text(encoding="utf8"))

    for path in [NIST, *annotation, *runs]:
        url = NIST if path == NIST else GIT + path
        raw = fetch(url)
        if path == NIST:
            assert sha(raw) == reg["nist_sha256"]
        else:
            assert hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == blobs[path]["sha"]
        is_run = path in runs
        stream = gzip.GzipFile(fileobj=io.BytesIO(raw)) if is_run else io.BytesIO(raw)
        retained = []
        key = SYSTEMS[runs.index(path)] if is_run else Path(path).stem
        runrows = {q: {} for q in ids}
        for line in stream:
            head = line.split(None, 1)
            if not head or head[0] not in allowed:
                continue
            fields = line.decode("utf8").split()
            q = fields[0]
            if is_run:
                assert len(fields) == 6 and fields[2] not in runrows[q]
                runrows[q][fields[2]] = float(fields[4])
            else:
                assert len(fields) == 4 and int(fields[3]) in range(4)
                mapping = bundle[q]["grades"] if path == NIST else bundle[q]["assessors"].setdefault(key, {})
                assert fields[2] not in mapping
                mapping[fields[2]] = int(fields[3])
            retained.append(line.rstrip(b"\r\n") + b"\n")
        if is_run:
            for q, scores in runrows.items():
                if not scores:
                    raise ValueError(f"missing entire run {key} on dev topic {q}")
                bundle[q]["runs"][key] = sorted(scores, key=lambda d: (scores[d], d), reverse=True)[:10]
        file = rawdev / (key + (".run" if is_run else ".qrels"))
        file.write_bytes(b"".join(retained))
        manifest.append([key, url, len(raw), sha(raw), len(retained), file.name, sha(file.read_bytes())])

    assessor_counts = {}
    for q, item in bundle.items():
        assert len(item["runs"]) == 6 and item["grades"] and len(item["assessors"]) >= 2, q
        assessor_counts[q] = {name: len(docs) for name, docs in sorted(item["assessors"].items())}
        alt = {}
        for ass in item["assessors"].values():
            for doc, grade in ass.items():
                if doc in item["grades"] and grade != item["grades"][doc]:
                    alt.setdefault(doc, set()).add(grade)
        item["alts"] = {d: sorted(v) for d, v in alt.items()}

    store(ROOT / "dev-input.json", bundle)
    with (ROOT / "manifest.tsv").open("x", encoding="utf8", newline="") as f:
        writer = csv.writer(f, delimiter="\t", lineterminator="\n")
        writer.writerow(["source", "url", "source_bytes", "source_sha256", "dev_rows", "dev_filename", "dev_sha256"])
        writer.writerows(manifest)

    anomalous = {q: counts for q, counts in assessor_counts.items() if len(counts) != 2}
    deviation = {
        "utc": datetime.now(timezone.utc).isoformat(),
        "frozen_file": "inputs.py",
        "frozen_file_sha256": sha((ROOT / "inputs.py").read_bytes()),
        "frozen_line": 110,
        "frozen_assertion": 'assert len(item["runs"])==6 and item["grades"] and len(item["assessors"])==2, q',
        "amended_assertion": 'assert len(item["runs"])==6 and item["grades"] and len(item["assessors"])>=2, q',
        "failure_observed": "AssertionError: 168216",
        "parry_commit": REV,
        "anomalous_dev_topics": anomalous,
        "all_dev_assessor_counts": assessor_counts,
        "all_11_frozen_files_unchanged": all(
            sha((ROOT / name).read_bytes()) == expected for name, expected in gate["sha256"].items()
        ),
        "dev_input_json_sha256": sha((ROOT / "dev-input.json").read_bytes()),
        "manifest_tsv_sha256": sha((ROOT / "manifest.tsv").read_bytes()),
    }
    store(ROOT / "inputs-deviation.json", deviation)
    print(json.dumps({"prepared_topics": len(bundle), "anomalous_topics": anomalous}, indent=2))


if __name__ == "__main__":
    prepare_amended()
