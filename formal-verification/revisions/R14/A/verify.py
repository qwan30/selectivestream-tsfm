from pathlib import Path
from hashlib import sha256
import json,ast
def sha(f): return sha256(Path(f).read_bytes()).hexdigest()
assert sha('R14_LOCK.json')=='1e8f9b8970c876d53f4431540062d42801840aad4dea15346c76065948596db7'
assert sha('SPEC_LOCK.json')=='2bed0884aa261c81f854da6bc53aed1c46d6b47ac4cb52b8b4a4c7b68febb92a'
locked={}
for name in ['R14_LOCK.json','SPEC_LOCK.json','../R13/SPEC_LOCK.json','../R12/R12_LOCK.json','../R12/SPEC_LOCK.json','../R11/R11_LOCK.json','../R11/SPEC_LOCK.json','../R10/R10_LOCK.json','../R10/SPEC_LOCK.json','../R9/R9_LOCK.json','../R9/SPEC_LOCK.json','../R8/R8_LOCK.json','../R8/SPEC_LOCK.json','../R7/SPEC_LOCK.json','../R6/R6_LOCK.json','../R6/SPEC_LOCK.json','../v9r27/R5_LOCK.json','../v9r27/SPEC_LOCK.json','../v9r27/PARTIAL_LOCK.json']:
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
mods=['../v9r27/StepsAudit','../v9r27/SingleAudit','../v9r27/ShiftAudit','../../Audit','../../extension/Audit','../../crossing/Audit','../v9r27/FullAudit','../R7/NextAudit','../R8/PairAudit','../R9/LocalAudit','../R10/RiskAudit','../R11/QuantAudit','../R12/OffsetAudit','../R13/LoadAudit','OptimalAudit']
imports=[]
bodies=[]
for f in mods:
    assert sha(f+'.lean') in locked.values()
    for line in Path(f+'.lean').read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('import '): imports.append(line)
        else:bodies.append(line)
assert len(imports)==15
names=[s.partition(':= Proof.')[2] for s in bodies if s.startswith('example ')]
queries=[s.split('Proof.')[1] for s in bodies if s.startswith('#print axioms')]
assert sorted(names)==sorted(queries) and len(set(names))==len(names)==33
assert 'example : GaussianCost.C056 := Proof.gaussianCost' in bodies
expected=b''.join((line+'\r\n').encode() for line in imports+bodies)
print('Combined.lean windows bytes',len(expected),sha256(expected).hexdigest())
print('declarations',names)
assert names==queries
assert [line for line in bodies if line.startswith('example ')][-10:-5]==['example : '+s for s in ['Posterior.C004 := Proof.posterior','Posterior.C063 := Proof.constrained','Posterior.C042 := Proof.endpoints','Decisions.C003 := Proof.clipped','Posterior.capped := Proof.capped']]
assert 'example : Decisions.C015 := Proof.quant' in bodies
assert 'example : Offset.C044 := Proof.gaussianOffset' in bodies
assert [line for line in bodies if line.startswith('example ')][-3:]==['example : LocalLoad.localLoad := Proof.unimodal','example : Candidate.C006 := Proof.globalLoad','example : Candidate.C007 := Proof.optimum']
common=['../../extension/Decisions','../v9r27/Steps','../v9r27/StepsProof_R5','../../crossing/Proof','../R6/Full','../R9/Local','../R9/LocalProof','../R10/Risk','../R10/RiskProof']
for rev,extra,dev in [('../R13',['../R13/Load','../R13/LoadProof','../R13/LoadAudit'],'dev02'),('.', ['OptimalProof','OptimalAudit'],'dev03')]:
    parts=['import Spec.Targets','import Solution.Stability','import Solution','import Mathlib.Analysis.SpecialFunctions.Integrals','import Mathlib.Analysis.Calculus.Deriv.Basic']
    for f in common+extra:
        parts.extend(line for line in Path(f+'.lean').read_text(encoding='utf-8-sig').splitlines() if not line.startswith('import '))
    assert sha(Path(rev,dev+'.lean'))==sha256(('\r\n'.join(parts)+'\r\n').encode()).hexdigest()
    for row in Path(rev,'decision.tsv').read_text().splitlines():
        tag,cmd,status,digest=row.split('\t')
        if tag in ('freeze','dev01','dev02','dev03','prooflock'):
            assert sha(Path(rev,tag+'.log'))==digest and status==('1' if tag.startswith('dev') and tag!=dev else '0')
    print(rev,dev,'source matches locked proof',sha(Path(rev,dev+'.lean')))
