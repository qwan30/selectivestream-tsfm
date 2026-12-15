"""Assemble the paper and its two source studies into a reproducible archive."""

import argparse
import hashlib
import json
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[2]
STUDY = "study/matched-budget-v1"
RESULTS = "results/matched-budget-v1"
PRIOR = ROOT / "results/first-return-transfer-v2/pilot-20261208/selectivestream-replay.zip"
PRIOR_SHA = "88898c3e04000a72e7143f660f94b6318bec26a3d0a0f25e0f6869e4b5c35b5f"
ARCHIVE = ROOT / RESULTS / "selectivestream-matched-budget-replay.zip"
MANIFEST = "SHA256SUMS.json"


def file_sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def check_extracted():
    manifest = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
    for name, expected in manifest.items():
        if file_sha(ROOT / name) != expected:
            raise ValueError(f"Digest mismatch in extracted file: {name}")
    print(f"Verified {len(manifest)} extracted files")


def followup_files():
    yield from ("colab/matched_budget_train.py", "evaluation/matched_budget.py", "tests/test_matched_budget.py")
    for name in ("PROTOCOL.md", "design-receipt.json", "lineage.tsv", "verify_fit.py",
                 "verify_bound.py", "bound-check.json", "REPLAY.md", "package_release.py"):
        yield f"{STUDY}/{name}"
    for name in ("fit-verification.json", "local-execution.json", "local-retry.json", "colab-closure.json",
                 "score-receipt.json", "compute_receipt.json", "historical-final-check.json", "numeric-review.json",
                 "REPORT.md"):
        yield f"{RESULTS}/{name}"
    for name in ("tune.csv", "verify.csv", "tuning_curves.csv", "freeze.json", "review.json",
                 "predictions.csv", "prediction_receipt.json", "outcomes.csv", "metrics.json"):
        yield f"{RESULTS}/run/{name}"
    fit = f"{RESULTS}/fit"
    expected = {"spec.json", "train_lineage.csv"}
    for arm in ("short", "long"):
        expected.update(f"{arm}/{name}" for name in (
            "fit.json", "training.npz", "teacher/finetuned-ckpt/README.md",
            "teacher/finetuned-ckpt/adapter_config.json", "teacher/finetuned-ckpt/adapter_model.safetensors"))
        expected.update(f"{arm}/students/kd-{seed}.pt" for seed in range(401, 406))
    receipt = json.loads((ROOT / fit / "receipt.json").read_text(encoding="utf-8-sig"))
    if receipt["files_sha256"].keys() != expected:
        raise ValueError("Unexpected file set in training receipt")
    for name in sorted(expected):
        if file_sha(ROOT / fit / name) != receipt["files_sha256"][name]:
            raise ValueError(f"Training file differs from receipt: {name}")
        yield f"{fit}/{name}"
    yield f"{fit}/receipt.json"


def build():
    if file_sha(PRIOR) != PRIOR_SHA:
        raise ValueError("Prior source release digest mismatch")
    with ZipFile(PRIOR) as previous:
        entries = {name: previous.read(name) for name in previous.namelist() if not name.startswith("paper/")}
        paper = {name for name in previous.namelist() if name.startswith("paper/")}
    paper.remove("paper/manuscript.log")
    paper.update({"paper/sign-bound.tex", "paper/matched-budget.tex", "paper/budget-abstract.tex"})
    for name in sorted(paper | set(followup_files())):
        entries[name] = (ROOT / name).read_bytes()
    manifest = {name: hashlib.sha256(data).hexdigest() for name, data in sorted(entries.items())}
    entries[MANIFEST] = (json.dumps(manifest, indent=2) + "\n").encode()
    with tempfile.NamedTemporaryFile(dir=ARCHIVE.parent, suffix=".zip", delete=False) as tmp:
        staged = Path(tmp.name)
    try:
        with ZipFile(staged, "w") as archive:
            for name, data in sorted(entries.items()):
                member = ZipInfo(name, (2026, 12, 8, 0, 0, 0))
                member.create_system = 3
                member.external_attr = 0o100644 << 16
                archive.writestr(member, data, compress_type=ZIP_DEFLATED, compresslevel=9)
        with ZipFile(staged) as archive:
            if archive.testzip() or set(archive.namelist()) != set(entries):
                raise ValueError("Archive integrity check failed")
        staged.replace(ARCHIVE)
    finally:
        staged.unlink(missing_ok=True)
    print(f"{file_sha(ARCHIVE)}  {ARCHIVE.name} ({len(entries)} files)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check an extracted release against its included digests")
    if parser.parse_args().check:
        check_extracted()
    else:
        build()
