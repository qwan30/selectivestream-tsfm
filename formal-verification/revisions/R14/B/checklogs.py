from pathlib import Path
import hashlib, re, sys, ast
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):
    return Path(p).read_text(encoding="utf-8-sig").splitlines()
def crlf(lines):
    return ("\r\n".join(lines)+"\r\n").encode()
if not __debug__: raise ValueError("optimized mode")
header=["import Spec.Targets","import Solution.Stability","import Solution","import Mathlib.Analysis.SpecialFunctions.Integrals","import Mathlib.Analysis.Calculus.Deriv.Basic"]
common=["../../extension/Decisions.lean","../v9r27/Steps.lean","../v9r27/StepsProof_R5.lean","../../crossing/Proof.lean","../R6/Full.lean","../R9/Local.lean","../R9/LocalProof.lean","../R10/Risk.lean","../R10/RiskProof.lean"]
dev=header.copy()
for path in common+["../R13/Load.lean","../R13/LoadProof.lean","../R13/LoadAudit.lean"]:
    dev.extend(l for l in read(path) if not l.startswith("import "))
assert crlf(dev)==Path("../R13/dev02.lean").read_bytes()
assert read("../R13/queue02.out")==[sha("../R13/dev02.lean")+" "+sha("../R13/LoadProof.lean")]
for row in read("../R13/decision.tsv"):
    tag,cmd,code,h=row.split("\t")
    assert sha("../R13/"+tag+".log")==h and code==("1" if tag=="dev01" else "0")
print("R13",sha("../R13/dev02.lean"),sha("../R13/LoadProof.lean"))
dev=header.copy()
for path in common+["OptimalProof.lean","OptimalAudit.lean"]:
    dev.extend(l for l in read(path) if not l.startswith("import "))
assert crlf(dev)==Path("dev03.lean").read_bytes()
assert read("dev03.out")==[sha("dev03.lean")+" "+sha("OptimalProof.lean")]
for row in read("decision.tsv"):
    tag,cmd,code,h=row.split("\t")
    assert sha(tag+".log")==h and code==("1" if tag in ["dev01","dev02"] else "0")
print("dev03",sha("dev03.lean"),"runner",sha("runner.py"),"optimal",sha("OptimalProof.lean"))
print("A/prefreeze.md",sha("A/prefreeze.md"))
paths=["../v9r27/"+v+"Audit.lean" for v in ["Steps","Single","Shift"]]+["../../Audit.lean","../../extension/Audit.lean","../../crossing/Audit.lean","../v9r27/FullAudit.lean","../R7/NextAudit.lean","../R8/PairAudit.lean","../R9/LocalAudit.lean","../R10/RiskAudit.lean","../R11/QuantAudit.lean","../R12/OffsetAudit.lean","../R13/LoadAudit.lean","OptimalAudit.lean"]
lines=[l for path in paths for l in read(path)]
imports=[l for l in lines if l.startswith("import ")]
body=[l for l in lines if not l.startswith("import ")]
names=[l.split(" := Proof.")[1] for l in body if l.startswith("example : ")]
assert len(set(imports))==len(imports)==15 and len(set(names))==len(names)==33
for n in names: assert body.count("#print axioms Proof."+n)==1
combined=hashlib.sha256(crlf(imports+body)).hexdigest()
print("Combined.lean",combined,len(imports),"imports",len(names),"exact targets",names)
for log in sys.argv[1:]:
    s=read(log)
    assert len(ast.literal_eval(next(x for x in s if x.startswith("{'lakefile.toml':"))))==48
    assert "combined "+combined in s
    checks=s[s.index("lake env lean Combined.lean")+1:s.index("lake env lean Bad.lean")]
    checks[0]=checks[0].removeprefix("exit 0 ")
    assert [x.split(chr(39))[1][6:] for x in checks if x.startswith(chr(39)+"Proof.")]==names
    for n in names:
        assert checks.count("'Proof."+n+"' depends on axioms: [propext, Classical.choice, Quot.sound]")==1,n
    assert len([x for x in s if x.startswith("exit 0 ")])==4
    assert len(set(x for x in s if x.startswith("REJECT ")))==30
    assert "REJECT sorryAx and forged" in s
    for n,v in [("bad","sorryAx"),("falseClaim","forged")]:
        assert any("'Proof."+n+"' depends on axioms: [" in x and v in x for x in s)
    assert "PASS local type and axiom checks including R14" in s
    print(log,sha(log),"48 files, 4 successful commands, 33 permitted axiom reports, 29 integrity controls, 2 axiom controls")




