# R15 A · C006 corrected-spec prefreeze

ACCEPT_TARGET for review and regression only. Do not alter the v9 manuscript or R14 registry. The original C006 remains AMBIGUOUS_SPEC.

Inputs

* C006_CORRECTED_SPEC.md D209BFCA2B0642EECB13168AFABAC2676C515F3FC1BA4CADF46CB2587351C158
* c006_regression.py FAB1BAE760C313F0A686AE436F50F3CBA793EC05ED8D7DD198E04C521C5680BA
* R13 LoadProof.lean 8D3EC766294505182FC57DA7670559D7AC3288D43E7B8F6714149D6FAD7C8B2A
* crossing.tex SHA3C3929EBA6484820C6E4D50A60DE8211B0AA50AA4724AFA21CB503B954CBC617

The corrected specification matches crossing.tex lines 36–43 while making the density ambiguity explicit. On (0,6), the local reading permits atoms at zero, both endpoints and symmetric mass outside the interval. The global reading is a separate specialization. For p=P(U=0), the price identity and

    g'(v)=p/(2sqrt(v))+(1/sqrt(v))*integral_0^sqrt(v) f

are correct for 0<v<36. A left derivative at 36 and no derivative assertion at 0 are appropriate.

The regression distinguishes readings. Half an atom at zero plus half uniform gives phi(d)=d/2+d^2/24 and g'(1)=7/24, while the old density-only term is 1/24. Half an atom plus a quarter uniform and endpoint atoms gives d/2+d^2/48 and g'(1)=13/48. The global uniform specialization has p=0, phi(d)=d^2/12 and g'(1)=1/12, so the old formula is restored. These tests expose the omitted zero-atom term without claiming that the reversal theorem fails.

R13 LoadProof establishes typed reversals for both local and global variants. Its interior derivative arguments avoid atoms because the restricted density is absolutely continuous on (0,6). The updated regression script executes successfully and reports `PASS corrected C006 atom and global regression`. This review does not certify the manuscript's unqualified density wording. No Lean build was run.
