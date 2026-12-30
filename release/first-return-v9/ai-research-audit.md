# AI Research & Bias Audit Ledger (`first-return-v9`)

## 1. Historical Review Session Ledger (v7 and v8 Baseline)

All 12 manuscript review sessions and 1 frozen-trial method review recorded in `release/first-return-v8/review/`:

| Round | Artifact | Model ID | Reported Label | Thread / Session ID | UTC Timestamp | Pages | PDF SHA-256 (prefix) | Prompt SHA-256 (prefix) | Response SHA-256 (prefix) | Reported Score / Verdict |
|---|---|---|---|---|---|---|---|---|---|---|
| 01-gemini | v7 blind | `gemini-4-neon-high` | Gemini 4 Neon (High) | `b14f46a8-7f0d-4767-8734-be7934b527e4` | `2026-12-15T17:29:46Z` | 16 | `fe88c0129389` | `5f46496c0a48` | `206c7f193b80` | 4.5/10, almost ready |
| 01-opus | v7 blind | `claude-opus-5-5-high` | Claude Opus 5.5 (High) | `f30817b0-52b4-46f1-8edf-816a73c59e02` | `2026-12-15T17:31:27Z` | 16 | `fe88c0129389` | `e2491ba47570` | `962ed8d262ce` | 4/10, not ready |
| 02-gemini | v8 | `gemini-4-hydrogen-high` | Gemini 4 Hydrogen (High) | `6049632f-52ae-464e-a2b9-7caf29a252b7` | `2026-12-16T01:08:56Z` | 13 | `b7f83d2f8200` | `a2e49aa843da` | `2b573802d965` | 7.0/10, almost ready |
| 03-gemini | v8 | `gemini-4-hydrogen-high` | Gemini 4 Hydrogen (High) | `72be8deb-ef5b-4ffe-a85f-fee3d346e845` | `2026-12-16T03:05:45Z` | 14 | `43823a51816e` | `ab1701228ccd` | `f1cd5ce6e032` | 5/10, not ready |
| method | trial freeze | `gemini-4-hydrogen-high` | Gemini 4 Hydrogen (High) | `e580bfee-e141-4102-b02f-89aeddaab8a0` | `2026-12-16` (logged) | — | — | — | `d98a58306770` | PASS (freeze `e1ec7248db44`) |
| 04-gemini | v8 | `gemini-4-hydrogen-high` | Gemini 4 Hydrogen (High) | `b54d215c-56e8-4b1a-9b55-8926a561a3e1` | `2026-12-16T04:13:04Z` | 15 | `caa35ebc79a0` | `66222d90daae` | `7797ec2e1cbe` | 7.5/10, almost ready |
| 05-final | v8 | `gemini-4-hydrogen-high` | Gemini 4 Hydrogen (High) | `60403231-0154-412a-b533-17741a42b1b8` | `2026-12-16T04:36:34Z` | 15 | `414983aa5c78` | `6552792c7433` | `6c657ad5d005` | 6/10, almost ready |
| 06-release | v8 | `gemini-4-hydrogen-high` | Gemini 4 Hydrogen (High) | `76526dd0-0cca-42e6-a9a4-2dc2c3320317` | `2026-12-16T04:51:04Z` | 16 | `6d51120b2a7b` | `52c1a631a85e` | `2bbda62e1c0a` | 7/10, almost ready |
| 07-check | v8 | `gemini-4-hydrogen-high` | Gemini 4 Hydrogen (High) | `a6493b2a-1d0a-4af4-af0f-8c42b0cb5464` | `2026-12-16T04:55:43Z` | 16 | `5c9d786865de` | `8df9e7031165` | `302043edce99` | 6/10, almost ready |
| 08-audit | v8 | `gemini-4-hydrogen-high` | Gemini 4 Hydrogen (High) | `e8506df4-6d56-4c29-b395-1cd89650ae05` | `2026-12-16T08:42:38Z` | 16 | `ac6acd07cf40` | `244d49452f17` | `527c1936b53c` | 7/10, almost ready |
| 09-final | v8 | `gemini-4-hydrogen-high` | Gemini 4 Hydrogen (High) | `8d6e19f7-bf75-4fb7-b0aa-cee8a67e21bc` | `2026-12-16T08:52:01Z` | 16 | `b1b3ef99358d` | `1c9e6640c31e` | `9216912d8e9d` | 5/10, not ready |
| 10-review | v8 | `gemini-4-hydrogen-high` | Gemini 4 Hydrogen (High) | `a638324c-0b85-43d9-95ea-9fab81c0ff4f` | `2026-12-16T09:15:16Z` | 17 | `65692a010b21` | `f8604c57422e` | `f88609b02c37` | 5/10, not ready |
| 11-focused | v8 | `gemini-4-hydrogen-high` | Gemini 4 Hydrogen (High) | `c3feb445-b62a-4073-ab63-733f93a6508a` | `2026-12-16T09:31:03Z` | 12 | `e2b100d99359` | `5585aa3dc269` | `1d02547d9ddd` | 7/10, Ready |

**Measured Observation:** Rounds `02-gemini` through `11-focused` plus `method.json` (11 consecutive evaluations) all executed on the single Google model `gemini-4-hydrogen-high` (recorded in `.aris/reviewer.json`). No Anthropic or OpenAI blind referee ever reviewed v8 (`e2b100d99359...`).

---

## 2. Analysis of 10 AI-Research & Review Bias Vectors and v9 Structural Controls

| # | Bias Vector | Observed Risk in v8 Baseline | v9 Structural Mitigation | Verification Gate |
|---|---|---|---|---|
| 1 | **Model-family bias** | All 10 v8 manuscript reviews (`02`–`11`) and `method.json` used `gemini-4-hydrogen-high` only. | Mandate multi-family blind audits & reviews across 3 vendor families: Anthropic (`claude-opus-5-5-high` for `00`–`02` prior to credit exhaustion), Google (`gemini-4-neon-high` for `03-scope` & final Gemini check), and OpenAI (`gpt-6.1-sol` via `codex exec` for `04-ai-bias`, `study/` freeze review, & primary final check). | `review/bind.py` verifies >=2 distinct model families + unique `conversation_id`s. |
| 2 | **Writer–reviewer coupling** | Same Gemini ecosystem assisted drafting/execution and approved v8 at `11-focused`. | Strict role split: execution in main session, independent math/stats/scope/bias auditors in Phase 1, independent pre-evaluation method judge in Phase 3, fresh cross-vendor final referees in Phase 4. | `review.json` enforces `reviewer_session != executor_session`; `bind.py` checks cross-vendor final approvals. |
| 3 | **Score chasing** | Scores oscillated `7.0 -> 5 -> 7.5 -> 6 -> 7 -> 6 -> 7 -> 5 -> 5 -> 7` across 10 rounds, showing score instability as a stopping criterion. | Replace score threshold with evidence/blocker Stopping Rule (zero verified blockers + zero `INCONCLUSIVE` primary claims + freeze/replay/release gates pass). | `decision.tsv` + `release-receipt.json` + Stopping Rule audit. |
| 4 | **Anchoring** | Iterative summaries or score targets can bias later reviewers toward prior verdicts. | Fresh-session prompts supply ONLY blind PDF + supplement extracts; ZERO prior reviews, ZERO scores, ZERO author defenses are passed. | `blind.py` enforces isolated 2-file temp dir & sanitized prompt builder. |
| 5 | **Prompt & representation bias** | In `11-focused`, reviewer failed to unpack binary `supplement.zip` (69.7 MB) and read only 10 selected extracts (`analysis/population.py` and `check.py` were excluded!). | Include `analysis/population.py`, `analysis/check.py`, `analysis/optimal_rule.py`, `study/*`, and `claim-evidence-matrix.tsv` in verbatim extracts; state archive limitations explicitly without claiming unrun checks. | `blind.py` extract allowlist + local `replay.py` execution parity. |
| 6 | **Post-hoc tuning** | `a = 0.82` in Section 4.1 (`Tables 3–4`) was selected after inspecting the restricted posterior slope; trial secondary grid `[0.75, 1]` missed 250/256 linear slopes. | Label `a = 0.82` explicitly as `oracle-informed comparator` inside captions of Tables 3–4; pre-register full adaptive slope grid (`0.02..1.00`) in `study/protocol.md` prior to opening held-out. | Phase 2 caption edit + `verify_freeze.py` + `verify_analysis.py` `operating_points`. |
| 7 | **Selective reporting** | 5 pages of earlier quantization/resolution work were moved to `archive/` in Round 10; risk of omitting negative/null sensitivity conditions. | Retain all `archive/` provenance intact; disclose exclusions explicitly in `claim-evidence-matrix.tsv` & Section 5; pre-commit to reporting ALL 12 cells in Phase 3 regardless of outcome. | `study/results.json` & `sensitivity.tex` report all 12 cells + Holm p-values. |
| 8 | **Automation overtrust** | Treating AI summaries ("no mathematical errors") or unit checks as ground truth without independent analytical verification. | Require deterministic recomputation (`check.py` adaptive `quad`, `audit.py` independent array audit, `verify_freeze.py`, `verify_analysis.py`, `verify_release.py`, `replay.py`) and cross-check every reviewer finding before editing. | Automated deterministic Python gates + `decision.tsv` evidence column. |
| 9 | **Scope inflation** | Framing 1D synthetic results broadly as general time-series forecasting after maintenance despite 0 qualified field events. | State 1D scalar synthetic scope and 0 eligible field events upfront in Abstract, Section 1, `claim-evidence-matrix.tsv`, and `study-contract.md`; separate Limitations from Future work. | `audit/03-scope.md` + `verify_analysis.py` `scope_claims` + `verify_release.py`. |
| 10 | **Polish bias** | Crisp prose/7-10 review tone masking missing caption disclosures, missing visual proof of `d_s(m)`, or untested sensitivity assumptions. | Enforce `claim-evidence-matrix.tsv` column-by-column traceability, add `optimal-rule.pdf` figure & `claim-table` appendix, and strip promotional prose. | Phase 1–4 audits + visual PDF page inspection. |

---

## 3. v9 AI Audit & Review Invocation Log (Append-Only)

| Stage / File | Purpose | Model ID | Selected Label | Session / Thread ID | UTC Timestamp | Prompt SHA-256 (prefix) | Response SHA-256 (prefix) | Status / Outcome |
|---|---|---|---|---|---|---|---|---|
| `00-blind-opus-v8` | Phase 1 blind referee (v8) | `claude-opus-5-5-high` | Claude Opus 5.5 (High) | `ef70b093-56a7-408f-a3e3-843c13a9cba2` | `2026-12-16T17:02:10Z` | `b517fed0604f` | `056d719dc021` | `NO_BLOCKERS` (7/10 almost ready) |
| `01-math` | Phase 1 math audit (v8) | `claude-opus-5-5-high` | Claude Opus 5.5 (High) | `b3a0a338-8317-4e09-9f43-6d8eac89ab87` | `2026-12-16T17:05:43Z` | `b5046d226b3b` | `007f672b1b10` | `NO_BLOCKERS` (`ED-1`..`ED-5`) |
| `02-statistics` | Phase 1 statistical audit (v8) | `claude-opus-5-5-high` | Claude Opus 5.5 (High) | `0e8f584e-cc80-4b1c-bdfd-f1aa9ef2ed2c` | `2026-12-16T17:06:25Z` | `e1be25caa6c9` | `7a79eb013258` | `NO_BLOCKERS` (7 editorial items) |
| `03-scope` | Phase 1 scope audit (v8) | `gemini-4-neon-high` | Gemini 4 Neon (High) | `d32ea6cc-dbba-4507-b344-0fd5aba83cbc` | `2026-12-16T17:09:29Z` | `77a881fecfad` | `701efb7c8b56` | `NO_BLOCKERS` (`S-01`..`S-06`) |
| `04-ai-bias` | Phase 1 AI-bias audit (v8) | `gpt-6.1-sol` | OpenAI Codex (`gpt-6.1-sol`) | `01a27fe0-9714-7d30-97f7-ac33ea24685b` | `2026-12-16T17:30:35Z` | `bbdaab0a626e` | `c214b306fd4e` | `SUCCESS` (10 vectors + v9 blocking controls) |
| `method-study` | Phase 3 pre-evaluation freeze review | `gpt-6.1-sol` | OpenAI Codex (`gpt-6.1-sol`) | `01a27ff1-9eab-7240-9bec-c959a9320b0c` | `2026-12-16T17:44:45Z` | `4ce48716f089` | `bf579a02f0d9` | `VERDICT: PASS` (freeze `e66287cd60a5`) |
