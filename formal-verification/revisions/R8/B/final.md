# B final review · cumulative R7–R8

ACCEPT C001 C002 C014 C052 C060 C061 96b146b87688e459b494dde3d650b46473bfa29902cfe35b421127473e6f041e

SPEC_LOCK.json 79a5a5c2d8d0cb9d874e79c77b104328e96aafde61f2ff51a53c2503b2e30e35
Main clean.log 410ddeb3b2a0a0d709afd2aea52b3c66d2f63caaf859ba0873d5ad9ac11c689a
B/grade.log abd1d401ec3b3c93bd7405553eb5bfd8147151eb9f3e48568a9332b1c427ca7a
Combined.lean a13ccd9f4bc3b514ed6a22ed884145c5c02795a45eaa3af20573966755cb1076

The main process exited before the independent replay, and the main clean exit and digest matched decision.tsv. The separate 322-file snapshot passed pre/post checks. Both clean runs succeeded. Independent reconstruction from all nine audit modules matched both generated digests. Each run had four command exits of zero and 22 distinct typed declarations with propext, Classical.choice and Quot.sound. All 13 byte mutation controls and two forbidden axiom controls were rejected. See B/replay.tsv and B/logchecks.tsv. No new build during final inspection.

ACCEPT A/static.md and the log and dependency findings in A/publication.md and A/replay.log. Claim dependencies need not be literal Lean calls. The grading scope includes 12 earlier claims and four supporting lemmas plus six new claims, for 18 total proved rows. No additional rows follow from those supporting lemmas. The historical counters in the logs describe the preserved original registry. Cache, local Lean tools, filesystem and checker are trusted under the typed local fallback. No comparator pass claimed.

See B/static.md for the proof-by-proof review. C001 covers all bounded corrections with special sign-only attainment. C002 uses the factorized common-seed model. C014 changes only the hidden return coordinate, choosing between two fixed policies for fresh evaluation. C052 holds for a constant prefix-independent probability. C060 concerns nested population bins. C061 establishes the two-point optimum against signed feasible competitors using expected stability, without proving general C003. No material issue remains in these six scoped targets.
