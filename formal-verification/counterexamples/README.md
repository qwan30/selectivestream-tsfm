# Witnesses and scope

C033. Use 8192 calibration observations balanced by sign. In the direction of x, 6144 have (|x|,u)=(.25,−1), 2048 have (1,.8), where u is the signed novel residual relative to b. At cap .07 mean excess is (.75−.25) × .07 = .035. At .99 it is .75 × .25 + .25 × (.19−.8) = .035. These roots are simple and separated, so discrepancies persist in open neighborhoods under the continuous law. The first bracket returns .07, the full bracket .99. The linear slope is 174/175. Reproduce via scripts/metrics.py and see A_cross.md and B_cross.md for independent checks. With u=1 in the second group the slope exceeds one and the sweep assertion fails. These are synthetic examples only.

C035. Take D(x)=1/|x| off zero and D(0)=0. The convolution of the uniform amplitude and a nondegenerate Gaussian has continuous density positive at zero, so E|D| diverges. Both target deviations and the anchor have finite absolute moments. By the reverse triangle inequality the two MAEs are infinite. The unrestricted strict comparison therefore fails. This example lies outside the bounded class used in the tables.

C036–037. Tables and unrounded p-values are in evidence/metrics.log. C024. See evidence/reviewer_B/pvalue-negative-control.log for a changed value accepted by the original checker.
