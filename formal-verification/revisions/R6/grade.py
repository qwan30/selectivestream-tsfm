if not __debug__:
    raise RuntimeError('optimization disabled for audit')
from check import R as current,S as R,F,sha,verify as prior
import subprocess,tempfile,os,re,json,sys,shutil
from pathlib import Path
sys.path.insert(0,str(R))
from run import verify
os.environ['LEAN_NUM_THREADS']='1'
def frozen():
    assert sha(current/'R6_LOCK.json')==sys.argv[1]
    assert sha(current/'SPEC_LOCK.json')=='58d5ccffc11cf2b9eccf83b80251b7c2df60079d7c6326475e69256e3b5349de'
    for name in ['R6_LOCK','SPEC_LOCK']:
        for f,h in json.loads((current/(name+'.json')).read_bytes())['files'].items():
            assert sha(f)==h,f
    prior()
lock=R/'SPEC_LOCK.json'
anchor='fff55ba1ca8b52faaea9823ef40554c6a04ae40ee033e492bc6935b47961e587'
assert __debug__ and sha(lock)==anchor
files=json.loads(lock.read_bytes())['files']
partial=R/'PARTIAL_LOCK.json'
def check():
    assert sha(partial)=='2800a5b62348d6186029bd3c95a7fec42c0972311011504bfbb441b2734af99e'
    for f,h in json.loads(partial.read_bytes())['files'].items(): assert sha(f)==h,f
    assert sha(F/'CLAIM_TRACEABILITY.csv')=='68cbbf272648325e6a2607adc760b78771fbfaa49a770de566694a6f46150c71'
    for f,h in json.loads((R/'R5_LOCK.json').read_bytes())['files'].items(): assert sha(f)==h,f
    frozen()
    verify()
    assert sha(lock)==anchor
    for f,d in files.items(): assert sha(f)==d,f
    for pkg in json.loads(Path('lake-manifest.json').read_bytes())['packages']:
        wd=F/'.lake/packages'/pkg['name']
        assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=wd,text=True).strip()==pkg['rev']
        subprocess.run(['git','diff','--quiet','HEAD','--'],cwd=wd,check=True)
check()
paths={f:F/f for f in ['lakefile.toml','lake-manifest.json','lean-toolchain','Spec/Claims.lean','Challenge.lean','Solution.lean','Audit.lean']}
for k,v in {'Spec/Crossing':'extension/Crossing','Spec/Targets':'crossing/Targets','Spec/Stability':'extension/Spec','Solution/Stability':'extension/Proof','Solution/Branches':'crossing/Proof','BranchesAudit':'crossing/Audit','StabilityAudit':'extension/Audit'}.items():
    paths[k+'.lean']=F/(v+'.lean')
for x in ['Single','Shift','Steps']:
    paths['Spec/'+x+'.lean']=R/(x+'.lean')
    paths['Solution/'+x+'.lean']=R/('StepsProof_R5.lean' if x=='Steps' else x+'Proof.lean')
    paths[x+'Audit.lean']=R/(x+'Audit.lean')
paths['Solution/Full.lean']=current/'Full.lean'
paths['FullAudit.lean']=R/'FullAudit.lean'
digests={f:sha(p) for f,p in paths.items()}
for f,p in paths.items():
    if f.startswith('Solution'):
        assert not re.search(r'sorry|admit|axiom|native|unsafe|macro|elab|Challenge|set_option|#',p.read_text(encoding='utf8')),f
print(digests,flush=True)
def audit(s,n):
    m=re.findall("'Proof[.]"+n+r"' depends on axioms: \[([^\]]*)\]",s)
    return len(m)==1 and set(m[0].split(', ')) <= {'propext','Classical.choice','Quot.sound'}
with tempfile.TemporaryDirectory(dir=F) as tmp:
    p=Path(tmp)
    for f,v in paths.items():
        (p/f).parent.mkdir(exist_ok=True)
        shutil.copyfile(v,p/f)
    (p/'.lake').mkdir()
    j=p/'.lake/packages'
    subprocess.run(['powershell','-NoProfile','-Command','New-Item -ItemType Junction -Path .lake/packages -Target (Resolve-Path ../.lake/packages).Path | Out-Null'],cwd=p,check=True)
    def checkcopy():
        for f,h in digests.items():
            if sha(p/f)!=h: raise ValueError(f)
    def call(cmd):
        print(cmd,flush=True)
        proc=subprocess.run(cmd.split(),cwd=p,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        s=proc.stdout.decode('utf8','replace')
        print('exit',proc.returncode,s,flush=True)
        return proc.returncode,s
    try:
        checkcopy()
        assert call('lake build')[0]==0
        ok=True
        for x,names in [('Steps',['shape','symmRisk','ratio','root']),('Single',['single']),('Shift',['shift']),('',['c0'+str(i) for i in range(26,33)]),('Stability',['c039']),('Branches',['branches']),('Full',['full'])]:
            if x and call('lake build Solution.'+x)[0]:
                ok=False
                continue
            code,s=call('lake env lean '+x+'Audit.lean')
            assert not code and all(audit(s,n) for n in names)
            print('TYPED',names,flush=True)
        checkcopy()
        for f,a,b in [('FullAudit.lean','Candidate.C005','True'),('Solution/Full.lean','theorem full','theorem other'),('Spec/Steps.lean','u < v','u ≤ v'),('Spec/Single.lean','0 < m','0 ≤ m'),('Spec/Crossing.lean','0 < x ∧ x < y','0 ≤ x ∧ x < y'),('ShiftAudit.lean','Revision.C050','True')]:
            (p/f).write_bytes(paths[f].read_bytes().replace(a.encode(),b.encode()))
            try: checkcopy()
            except ValueError as ex: assert str(ex)==f
            else: raise ValueError('accepted '+f)
            print('REJECT',f)
            shutil.copyfile(paths[f],p/f)
        (p/'Bad.lean').write_text('import Spec.Claims\ntheorem Proof.bad : Paper.TwoPoint := by sorry\naxiom forged : Paper.TwoPoint\ntheorem Proof.falseClaim : Paper.TwoPoint := forged\n#print axioms Proof.bad\n#print axioms Proof.falseClaim\n')
        code,s=call('lake env lean Bad.lean')
        assert not code and 'sorryAx' in s and 'forged' in s and not audit(s,'bad') and not audit(s,'falseClaim')
        print('REJECT sorryAx and forged')
        checkcopy()
        check()
        if not ok: raise RuntimeError('incomplete typed audit')
        print('PASS local type and axiom checks including full C005')
    finally:
        if j.is_junction(): j.rmdir()

