"""Canonical v9 double-blind packaging and analysis verification."""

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


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect_tex_inputs(paper_dir: Path, entry: str = "manuscript.tex") -> list[str]:
    seen: list[str] = []
    visited: set[str] = set()
    queue = [entry]
    while queue:
        cur = queue.pop(0)
        if cur in visited:
            continue
        visited.add(cur)
        seen.append(cur)
        text = (paper_dir / cur).read_text(encoding="utf8")
        for ref in re.findall(r"\\input\{([^}]+)\}", text):
            name = ref if ref.endswith(".tex") else f"{ref}.tex"
            if name not in visited:
                queue.append(name)
    return seen


def bundle(kind: str, base: Path) -> None:
    target = ROOT.parent / f"selectivestream-first-return-v9-{kind}.zip"
    with zipfile.ZipFile(target.with_suffix(".part"), "w") as z:
        for p in sorted(base.rglob("*")):
            if p.is_file():
                info = zipfile.ZipInfo(p.relative_to(base).as_posix(), (2026, 12, 17, 0, 0, 0))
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


def package(stage: Path) -> None:
    audit = json.loads((HISTORY / "analysis-audit.json").read_bytes())
    records = json.loads((HISTORY / "SHA256SUMS.json").read_bytes())
    assert len(records) == 233
    evidence: dict[str, str] = {}
    for k in [*records, "SHA256SUMS.json"]:
        source = HISTORY / k
        key = "archive/" + k
        destination = stage / key
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
        evidence[key] = sha(destination)
        if k in records and evidence[key] != records[k]:
            raise ValueError(k)

    tex_files = collect_tex_inputs(ROOT / "paper", "manuscript.tex")
    paper_names = list(
        dict.fromkeys(
            tex_files
            + [
                "noise.pdf",
                "optimal-rule.pdf",
                "sensitivity.pdf",
                "tmlr.sty",
                "tmlr.bst",
                "fancyhdr.sty",
                "tmlr-LICENSE",
            ]
        )
    )
    files = ["paper/" + s for s in paper_names]
    files.extend(
        "analysis/" + s
        for s in [
            "adaptation.py",
            "adaptation.json",
            "population.py",
            "population.json",
            "decisions.py",
            "decisions.json",
            "optimal_rule.py",
            "optimal_rule.json",
            "figure.py",
            "figure_optimal.py",
            "check.py",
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
    files.extend(
        "study/" + k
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
            "figure_sensitivity.py",
            "figures/sensitivity.pdf",
        ]
    )
    files.extend(["README.md", "LICENSE", "claim-evidence-matrix.tsv"])

    for key in files:
        dest = stage / key
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / key, dest)
        evidence[key] = sha(dest)

    audit["evidence_files"] = evidence
    audit["plateau"] = json.loads((ROOT / "trial/audit.json").read_bytes())
    audit["sensitivity_v9"] = json.loads((ROOT / "study/audit.json").read_bytes())

    trial_scope = (
        "Mean performance over 256 independent fits and test batches for the two specified "
        "synthetic plateau conditions; mean harm bounds average over fits and episodes."
    )
    sens_scope = (
        "Holm-adjusted intersection-union inference over 128 replications per cell across 12 "
        "synthetic plateau factorial cells (Gaussian/Laplace novel x Gaussian/t3 return x 3 budgets); "
        "secondary adaptive rule reported strictly as descriptive calibration-labeled exploration."
    )
    pop_scope = (
        "Exploratory population expectations under the stated synthetic laws and matched mean costs "
        "(with posterior-informed a=0.82 comparator labeled explicitly)."
    )
    audit["scope_claims"].extend(
        [
            {"name": "Empirical calibration reversal", "tested_scope": trial_scope, "claimed_scope": trial_scope},
            {"name": "Frozen 12-cell sensitivity study", "tested_scope": sens_scope, "claimed_scope": sens_scope},
            {"name": "Matched population calculations", "tested_scope": pop_scope, "claimed_scope": pop_scope},
        ]
    )
    audit["notes"] += (
        " v9 adds adaptive quadrature verification for d_s(m), frozen 12-cell Holm-adjusted "
        "confirmatory sensitivity analysis under study/, and explicit claim-evidence traceability."
    )
    (stage / "analysis-audit.json").write_text(json.dumps(audit, separators=(",", ":")), encoding="utf8")

    manifest = json.loads((ROOT / "release-manifest.json").read_bytes())
    if manifest.get("final_review"):
        raise RuntimeError("Set final_review to null before rebuilding packages")

    sections = ",".join(manifest["required_analysis_sections"])
    receipt = "analysis-receipt.json"
    subprocess.run(
        [
            sys.executable,
            str(SKILL / "verify_analysis.py"),
            str(stage / "analysis-audit.json"),
            "--require-sections",
            sections,
            "--receipt-out",
            str(stage / receipt),
        ],
        check=True,
    )
    shutil.copyfile(stage / receipt, ROOT / receipt)
    bundle("overleaf", stage / "paper")
    bundle("tmlr", stage)
    print("pdf", sha(ROOT / "paper/manuscript.pdf"), "receipt", sha(ROOT / receipt))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="package-v9-") as directory:
        package(Path(directory))
