from pathlib import Path
from hashlib import sha256
import json,ast
def sha(f): return sha256(Path(f).read_bytes()).hexdigest()
assert sha('R11_LOCK.json')=='f8e2c4de2d920691ea076158186ba009b847cf4c1fcd13d55fc7ca74906595b5'
assert sha('SPEC_LOCK.json')=='ff1274eeb776dfccd9e9b8f8fad426816971cc8836010edc24cbb6e22bc0bda6'
locked={}
for name in ['R11_LOCK.json','SPEC_LOCK.json','../R10/R10_LOCK.json','../R10/SPEC_LOCK.json','../R9/R9_LOCK.json','../R9/SPEC_LOCK.json','../R8/R8_LOCK.json','../R8/SPEC_LOCK.json','../R7/SPEC_LOCK.json','../R6/R6_LOCK.json','../R6/SPEC_LOCK.json','../v9r27/R5_LOCK.json','../v9r27/SPEC_LOCK.json','../v9r27/PARTIAL_LOCK.json']:
    d=json.loads(Path(name).read_bytes())['files']
    for f,h in d.items():assert sha('../../'+f)==h,f
    locked.update(d)
    print(name,len(d),sha(name))
for rev in ['../R6','../v9r27']:
    rows=Path(rev,'SHA256SUMS.txt').read_text().splitlines()
    for row in rows:
        h,k=row.split('  ',1)
        assert sha(Path(rev,k))==h,k
    print(rev,len(rows),'prior checks')
for f in ['grade.py','runner.py']:ast.parse(Path(f).read_bytes())
mods=['../v9r27/StepsAudit','../v9r27/SingleAudit','../v9r27/ShiftAudit','../../Audit','../../extension/Audit','../../crossing/Audit','../v9r27/FullAudit','../R7/NextAudit','../R8/PairAudit','../R9/LocalAudit','../R10/RiskAudit','QuantAudit']
imports=[]
bodies=[]
for f in mods:
    assert sha(f+'.lean') in locked.values()
    for line in Path(f+'.lean').read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('import '): imports.append(line)
        else:bodies.append(line)
assert len(imports)==12
names=[s.partition(':= Proof.')[2] for s in bodies if s.startswith('example ')]
queries=[s.split('Proof.')[1] for s in bodies if s.startswith('#print axioms')]
assert sorted(names)==sorted(queries) and len(set(names))==len(names)==29
assert 'example : GaussianCost.C056 := Proof.gaussianCost' in bodies
expected=b''.join((line+'\r\n').encode() for line in imports+bodies)
print('Combined.lean windows bytes',len(expected),sha256(expected).hexdigest())
print('declarations',names)
assert names==queries
assert [line for line in bodies if line.startswith('example ')][-6:-1]==['example : '+s for s in ['Posterior.C004 := Proof.posterior','Posterior.C063 := Proof.constrained','Posterior.C042 := Proof.endpoints','Decisions.C003 := Proof.clipped','Posterior.capped := Proof.capped']]
assert 'example : Decisions.C015 := Proof.quant' in bodies
parts=['import Spec.Targets','import Solution.Stability','import Solution','import Mathlib.Analysis.SpecialFunctions.Integrals','import Mathlib.Analysis.Calculus.Deriv.Basic']
for f in ['../../extension/Decisions.lean','../R7/Next.lean','../v9r27/Steps.lean','../v9r27/StepsProof_R5.lean','../../crossing/Proof.lean','../R6/Full.lean','../R7/NextProof.lean','../R8/Pair.lean','../R8/PairProof.lean','QuantProof.lean','QuantAudit.lean']:
    parts.extend(line for line in Path(f).read_text(encoding='utf-8-sig').splitlines() if not line.startswith('import '))
assert sha('dev02.lean')==sha256(('\r\n'.join(parts)+'\r\n').encode()).hexdigest()
for row in Path('decision.tsv').read_text().splitlines():
    tag,cmd,status,digest=row.split('\t')
    if tag in ('freeze','dev01','dev02','prooflock'):
        assert sha(tag+'.log')==digest and status==('1' if tag=='dev01' else '0')
print('dev02 source matches locked proof',sha('dev02.lean'))
print('runner',sha('runner.py'))

