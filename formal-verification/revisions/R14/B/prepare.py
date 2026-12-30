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
add('revisions/R8/R8_LOCK.json','96b146b87688e459b494dde3d650b46473bfa29902cfe35b421127473e6f041e')
add('revisions/R8/SPEC_LOCK.json','79a5a5c2d8d0cb9d874e79c77b104328e96aafde61f2ff51a53c2503b2e30e35')
add('revisions/R9/R9_LOCK.json','1cba9b56293256937343f253e02815aad1a83ba44e5659d0e015a5e0b66b6b5c')
add('revisions/R9/SPEC_LOCK.json','2e3a3fc2277e0e77ee49584ff2559de8de29635ba9d93027a1f9b1ee5b949e38')
add('revisions/R10/R10_LOCK.json','000b9450903892d5d5bb4f14b4d7d868715180562b8f0d5535512318739b5282')
add('revisions/R10/SPEC_LOCK.json','4a21b8b7ae0f1a202e9fe33cf545c45e2e4f2f58ce8c893c1a8fdbf067bc02de')
add('revisions/R11/R11_LOCK.json','f8e2c4de2d920691ea076158186ba009b847cf4c1fcd13d55fc7ca74906595b5')
add('revisions/R11/SPEC_LOCK.json','ff1274eeb776dfccd9e9b8f8fad426816971cc8836010edc24cbb6e22bc0bda6')
add('revisions/R12/R12_LOCK.json','f9168c7f6bef138048d16da9d548a1909d22ea7049a442e63197f177b641f6ca')
add('revisions/R12/SPEC_LOCK.json','77969c7caa6a12a50e83db5830cd7730e8ac29a86c87157b2de65405b3f5522a')
add('revisions/R14/R14_LOCK.json','1e8f9b8970c876d53f4431540062d42801840aad4dea15346c76065948596db7')
add('revisions/R14/SPEC_LOCK.json','2bed0884aa261c81f854da6bc53aed1c46d6b47ac4cb52b8b4a4c7b68febb92a')
for name in ['revisions/R14/R14_LOCK.json','revisions/R14/SPEC_LOCK.json','revisions/R13/SPEC_LOCK.json','revisions/R12/R12_LOCK.json','revisions/R12/SPEC_LOCK.json','revisions/R11/R11_LOCK.json','revisions/R11/SPEC_LOCK.json','revisions/R10/R10_LOCK.json','revisions/R10/SPEC_LOCK.json','revisions/R9/R9_LOCK.json','revisions/R9/SPEC_LOCK.json','revisions/R8/R8_LOCK.json','revisions/R8/SPEC_LOCK.json','revisions/R7/SPEC_LOCK.json','revisions/R6/R6_LOCK.json']:
    check(F)
    for k,h in json.loads((F/name).read_bytes())['files'].items():add(k,h)
check(F)
for line in (F/'revisions/R6/SHA256SUMS.txt').read_text().splitlines():
    h,k=line.split('  ',1)
    add('revisions/R6/'+k,h)
for arg in sys.argv[1:]:
    if arg!='--stage':
        k,h=arg.rsplit('=',1)
        add(k,h)
check(F)
print('verified',len(files),'files')
if '--stage' in sys.argv:
    dest=Path(tempfile.mkdtemp(prefix='R14B-'))
    work=dest/'f'
    for k in files:
        (work/k).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(F/k,work/k)
    check(work)
    (work/'.lake').mkdir()
    for p,t in [(work/'.lake/packages',F/'.lake/packages'),(dest/'release',F.parent/'release')]:
        subprocess.run(['powershell','-NoProfile','-Command','New-Item -ItemType Junction -Path $env:R6LINK -Target $env:R6SOURCE | Out-Null'],env={**__import__('os').environ,'R6LINK':str(p),'R6SOURCE':str(t)},check=True)
    print(work)






