Method review findings:

1. **Protocol clarity — PASS.** The factorial grid is 12 cells: novel distribution × return distribution × budgets 0.020/0.035/0.050, with `R=128`. The six tests, `h + 0.015` limits, IUT maximum p-value, and Holm–Bonferroni adjustment are specified and implemented.

2. **Label leakage — PASS.** Primary alpha/cap fitting uses only `(x, u)`. Return labels are used only for secondary adaptive selection over `[0.02, 0.04, …, 1.00]` above `alpha`. `prepare()` never generates `split=2`; held-out generation occurs only after the freeze gate.

3. **RNG and lineage isolation — PASS.** RNG construction is exactly `PCG64([9410723, split, cell_idx, rep])`. The lineage ledger contains 3,084 disjoint `unit` rows across `train_dev`, `calibration_val`, and `sealed_heldout`.

4. **Pilot controls — PASS.** Controls show zero maintenance harm, lower low-noise clipping MAE than maintenance in every cell, and the wrong-offset positive-control assertion. Both `positive_control` and `negative_control` receipts are completed in `pilot.jsonl` with matching protocol/control hashes.

5. **AST and digests — PASS.** `run.py` has no local project imports; only standard-library, NumPy, SciPy, and local file paths are used. The freeze manifest covers the staged files, and pilot receipt hashes agree with the manifest references.

**freeze.json SHA-256:** `e66287cd60a50b337981affe707d819afffbff15f2b013ea11cf23d5bfea9c9f`

VERDICT: PASS
