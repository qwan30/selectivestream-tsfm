# Review log for the first-return preprint

These are condensed records of the separate review sessions. Scores describe the reviewers' opinions about a bounded draft. They are neither acceptance probabilities nor votes. The reviewers were given separate contexts with no prior verdicts. All used the same model family. No medium versus high treatment was assigned. The configured Antigravity MCP reviewer was absent from this session's tools. No manuscript was sent to another service.

## Review 1 · archived anonymous paper

The fresh reader inspected the 13-page [original](../../first-return-v6/paper/manuscript.pdf), protocol and metrics. Verdict 8.5/10, ready for the narrow contrast. The reader proposed a four-step policy with cuts 0.30, 0.62 and 0.98 and steps 0.125, 0.375, 0.635 and 0.910. Integration gave ABA 0.236946 and harm 0.034748. The new paper uses a different, nested grid matched at 0.035. The review also identified an independence loophole in the randomized sign proof, and distinguished the computable two-point population harm from the realized interval. The matched linear baseline in the previous strict review was still necessary despite the positive rating.

## Review 2 · first edit

The [first anonymous edit](round1-blind.pdf) received 8.5/10. A fresh reader checked all 16 pages against the exploratory snapshot. They requested definitions for ABA and ABC and precise theorem assumptions. The public working copy uses preprint mode. The anonymous typesetting is local review material only. A separate methods reviewer reproduced the posterior and 64 refits, then demonstrated that the first check script accepted a negative MAE and null rows. The repaired checker rejects both. The old and new logs record the same injected errors.

## Review 3 · second edit

Two first attempts failed due to a usage limit. Neither counted as a review. Both retries completed on the [same second edit](round2-blind.pdf). A statistical reader rescored all seven blocks, checked the subgroup weights, inspected both figures and flagged the scope of the nesting statement, placement of Tables 9 and 10, and unexplained C3 notation. Verdict 8/10. A mathematical reader checked both figures, all analysis files, the crossing at 0.08747344, five finite-bin budgets and residuals, and suggested including the known sign in X. Verdict 9/10. These edits are in the final copy.

## Review 4 · frozen content

Two new readers examined [the same anonymous PDF](blind/manuscript.pdf). Its SHA-256 is fe88c01293893162f66aed26459a5c85c035c5aeec2d822bb0269e352ff426cf. Neither reported a major error.

- The statistical reader examined all 16 pages and independently recovered the two budget contrasts and the four-bin result from the printed steps. Verdict 8.7/10. Optional edits include printing the exact margin in the abstract, clarifying local registration again in Appendix B and shortening the diagnostics. The margin and local lock are stated in Section 3. PDF review cannot establish timing or raw-data completeness.
- The mathematical reader inspected every page and figure, reproduced the 80-node snapshot, checked finite-bin budgets and stationarity, the six operating points and 64 refits. Verdict 9/10. They suggested adding a sentence about independent historical errors. The simulator uses separate random streams and independent draws. This assumption matters for the stated proxy variance. The review did not re-score the archived arrays.
- Separate deterministic checks address those gaps within the scope of the supplied records. The original chronology is locally committed only. No external timestamp, field validation, independent human assessment or cross-vendor verdict is claimed.

The public preprint SHA-256 is 69f11a6f45b9e9660ca376ee01b81476a77240fb896d35ff30cb6f83c6914a00. Anonymous and named copies have different page breaks. The guard compares body source order, every rendered line and its multiplicity after removal of running headers and page numbers, and exact hashes. It also checks font size and page bounds. The clean extraction checks separately establish that both delivered archives reproduce the named preprint.

## Reuse

Start with the prompts and stopping rules in [report-v2.md](../../../report-v2.md). Keep this log hidden for the first review of a new revision. Before editing, record the new candidate hashes. Re-run the checks on that version, including an independently recomputed failure case. The guard is deliberately pinned to this edition and must reject another edition until it receives its own review. Archive the prior log and guard first. Do not overwrite an earlier review or change a stored hash to make a failing test pass.
