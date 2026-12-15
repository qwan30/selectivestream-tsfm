"""Filter public combined sources by topic ID before parsing their payloads."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NIST = "https://trec.nist.gov/data/deep/2019qrels-pass.txt"
REV = "12969fb4f189bd87fcfe3d4953d3ee0da110c379"
GIT = f"https://raw.githubusercontent.com/Parry-Parry/sigir25-annotation/{REV}/"
SYSTEMS = ("bm25base_p", "bm25base_rm3_p", "TUW19-p1-f", "idst_bert_p1", "ms_duet_passage", "p_bert")
PROTOCOL = "eb608e577c035912d8d77eb1f4d7577ed24a4942010afeec5316eb986a29bd9f"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def fetch(url):
    # The original response participates in source identity, but is never saved to disk.
    return subprocess.check_output(["curl.exe", "--fail", "--silent", "--show-error", "--location",
                                    "--retry", "2", "--max-time", "60", url])


def store(path, value):
    with path.open("x", encoding="utf8", newline="\n") as file:
        json.dump(value, file, ensure_ascii=False, indent=2)
        file.write("\n")


def split():
    assert sha((ROOT/"registration.md").read_bytes()) == PROTOCOL
    original = fetch(NIST)
    ids = {line.split(None, 1)[0].decode("ascii") for line in io.BytesIO(original) if line.strip()}
    assert len(ids) == 43 and all(x.isdigit() for x in ids)
    ranked = sorted(ids, key=lambda q: sha(("ir-radius-v1|"+q).encode()))
    content = "qid\tsplit\n" + "".join(f"{q}\t{'dev' if i<12 else 'sealed'}\n" for i,q in enumerate(ranked))
    with (ROOT/"split.tsv").open("xb") as f:
        f.write(content.encode("ascii"))
    store(ROOT/"registration.json", dict(utc=datetime.now(timezone.utc).isoformat(), protocol=PROTOCOL,
          adopted_plan=sha((ROOT.parent/"KE_HOACH_PILOT_DO_BEN_XEP_HANG_IR.md").read_bytes()),
          split_sha256=sha(content.encode()), nist_source=NIST, nist_sha256=sha(original), dev=ranked[:12],
          sealed_count=31, score_rows_parsed=0))
    print("Dev:", ", ".join(ranked[:12]))


def dev_ids():
    registration = json.loads((ROOT/"registration.json").read_text())
    assert sha((ROOT/"registration.md").read_bytes()) == registration["protocol"] == PROTOCOL
    assert sha((ROOT/"split.tsv").read_bytes()) == registration["split_sha256"]
    assert len(set(registration["dev"])) == 12
    return registration["dev"]


def prepare():
    if not json.loads((ROOT/"synthetic-gate.json").read_text())["passed"]:
        raise ValueError("synthetic gate is closed")
    ids = dev_ids()
    allowed = {q.encode() for q in ids}
    tree = json.loads(fetch(f"https://api.github.com/repos/Parry-Parry/sigir25-annotation/git/trees/{REV}?recursive=1"))
    blobs = {r["path"]:r for r in tree["tree"] if r["type"]=="blob"}
    annotation = sorted(p for p in blobs if p.startswith("judgments/main/qrels/") and p.endswith(".txt"))
    assert len(annotation)==8
    runs = [f"runs/trec-dl-2019/dl-19-official-input.{s}.gz" for s in SYSTEMS]
    bundle = {q:dict(grades={}, assessors={}, runs={}) for q in ids}
    manifest = []
    rawdev = ROOT/"dev-input"
    rawdev.mkdir(exist_ok=False)
    for path in [NIST, *annotation, *runs]:
        url = NIST if path==NIST else GIT+path
        raw = fetch(url)
        if path==NIST:
            assert sha(raw)==json.loads((ROOT/"registration.json").read_text())["nist_sha256"]
        else:
            assert hashlib.sha1(f"blob {len(raw)}\0".encode()+raw).hexdigest() == blobs[path]["sha"]
        is_run = path in runs
        stream = gzip.GzipFile(fileobj=io.BytesIO(raw)) if is_run else io.BytesIO(raw)
        retained = []
        key = SYSTEMS[runs.index(path)] if is_run else Path(path).stem
        runrows = {q:{} for q in ids}
        for line in stream:
            head = line.split(None, 1)
            if not head or head[0] not in allowed:
                continue
            fields = line.decode("utf8").split()
            q = fields[0]
            if is_run:
                assert len(fields)==6 and fields[2] not in runrows[q]
                runrows[q][fields[2]] = float(fields[4])
            else:
                assert len(fields)==4 and int(fields[3]) in range(4)
                mapping = bundle[q]["grades"] if path==NIST else bundle[q]["assessors"].setdefault(key, {})
                assert fields[2] not in mapping
                mapping[fields[2]] = int(fields[3])
            retained.append(line.rstrip(b"\r\n")+b"\n")
        if is_run:
            for q, scores in runrows.items():
                if not scores:
                    raise ValueError(f"missing entire run {key} on dev topic {q}")
                bundle[q]["runs"][key] = sorted(scores, key=lambda d:(scores[d],d), reverse=True)[:10]
        file = rawdev/(key+(".run" if is_run else ".qrels"))
        file.write_bytes(b"".join(retained))
        manifest.append([key,url,len(raw),sha(raw),len(retained),file.name,sha(file.read_bytes())])
    for q, item in bundle.items():
        assert len(item["runs"])==6 and item["grades"] and len(item["assessors"])==2, q
        alt = {}
        for ass in item["assessors"].values():
            for doc, grade in ass.items():
                if doc in item["grades"] and grade != item["grades"][doc]:
                    alt.setdefault(doc,set()).add(grade)
        item["alts"] = {d:sorted(v) for d,v in alt.items()}
    store(ROOT/"dev-input.json", bundle)
    with (ROOT/"manifest.tsv").open("x",encoding="utf8",newline="") as f:
        writer = csv.writer(f,delimiter="\t")
        writer.writerow(["source","url","source_bytes","source_sha256","dev_rows","dev_filename","dev_sha256"])
        writer.writerows(manifest)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("stage",choices=["split","prepare"])
    split() if parser.parse_args().stage=="split" else prepare()
