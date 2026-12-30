from pathlib import Path
from hashlib import sha256
import json,ast
def sha(f): return sha256(Path(f).read_bytes()).hexdigest()
assert sha('R9_LOCK.json')=='1cba9b56293256937343f253e02815aad1a83ba44e5659d0e015a5e0b66b6b5c'
assert sha('SPEC_LOCK.json')=='2e3a3fc2277e0e77ee49584ff2559de8de29635ba9d93027a1f9b1ee5b949e38'
locked={}
for name in ['R9_LOCK.json','SPEC_LOCK.json','../R8/R8_LOCK.json','../R8/SPEC_LOCK.json','../R7/SPEC_LOCK.json','../R6/R6_LOCK.json','../R6/SPEC_LOCK.json','../v9r27/R5_LOCK.json','../v9r27/SPEC_LOCK.json','../v9r27/PARTIAL_LOCK.json']:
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
mods=['../v9r27/StepsAudit','../v9r27/SingleAudit','../v9r27/ShiftAudit','../../Audit','../../extension/Audit','../../crossing/Audit','../v9r27/FullAudit','../R7/NextAudit','../R8/PairAudit','LocalAudit']
imports=[]
bodies=[]
for f in mods:
    assert sha(f+'.lean') in locked.values()
    for line in Path(f+'.lean').read_text(encoding='utf-8-sig').splitlines():
        if line.startswith('import '): imports.append(line)
        else:bodies.append(line)
assert len(imports)==10
names=[s.partition(':= Proof.')[2] for s in bodies if s.startswith('example ')]
queries=[s.split('Proof.')[1] for s in bodies if s.startswith('#print axioms')]
assert sorted(names)==sorted(queries) and len(set(names))==len(names)==23
assert 'example : GaussianCost.C056 := Proof.gaussianCost' in bodies
expected=b''.join((line+'\r\n').encode() for line in imports+bodies)
print('Combined.lean windows bytes',len(expected),sha256(expected).hexdigest())
print('declarations',names)
