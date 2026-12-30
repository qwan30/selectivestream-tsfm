# A · R13 and R14 combined locked review

ACCEPT static correspondence of three exact mathematical propositions. Keep AMBIGUOUS_SPEC for source C006. Pending both clean logs, independent re-review and final verdict.

* R14_LOCK 1e8f9b8970c876d53f4431540062d42801840aad4dea15346c76065948596db7
* R13 SPEC_LOCK 240b9b0bd7c48ee1c36f24830543c565dd7f1f74f58bc8b16e6e9bb09c4d76e2
* R14 SPEC_LOCK 2bed0884aa261c81f854da6bc53aed1c46d6b47ac4cb52b8b4a4c7b68febb92a
* LoadProof.lean 8d3ec766294505182fc57da7670559d7ac3288d43e7b8f6714149d6fad7c8b2a
* OptimalProof.lean d5210bad494241d683e52795f0be249830832d5e1c854b6e35fdc12281755937

I agree with R13/B/prefreeze.md and R14/B/prefreeze.md and B/audit.md at the locked hashes. R13/A/static.md details the localized density argument. Proof.unimodal uses the actual density of the restricted law, symmetry and finite first moment. The possible zero atom is handled by S(0)≥0. The secant proofs use derivatives strictly inside (0,6). No global CDF continuity is needed. The matched slope is unique in [0,1] and may equal α. The strict gap at zero, strictly smaller squared linear residual, and Gaussian argument establish both strict sides and the unique positive crossing. Proof.globalLoad then specializes this result to unchanged Candidate.C006. The two standalone interpretations do not resolve intended wording or validate the missing zero-atom term at L39.

Proof.optimum matches unchanged Candidate.C007. The increasing residual equation has a solution on [0,m]. Strict concavity of the Gaussian CDF on the nonnegative ray gives strict concavity of the resulting action, including chords through zero. The action is measurable and continuous for fixed positive s and a. Continuity in a, its endpoint behavior and bounded convergence supply a common positive multiplier matching the cap's energy. The integrated supporting inequality bounds squared action discrepancy by 2a times the risk difference plus the signed energy difference. Feasibility with slack is enough, and ties imply a.s. equality even for signed competitors. Continuity transports a.s. equality to support points. Strict increase with 0<D<m excludes clipping there, while strict concavity through zero rules out linearity at two positive support values.

The low-noise bound is 4 c s E|N| by stability and the triangle inequality. The high-noise bound uses r⁴/2≤648 for |r|≤6 in the Gaussian sandwich. The common loss at zero cancels. The matched identity then controls squared action error by 648/s². These bounds imply both mean-square limits. The core does not separately grade multiplier uniqueness, the implicit derivative, tangent claims, asymptotic expansion or figure numerics.

PYTHONUTF8=1 py -3.12 -B A/verify.py exited 0. Nineteen lock maps and R6/R5 manifests matched. Both development sources R13 dev02 and R14 dev03 were reconstructed in memory. Fifteen audit inputs give Combined SHA 1643c501e47300947869f6855d4177974ce20f551abd9cf251849e991626b4a4 (2689 Windows bytes). Locked grade.py stages five new files beyond R12. Its five new mutation patterns occur in the reviewed files. Expect 48 staged files, 33 typed examples, 33 ordered axiom lists and 29 digest rejections plus two forbidden axiom controls. Shared dependency cache and local typed fallback remain trusted. A ran no Lean builds.
