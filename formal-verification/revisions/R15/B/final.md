# R15 B final review, C006 corrected specification

ACCEPT the corrected local and global C006 specifications as typed variants only. The original crossing.tex wording remains AMBIGUOUS_SPEC and stays OPEN until the author selects a density reading.

The local restriction to (0,6) excludes singular mass in that open interval while allowing atoms at 0, +6, -6 and symmetric mass outside. For 0<d<6, symmetry gives phi(d)=E[(d-|U|)_+]. The p term and the displayed derivative of g(v)=phi(sqrt(v)) are correct, with a left derivative at v=36 and no derivative claim at v=0.

Independent regression command `py -3.12 -P -B c006_regression.py` exited 0 and printed `PASS corrected C006 atom and global regression`.

The atom witness p=1/2 with a uniform continuous component q=1/2 gives g(v)=sqrt(v)/2+v/24 and g'(1)=7/24. The old formula gives 1/24. The endpoint witness p=1/2, q=1/4 uniform and remaining mass split at +6 and -6 gives g(v)=sqrt(v)/2+v/48 for 0<v<36. The global specialization p=0,q=1 also passes.

Hashes

C006_CORRECTED_SPEC.md D209BFCA2B0642EECB13168AFABAC2676C515F3FC1BA4CADF46CB2587351C158
c006_regression.py FAB1BAE760C313F0A686AE436F50F3CBA793EC05ED8D7DD198E04C521C5680BA
A/source.md 10EF32B80B8255825463E0D1EEB38CE97C01E5C79E55931E2896B90E6F1FA2C2
crossing.tex 3C3929EBA6484820C6E4D50A60DE8211B0AA50AA4724AFA21CB503B954CBC617
