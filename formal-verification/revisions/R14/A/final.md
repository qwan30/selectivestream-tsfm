# A · R14 combined final review

ACCEPT C006 C007 1e8f9b8970c876d53f4431540062d42801840aad4dea15346c76065948596db7

C006 acceptance covers only the two typed variants. The original source remains OPEN, AMBIGUOUS_SPEC. C007 acceptance covers only the registered core.

R13 SPEC_LOCK 240b9b0bd7c48ee1c36f24830543c565dd7f1f74f58bc8b16e6e9bb09c4d76e2
R14 SPEC_LOCK 2bed0884aa261c81f854da6bc53aed1c46d6b47ac4cb52b8b4a4c7b68febb92a

I confirm A/locked.md 25c94f145c19518adf81b470b3581332e85174dfa4771d1059305cf12bc19c77 and agree with B/static.md 6b8aa2b9be6977a6574abb7a891d53dc4fe1f4ac402fa09660f96b54b14a91ef.

Proof.unimodal allows zero and endpoint atoms under the local density law. Proof.globalLoad specializes to Candidate.C006. Both prove slope matching and the unique reversal. The density-only derivative at crossing.tex L39 omits P(U=0)/(2√v) under the local reading. R13/CORRECTED_SPEC.md correctly separates this issue from the theorem's validity. Author intent is unresolved.

Proof.optimum proves Candidate.C007 including signed competitors with slack, a common positive multiplier for each positive s, strict concavity of the canonical action, strict improvement over both comparators, uniqueness up to a.s. equality and both mean-square limits. SUPPLEMENT.md correctly derives multiplier uniqueness, derivative and tangent bounds, and the sharper uniform error estimate by hand. These and the numerical figure are not separate graded targets.

Independent checks matched all nineteen lock maps, both receipts and the reconstructed Combined SHA 1643c501e47300947869f6855d4177974ce20f551abd9cf251849e991626b4a4. Each run recorded four successful commands, 48 staged files, 33 typed examples including the original nine, 33 ordered axiom lists with only propext, Classical.choice, Quot.sound, and rejection of 29 integrity mutations plus sorryAx and forged. Local typed fallback, toolchain and shared dependency cache remain trusted. A checked both runs without a third Lean build.

Both commands from R14 with PYTHONUTF8=1 exited 0, as recorded in A/decision.tsv.

    py -3.12 -B A/checklog.py clean.log decision.tsv
    py -3.12 -B A/checklog.py B/grade.log B/replay.tsv

Parent log e0cc68f3614b6b8cf35ee1fcfb504bf0e3c98194ae10285ba9d3f7407b1bf75e
B log 538825ac35ab8572d2383bb9265538a26f4fc35966c0144a8c0c600184a0bee2

The in-memory registry transformation in publish.py 921f4d104e0749178e5923836c1552685eba8fcda9c8d592250cadd7b8b652c0 passes the corrected counter assertion. It yields 27 KERNEL_VERIFIED, 2 REFUTED and 37 NOT_APPLICABLE, with 26 CLOSED, 39 BLOCKED and C006 alone OPEN. This check did not write registry outputs.
