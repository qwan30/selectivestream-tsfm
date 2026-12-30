# C006 corrected specification, R15

The original wording remains unchanged and is marked `AMBIGUOUS_SPEC`.

The proposed replacement is a symmetric probability law U with finite first absolute moment. Its restriction to `(0,6)` has a measurable density `f` that is strictly positive and antitone. Atoms at `0`, `+6`, `-6`, and mass outside `[-6,6]` are allowed. The global-density reading is a separate specialization.

Let `p = P(U=0)`. For `0 < d < 6`,

    phi(d) = E[(d-|U|)_+] = p*d + 2*∫₀ᵈ (d-u) f(u) du.

For `0 < v < 36`, with `g(v)=phi(sqrt v)`,

    g'(v) = p/(2*sqrt v) + (1/sqrt v)*∫₀^(sqrt v) f(u) du.

The first term is required whenever an atom at zero is permitted. At `v=36`, use the left derivative. No derivative at `v=0` is asserted.

The typed R13 proof establishes the reversal theorem for both this local reading and the original global-density reading. The source text remains open until the author selects one reading and adopts the corrected derivative formula.
