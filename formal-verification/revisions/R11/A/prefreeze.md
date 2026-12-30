# Reviewer A · R11 prefreeze · ACCEPT C015 target only

SHA-256 inputs are also recorded in pre-input.csv.

* extension/Decisions.lean A4385A713B1AC9570BEE662FA255B789B44A479DC77D66025674E2B5FF1CF5B2
* QuantAudit.lean 5FE62B3C9C7C87027DACB652D2955A781F80A71853FDF2A970654D2C616CE1B7
* map.md DA59624E8AE138E3C70068AAD42D21D7B7204D30C81A4943DFE9F7C9E6D70F08
* A/source.md 7F5C593084635218C7B1D6B050B63F7A6492F4FF08F26000EEFC0FB54D3F161A
* B/source.md 47771EC9F7D2BD8F0CDC10674377BEC2ABF0143BD52FEECD54DDE423653F2562

QuantAudit checks Proof.quant against the unchanged full Decisions.C015 and requests its axioms. The independent readings agree on both manuscript passages, domain, fixed common list, randomized assignments, two distinct lower estimates including K=1, and K≥2 for the upper witness. Only used levels are constrained a.s. Auxiliary unused real entries need no projection. The list may be padded. The original price and gain are retained. C049 and the restricted empirical grid stay separate.

The alternative envelope handles randomization pointwise for every chosen index. The selected deficit alone suffices, all others are nonnegative. Even with overlapping supports and exterior levels, each deficit integrated on [0,a] is at most its full integral on [v−r,v+r]. At r=a/(2K), subtraction gives a³/(12K²) and a²/(4K) for powers 2 and 1. Dividing the former at a=c by 2cL and the latter at a=c/2 by 2L gives precisely the stated constants. The envelope may be negative, so restrict it by an indicator or integrate directly on the intended subinterval and use nonnegativity of the actual cost elsewhere. The upper witness must include c exactly and establish measurability, a.s. range and price before relying on the pointwise bound.

Suitable for freezing as proposed. This is an alternative proof strategy. No proof, build or kernel result assessed here.
