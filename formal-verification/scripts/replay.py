import hashlib
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

import fitz
import matplotlib
import numpy
import scipy
from replay_snapshot_policy import is_derived_review_artifact
root = Path(__file__).resolve().parents[1]
ev = root/'evidence'
release = root.parent/'release'
src = release/'first-return-v9'
skill = Path.home()/'.codex/plugins/marketplaces/ecc/skills/wf-research'
os.environ.update(OPENBLAS_NUM_THREADS='1', PYTHONUTF8='1', PYTHONDONTWRITEBYTECODE='1', SOURCE_DATE_EPOCH='1797292800')
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot():
    files = [*src.rglob('*'), *release.glob('*v9*.zip')]
    return {
        p.relative_to(release).as_posix(): sha(p)
        for p in files
        if p.is_file()
        and '__pycache__' not in p.parts
        and not is_derived_review_artifact(p.relative_to(release).as_posix())
    }
def run(folder,*args):
    proc = subprocess.run([sys.executable,*args],cwd=folder,capture_output=True)
    name=folder.name+'-'+Path(args[0]).stem
    (ev/(name+'.log')).write_bytes(f'{args} exit={proc.returncode}\nstdout\n'.encode()+proc.stdout+b'\nstderr\n'+proc.stderr)
    print(name,proc.returncode,flush=True)
    proc.check_returncode()
def check(flag,label):
    print(label,flag,flush=True)
    if not flag:
        raise ValueError(label)


if not __debug__ or os.getenv('PYTHONOPTIMIZE'):
    raise SystemExit('assertions required')
saved=ev/'inputs.json'
if not saved.exists():
    saved.write_text(json.dumps(snapshot(),indent=2))
expected={
    key: value
    for key, value in json.loads(saved.read_bytes()).items()
    if not is_derived_review_artifact(key)
}
check(snapshot()==expected,'input hashes')
print(sys.version,numpy.__version__,scipy.__version__,matplotlib.__version__,fitz.VersionBind)
print(subprocess.check_output(['git','rev-parse','HEAD'],cwd=root).decode())
with fitz.open(src/'paper/manuscript.pdf') as doc:
    pages=[p.get_text() for p in doc]
    (ev/'pdf.txt').write_text('\n'.join(f'PAGE {i+1}\n{s}' for i,s in enumerate(pages)),encoding='utf8')
    print(len(pages),[i+1 for i,s in enumerate(pages) if '??' in s])
with tempfile.TemporaryDirectory() as tmp:
    p=Path(tmp)/'tmlr'
    with zipfile.ZipFile(release/'selectivestream-first-return-v9-tmlr.zip') as z:
        check(z.testzip() is None,'archive CRC')
        z.extractall(p)
    for rel in ['trial','study','analysis','paper']:
        for f in (src/rel).rglob('*'):
            if f.is_file() and '__pycache__' not in f.parts:
                peer=p/f.relative_to(src)
                if peer.exists() and sha(f)!=sha(peer):
                    raise ValueError(str(peer))
                if not peer.exists():
                    print('loose-only',f.name)
    for k,v in json.loads((p/'analysis-audit.json').read_bytes())['evidence_files'].items():
        if sha(p/k)!=v:
            raise ValueError(k)
    for folder in ['trial','study']:
        run(p/folder,skill/'verify_freeze.py','freeze.json','review.json')
    run(p,skill/'verify_analysis.py','analysis-audit.json','--require-sections','all')
    for folder in ['trial','study']:
        run(p/folder,'audit.py')
    for folder in ['trial','study']:
        run(p/folder,'run.py','replay')
    for script in ['population','decisions','optimal_rule','check','adaptation','figure','figure_optimal']:
        run(p/'analysis',script+'.py')
    run(p/'study','figure_sensitivity.py')
    for f in [*(src/'analysis').glob('*.json'),*(src/'paper').glob('*.pdf')]:
        if f.name!='manuscript.pdf':
            check(sha(f)==sha(p/f.relative_to(src)),f.name)
check(snapshot()==expected,'original files unchanged')
