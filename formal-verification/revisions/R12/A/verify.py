from pathlib import Path
from hashlib import sha256
import json,ast
def sha(f): return sha256(Path(f).read_bytes()).hexdigest()
assert sha('R12_LOCK.json')=='f9168c7f6bef138048d16da9d548a1909d22ea7049a442e63197f177b641f6ca'
assert sha('SPEC_LOCK.json')=='77969c7caa6a12a50e83db5830cd7730e8ac29a86c87157b2de65405b3f5522a'
locked={}
for name in ['R12_LOCK.json','SPEC_LOCK.json','../R11/R11_LOCK.json','../R11/SPEC_LOCK.json','../R10/R10_LOCK.json','../R10/SPEC_LOCK.json','../R9/R9_LOCK.json','../R9/SPEC_LOCK.json','../R8/R8_LOCK.json','../R8/SPEC_LOCK.json','../R7/SPEC_LOCK.json','../R6/R6_LOCK.json','../R6/SPEC_LOCK.json','../v9r27/R5_LOCK.json','../v9r27/SPEC_LOCK.json','../v9r27/PARTIAL_LOCK.json']:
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
mods=['../v9r27/StepsAudit','../v9r27/SingleAudit','../v9r27/ShiftAudit','../../Audit','../../extension/Audit','../../crossing/Audit','../v9r27/FullAudit','../R7/NextAudit','../R8/PairAudit','../R9/LocalAudit','../R10/RiskAudit','../R11/QuantAudit','OffsetAudit']
imports=[]
bodies=[]
for f in mods:
    assert sha(f+'.lean') in locked.values()
    for line in Path(f+'.lean').read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('import '): imports.append(line)
        else:bodies.append(line)
assert len(imports)==13
names=[s.partition(':= Proof.')[2] for s in bodies if s.startswith('example ')]
queries=[s.split('Proof.')[1] for s in bodies if s.startswith('#print axioms')]
assert sorted(names)==sorted(queries) and len(set(names))==len(names)==30
assert 'example : GaussianCost.C056 := Proof.gaussianCost' in bodies
expected=b''.join((line+'\r\n').encode() for line in imports+bodies)
print('Combined.lean windows bytes',len(expected),sha256(expected).hexdigest())
print('declarations',names)
assert names==queries
assert [line for line in bodies if line.startswith('example ')][-7:-2]==['example : '+s for s in ['Posterior.C004 := Proof.posterior','Posterior.C063 := Proof.constrained','Posterior.C042 := Proof.endpoints','Decisions.C003 := Proof.clipped','Posterior.capped := Proof.capped']]
assert 'example : Decisions.C015 := Proof.quant' in bodies
assert 'example : Offset.C044 := Proof.gaussianOffset' in bodies
parts=['import Mathlib.Probability.Distributions.Gaussian','import Mathlib.Probability.Moments.MGFAnalytic']
for f in ['Offset.lean','OffsetProof.lean','OffsetAudit.lean']:
    parts.extend(line for line in Path(f).read_text(encoding='utf-8-sig').splitlines() if not line.startswith('import '))
assert sha('dev03.lean')==sha256(('\r\n'.join(parts)+'\r\n').encode()).hexdigest()
for row in Path('decision.tsv').read_text().splitlines():
    tag,cmd,status,digest=row.split('\t')
    if tag in ('freeze','dev01','dev02','dev03','mgf','prooflock'):
        assert sha(tag+'.log')==digest and status==('1' if tag in ('dev01','dev02') else '0')
print('dev03 source matches locked proof',sha('dev03.lean'))
print('runner',sha('runner.py'))


