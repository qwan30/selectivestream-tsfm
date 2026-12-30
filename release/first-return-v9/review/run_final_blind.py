"""Run fresh cross-vendor blind TMLR referees (OpenAI Codex + Google Gemini)."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import sys
from pathlib import Path

V9_ROOT = Path(__file__).resolve().parents[1]
V8_ROOT = V9_ROOT.parent / "first-return-v8"
sys.path.insert(0, str(V9_ROOT / "review"))

from blind import stage_blind_bundle
from run_reviewer import run_call

PDF_PATH = V9_ROOT / "paper/manuscript.pdf"
ZIP_PATH = V9_ROOT.parent / "selectivestream-first-return-v9-tmlr.zip"
RECEIPT_PATH = V9_ROOT / "analysis-receipt.json"

PROMPT = """You are an independent TMLR referee evaluating an anonymous manuscript from scratch.
Consult ONLY manuscript.pdf and supplement.zip in your current working directory and the accessibility/verbatim extracts below.
Do NOT search for prior versions or author identities, do NOT run shell commands, and do NOT modify any file.

Read the complete 16-page manuscript (pp. 1-16, including all figures, tables, proofs, and Appendices A-E) plus the extracted code, protocols, and statistical snapshots from supplement.zip (`trial/`, `study/`, `analysis/`, `claim-evidence-matrix.tsv`, `README.md`, `archive/` notice).

Evaluate rigorously:
1. Mathematical soundness: Section 2 scaling note (`[-W,W]`), `symmetric-novel.tex`, Section 2.1 single-reversal proposition & unimodal extension (notation clash free), quadratic-cost stability lemma, optimal finite-noise curve `d_s(m)` (Figure 1, `optimal_rule.py`, `check.py`), minimax regret bound, and Appendix C Eq. (4) & `O(1/K)` bound.
2. Confirmatory & exploratory statistical integrity: Section 3 primary trial (`R=256`, `df=255`, 6-test IUT, per-replication spread), Section 3.1 exploratory sweep chronology & harm-adjusted comparison, and Section 3.2 frozen 12-cell sensitivity study (`study/protocol.md`, `study/run.py`, `study/audit.py`, Table 3, Figure 2, Holm-Bonferroni across 12 cells, tight-budget `t3`/Laplace reduction, adaptive harm drift `+0.00002..+0.00040`).
3. Disclosures & scope fairness: oracle-informed `a=0.82` disclosures in Tables 4-5 / Figure 3, per-replication harm exceedance caveat, 0 eligible field events in BizITObs upfront (Abstract, Section 1, Appendix A), Scope limitations vs Future work separation, Appendix B integrated-vs-sampled harm distinction, Appendix D floor diagnostic, and Appendix E Table 7 / `claim-evidence-matrix.tsv`.
4. Reproducibility & archive clarity: whether protocols, code extracts, and README support full verification without internal contradictions.

Output format (strict):
- Materials Read & Archive Access
- Substantive Assessment (Math, Statistics, Sensitivity Study, Scope/Disclosures)
- `VERIFIABLE_BLOCKERS`: list ONLY genuine errors (mathematical falsehoods, statistical invalidities, table/text mismatches, double-blind leaks, missing critical disclosures, or visual figure defects) with exact page, table, equation, or code evidence. Write `None` if no verifiable blocker exists.
- `OPTIONAL_EDITORIAL`: non-blocking suggestions separated cleanly from blockers.
- Final Line: `VERDICT: PASS` (zero verifiable blockers) or `VERDICT: REVISE` (if any verifiable blocker exists). Do not use a numeric score threshold."""


def launch_one(vendor_key: str, backend: str, model: str, rnd: str) -> dict:
    label = f"final-blind-{vendor_key}-{rnd}"
    out_dir = V9_ROOT / "review" / label
    out_dir.mkdir(parents=True, exist_ok=True)
    cwd, meta, full_prompt = stage_blind_bundle(
        pdf_src=PDF_PATH,
        zip_src=ZIP_PATH,
        role_instruction=PROMPT,
        analysis_receipt_src=RECEIPT_PATH,
        extra_files=None,
    )
    (out_dir / "input.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf8")
    print(f"[STAGE] {label} | backend={backend} | model={model} | chars={len(full_prompt)} | pdf={meta['pdf_sha256'][:12]}", flush=True)
    rec = run_call(
        backend=backend,
        model=model,
        effort="high",
        cwd=cwd,
        prompt_text=full_prompt,
        timeout=600,
        out_dir=out_dir,
        label=label,
        seen_roots=[V9_ROOT / "audit", V9_ROOT / "review", V8_ROOT / "review"],
    )
    print(
        f"[DONE]  {label} | model={rec['model']} | dt={rec['duration_seconds']}s | tid={rec['threadId'][:8]} | chars={len(rec['content'])}",
        flush=True,
    )
    return rec


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--round", default="r1")
    parser.add_argument("--only", nargs="*", default=None)
    args = parser.parse_args()

    targets = [
        ("openai", "codex", "gpt-6.1-sol"),
        ("gemini", "agy", "gemini-4-neon-high"),
    ]
    if args.only:
        targets = [t for t in targets if t[0] in args.only]

    with concurrent.futures.ThreadPoolExecutor(max_workers=len(targets)) as ex:
        futs = [ex.submit(launch_one, vk, bk, mdl, args.round) for vk, bk, mdl in targets]
        for fut in futs:
            fut.result()


if __name__ == "__main__":
    main()
