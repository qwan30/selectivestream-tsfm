# R23 Lean status

Measured command: `lake env lean Audit.lean`

Exit code: `0`.

The command reported `C026` through `C032` with permitted axioms `propext`, `Classical.choice`, and `Quot.sound`. This is a local formal-audit result for those declarations. It does not close the original C006 row, prove the seven unproved obligations described in the handoff, or establish whole-paper validity.

| Item | Status | Evidence | Scope |
| --- | --- | --- | --- |
| C026–C032 | KERNEL_VERIFIED | `CHECKPOINTS/formal-audit-output.txt` | declarations checked by `Audit.lean` |
| Corrected C006 | KERNEL_VERIFIED | R18 handoff state | corrected local-density theorem only |
| Original C006 | OPEN | R22 handoff | omitted atom term remains unresolved |
| C033, C035 | REFUTED | R22 handoff | unrestricted reading |
| Seven unproved obligations | OPEN | R22 handoff / no new proof artifact | no claim widening |
