from pathlib import Path
import hashlib,json,sys,shutil,subprocess,tempfile
B=Path(__file__).resolve().parent
F=B.parents[2]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
files={'revisions/R6/SPEC_LOCK.json':'58d5ccffc11cf2b9eccf83b80251b7c2df60079d7c6326475e69256e3b5349de','CLAIM_TRACEABILITY.csv':'68cbbf272648325e6a2607adc760b78771fbfaa49a770de566694a6f46150c71'}
def add(k,h):
    if Path(k).is_absolute() or '..' in Path(k).parts or files.setdefault(k,h)!=h: raise ValueError(k)
def check(base):
    for k,h in files.items():
        if sha(base/k)!=h: raise ValueError(k)
R='revisions/v9r27/'
for name in ['revisions/R6/SPEC_LOCK.json',R+'R5_LOCK.json',R+'PARTIAL_LOCK.json',R+'SPEC_LOCK.json']:
    check(F)
    for k,h in json.loads((F/name).read_bytes())['files'].items(): add(k,h)
for line in (F/R/'SHA256SUMS.txt').read_text().splitlines():
    h,k=line.split('  ',1)
    add(R+k,h)
for arg in sys.argv[1:]:
    if arg!='--stage':
        k,h=arg.rsplit('=',1)
        add(k,h)
check(F)
print('verified',len(files),'files')
if '--stage' in sys.argv:
    dest=Path(tempfile.mkdtemp(prefix='R6B-'))
    work=dest/'f'
    for k in files:
        (work/k).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(F/k,work/k)
    check(work)
    (work/'.lake').mkdir()
    for p,t in [(work/'.lake/packages',F/'.lake/packages'),(dest/'release',F.parent/'release')]:
        subprocess.run(['powershell','-NoProfile','-Command','New-Item -ItemType Junction -Path $env:R6LINK -Target $env:R6SOURCE | Out-Null'],env={**__import__('os').environ,'R6LINK':str(p),'R6SOURCE':str(t)},check=True)
    print(work)
