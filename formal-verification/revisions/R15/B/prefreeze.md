# R15 B prefreeze review, C006

ACCEPT the corrected mathematical scope and derivative formula in C006_CORRECTED_SPEC.md. The local restriction to (0,6) excludes singular mass in the open interval while allowing atoms at 0, ?6 and symmetric mass outside. For d in (0,6), symmetry gives phi(d)=E[(d-|U|)_+], and the displayed p term and g'(v) term are correct. Endpoint atoms contribute zero through d=6. The global-density reading is a separate specialization. The source sentence remains AMBIGUOUS_SPEC and must stay open until the author chooses a reading.

A counterexample to the old derivative is the exact law with p=1/2 at zero and q=1/2 uniform on [-6,6]. It gives g(v)=sqrt(v)/2+v/24 and g'(1)=7/24, while the old formula gives 1/24. The endpoint witness p=1/2, q=1/4 uniform and remaining mass split at ?6 gives g(v)=sqrt(v)/2+v/48 for 0<v<36. These match the intended regression checks.

BLOCKER before freeze. The checked c006_regression.py is syntactically invalid. It contains a literal backtick-n sequence before `def check_atom_uniform`, shown by Python 3.12 as `SyntaxError: unexpected character after line continuation character` at line 7. The recorded command was `py -3.12 -P -B c006_regression.py`, exit code 1. The file must be corrected and rerun before a PASS verdict. I did not alter it.

Hashes

C006_CORRECTED_SPEC.md D209BFCA2B0642EECB13168AFABAC2676C515F3FC1BA4CADF46CB2587351C158
c006_regression.py 21708F908BE180525DBA2142A7045873AB8AADF15A0D91399B15B367482FE4DB
A/source.md 10EF32B80B825582DBB2142A7045873AB8AADF15A0D91399B15B367482FE4DB
crossing.tex 3C3929EBA6484820C6E4D50A60DE8211B0AA50AA4724AFA21CB503B954CBC617
