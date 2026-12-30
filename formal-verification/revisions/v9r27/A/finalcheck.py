import ast,json,re,hashlib
from pathlib import Path
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert sha("R5.log")=="07526ff8a9ba028b3397b8348f5e35a6cfb7337e5b073d0b751a86d0fc525e90"
assert sha('R5_LOCK.json')=='ef084800007a33a99836e4dd01e3317147de03871f23dd8d54d232c304db5103'
locked=set()
for f in ['R5_LOCK.json','PARTIAL_LOCK.json','SPEC_LOCK.json']:
    for p,h in json.loads(Path(f).read_bytes())['files'].items():
        assert sha(Path('../..')/p)==h,p
        locked.add(h)
log=Path('R5.log').read_text()
dig=ast.literal_eval(log.splitlines()[4])
assert set(dig.values())<=locked
assert re.findall(r'^exit (\d+)',log,re.M)==['0']*13
expected={'shape','symmRisk','ratio','root','single','shift','c039','branches'}|{f'c0{i}' for i in range(26,33)}
good=log.split('lake env lean Bad.lean')[0]
typed=[n for l in re.findall(r'^TYPED (.+)',good,re.M) for n in ast.literal_eval(l)]
assert set(typed)==expected and len(typed)==15
decl=re.findall(r"'Proof\.(\w+)' depends on axioms: \[([^\]]+)\]",good)
assert {n for n,_ in decl}==expected
assert all(a=='propext, Classical.choice, Quot.sound' for _,a in decl)
assert "sorryAx" not in good and "forged" not in good
assert log.count('REJECT ')==5 and 'REJECT sorryAx and forged' in log
assert log.strip().endswith('PASS local type and axiom checks only, no C005')
print('LOCKED inputs',len(dig),'typed',sorted(expected))
print('field matches',Path('field.log').read_text().count('match True'))
