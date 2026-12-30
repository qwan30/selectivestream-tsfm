from pathlib import Path
import hashlib,json,subprocess
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
files=['Spec/Claims.lean','Audit.lean','Challenge.lean','lean-toolchain','lakefile.toml','lake-manifest.json','scripts/check.py','evidence/protocol.txt','evidence/inputs.json']
names='TwoPoint Regret StabilityPoint HalfCap Anchor UniformAlgebra Weight'.split()
lock=dict(version=1,mode='frozen Prop fallback',permitted=['propext','Classical.choice','Quot.sound'],
    files={p:sha(p) for p in files},claims={f'C{i:03}':['Paper.'+n,f'Proof.c{i:03}'] for i,n in enumerate(names,26)})
with open('SPEC_LOCK.json','x') as f: json.dump(lock,f,indent=2)
print(sha('SPEC_LOCK.json'))
