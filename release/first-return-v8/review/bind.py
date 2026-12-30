"""Check the independent review chain and the exact bytes used for final review."""

import hashlib
import json
import zipfile

import fitz
from package import ROOT, sha


def read(path):
    return json.loads(path.read_bytes())


sessions = set()
here = ROOT / "review"
v7 = ROOT.parent / "first-return-v7/review-stage/blind/manuscript.pdf"
for name in (
    "01-opus",
    "01-gemini",
    "02-gemini",
    "03-gemini",
    "04-gemini",
    "05-final",
    "06-release",
    "07-check",
    "08-audit",
    "09-final",
    "10-review",
    "11-focused",
):
    path = here / name
    response = read(path / "response.json")
    meta = read(path / "input.json")
    if name.startswith("01"):
        assert meta["pdf_sha256"] == sha(v7)
    assert sorted(meta["files"]) == ["manuscript.pdf", "supplement.zip"]
    assert response["status"] == "SUCCESS"
    assert response["model"] == response["requestedModel"] == response["requested"]
    assert response["threadId"] not in sessions
    sessions.add(response["threadId"])
    if "input_sha256" in response:
        assert response["input_sha256"] == sha(path / "prompt.txt")
    assert (
        response["content"].strip()
        == (path / "review.md").read_text(encoding="utf8").strip()
    )
    print(name, meta["pages"], response["selectedModelLabel"], response["threadId"][:8])

method = read(here / "method.json")
assert method["threadId"] not in sessions
assert method["threadId"] == read(ROOT / "trial/review.json")["reviewer_session"]
assert sha(ROOT / "trial/freeze.json") in method["content"]
pdf = ROOT / "paper/manuscript.pdf"
archive = ROOT.parent / "selectivestream-first-return-v8-tmlr.zip"
receipt = ROOT / "analysis-receipt.json"
assert archive.stat().st_size < 100000000
for k, f in [("zip", archive), ("pdf", pdf), ("analysis_receipt", receipt)]:
    assert meta[k + "_sha256"] == sha(f)
    print(k, f.stat().st_size, sha(f))
with zipfile.ZipFile(archive) as z:
    assert len(set(z.namelist())) == len(z.namelist())
    assert not any(
        "/review/" in "/" + s or "report-v" in s or s.endswith(".log")
        for s in z.namelist()
    )
    assert z.read("analysis-receipt.json") == receipt.read_bytes()
    manifest = read(receipt)
    assert (
        hashlib.sha256(z.read("analysis-audit.json")).hexdigest()
        == manifest["manifest_sha256"]
    )
    for key, h in manifest["artifact_sha256s"].items():
        assert hashlib.sha256(z.read(key)).hexdigest() == h, key
        if not key.startswith("archive/"):
            assert sha(ROOT / key) == h
    assert len(z.namelist()) == len(manifest["artifact_sha256s"]) + 2
    print("All evidence digests verified", len(manifest["artifact_sha256s"]))
    with zipfile.ZipFile(
        ROOT.parent / "selectivestream-first-return-v8-overleaf.zip"
    ) as src:
        assert set(src.namelist()) == {
            k[6:] for k in z.namelist() if k.startswith("paper/")
        }
        for k in src.namelist():
            assert src.read(k) == z.read("paper/" + k)
with fitz.open(pdf) as doc:
    sizes = [
        s["size"]
        for pg in doc
        for b in pg.get_text("dict")["blocks"]
        if "lines" in b
        for line in b["lines"]
        for s in line["spans"]
        if s["text"].strip()
    ]
    assert min(sizes) >= 7 and not doc.metadata["author"]
    assert len(doc) == meta["pages"] == 12 and "References" in doc[9].get_text()[:80]
    assert "Anonymous authors" in doc[0].get_text()
    print(
        "Anonymous PDF, 9 main pages, references on 10, appendices 11-12, smallest glyph",
        min(sizes),
    )
print("PASS review chain and artifact integrity")
