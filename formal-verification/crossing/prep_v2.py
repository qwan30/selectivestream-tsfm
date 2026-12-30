from pathlib import Path
import json,hashlib
src=Path('extension/check.py').read_text(encoding='utf8')
src=src.replace("root/'extension/SPEC_LOCK.json'","root/'crossing/LOCK_V2.json'").replace("root/'extension/Proof.lean'","root/'crossing/Proof.lean'")
src=src.replace("Proof.c039","Proof.branches").replace('Extension.Stability','Candidate.C005Branches').replace('PASS C039','PASS C005Branches')
src=src.replace("aliases={'extension/Spec.lean'", "aliases={'crossing/Targets.lean':'Spec/Targets.lean','crossing/Audit.lean':'BranchesAudit.lean','extension/Crossing.lean':'Spec/Crossing.lean','crossing/Proof.lean':'Solution/Branches.lean','extension/Spec.lean'")
src=src.replace("run(p,'lake','env','lean','StabilityAudit.lean')","run(p,'lake','env','lean','BranchesAudit.lean')").replace("run(p,'lake','build','Solution.Stability')","run(p,'lake','build','Solution.Branches')")
src=src.replace("list(aliases.items())[:2]","list(aliases.items())[:3]").replace(".replace('c ≤ 6','c ≤ 5')",".replace('a < 1','a ≤ 1').replace('0 < x ∧ x < y','0 ≤ x ∧ x < y')").replace('import Spec.Stability','import Spec.Targets')
src=src.replace("p/'Bad.lean').write_text('import Spec.Targets", "p/'Bad.lean').write_text('import Spec.Targets")
Path('crossing/check_v2.py').write_text(src,encoding='utf8')
m=json.loads(Path('extension/SPEC_LOCK.json').read_bytes())
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
m['parent']=sha('extension/SPEC_LOCK.json')
m['version']='C005Branches-v2'
m['claims']={'C005Branches':['Candidate.C005Branches','Proof.branches']}
m['files'].update({p:sha(p) for p in ['extension/SPEC_LOCK.json','extension/Proof.lean','extension/Crossing.lean','crossing/Audit.lean','crossing/Targets.lean','crossing/check_v2.py']})
with open('crossing/LOCK_V2.json','x') as f:json.dump(m,f,indent=2)
print(sha('crossing/LOCK_V2.json'))

