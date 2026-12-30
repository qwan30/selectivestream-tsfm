# A · R9 static review

ACCEPT mathematical argument of LocalProof.lean 4d4e2f2831a3b547c66a2cce320af3bd1fed73c1ee5f42ce72bc6804e7499c16, subject to frozen imports and independent clean runs. No Lean execution by A. Development logs grant no closure.

Evenness uses reflection of the Gaussian. The finite residual estimate integrates the nonnegative even tent with area r². Where |u|≤|r|, the density factor is between its value at r and its peak. Outside that smaller interval the tent vanishes. The endpoints |r|=6 and r=0 are legitimate. Dividing by r² occurs only inside the punctured neighborhood and the coefficient tends to 1/√(2πs²) by squeezing from both signs at fixed s>0.

The tail argument reexpresses the uncentered gap as E max(|sN|−|r|,0). Its envelope |sN| is integrable at fixed s. Dominated convergence uses the nonnegative radius eventually and then composes with |r| on the specified filter. This does not impose the finite box constraint on large residuals. No crossing or empirical inference is introduced.
