import sys,json,tempfile,hashlib,subprocess,os,re,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def require(ok,label):
    if not ok: raise ValueError(label)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
lock=root/'crossing/LOCK_V2.json'
anchor=sys.argv[1]
require(sha(lock)==anchor,'lock')
m=json.loads(lock.read_bytes())
def verify(p):
    require(sha(lock)==anchor,'lock')
    for k,v in m['files'].items():require(sha(p/k)==v,k)
    for pkg in json.loads((p/'lake-manifest.json').read_bytes())['packages']:
        d=p/'.lake/packages'/pkg['name']
        require(subprocess.check_output(['git','rev-parse','HEAD'],cwd=d,text=True).strip()==pkg['rev'],'revision')
        subprocess.run(['git','diff','--quiet','HEAD','--'],cwd=d,check=True)
def run(p,*cmd):
    r=subprocess.run(cmd,cwd=p,capture_output=True)
    print(cmd,r.returncode,'stdout',r.stdout.decode(),'stderr',r.stderr.decode(),flush=True)
    r.check_returncode()
    return r.stdout.decode()
def audit(s):
    found=re.findall(r"'Proof.branches' depends on axioms: \[([^\]]*)\]",s)
    require(len(found)==1 and set(found[0].split(', '))<=set(m['permitted']),'axioms')
verify(root)
src=root/'crossing/Proof.lean'
print('anchor',anchor,'solution',sha(src))
require(not re.search(r'sorry|admit|native|unsafe|macro|elab|axiom|#|set_option|Challenge',src.read_text(encoding='utf8')),'source')
with tempfile.TemporaryDirectory(dir=root) as tmp:
    p=Path(tmp)
    for k in m['files']:
        (p/k).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/k,p/k)
    (p/'Solution').mkdir()
    (p/'.lake').mkdir()
    junction=p/'.lake/packages'
    subprocess.run(['powershell','-NoProfile','-Command','New-Item -ItemType Junction -Path .lake/packages -Target (Resolve-Path ../.lake/packages).Path | Out-Null'],cwd=p,check=True)
    try:
        aliases={'crossing/Targets.lean':'Spec/Targets.lean','crossing/Audit.lean':'BranchesAudit.lean','extension/Crossing.lean':'Spec/Crossing.lean','crossing/Proof.lean':'Solution/Branches.lean','extension/Spec.lean':'Spec/Stability.lean','extension/Audit.lean':'StabilityAudit.lean','extension/Proof.lean':'Solution/Stability.lean'}
        for k,v in aliases.items():shutil.copyfile(root/k,p/v)
        def aliases_ok():
            for k,v in aliases.items():require(sha(root/k)==sha(p/v),v)
        verify(p)
        aliases_ok()
        run(p,'lake','build')
        run(p,'lake','build','Solution.Branches')
        audit(run(p,'lake','env','lean','BranchesAudit.lean'))
        verify(p)
        aliases_ok()
        for k,v in list(aliases.items())[:3]:
            file=p/v
            file.write_text(file.read_text(encoding='utf8').replace('a < 1','a ≤ 1').replace('0 < x ∧ x < y','0 ≤ x ∧ x < y').replace('Candidate.C005Branches','Paper.Weight'),encoding='utf8')
            try:aliases_ok()
            except ValueError as e:require(str(e)==v,'wrong gate')
            else:raise ValueError('mutation accepted')
            print('REJECT',v)
            shutil.copyfile(root/k,file)
        (p/'Bad.lean').write_text('import Spec.Targets\ntheorem Proof.branches : Candidate.C005Branches := by sorry\n#print axioms Proof.branches\n')
        out=run(p,'lake','env','lean','Bad.lean')
        require('sorryAx' in out,'control')
        try:audit(out)
        except ValueError as e:require(str(e)=='axioms','wrong gate')
        else:raise ValueError('admission accepted')
        print('REJECT sorryAx')
        verify(p)
        aliases_ok()
    finally:
        if junction.is_junction():junction.rmdir()
verify(root)
print('PASS C005Branches')
