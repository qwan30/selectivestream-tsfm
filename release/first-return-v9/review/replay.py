"""Full clean-environment replay of distributed v9 TMLR and Overleaf archives."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import fitz
from PIL import Image
from package import ROOT, SKILL, sha
from pdf_export import export

TECTONIC = Path.home() / "AppData/Local/Programs/tectonic/tectonic.exe"


def run(folder: Path, *args: str) -> None:
    job = subprocess.run(args, cwd=folder, capture_output=True, text=True)
    print(Path(args[0]).name, *args[1:], job.returncode, job.stdout[-180:].strip(), flush=True)
    if job.returncode:
        print(job.stderr[-800:])
    job.check_returncode()


def replay(base: Path) -> None:
    os.environ.update(
        SOURCE_DATE_EPOCH="1797292800",
        PYTHONDONTWRITEBYTECODE="1",
        OPENBLAS_NUM_THREADS="1",
        PYTHONUTF8="1",
    )
    for kind in ["tmlr", "overleaf"]:
        with zipfile.ZipFile(ROOT.parent / f"selectivestream-first-return-v9-{kind}.zip") as archive:
            assert not archive.testzip()
            archive.extractall(base / kind)

    p = base / "tmlr"
    assert sha(p / "analysis-receipt.json") == sha(ROOT / "analysis-receipt.json")
    evidence = json.loads((p / "analysis-audit.json").read_bytes())["evidence_files"]
    for key, digest in evidence.items():
        assert sha(p / key) == digest, key
    print("Archive parity", len(evidence), flush=True)

    run(p / "trial", sys.executable, str(SKILL / "verify_freeze.py"), "freeze.json", "review.json")
    run(p / "study", sys.executable, str(SKILL / "verify_freeze.py"), "freeze.json", "review.json")
    run(
        p,
        sys.executable,
        str(SKILL / "verify_analysis.py"),
        "analysis-audit.json",
        "--require-sections",
        "all",
    )

    for folder in [p / "paper", base / "overleaf"]:
        run(folder, str(TECTONIC), "--only-cached", "manuscript.tex")
        source = folder / "manuscript.pdf"
        source.write_bytes(export(source))
        print("PDF", folder.name, sha(source), flush=True)
        assert sha(source) == sha(ROOT / "paper/manuscript.pdf")

    with fitz.open(p / "paper/manuscript.pdf") as doc:
        sheet = Image.new("RGB", (4 * 285, ((len(doc) + 3) // 4) * 370), "#dadada")
        for i, page in enumerate(doc):
            pix = page.get_pixmap(matrix=fitz.Matrix(0.45, 0.45))
            sheet.paste(
                Image.frombytes("RGB", (pix.width, pix.height), pix.samples),
                (i % 4 * 285, i // 4 * 370),
            )
            hi = page.get_pixmap(dpi=150)
            hi.save(ROOT / f"review/final-p{i + 1}.png")
            assert "??" not in page.get_text()
        sheet.save(ROOT / "review/pages-v9-final.png")

    for script in [
        "population.py",
        "decisions.py",
        "optimal_rule.py",
        "check.py",
        "figure.py",
        "figure_optimal.py",
        "adaptation.py",
    ]:
        run(p / "analysis", sys.executable, script)

    run(p / "study", sys.executable, "run.py", "replay")
    run(p / "study", sys.executable, "audit.py")
    run(p / "study", sys.executable, "figure_sensitivity.py")

    for key in [
        "analysis/decisions.json",
        "analysis/adaptation.json",
        "analysis/population.json",
        "analysis/optimal_rule.json",
        "paper/noise.pdf",
        "paper/optimal-rule.pdf",
        "paper/sensitivity.pdf",
        "study/figures/sensitivity.pdf",
    ]:
        match = sha(p / key) == sha(ROOT / key)
        print("Replay parity", key, match, flush=True)
        assert match

    run(p / "archive", sys.executable, "study/clipping/resolution.py", "replay")
    run(p / "archive", sys.executable, "study/clipping/audit_resolution.py")
    run(p / "trial", sys.executable, "run.py", "replay")
    run(p / "trial", sys.executable, "audit.py")
    print("PASS clean replay", flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="replay-v9-") as directory:
        replay(Path(directory))
