# FeMux handoff and evidence provenance

The new timing study starts with a completed negative decision on the two-window Azure 2021 rank-reversal pilot. The forecasting diagnostic, FeMux release checks and both development studies remain separate lines of evidence.

| Prior work | Verified scope | Portable evidence |
|---|---|---|
| Forecasting branch A | Five-page diagnostic. Confirmation closed unscored. | [Diagnostic PDF](evidence/forecasting/diagnostic.pdf) |
| FeMux B1 | The packaged default Figure 11 left point contains 85,541 cold starts and 219,511.5603 RUM. The Figure 11 right rerun covered a two-app development partition. | [Baseline table](evidence/baseline-reproduction.tsv) · [Archive receipt](evidence/femux/archive-receipt.json) |
| Azure 2019 B2 | The 60-minute quantile cost 14.86% more than the five-arm FeMux port on the primary 12-app sample. This closed the investment gate for training and live deployment. | [Decision](evidence/decision.md) · [Dev points](evidence/headroom.tsv) · [Prior handoff digests](evidence/handoff-verification.json) |
| Azure 2021 development | For FeMux versus the quantile, aggregate rank reversals were 0/4 at each of two startup times. Both six-hour windows included 45,366 distinct invocation records in total. Replay used 115 app–function pairs from 42 applications. | [Protocol](evidence/d02/femux-pilot/protocol.md) · [Report](evidence/d02/femux-pilot/REPORT.md) · [Decision](evidence/d02/femux-pilot/run-001/decision.json) |
| Cost and deletion audit | FeMux on day 2 at 808 ms cost 7,031.75 RUM under the inferred schedule and 18,609.32 under the simultaneous one. The prior independent AI review compared all 24 total rows, eight pairwise contrasts and 336 app deletions. Its fresh replay of one function covered all 24 cells for that function. | [Totals](evidence/d02/femux-pilot/run-001/totals.tsv) · [Contrasts](evidence/d02/femux-pilot/run-001/contrasts.tsv) · [App deletions](evidence/d02/femux-pilot/run-001/leave-one-app-out.tsv) · [Review](evidence/d02/femux-pilot/audit.json) |
| One-request counterexample | A request with 1 s service placed at second 1 gives the quantile a cost advantage of 0.196103 RUM. Moving it to second 30 gives FeMux a cost advantage of 0.094799 RUM. | [Exact components, actions and history](evidence/d02/femux-pilot/witness.json) |

**Scope of the current verification.** Fifteen source digests were compared with earlier receipts or the recorded witness handoff digest. Fifteen selected artifacts were copied byte-for-byte and verified against their originals. The manifest lists both packaged and hash-checked-only files and identifies items whose hash was first recorded for this package. The raw trace was not touched during packaging. The Azure 2021 experiment numbers and its previous independent replay above are historical. The new exhaustive CPU experiments are recorded separately in `pilot/oracle-results.json`. [Manifest](evidence/manifest.tsv) · [Historical CPU receipt](evidence/d02/femux-pilot/run-001/receipt.json)

**Original locations and commands.** The manifest's paths are relative to the original project's `study/replica-control/`. Published numbers, the source revision, environment and source-data attribution are retained in the copied reports. Their links to full source files resolve in the original workspace. The stand-alone package includes the subset linked in this index. The old dev run requires its published archive, pinned upstream repository, original code and Python environment. Use its recorded thread limits, working directory and a fresh output path.

```powershell
# From the original project root, with the inputs of the historical study.
$p = 'study/replica-control/d02/femux-pilot'
$py = 'study/replica-control/femux/.venv/Scripts/python.exe'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:PYTHONHASHSEED = '0'
$newRun = "$p/repeat-$([guid]::NewGuid())"
& $py -B "$p/witness.py" "$newRun-witness.json"
& $py -B "$p/run.py" $newRun
& $py -B "$p/verdict.py" $newRun
```

The full B1 regeneration command sequence is in `study/replica-control/femux/README.md` in the original project. Its B2 ledger records `python replay/summarize_b2.py replay/runs/b2-cpu-001` from `study/replica-control/` as the final join of existing development outputs. All old Azure and IBM confirmation payloads remained sealed throughout this work.
