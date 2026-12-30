from pathlib import Path
from ast import literal_eval
from hashlib import sha256
import re,sys,json
def sha(p):return sha256(Path(p).read_bytes()).hexdigest()
assert sha("R6_LOCK.json")=="9246e6edefa6b0f8cf13a9041128633b084be8e1de5a265936b10aaa9d187989"
for lock in ['R6_LOCK.json','SPEC_LOCK.json','../v9r27/R5_LOCK.json','../v9r27/SPEC_LOCK.json','../v9r27/PARTIAL_LOCK.json']:
    for f,h in json.loads(Path(lock).read_bytes())['files'].items(): assert sha('../../'+f)==h
p=Path(sys.argv[1])
receipt=Path(sys.argv[2]).read_text().lower()
assert any(sha(p) in l and '\t0\t' in l for l in receipt.splitlines())
s=p.read_text(encoding='utf-8-sig')
assert re.findall(r'^exit (\d+)',s,re.M)==['0']*15
stage=literal_eval(s.splitlines()[4])
old=literal_eval(Path('../v9r27/R5.log').read_text().splitlines()[4])
assert sha('../v9r27/R5.log')=='07526ff8a9ba028b3397b8348f5e35a6cfb7337e5b073d0b751a86d0fc525e90'
assert stage==dict(old,**{'Solution/Full.lean':sha('Full.lean'),'FullAudit.lean':sha('../v9r27/FullAudit.lean')})
expected={'shape','symmRisk','ratio','root','single','shift','c039','branches','full'}|{f'c0{i}' for i in range(26,33)}
good,bad=s.split('lake env lean Bad.lean')
assert not re.search('sorryAx|forged|error:',good)
typed=[n for l in re.findall(r'^TYPED (.+)',good,re.M) for n in literal_eval(l)]
assert set(typed)==expected and len(typed)==16
decl=re.findall(r"'Proof\.(\w+)' depends on axioms: \[([^\]]+)\]",good)
assert {n for n,_ in decl}==expected
assert all(a=='propext, Classical.choice, Quot.sound' for _,a in decl)
assert set(re.findall('^REJECT (.+)',good,re.M))=={'FullAudit.lean','Solution/Full.lean','Spec/Steps.lean','Spec/Single.lean','Spec/Crossing.lean','ShiftAudit.lean'}
assert 'sorryAx' in bad and 'forged' in bad and 'REJECT sorryAx and forged' in bad
assert s.strip().endswith('PASS local type and axiom checks including full C005')
print(p,sha(p),len(stage),'staged',len(typed),'typed',len(decl),'axiom records', 'controls 6+2')
