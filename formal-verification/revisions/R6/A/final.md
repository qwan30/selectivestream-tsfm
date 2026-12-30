# A · final R6 verdict

ACCEPT C005 9246e6edefa6b0f8cf13a9041128633b084be8e1de5a265936b10aaa9d187989

Proof.full SHA256 1602101f4e246ee5847a34f4d931e6b43e0e9b2e368f36e7387d8d3b6563446a (Full.lean). SPEC_FIDELITY VERIFIED, PROOF KERNEL_VERIFIED by local trusted typed fallback, ORIGINAL_ARGUMENT ALTERNATIVE_PROOF, REVIEW CLOSED from A. No open material finding for C005. This adds one row to R5 and gives 12 total with matching B acceptance.

Independent log checks from this revision folder with PYTHONUTF8=1 and Python 3.12:

* A/checklog.py clean.log decision.tsv, exit 0. Main digest 2e3e7bb9bf4e7aa4a5fc2b704581bdeddd619b043376c8f114aaca24277e170c.
* A/checklog.py B/grade.log B/replay.tsv, exit 0. Replay digest f28f3fc177f68cfd6fdec3d928382541893343793991d409744fa47692f26884.

Both logs match their receipt and exact 25-entry staged path-to-digest map, including all 23 R5 inputs and the intended FullAudit and Full. All 15 commands per log exited zero. All 16 typed declarations including C005 have only propext, Classical.choice and Quot.sound. Six mutations failed digest checks and the separate bad declarations exposed sorryAx and forged as expected. Reviewer A inspected sources and checked both logs without running Lean. This trusts the pinned installation, cache, filesystem and checker, with no comparator replay.

Cross-review ACCEPT B/pre.md and B/static.md. Recomputed B's threshold atom example. At c=1 with masses 5,8,3 over 16 at 1,2,3, E M²=(5+32+27)/16=4, so a=1/2 and the hinge vanishes at M=2. J(0)=(5−3)/32>0 survives. The even extension yields exactly one full second moment per tent. The negative witness uses a positive subsequence and the weighted strict comparison applies in absolute radius. Continuity at zero and the complete nonbinding branch hold without extra distribution assumptions. See static.md for detailed correspondence. Pairing replaces differentiation and does not certify every line of the original survival proof. No empirical extension follows.
