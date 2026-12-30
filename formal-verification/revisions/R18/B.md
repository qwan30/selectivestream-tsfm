# R18 B independent decision review

ACCEPT the recorded C006 author decision and its scope. The local-density reading is explicitly selected by user authorization in the active verification thread. The corrected specification at R15 is unchanged and allows atoms at 0, ±6 and symmetric mass outside [-6,6], with positive antitone density on (0,6). The derivative retains p/(2*sqrt(v)) when p=P(U=0). The original manuscript sentence remains unchanged and is correctly classified INVALID_STEP because its derivative sentence omits this atom term under the selected scope.

Independent checks

* R18 SPEC_LOCK SHA-256 E0A988E7B48B113529C1D73E5D52F25016168541113EA92A244EF4F39395FE5D.
* All eight referenced files match their recorded hashes, including LoadProof.lean 8d3ec766294505182fc57da7670559d7ac3288d43e7b8f6714149d6fad7c8b2a, R15 corrected spec and regression, and R15/R16/R17 SPEC_LOCK files.
* `py -3.12 -P -B revisions/R15/c006_regression.py` exited 0 and printed `PASS corrected C006 atom and global regression`.

The typed R13 proof covers the selected local theorem and global specialization. This decision closes the ambiguity for the corrected target while preserving the distinction from the unchanged paper sentence. It does not promote the original sentence to full-paper fidelity, and it does not alter manuscript, raw data, holdout, protocol or prior locks.
