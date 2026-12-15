**Verdict: ALMOST READY FOR AUTHOR REVIEW. Score: 8.5/10.** This is a scoped technical report, not a venue verdict.

I used three tool calls, not two, because the first output was truncated. All three were read-only. I did not replay anything or run extra calculations beyond arithmetic checks of numbers printed in the text.

**SHA-256 (computed in the first Python command)**
- `manuscript.pdf`: `a66697e800e820fbfa6b8fdd16c5b45e9e8e86ba156aaa2d8e4db2d13f46e6e5`
- `selectivestream-first-return-v3.zip`: `d542548671698b11c9be3393acc4c6a7f84c5bd389327b828738804cb0ef1898`
- `analysis-receipt.json` (inside the zip): `e7f8a91ac941f488afd5cbd342a43a948dacb58f4d9369ccb8109c7438c75701`
- The zip's `paper/manuscript.pdf` has the same hash as the top-level `manuscript.pdf`, and the byte-equality check returned True.

**Scope.** I read `paper/amplitude-results.tex` and `paper/symmetric-novel.tex` in full. For `paper/manuscript.tex` I read only the first 14,000 of 45,415 characters, plus a regex search for key terms. I also read three `\input` abstract files, which go beyond the three files you named. I did not open the large-load results section, the experiment scripts or `analysis-receipt.json`. I did not verify the receipt's contents.

**1. Anchor fallback versus sign: stated correctly.**
- `amplitude-abstract.tex` says the tag-mean policy reverted to the anchor and "the primary comparison therefore measured anchor minus sign."
- `amplitude-results.tex` says the tag-mean forecast equaled the anchor for every held-out prefix, and that the nonzero scale remains unmeasured.
- The table agrees with the text: 1.0700 − 0.9483 = 0.1217 on ABA, and 2.9977 − 3.0254 = −0.0277 on ABC. The control contrasts also match, within rounding.

**2. Noisy 0.1217 versus the noiseless 0.1 ceiling: distinguished.**
- A manuscript paragraph says the 0.1 ceiling is a population gain from the true baseline. It says 0.1217 is an estimate against the noisy maintenance mean.
- It offers a noise mechanism for the gap, hedged with "can". The mechanism is not shown, so it is plausible but not established.
- The 0.1 ceiling is consistent with the two-point magnitudes {0.1, 2}: any constant sign scale s in [0.1, 2] gives a gain of exactly 0.1.

**3. Large-load result scoped to unequal ABC harms: mostly.**
- The limitations section says "Their ABC harms differ even though both clear the same cap" and ties the comparison to the selected scales.
- The budget abstract reports only realized harms of 0.0137 and 0.0197. It never says the student-minus-sign contrast is not risk-matched.
- Suggested fix: add "at unequal realized ABC harm" to that abstract sentence.

**4. Clipping proof.** I found no fatal defect. The reflection, clipping, Lagrangian-sufficiency and convexity steps hold. I confirmed that φ(d) = d²/12 for uniform U on [−6, 6]. These points are minor:
- The proof asserts φ′(c) > 0 at a positive interior budget without justifying it. It follows because φ(c) > 0 forces c past the zero-cost interval, so the step should be stated.
- The statement that the maximizer is "min{M,c}" for each M relies on φ′ being nondecreasing and continuous. That holds here but is not named.
- The proof does not cover randomized actions. It also does not show that the clipped solution is unique, though it notes that ties can occur.
- The abstract says sign suffices when old magnitudes "exceed" the cap, while the theory text says "reach". Align the wording.
- I could not check the "preceding two-point example" at h = 0.05, because it is outside what I read. By my arithmetic it gives c = √1.19 ≈ 1.09 under the budget equation, and manuscript.tex should state that value.

**Why not higher.** The abstract lacks the unequal-harm scoping, there are the proof-exposition gaps above, and the large-load section and the middle of `manuscript.tex` were not inspected.
