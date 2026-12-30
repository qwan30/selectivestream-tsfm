# R23 local reproduction report

Measured against the existing `release/first-return-v9` artifacts.

| Command | Exit code | Result |
| --- | ---: | --- |
| `py -3.12 scripts/metrics.py` | 0 | Recomputed metrics and synthetic counterexample checks |
| `py -3.12 scripts/tables.py` | 0 | Tables 1–6, 72 component p-values, and 12 adjusted values matched |
| `py -3.12 scripts/replay.py` | 0 | Freeze, archive, audits, replay scripts, figures, and input hashes passed |
| `py -3.12 scripts/finish.py` | 0 | Rebuilt cached PDF and PDF parity passed |
| `lake env lean Audit.lean` | 0 | C026–C032 checked with permitted axioms |

Receipts are preserved in `CHECKPOINTS/`. These results establish local reproducibility for the measured release artifacts. They do not resolve external provenance, inaccessible references, deployment labels, or fresh holdout data.
