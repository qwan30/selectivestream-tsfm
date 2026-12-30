# R20 · Exact axiom evidence audit

The prior R14 clean and independent grade logs contain direct Lean evidence for the C006 declarations.

- `Proof.unimodal` depends only on `[propext, Classical.choice, Quot.sound]`.
- `Proof.globalLoad` depends only on `[propext, Classical.choice, Quot.sound]`.
- The same logs record `TYPED` for `unimodal` and `globalLoad`, and mutation controls reject altered `Spec/Load.lean` and `LoadAudit.lean`.

A fresh standalone projection was attempted. It compiled `Spec.Load` and `Spec.Targets`, but the minimal projection omitted transitive `Solution.Steps` and `Spec.Risk` modules required by `LoadProof.lean`, so the targeted build stopped with missing-module errors. This is a projection-construction limitation and is not used as positive proof. The frozen R14 build remains the authoritative accepted build and is hash-locked.

No new axiom, sorry, admit or manuscript change was introduced. C006 corrected theorem remains kernel-verified only under the R18 corrected specification.
