from pathlib import Path
import hashlib, re, sys, ast
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):
    return Path(p).read_text(encoding="utf-8-sig").splitlines()
def crlf(lines):
    return ("\r\n".join(lines)+"\r\n").encode()
if not __debug__: raise ValueError("optimized mode")
dev=["import Mathlib.Probability.Distributions.Gaussian","import Mathlib.Probability.Moments.MGFAnalytic"]
for path in ("Offset.lean","OffsetProof.lean","OffsetAudit.lean"):
    dev.extend(l for l in read(path) if not l.startswith("import "))
assert crlf(dev)==Path("dev03.lean").read_bytes()
assert read("queue03.out")==[sha("dev03.lean")+" "+sha("OffsetProof.lean")]
for row in read("decision.tsv"):
    tag,cmd,code,h=row.split("\t")
    assert sha(tag+".log")==h and code==("1" if tag in ["dev01","dev02"] else "0")
print("dev03",sha("dev03.lean"),"runner",sha("runner.py"),"offset",sha("OffsetProof.lean"))
print("A/prefreeze.md",sha("A/prefreeze.md"))
paths=["../v9r27/"+v+"Audit.lean" for v in ["Steps","Single","Shift"]]+["../../Audit.lean","../../extension/Audit.lean","../../crossing/Audit.lean","../v9r27/FullAudit.lean","../R7/NextAudit.lean","../R8/PairAudit.lean","../R9/LocalAudit.lean","../R10/RiskAudit.lean","../R11/QuantAudit.lean","OffsetAudit.lean"]
lines=[l for path in paths for l in read(path)]
imports=[l for l in lines if l.startswith("import ")]
body=[l for l in lines if not l.startswith("import ")]
names=[l.split(" := Proof.")[1] for l in body if l.startswith("example : ")]
assert len(set(imports))==len(imports)==13 and len(set(names))==len(names)==30
for n in names: assert body.count("#print axioms Proof."+n)==1
combined=hashlib.sha256(crlf(imports+body)).hexdigest()
print("Combined.lean",combined,len(imports),"imports",len(names),"exact targets",names)
for log in sys.argv[1:]:
    s=read(log)
    assert len(ast.literal_eval(next(x for x in s if x.startswith("{'lakefile.toml':"))))==43
    assert "combined "+combined in s
    checks=s[s.index("lake env lean Combined.lean")+1:s.index("lake env lean Bad.lean")]
    checks[0]=checks[0].removeprefix("exit 0 ")
    assert [x.split(chr(39))[1][6:] for x in checks if x.startswith(chr(39)+"Proof.")]==names
    for n in names:
        assert checks.count("'Proof."+n+"' depends on axioms: [propext, Classical.choice, Quot.sound]")==1,n
    assert len([x for x in s if x.startswith("exit 0 ")])==4
    assert len(set(x for x in s if x.startswith("REJECT ")))==25
    assert "REJECT sorryAx and forged" in s
    for n,v in [("bad","sorryAx"),("falseClaim","forged")]:
        assert any("'Proof."+n+"' depends on axioms: [" in x and v in x for x in s)
    assert "PASS local type and axiom checks including R12" in s
    print(log,sha(log),"43 files, 4 successful commands, 30 permitted axiom reports, 24 integrity controls, 2 axiom controls")



