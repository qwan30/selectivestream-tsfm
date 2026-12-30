from pathlib import Path
import hashlib
import json
import zipfile
from replay_snapshot_policy import is_derived_review_artifact
root=Path(__file__).resolve().parents[2]
src=root/'release/first-return-v9'
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def verify(base,m):
    locked={k:h for k,h in m.items() if not is_derived_review_artifact(k)}
    errors=[k for k,h in locked.items() if not (base/k).is_file() or sha(base/k)!=h]
    print(len(locked),'digests, deviations',errors)
    if errors:
        raise ValueError(errors)
verify(root/'release',json.loads((root/'formal-verification/evidence/inputs.json').read_bytes()))
verify(root,{k:v['sha256'] for k,v in json.loads((src/'v8-baseline-snapshot.json').read_bytes()).items()})
with zipfile.ZipFile(src.parent/'selectivestream-first-return-v9-overleaf.zip') as z:
    for f in (src/'paper').glob('*.tex'):
        if f.read_bytes()!=z.read(f.name):
            raise ValueError(f)
    print('All TeX sources match Overleaf ZIP')
