from pathlib import Path
from hashlib import sha256
import json
base=Path('revisions/v9r27')
def match(f,want):
    d=sha256(Path(f).read_bytes()).hexdigest()
    if d!=want: raise ValueError(f)
    print(d,f)
match(base/'B/B0.md','2181fd37ad5513fbf00c0b4c7e0d28de32aa6b379c39f6e9f7c440c341176f5d')
match(base/'R5_LOCK.json','ef084800007a33a99836e4dd01e3317147de03871f23dd8d54d232c304db5103')
for name in ['R5_LOCK.json','SPEC_LOCK.json','PARTIAL_LOCK.json']:
    for path,digest in json.loads((base/name).read_bytes())['files'].items(): match(path,digest)
