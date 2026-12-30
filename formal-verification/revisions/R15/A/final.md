# R15 A · C006 corrected-spec final review

ACCEPT corrected typed variants only. The original C006 remains AMBIGUOUS_SPEC and OPEN.

The corrected specification is recorded in `C006_CORRECTED_SPEC.md`. Its local reading permits atoms at zero and at the endpoints, with arbitrary symmetric mass outside the interval. The global-density reading is a separate specialization. The derivative of `g(v)=phi(sqrt(v))` correctly includes `p/(2*sqrt(v))` when `p=P(U=0)`, uses a left derivative at `v=36`, and makes no assertion at zero.

The updated regression script is `c006_regression.py` with SHA-256 `FAB1BAE760C313F0A686AE436F50F3CBA793EC05ED8D7DD198E04C521C5680BA`. It passed with `PASS corrected C006 atom and global regression`, distinguishing the atom-at-zero examples from the global uniform specialization.

`A/prefreeze.md` SHA-256 is `D836BFAA534D4C5D85F0BCDB5C68B221147F20FA0D784684497DB7DD439FD4DD`. The R13 typed reversals support both readings. This review does not select the author's intended source wording and does not alter the manuscript or prior revisions. No Lean build was run.
