# B final independent review R10

ACCEPT C003 C004 C042 C063 000b9450903892d5d5bb4f14b4d7d868715180562b8f0d5535512318739b5282

SPEC_LOCK.json 4a21b8b7ae0f1a202e9fe33cf545c45e2e4f2f58ce8c893c1a8fdbf067bc02de
RiskProof.lean fb3b0f705dcb3cea49590281115d7d6895f7b1fd5eb65ddf05d84949d540e536
Combined.lean 07313d5903374abb84a6a589020488c1636a6a3ca48271aaf5dd7d0723a951df
clean.log 6cfb4bbbb241a077b68db9f3c89e731df0874f852b29181483f5ffaab24e6929
B/grade.log 76fcbeb70e5eb38021814e7d15fbd5f41d53f17de7390932aa7cdb4b15022cd5

Independent clean replay on a separate snapshot after the main receipt verified successful exit and digest. B/replay.tsv shows 347 pre/post inputs and grader exit 0. Both logs have four successful commands, 38 staged inputs, 11 audit imports reconstructed independently, 28 exact declarations in order with only propext, Classical.choice and Quot.sound, 19 integrity rejections plus rejection of sorryAx and forged. The first private log parser reported "AssertionError: shape" because the grader prefixes the first line with "exit 0 ". The corrected parser checks that prefix, order and multiplicity in the unmodified logs. See B/logchecks.tsv and B/logcheck2.log. No comparator coverage. Local typed fallback trusts toolchain, grader and dependency cache. Development and accidental attempts receive no acceptance credit.

ACCEPT A/locked.md and its scope, as detailed in B/static.md. C003 requires clipped and capped, C042 requires endpoints and clipped, C004 uses posterior including separate slopes at atoms, C063 uses constrained conditional on supplied continuous laws, a common nonnegative multiplier and a binding budget. No numeric multiplier or kernel construction certified. Five distinct new declarations give four additional claim rows, hence 23 through this revision.
