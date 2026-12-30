# B final independent C015 review

ACCEPT C015 f8e2c4de2d920691ea076158186ba009b847cf4c1fcd13d55fc7ca74906595b5

SPEC_LOCK.json ff1274eeb776dfccd9e9b8f8fad426816971cc8836010edc24cbb6e22bc0bda6
QuantProof.lean b0b76de8600b02ff01f8eac7da8f3149d05e2a55949ec6f9c94b2c732d4fefc7
Combined.lean 9e014322ea1494f763e61d431263272cba7153e53e88225bcc8628f0edbc12dc
clean.log 598fdcd58f9533c75b12a2cfef5271b464aee06240e4db7fe3af8a83662960b8
B/grade.log 60be0eb81bf66882eca6461c534c633b78f1431fca166909149e3dbc8e00e491

ACCEPT A/locked.md 0eca40df6e1ca7492cbce6a6ccdb713cccb438df62440f4a1d587c3960838267. Proof.quant inhabits unchanged Decisions.C015. As detailed in B/static.md the envelope allows arbitrary assignment to a fixed list and the two lower bounds apply to the correct quantities including K=1. The explicit floor-grid action is measurable and feasible including the cap itself for K>=2. C049 is separate.

Independent replay ran after main success on a fresh 359-file verified snapshot with the pinned grader and exit 0. B/replay.tsv records precheck, grader and postcheck. Reconstructed the twelve audits and checked both grade logs independently via B/checklogs.py as recorded in B/logchecks.tsv. Each has four successful commands, 40 inputs, all 29 exact declarations in order with only propext, Classical.choice and Quot.sound, 21 integrity rejections and two axiom rejections. These are 24 claim rows through R11 and five additional declarations. Local typed fallback trusts the toolchain, grader and package cache. No comparator pass claimed.
