# Reviewer A · independent R7 pre-reading

Recorded before viewing R7 targets. I reuse the v9 source and my earlier A0. Previous rounds included older draft targets, so this is a separate reading for R7, not a claim of total historical blinding.

## C001 · sign-bound.tex 1–28

Known true baseline, noiseless return, one signed pre-feedback correction D used for both branches, bounded |D|≤W a.s., W>0. Independent U uniform [−W,W]. All policies, including randomized, may depend on history; no independence of A and D. G and H are expectations of within-episode differences, so do not add finite E|A| merely to split G. The uniform cost must be integrated or linked to independence, not postulated. The upper bound G≤√(2Wh) for H≤h includes the stated general interval 0≤h≤a_min²/(2W). At W=6, G≤√(12h) is universal. Attainment is separate, sign accessible and |A|≥2 a.s., all h∈[0,1/3], including 0 and 1/3. The chosen step depends only on the sign and h. Test equiprobable A=±2, h=1/3 yields D=±2, G=2, H=1/3. At h=.05, gain √.6. For arbitrary W do not promise equality if √(2Wh)>W, e.g. W=1,a_min=2,h=2. No noisy simulator guarantee.

## C052 · manuscript.tex 52–53

One common p independent of prefix, 0≤p<1, branch losses finite, one rule-independent expected novel baseline B. Every policy in the same class has mixture objective (1−p)R+p(H+B). Ordering, ties and all minimizers agree with R+pH/(1−p); existence of an optimizer need not be assumed. H can be negative for a nonoptimal baseline. At p=0 only R matters. At p=1 the weight is undefined. Test p=1/2, B=2 and two rules with (R,H)=(1,0),(2,−1), giving a tie. Matching a multiplier does not estimate a probability.

## C060 · population.tex 47

Keep sign and bin |x| by cuts 1.5j/K, positive integer K, unbounded last bin. Actions have magnitudes in [0,2], same simulator population law, anchor and budget in both comparisons. For nested partitions a fine policy can reproduce any coarse signed action at each input, hence no worse optimal MAE, including ties. The claim is about the feasible sets, not strict improvement or learned fits. Test K=1 to 2 with identical steps on both child bins; K=2 to 4 repeats [0,2] as [0,0,2,2]. Include x=0, both signs, boundary |x|=.75 and |x|=100. Use consistent tie conventions. K=2 to 3 is not nested. An arbitrary refinement theorem needs concrete instantiation on the paper cuts. Infima over real costs require boundedness below and nonempty feasible sets.

## C014 · manuscript.tex 65–66

Two exact-history models differ only in return-noise scale on opposite sides of the same crossing. Same law for histories and labeled novel observations, all sample sizes, no return labels. Selector chooses between the two fixed policies, potentially randomized with common mechanism. Identical observed laws imply identical clipping probability q∈[0,1]. Regrets relative to the better of those two are (1−q)g₋ and qg₊ with both gaps positive. The maximum is at least g₋g₊/(g₋+g₊)>0. Test gaps 2 and 3 with q=2/5 for equality 6/5; pure selectors q=0,1 each lose in one world. A model directly at the crossing is excluded. The abstract equal-law inequality alone does not verify the model-to-observation equality, and the conclusion does not cover arbitrary third policies. Separate conditional transport in preceding prose needs separate evidence.
