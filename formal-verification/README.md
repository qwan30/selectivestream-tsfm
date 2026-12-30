# SelectiveStream v9 verification

Read [the verdict](FINAL_VERIFICATION_REPORT.md), [claim register](CLAIM_REGISTRY.md), [empirical audit](EMPIRICAL_REPRODUCIBILITY.md) and [proposed corrections](PAPER_CORRECTIONS.md). The audit is local to this Windows checkout. Keep it in a short path. No original files are rewritten.

## Replay

Use PowerShell in this folder. Local Lean 4.19.0 and the pinned Mathlib checkout are under D:/fvlean419. The .lake/packages junctions use that checkout and its cached dependencies. On a fresh machine install the matching Lean release and restore the pinned packages using Lake and the checked-in manifest before running the audit. The manifest was assembled from Mathlib's release manifest and exact Git revision after an interrupted fetch. The clean audit verifies package revisions and tracked diffs. It trusts installed tools, shared compiled dependencies and the local filesystem.

```powershell
$env:PATH="D:/fvlean419/lean-4.19.0-windows/bin;$env:PATH"
$env:PYTHONUTF8=1
py -3.12 scripts/snapshot.py
py -3.12 scripts/check.py af8933678f64d78082736e0b615b2b1fafbe9ec6bc16a487fcc4cc15c4a1289a
py -3.12 scripts/metrics.py
py -3.12 scripts/tables.py
py -3.12 scripts/replay.py
py -3.12 scripts/finish.py
py -3.12 scripts/registry.py
```

The audit runs lake build and lake env lean Audit.lean in a disposable project. Only the negative control intentionally uses an admitted proof. Do not regenerate the anchor. The reviewer reports independently record its value. The main proof file is Solution.lean. A comparator configuration is absent because the pinned Lake rejected the command.

Python 3.12.10, NumPy 2.3.5, SciPy 1.18.1, Matplotlib 3.11.1 and PyMuPDF 1.27.2.3 were used. Replay requires the local ECC wf-research validators and released v9 ZIP. finish.py uses the installed Tectonic and offline cache to repeat the population, figure and PDF stages. The first replay session ended after optimal_rule and finish.py completed the remaining checks in a new copy. Do not use prepare or evaluate. Logs of fresh replays overwrite per-command log files, so preserve the audit directory before a new run. Registry generation requires the two reviewed revision hashes and recorded audit logs.

## Further checks of §2.1

The expected stability extension has a separate [specification and command](extension/README.md). Its lock includes the earlier proof and specification. The [source index](SOURCE_LOCATIONS.csv) covers repeated claims, tables, captions and proof paragraphs. Rebuild it with `py -3.12 scripts/locations.py`. The registry distinguishes type-checked drafts from kernel-accepted proofs. Its evidence checks bind review records to the pinned solution revisions.

## Crossing branches

Run the [branch certificate and exploratory stress tests](crossing/README.md) after the stability check. The C066 result covers part of C005. Regenerate the combined registry and source index after all three certificates are available. The registry checks both final reviewer records and both audit logs for C066.
