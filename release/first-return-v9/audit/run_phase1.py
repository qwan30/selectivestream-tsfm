"""Execute the 5 independent Phase 1 audits on immutable v8 artifacts."""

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

V8_PDF = V8_ROOT / "paper/manuscript.pdf"
V8_ZIP = V9_ROOT.parent / "selectivestream-first-return-v8-tmlr.zip"

PROMPTS = [
    (
        "00-blind-opus-v8",
        "agy",
        "claude-opus-5-5-high",
        False,
        """You are an independent TMLR referee evaluating an anonymous submission from scratch.
Consult ONLY manuscript.pdf and supplement.zip in your current working directory and the accessibility extracts below.
Do NOT look for prior reviews or author identities. Read the complete 12-page paper including all proofs and appendices.

Evaluate:
1. Mathematical soundness of every theorem, proof, boundary condition, and numerical derivation.
2. Statistical hygiene, experimental protocol integrity, and calibration-vs-evaluation separation.
3. Fairness of comparisons (including a=0.82 in Section 4.1, adaptive sweeps, and optimal finite-noise rule d_s(m)).
4. Generalization scope, field eligibility disclosure, and clarity of the specific lesson for ML readers.

Output format:
- Materials Read & Archive Access
- Summary & Scientific Substance
- Verifiable Genuine Blockers (if any; provide exact page, equation, or code evidence; state "None" if none exist)
- Moderate / Editorial Improvements (strictly separated from blockers)
- Score (1-10) and TMLR Verdict (ready / almost ready / not ready)""",
    ),
    (
        "01-math",
        "agy",
        "claude-opus-5-5-high",
        False,
        """You are an independent Mathematical Auditor inspecting an anonymous TMLR manuscript and its supporting analysis code.
Verify EVERY theorem, lemma, proof, boundary condition, equation, and numerical identity in manuscript.pdf (pp. 1-12) and the supplied code extracts (population.py, decisions.py, check.py, run.py).

Specifically check:
1. Eq. (1) sign-only sharp bound (G <= sqrt(12h)) and attainability for 0 <= h <= 1/3 when |A| >= 2 a.s., plus the two-point example.
2. Clipped recall optimality Eq. (2) under symmetric continuous novel load and noisy posterior optimality Eq. (3).
3. Section 2.1 Single-reversal Proposition (distinct positive magnitudes condition, 0 < c < ess sup M, Cauchy-Schwarz strictness, sign change of J(u), Gaussian weight ratio monotonicity) and unimodal/Gaussian extension (concavity of g(v)=phi(sqrt(v)), alpha <= beta < 1).
4. Optimal finite-noise action d_s(m): implicit differentiation d_s' = w/(1+w), strict concavity, non-proportionality, and L^2 convergence as s->0 and s->infinity.
5. Section 4 / Appendix B derivations (center offset v_E/12 ~= 0.000434, unknown-center conditional mean -2v_E z/q and conditional variance, Gaussian novel matching, Gauss-Legendre quadrature splits).
6. Section 5 minimax regret bound g_- g_+ / (g_- + g_+) and Appendix C quantization lower bounds Eq. (4) & O(1/K) rate.

Output a structured Markdown report containing:
- Audit Scope & Access
- Structured Issue Table with exact columns: `| issue_id | severity | location | claim | check_result | counterexample_or_proof |` where severity is strictly `BLOCKER`, `MODERATE`, or `EDITORIAL` (or `PASS` row if verified clean).
- Detailed Proof Verification Notes
- Overall Mathematical Verdict (`NO_BLOCKERS` or `BLOCKERS_FOUND`).""",
    ),
    (
        "02-statistics",
        "agy",
        "claude-opus-5-5-high",
        False,
        """You are an independent Statistical Auditor inspecting an anonymous TMLR manuscript and its frozen trial / exploratory scripts (trial/protocol.md, trial/run.py, trial/results.json, trial/audit.json, analysis/adaptation.py, analysis/adaptation.json, analysis/population.py, analysis/decisions.py, analysis/check.py).

Specifically audit:
1. Inference unit (R=256 replications including refitting vs episode count), degrees of freedom (df=255), and normality/approximation caveats of Student t intervals.
2. Intersection-Union Test (IUT) validity across the 6 one-sided tests and multiplicity handling.
3. Calibration-vs-held-out split isolation (PCG64 seed streams, no leakage of targets or returns into primary calibration, no post-hoc selection on held-out).
4. Shared standard normal draw z between s=0.01 and s=0.35 in trial/run.py: does cross-noise correlation affect marginal IUT validity?
5. Post-hoc tuning in Section 4.1 (a=0.82) and Appendix D (restricted slope grid [0.75, 1] hitting floor in 249/256 high-noise runs).
6. Exploratory 10-noise sweep (Section 3.1, adaptation.py): evaluate the harm exceedance of `Selected` (0.03639-0.03661 vs 0.03626) and whether prose overclaims strict dominance.
7. Refit SD calculations and sampled vs integrated novel harm uncertainty (Appendix B).

Output a structured Markdown report containing:
- Audit Scope & Access
- Structured Issue Table with exact columns: `| issue_id | severity | location | claim | check_result | statistical_evidence |` where severity is strictly `BLOCKER`, `MODERATE`, or `EDITORIAL` (include `PASS` items for verified sound checks).
- Detailed Statistical Findings
- Overall Statistical Verdict (`NO_BLOCKERS` or `BLOCKERS_FOUND`).""",
    ),
    (
        "03-scope",
        "agy",
        "gemini-4-neon-high",
        False,
        """You are an independent Scope Auditor inspecting an anonymous TMLR manuscript and its code/data extracts.
Your job is to catch ANY claim, title phrasing, abstract statement, introduction framing, table caption, or conclusion that overstates external validity beyond the 1D scalar synthetic model and simulated data.

Specifically audit:
1. Title, Abstract, Section 1, Section 4, Section 5, and Appendix A: are the 1D scalar assumption, synthetic simulation setup, and ZERO eligible field events in BizITObs stated upfront and unmistakably?
2. Does any citation or framing of online/retrieval forecasting or Conformal Risk Control / Learn-then-Test imply empirical ML validation or distribution-free guarantees that this paper does not establish?
3. Are theorem, confirmatory experiment, exploratory analysis, limitation, and future work cleanly separated throughout?
4. Do Table 3 and Table 4 captions clearly disclose that Clipped shrinkage (a=0.82) is oracle-informed (tuned after inspecting the restricted posterior slope), and are Section 2 scales ([-6,6], |A|>=2, h=0.05) clearly scoped?

Output a structured Markdown report containing:
- Audit Scope & Access
- Structured Issue Table with exact columns: `| issue_id | severity | location | claim | check_result | recommended_scope_fix |` where severity is strictly `BLOCKER`, `MODERATE`, or `EDITORIAL`.
- Title & Abstract Assessment
- Overall Scope Verdict (`NO_BLOCKERS` or `BLOCKERS_FOUND`).""",
    ),
    (
        "04-ai-bias",
        "codex",
        "gpt-6.1-sol",
        True,
        """You are an independent AI-Research-Bias Auditor auditing the AI-assisted research and review pipeline that produced v8.
Consult manuscript.pdf, supplement.zip extracts, and the additional audit artifacts in your directory (v8-baseline-snapshot.json, ai-research-audit.md, v8-decision.tsv, claim-evidence-matrix.tsv).

Audit all 10 AI-bias vectors explicitly:
1. Model-family bias (single-vendor Gemini Hydrogen dominance in rounds 02-11 and method.json)
2. Writer-reviewer coupling
3. Score chasing (7 -> 5 -> 7.5 -> 6 -> 7 -> 6 -> 7 -> 5 -> 5 -> 7 oscillation)
4. Anchoring across iterative rounds
5. Prompt and representation bias (e.g., ZIP binary unreadability, omitted scripts in v8 extracts)
6. Post-hoc tuning (a=0.82, Appendix D grid floor)
7. Selective reporting (archiving 5 pages of earlier quantization experiments, reporting negative/null results)
8. Automation overtrust (AI verdicts vs deterministic mathematical/statistical verification)
9. Scope inflation (1D synthetic toy model vs broader ML/time-series framing)
10. Polish bias (fluent prose / high polish hiding missing disclosures or visual gaps)

Output a structured Markdown report containing:
- Audit Scope & Materials Consulted
- Vector-by-Vector Assessment Table (`| bias_id | bias_vector | observed_severity_in_v8 | concrete_evidence | required_v9_remedy |`)
- Audit of `claim-evidence-matrix.tsv` completeness
- Overall AI-Bias Audit Summary & Blocking Controls for v9.""",
    ),
]


def run_one(item):
    label, backend, model, include_extra, instruction = item
    extra = None
    if include_extra:
        extra = {
            "v8-baseline-snapshot.json": V9_ROOT / "v8-baseline-snapshot.json",
            "ai-research-audit.md": V9_ROOT / "ai-research-audit.md",
            "v8-decision.tsv": V8_ROOT / "review/decision.tsv",
            "claim-evidence-matrix.tsv": V9_ROOT / "claim-evidence-matrix.tsv",
        }
    cwd, meta, prompt = stage_blind_bundle(
        pdf_src=V8_PDF,
        zip_src=V8_ZIP,
        role_instruction=instruction,
        extra_files=extra,
    )
    out_dir = V9_ROOT / "audit"
    (out_dir / f"{label}.input.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8"
    )
    print(f"[STAGE] {label} | backend={backend} | model={model} | prompt_chars={len(prompt)} | cwd={cwd}", flush=True)
    rec = run_call(
        backend=backend,
        model=model,
        effort="high",
        cwd=cwd,
        prompt_text=prompt,
        timeout=600,
        out_dir=out_dir,
        label=label,
        seen_roots=[V9_ROOT / "audit", V9_ROOT / "review", V8_ROOT / "review"],
    )
    print(
        f"[DONE]  {label} | model={rec['model']} ({rec['selectedModelLabel']}) | "
        f"dt={rec['duration_seconds']}s | tid={rec['threadId'][:8]} | "
        f"resp_chars={len(rec['content'])}",
        flush=True,
    )
    return rec


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--only", nargs="*", default=None)
    parser.add_argument("--workers", type=int, default=2)
    args = parser.parse_args()

    selected = [p for p in PROMPTS if args.only is None or p[0] in args.only]
    if args.dry_run:
        for label, backend, model, include_extra, instruction in selected:
            extra = (
                {
                    "v8-baseline-snapshot.json": V9_ROOT / "v8-baseline-snapshot.json",
                    "ai-research-audit.md": V9_ROOT / "ai-research-audit.md",
                    "v8-decision.tsv": V8_ROOT / "review/decision.tsv",
                    "claim-evidence-matrix.tsv": V9_ROOT / "claim-evidence-matrix.tsv",
                }
                if include_extra
                else None
            )
            cwd, meta, prompt = stage_blind_bundle(
                pdf_src=V8_PDF,
                zip_src=V8_ZIP,
                role_instruction=instruction,
                extra_files=extra,
            )
            print(f"DRY {label}: backend={backend}, model={model}, chars={len(prompt)}, extracts={len(meta['included_extracts'])}, extra={meta['extra_files']}")
        return

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(run_one, item): item[0] for item in selected}
        for fut in concurrent.futures.as_completed(futs):
            label = futs[fut]
            fut.result()


if __name__ == "__main__":
    main()
