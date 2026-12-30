# R21 B independent completed-scope review

ACCEPT the completed-scope audit. It includes only locally complete and independently replayable items, while explicitly excluding historical review provenance, blocked full text, deployment labels and new holdout data.

Independent checks

* R21 SPEC_LOCK SHA-256 is 0B4CE41E3E5F6B287C2783B7E0C3247E64338A9FB83D57E2A1804DC8699B7E59. All ten referenced files match their recorded hashes.
* CLAIM_TRACEABILITY.csv has 26 rows exactly matching KERNEL_VERIFIED / NOT_TESTABLE / CLOSED. C006 is correctly excluded from that closed count because it is KERNEL_VERIFIED but OPEN in the R14 registry, despite the corrected local theorem being accepted separately in R18.
* `py -3.12 -B scripts/tables.py` exited 0 and matched all six tables, 72 component p-values and 12 adjusted values.
* `py -3.12 -B revisions/R15/c006_regression.py` exited 0 with `PASS corrected C006 atom and global regression`.
* `report_gate.py revisions/R14/registry.json revisions/R14/report.json` exited 0 with `STRUCTURAL_PASS`, retaining the warning that it is not a semantic or evidence-authenticity check.

The scope audit does not claim whole-paper verification. Its explicit exclusions are consistent with R16 and R19 evidence. No manuscript, raw data, holdout, protocol or prior lock was changed.
