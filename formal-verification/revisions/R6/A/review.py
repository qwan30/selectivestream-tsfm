from pathlib import Path
import hashlib,json,ast
def hashbytes(b): return hashlib.sha256(b).hexdigest()
def sha(f):return hashbytes(Path(f).read_bytes())
assert sha('R6_LOCK.json')=='9246e6edefa6b0f8cf13a9041128633b084be8e1de5a265936b10aaa9d187989'
for name in ['R6_LOCK.json','SPEC_LOCK.json','../v9r27/R5_LOCK.json','../v9r27/PARTIAL_LOCK.json','../v9r27/SPEC_LOCK.json']:
    data=json.loads(Path(name).read_bytes())['files']
    for f,h in data.items():assert sha('../../'+f)==h,f
    print(name,len(data),sha(name))
s=Path('Full.lean').read_bytes()
print('prefix',hashbytes(s.split(b'lemma totalNeg')[0].rstrip()))
for f in ['grade.py','execute.py','check.py']:
    ast.parse(Path(f).read_bytes())
    print(f,sha(f))
print('proof',hashbytes(s))
print('d05 contains theorem',s.decode().split('theorem full :')[1].strip() in Path('d05.lean').read_text())
