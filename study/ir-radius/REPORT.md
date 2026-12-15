# IR Rank-Robustness Pilot Report (TREC DL'19 Dev Partition)

**Verdict: STOP (`decision.json["go"] = false`). Clean closure; do not promote to a full paper and do not open the 31 sealed confirmation topics.**

All 11 SHA-256-frozen protocol and solver files remained byte-identical throughout execution. The pre-registered baseline (`baseline.py`) certified **15/15** TREC DL'19 system pairs on the 12-topic dev partition in **0.609 CPU seconds** (`0.821 s` wall time, `27.62 MB` peak working set) with **0 branch-and-bound nodes expanded**, triggering the pre-registered ceiling stop rule (`baseline_count >= 13`, so `candidate_run = false`). Independently, the two reversible pairs exceeding `abs_gap >= 0.01` share `idst_bert_p1`, failing the disjoint-pair materiality gate (`disjoint_material_examples = false`).

---

## 1. Frozen Protocol Integrity and Verification Gates

### 1.1 Synthetic Gate (`oracle-results.json`, `synthetic-gate.json`)
- **Exhaustive oracle (`oracle.py run`, seed `20261203`):** Evaluated 120 synthetic fixtures (`22,431` total assignments: `19` `r=1`, `10` `r=2`, `4` `r=3`, `2` `r=4`, `1` `r=5`, `70` `r>5`, `14` `tie`) and 10 named adversarial controls (`86` assignments: `3` `r=1`, `1` `r=2`, `3` `r>5`, `3` `tie`).
- **Gate outcome (`pilot.py synthetic`):** `passed = true` (`130/130` exact agreement between `oracle.py`, `baseline.py`, and `candidate.py`; `0` invalid witnesses).
- **Frozen checksums:** All 11 frozen files (`registration.json`, `registration.md`, `split.tsv`, `inputs.py`, `pilot.py`, `oracle.py`, `baseline.py`, `numeric.py`, `candidate.py`, `fixtures-120.json`, `controls.json`) match their SHA-256 digests in both `synthetic-gate.json` and `dev-freeze.json` with zero mismatches.
- **Confirmation holdout protection.** The split records all 43 public topic IDs. During filtering, only the ID field of excluded rows was interpreted. The saved score inputs contain labels and rankings for the 12 dev topics only.

### 1.2 Official NIST `trec_eval` Verification (`scorer-check.json`)
- **Reference source:** Official `usnistgov/trec_eval` at exact pinned commit `5a3423cf19024371c2ca8c666ac70d83b4a36b71` (`version 10.0-rc4`) with its pinned Windows compatibility submodules (`mman-win32`, `ya_getopt`, `strings_h`), compiled unmodified with `C:\mingw64\mingw64\bin\gcc.exe` (`-O2 -lm`).
- **Binary SHA-256 (`%TEMP%\rp2-trec-eval\trec_eval.exe`):** `88306f3249e780e99768453540e448840475c20625e6385498967c8863660bfe`.
- **Agreement (`trec_eval -q -m ndcg_cut.10` across 6 systems x 13 rows = 78 comparisons):**
  - `max_abs_error = 4.981385879360145e-05` (within the registered threshold `<= 0.00005000001`, matching 4-decimal rounding).
  - Worst-case cell: topic `451602`, run `idst_bert_p1` (`independent = 0.4879501861412064`, `trec_eval = 0.4880`).

| System | Macro nDCG@10 (Independent) | Macro nDCG@10 (`trec_eval`) | Abs Error |
|---|---:|---:|---:|
| `idst_bert_p1` | 0.79727785 | 0.7973 | 0.00002215 |
| `p_bert` | 0.77515617 | 0.7752 | 0.00004383 |
| `TUW19-p1-f` | 0.76824652 | 0.7682 | 0.00004652 |
| `ms_duet_passage` | 0.67116757 | 0.6712 | 0.00003243 |
| `bm25base_rm3_p` | 0.60383624 | 0.6038 | 0.00003624 |
| `bm25base_p` | 0.55581762 | 0.5558 | 0.00001762 |

---

## 2. Documented Input Schema Deviation and Sensitivity Audit (`inputs-deviation.json`)

During preparation, NIST qrels matched their registered SHA-256. The eight assessor files and six compressed runs matched their Git blob IDs at commit `12969fb4f189bd87fcfe3d4953d3ee0da110c379`. The manifest also records SHA-256 for each downloaded source. Execution stopped at the two-assessor assertion in frozen `inputs.py` for topic `168216`.

```python
assert len(item["runs"])==6 and item["grades"] and len(item["assessors"])==2, q
```

**Observed upstream structure:** 11 of the 12 dev topics appear in exactly 2 of the 8 Parry main-round assessor files. Dev topic `168216` appears in all 8 files:
- 2 full re-annotators: `ferdinand-schlatt-qrels` (`301` docs) and `froebe-qrels` (`301` docs; `300` shared + `1` unique each).
- 6 partial files with `2-4` NIST-grade-0 passages each (`20` rows total, `0` overlap with the 2 full re-annotators): `andrew-parry-qrels` (`4` rows; `3` rated grade `1`, `1` rated `0`), `eugene-yang-qrels` (`4`, all `0`), `guglielmo-faggioli-qrels` (`4`, all `0`), `harry-scells-qrels` (`4`, all `0`), `saber-zerhoudi-qrels` (`2`, all `0`), `sean-macavaney-qrels` (`2`, all `0`).

**Resolution (Option A, zero edits to frozen files):** All 11 frozen files remained untouched. Helper script `prepare_dev_bundle.py` reproduced `inputs.py:prepare()` with identical blind first-field filtering and cryptographic verification while relaxing line 110 to `len(item["assessors"]) >= 2`, writing `dev-input/`, `dev-input.json`, `manifest.tsv`, and `inputs-deviation.json`. Unmodified frozen `pilot.py dev` then executed end-to-end against `dev-input.json`.

**Dual-reporting sensitivity check (`168216` all-8-files vs 2-full-assessors, logged in `inputs-deviation.json`):**
1. **Primary endpoint (`r`, witnesses, `decision.json["go"]`) is 100% identical across all 15 pairs:** `baseline_count = 15/15`, identical status and minimal witness on every pair, and `go = false` under both definitions. On `168216`, none of the 20 partial-file documents appear in any of the 6 runs' top-10, and NIST has `72` grade-3 documents (making IDCG@10 strictly invariant under `r <= 5`). Editable cells on `168216` drop from `293` (8-file) to `290` (2-full, removing only the 3 off-top-10 grade-0-to-1 edits by `andrew-parry-qrels`).
2. **Diagnostic candidate check (read-only, out of protocol):** Running `candidate.solve` across all 15 pairs under both 8-file and 2-full bundles agreed 15/15 with `baseline.solve`.
3. **Secondary `coherent()` sensitivity:** Keeping all 8 files in `bundle["168216"]["assessors"]` causes the 5 all-0 partial files to contribute an unchanged-NIST option to `pilot.py:coherent()` on topic `168216`, shifting `coherent_min` downward by up to `0.013778` (on `ms_duet_passage__p_bert`) and `coherent_max` upward by `0.001516` (on `idst_bert_p1__p_bert`). Both 8-file (`pairs.tsv`) and 2-full intervals are reported in Section 4; the sign of `coherent_min` is identical across all 15 pairs under both definitions.

---

## 3. Dev Topic Coverage and NIST Grade Distribution (`topic-coverage.tsv`)

| Topic ID | NIST Judged | Grade Counts (3 / 2 / 1 / 0) | Rejudged (NIST Overlap) | Editable Cells (`alts`, 8-file) |
|---|---:|---|---:|---:|
| `451602` | 220 | 65 / 35 / 54 / 66 | 162 (73.6%) | 150 |
| `962179` | 161 | 20 / 1 / 4 / 136 | 37 (23.0%) | 22 |
| `156493` | 300 | 1 / 116 / 16 / 167 | 141 (47.0%) | 131 |
| `1133167` | 492 | 11 / 208 / 66 / 207 | 293 (59.6%) | 233 |
| `1115776` | 152 | 2 / 2 / 20 / 128 | 31 (20.4%) | 20 |
| `131843` | 132 | 17 / 2 / 45 / 68 | 71 (53.8%) | 63 |
| `1114646` | 151 | 6 / 6 / 40 / 99 | 60 (39.7%) | 41 |
| `104861` | 306 | 0 / 111 / 30 / 165 | 153 (50.0%) | 143 |
| `264014` | 382 | 22 / 130 / 59 / 171 | 222 (58.1%) | 201 |
| `1129237` | 147 | 14 / 3 / 11 / 119 | 39 (26.5%) | 27 |
| `1037798` | 154 | 2 / 5 / 6 / 141 | 20 (13.0%) | 12 |
| `168216` | 582 | 72 / 128 / 89 / 293 | 320 (55.0%) | 293 (290 in 2-full) |
| **Total** | **3,179** | **232 / 747 / 440 / 1,760** | **1,549 (48.7%)** | **1,336 (1,333 in 2-full)** |

---

## 4. All 15 TREC DL'19 Dev Pairs (`pairs.tsv` + Dual-Reported `coherent()`)

| Pair (`a__b`) | Original Winner | `abs_gap` | Baseline | Candidate | `coherent_min` / `max` (`pairs.tsv`, 8-file) | `coherent_min` / `max` (2-full on `168216`) |
|---|---|---:|:---:|:---:|:---:|:---:|
| `bm25base_p__bm25base_rm3_p` | `bm25base_rm3_p` | 0.048019 | `r>5` | `not_run` | `[+0.044189, +0.070396]` | `[+0.047745, +0.070396]` |
| `bm25base_p__TUW19-p1-f` | `TUW19-p1-f` | 0.212429 | `r>5` | `not_run` | `[+0.200802, +0.313804]` | `[+0.203575, +0.313804]` |
| `bm25base_p__idst_bert_p1` | `idst_bert_p1` | 0.241460 | `r>5` | `not_run` | `[+0.241310, +0.374109]` | `[+0.250297, +0.374109]` |
| `bm25base_p__ms_duet_passage` | `ms_duet_passage` | 0.115350 | `r>5` | `not_run` | `[+0.126256, +0.266529]` | `[+0.126256, +0.266529]` |
| `bm25base_p__p_bert` | `p_bert` | 0.219339 | `r>5` | `not_run` | `[+0.218247, +0.348543]` | `[+0.228751, +0.348543]` |
| `bm25base_rm3_p__TUW19-p1-f` | `TUW19-p1-f` | 0.164410 | `r>5` | `not_run` | `[+0.138877, +0.260362]` | `[+0.138877, +0.260362]` |
| `bm25base_rm3_p__idst_bert_p1` | `idst_bert_p1` | 0.193442 | `r>5` | `not_run` | `[+0.175347, +0.325487]` | `[+0.180779, +0.325487]` |
| `bm25base_rm3_p__ms_duet_passage` | `ms_duet_passage` | 0.067331 | `r>5` | `not_run` | `[+0.064944, +0.209700]` | `[+0.064944, +0.209700]` |
| `bm25base_rm3_p__p_bert` | `p_bert` | 0.171320 | `r>5` | `not_run` | `[+0.154862, +0.297343]` | `[+0.161810, +0.297343]` |
| `TUW19-p1-f__idst_bert_p1` | `idst_bert_p1` | 0.029031 | **`r=4`** | `not_run` | `[+0.002236, +0.100941]` | `[+0.006087, +0.100941]` |
| `TUW19-p1-f__ms_duet_passage` | `TUW19-p1-f` | 0.097079 | `r>5` | `not_run` | `[-0.011847, +0.128188]` | `[-0.003594, +0.128188]` |
| `TUW19-p1-f__p_bert` | `p_bert` | 0.006910 | **`r=1`** | `not_run` | `[-0.015525, +0.069972]` | `[-0.010057, +0.069972]` |
| `idst_bert_p1__ms_duet_passage` | `idst_bert_p1` | 0.126110 | `r>5` | `not_run` | `[+0.038161, +0.181300]` | `[+0.050322, +0.181300]` |
| `idst_bert_p1__p_bert` | `idst_bert_p1` | 0.022122 | **`r=3`** | `not_run` | `[+0.003981, +0.044648]` | `[+0.003981, +0.043132]` |
| `ms_duet_passage__p_bert` | `p_bert` | 0.103989 | `r>5` | `not_run` | `[+0.020411, +0.150319]` | `[+0.034189, +0.150319]` |

### Certified Minimal Reversal Witnesses (`certificates.json`)
All three reversible pairs involve the tightly clustered top-3 neural systems (`idst_bert_p1`, `p_bert`, `TUW19-p1-f`), and every witness edit acts directly on top-10 DCG rather than off-top-10 IDCG shifts:
1. **`TUW19-p1-f__p_bert` (`r=1`, `abs_gap = 0.006910`, non-material `< 0.01`):**
   - `("104861", "5703400", 0)` (NIST `2 -> 0`, rank 3 in `TUW19-p1-f`, rank 1 in `p_bert`; observed in `guglielmo-faggioli-qrels` and `harry-scells-qrels`).
2. **`idst_bert_p1__p_bert` (`r=3`, `abs_gap = 0.022122`, material):**
   - `("104861", "5703401", 0)` (NIST `2 -> 0`, rank 1 in `idst_bert_p1`, rank 4 in `p_bert`; `guglielmo-faggioli-qrels`, `harry-scells-qrels`).
   - `("104861", "1773805", 0)` (NIST `2 -> 0`, rank 7 in `idst_bert_p1`, outside top-10 in `p_bert`; `harry-scells-qrels`).
   - `("168216", "8731623", 2)` (NIST `3 -> 2`, rank 1 in `idst_bert_p1`, outside top-10 in `p_bert`; `froebe-qrels`).
3. **`TUW19-p1-f__idst_bert_p1` (`r=4`, `abs_gap = 0.029031`, material):**
   - `("131843", "985991", 0)` (NIST `3 -> 0`, outside top-10 in `TUW19-p1-f`, rank 6 in `idst_bert_p1`; `sean-macavaney-qrels`).
   - `("104861", "5703401", 0)` (NIST `2 -> 0`, rank 6 in `TUW19-p1-f`, rank 1 in `idst_bert_p1`; `guglielmo-faggioli-qrels`, `harry-scells-qrels`).
   - `("104861", "1773807", 0)` (NIST `2 -> 0`, outside top-10 in `TUW19-p1-f`, rank 6 in `idst_bert_p1`; `harry-scells-qrels`).
   - `("104861", "1773805", 0)` (NIST `2 -> 0`, outside top-10 in `TUW19-p1-f`, rank 7 in `idst_bert_p1`; `harry-scells-qrels`).

Notably, `TUW19-p1-f__ms_duet_passage` has a large starting gap (`0.097079`) and is certified `r > 5` under sparse cell edits, yet its full-coherent assessor sensitivity crosses zero (`coherent_min = -0.011847` in 8-file, `-0.003594` in 2-full), illustrating the structural difference between sparse edit radius (`r <= 5`) and topic-wide assessor replacement.

---

## 5. Registered Decision Gate, Mechanistic Diagnosis, and Resource Profile

### 5.1 Decision Summary (`decision.json`)
- `pairs`: `15`
- `baseline_count`: `15` (`r>5`: `12`, `r=1`: `1`, `r=3`: `1`, `r=4`: `1`)
- `candidate_run`: `false` (stopped by pre-registered ceiling rule `baseline_count >= 13`)
- `candidate_count`: `null`
- `newly_certified`: `null`
- `material_pairs` (`abs_gap >= 0.01` and `r <= 5`): `["TUW19-p1-f__idst_bert_p1", "idst_bert_p1__p_bert"]`
- `disjoint_material_examples`: `false` (both pairs share `idst_bert_p1`)
- **`go`: `false`**

### 5.2 Why the Methodological Hypothesis Was Refuted
The pilot tested whether dynamic per-topic IDCG@10 recalculation would cause the baseline portfolio to leave `>= 3/15` pairs uncertified under a 60 s CPU cap, creating algorithmic value for the grouped-menu combinatorial DP (`candidate.py`). Measured evidence refutes this premise on TREC DL'19:
- **Zero search nodes expanded:** Across all `15` pairs and `12` topics (`180` topic-pair subproblems), `baseline.py` expanded `max(topic_nodes) = 0` branch-and-bound nodes. Root denominator-interval relaxation plus greedy witnesses closed every pair immediately.
- Five dev topics have at least 15 grade-3 documents under the original judgments. These topics retain ten grade-3 documents after any five edits. The other seven topics can use bounds on how many documents cross each grade threshold. Across all 15 pairs, the combined bounds and replayable witnesses settled the registered decision without expanding a search node.

### 5.3 Process Resource Profile and Instrumentation Limits
All measured costs are orders of magnitude below the registered caps (`2 CPU hours`, `2 GiB` peak worker RAM, `250 MiB` new persistent files):

| Stage | CPU Time (`s`) | Wall Time (`s`) | Peak Working Set | Artifact |
|---|---:|---:|---:|---|
| Exhaustive oracle (`oracle.py run`) | 0.203 | 0.229 | 24.88 MiB (`26,091,520 B`) | `oracle-results.json` |
| Synthetic gate (`pilot.py synthetic`) | 0.109 | 0.118 | 25.03 MiB (`26,243,072 B`) | `synthetic-gate.json` |
| Dev pilot (`pilot.py dev`, incl. `trec_eval` check) | 0.609 | 0.821 | 26.34 MiB (`27,615,232 B`) | `decision.json` |
| Sum of baseline solver calls (15 pairs) | 0.500 | -- | -- | `certificates.json` |

- The retained pilot directory, including filtered source rows, certificates and verification artifacts, occupies approximately 4 MiB. The registered cap was 250 MiB.
- **Instrumentation limits:** `time.process_time()` on Windows has `15.625 ms` (1/64 s) tick granularity, so per-pair baseline timings (`0.03125 s` or `0.046875 s`) reflect coarse timer quantization; `peak_working_set_bytes` (`psutil.Process().memory_info().peak_wset`) captures the Python worker process only and excludes the short-lived `trec_eval.exe` and `curl.exe` child subprocesses.

---

## 6. Recommendation: Clean Closure

This pilot should be **closed cleanly as an internal technical report** and **not promoted to a full research paper**:
1. The core algorithmic hypothesis (`candidate.py` needed to certify pairs where baseline fails due to per-topic IDCG@10 coupling) was directly falsified: the baseline certifies `15/15` pairs at the root in `0.50 s` total solver CPU (`0` B&B nodes).
2. The empirical materiality bar (`>= 2` disjoint pairs with `abs_gap >= 0.01` and `r <= 5`) also failed (`disjoint_material_examples = false`).
3. The registered holdout comprises 31 public IDs. Their labels and rankings were excluded from both scoring and the retained inputs.
