"""Local build utility. Package only the allowlisted sources and evidence."""

from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT.parent / "first-return-v6"
SKILL = Path.home() / ".codex/plugins/marketplaces/ecc/skills/wf-research"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def bundle(kind, base):
    target = ROOT.parent / ("selectivestream-first-return-v8-" + kind + ".zip")
    with zipfile.ZipFile(target.with_suffix(".part"), "w") as z:
        for p in sorted(base.rglob("*")):
            if p.is_file():
                info = zipfile.ZipInfo(
                    p.relative_to(base).as_posix(), (2026, 12, 16, 0, 0, 0)
                )
                z.writestr(
                    info,
                    p.read_bytes(),
                    compress_type=zipfile.ZIP_DEFLATED,
                    compresslevel=6,
                )
    for attempt in range(12):
        try:
            target.with_suffix(".part").replace(target)
            break
        except PermissionError:
            if attempt == 11:
                raise
            time.sleep(2)
    print(kind, target.stat().st_size, sha(target))


def package(stage):
    audit = json.loads((HISTORY / "analysis-audit.json").read_bytes())
    records = json.loads((HISTORY / "SHA256SUMS.json").read_bytes())
    assert len(records) == 233
    evidence = {}
    for k in [*records, "SHA256SUMS.json"]:
        source = HISTORY / k
        key = "archive/" + k
        destination = stage / key
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        evidence[key] = sha(destination)
        if k in records and evidence[key] != records[k]:
            raise ValueError(k)
    tex = (ROOT / "paper/manuscript.tex").read_text(encoding="utf8")
    names = [
        "manuscript.tex",
        "empirical-results.tex",
        "noise.pdf",
        "tmlr.sty",
        "tmlr.bst",
        "fancyhdr.sty",
        "tmlr-LICENSE",
    ]
    names.extend(s + ".tex" for s in re.findall(r"\\input\{([^}]+)\}", tex))
    files = ["paper/" + s for s in names]
    files.extend(
        "analysis/" + s
        for s in [
            "adaptation.py",
            "adaptation.json",
            "population.py",
            "decisions.py",
            "figure.py",
            "check.py",
            "population.json",
            "decisions.json",
        ]
    )
    files.extend(
        "trial/" + k
        for k in [
            "protocol.md",
            "run.py",
            "controls.json",
            "fits.json",
            "pilot.jsonl",
            "lineage.tsv",
            "freeze.json",
            "review.json",
            "results.json",
            "measurements.npy",
            "audit.py",
            "audit.json",
        ]
    )
    for key in [*files, "README.md"]:
        (stage / key).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / key, stage / key)
        evidence[key] = sha(stage / key)
    audit["evidence_files"] = evidence
    audit["plateau"] = json.loads((ROOT / "trial/audit.json").read_bytes())
    scope = "Mean performance over 256 independent fits and test batches for the two specified synthetic plateau conditions."
    audit["scope_claims"].append(
        dict(
            name="Empirical calibration reversal",
            tested_scope=scope,
            claimed_scope=scope,
        )
    )
    scope = "Population expectations under the stated synthetic laws and matched mean costs. No additional held-out inference."
    audit["scope_claims"].append(
        dict(
            name="Matched population calculations",
            tested_scope=scope,
            claimed_scope=scope,
        )
    )
    audit["notes"] += (
        " Current analytic comparisons and sensitivity analyses are exploratory. The section IDs for the frozen studies follow archive/."
    )
    (stage / "analysis-audit.json").write_text(
        json.dumps(audit, separators=(",", ":")), encoding="utf8"
    )
    manifest = json.loads((ROOT / "release-manifest.json").read_bytes())
    if manifest.get("final_review"):
        raise RuntimeError("Archive the final review before rebuilding")
    sections = ",".join(manifest["required_analysis_sections"])
    receipt = "analysis-receipt.json"
    subprocess.run(
        [
            sys.executable,
            SKILL / "verify_analysis.py",
            stage / "analysis-audit.json",
            "--require-sections",
            sections,
            "--receipt-out",
            stage / receipt,
        ],
        check=True,
    )
    shutil.copyfile(stage / receipt, ROOT / receipt)
    bundle("overleaf", stage / "paper")
    bundle("tmlr", stage)
    print("pdf", sha(ROOT / "paper/manuscript.pdf"), "receipt", sha(ROOT / receipt))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="package-") as directory:
        package(Path(directory))
