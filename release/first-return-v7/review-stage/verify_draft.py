"""Check the distributed v7 preprint and the local review copy against their evidence."""

from collections import Counter
import csv
import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import fitz
from math import erf, sqrt, inf
from scipy.integrate import quad

here = Path(__file__).resolve().parent
v7 = here.parent
root = v7.parents[1]
paper = v7 / "paper"
analysis = v7 / "analysis"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


with (here / "baseline.csv").open(encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
for row in rows:
    source = root.joinpath(*row["File"].split("\\"))
    require(digest(source.read_bytes()) == row["Hash"].lower(), source)
print("Original files unchanged", len(rows))

subprocess.run([sys.executable, "check.py"], cwd=analysis, check=True)
population = json.loads((analysis / "population.json").read_bytes())
body = (paper / "population.tex").read_text(encoding="utf-8")
for label in ("oracle", "target_anchor", "full", "centered", "fixed_cap"):
    row = population[label]
    require(
        f"{row['harm']:.6f} & {row['clip']:.5f} & {row['linear']:.5f}" in body, label
    )
for method in ["clip", "linear"]:
    prices = " & ".join(f"{r[method]:.5f}" for r in population["budgets"])
    require(prices in body, method)
bins = [
    population["levels"][x]["aba"] for x in ["1", "2", "4", "8", "16", "continuous"]
]
require(" & ".join(f"{n:.5f}" for n in bins) in body, "bin table")
require(all(a >= b for a, b in zip(bins, bins[1:])), "nested partitions")


def verify_bins(row, k):
    # Integrate bin membership conditional on A, independently of the posterior grid.
    hist_sd = 0.30 / sqrt(48)
    return_sd = sqrt(0.15**2 + 0.25**2 / 12)
    cost = 0.0
    require(len(row["steps"]) == k and row["penalty"] >= 0, k)
    for i, d in enumerate(row["steps"]):
        left, right = 1.5 * i / k, (1.5 * (i + 1) / k if i + 1 < k else inf)
        require(0 < d < 2, (k, i, d))

        def density(a):
            scale = sqrt(2) * hist_sd
            return (erf((right - a) / scale) - erf((left - a) / scale)) / 3

        mass = quad(density, -1.5, 1.5, epsabs=1e-13, epsrel=1e-13)[0]
        derivative = quad(
            lambda a: density(a) * erf((d - a) / (sqrt(2) * return_sd)),
            -1.5,
            1.5,
            epsabs=1e-13,
            epsrel=1e-13,
        )[0]
        require(
            abs(derivative / mass + row["penalty"] * d / 6) < 1e-9,
            (k, i, "stationarity"),
        )
        cost += mass * d * d / 12
    require(abs(cost - 0.035) < 1e-10 and abs(cost - row["harm"]) < 1e-10, (k, cost))


for k in [1, 2, 4, 8, 16]:
    verify_bins(population["levels"][str(k)], k)
print("Finite-bin costs and conditional derivatives independently verified")
text = "\n".join(f.read_text(encoding="utf-8") for f in paper.glob("*.tex"))
cites = {k for g in re.findall(r"\\cite[pt]\{([^}]+)\}", text) for k in g.split(",")}
bib = re.findall(r"\\bibitem\[[^]]+\]\{([^}]+)\}", text)
require(len(bib) == len(cites) == 13 and set(bib) == cites, "bib keys")
for item in re.findall(r"\\input\{([^}]+)\}", text):
    require((paper / (item + ".tex")).is_file(), item)
print("Tables 4 to 6, 13 references and TeX inputs OK")

with (
    fitz.open(paper / "manuscript.pdf") as doc,
    fitz.open(here / "blind/manuscript.pdf") as anon,
):
    require(len(doc) == len(anon) == 16, "page count")

    source = (paper / "manuscript.tex").read_text(encoding="utf8")
    reviewed = (here / "blind/manuscript.tex").read_text(encoding="utf8")
    require(
        source.split(r"\begin{document}", 1)[1]
        == reviewed.split(r"\begin{document}", 1)[1],
        "source order differs",
    )
    require(
        digest((here / "blind/manuscript.pdf").read_bytes())
        == "fe88c01293893162f66aed26459a5c85c035c5aeec2d822bb0269e352ff426cf",
        "review digest changed",
    )
    require(
        digest((paper / "manuscript.pdf").read_bytes())
        == "69f11a6f45b9e9660ca376ee01b81476a77240fb896d35ff30cb6f83c6914a00",
        "preprint digest changed",
    )

    def scientific_lines(pdf):
        # The anonymous masthead moves floats and page breaks. Preserve duplicate lines.
        result = Counter()
        for page in pdf:
            raw = page.get_text().replace("Under review as submission to TMLR", "")
            if page.number == 0:
                raw = raw.split("Abstract", 1)[1]
            lines = raw.strip().splitlines()
            require(lines[-1] == str(page.number + 1), "unexpected footer")
            result.update(lines[:-1])
        return result

    require(
        scientific_lines(doc) == scientific_lines(anon),
        "review and preprint lines diverge",
    )
    for p in doc:
        require("??" not in p.get_text(), p.number)
        for block in p.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    require(span["size"] >= 7.0, (p.number, span["size"]))
                    require(
                        p.rect.contains(fitz.Rect(span["bbox"])),
                        (p.number, span["text"]),
                    )
    print(
        "Scientific source order and all rendered line counts match, 16 pages, font and bounds OK"
    )

receipt = json.loads((v7 / "analysis-receipt.json").read_bytes())
for kind in ("replay", "overleaf"):
    path = v7.parent / f"selectivestream-first-return-v7-{kind}.zip"
    with zipfile.ZipFile(path) as z:
        require(z.testzip() is None, kind)
        if kind == "overleaf":
            expected = {
                f.name
                for f in paper.iterdir()
                if f.is_file() and f.name not in {"manuscript.pdf", "manuscript.log"}
            }
            require(set(z.namelist()) == expected, kind)
            for k in expected:
                require(z.read(k) == (paper / k).read_bytes(), k)
        else:
            require(
                z.read("analysis-receipt.json")
                == (v7 / "analysis-receipt.json").read_bytes(),
                kind,
            )
            require(
                digest(z.read("analysis-audit.json")) == receipt["manifest_sha256"],
                "audit",
            )
            for k, h in receipt["artifact_sha256s"].items():
                require(digest(z.read(k)) == h, k)
                if (v7 / k).exists():
                    require(digest((v7 / k).read_bytes()) == h, k)
    print(kind, digest(path.read_bytes()))
