if not __debug__:
    raise RuntimeError('optimization disabled for audit')
from runner import V,U,P,Q,R as current,S as R,F,sha,base as prior,locked
import subprocess,tempfile,os,re,json,sys,shutil
from pathlib import Path
sys.path.insert(0,str(R))
from run import verify
os.environ['LEAN_NUM_THREADS']='1'
T=Q.parent/'R10'
J=Q.parent/'R11'
K=Q.parent/'R12'
X=Q.parent/'R13'
def frozen():
    locked(K/'R12_LOCK.json','f9168c7f6bef138048d16da9d548a1909d22ea7049a442e63197f177b641f6ca')
    locked(K/'SPEC_LOCK.json','77969c7caa6a12a50e83db5830cd7730e8ac29a86c87157b2de65405b3f5522a')
    locked(X/'SPEC_LOCK.json','240b9b0bd7c48ee1c36f24830543c565dd7f1f74f58bc8b16e6e9bb09c4d76e2')
    locked(J/'R11_LOCK.json','f8e2c4de2d920691ea076158186ba009b847cf4c1fcd13d55fc7ca74906595b5')
    locked(J/'SPEC_LOCK.json','ff1274eeb776dfccd9e9b8f8fad426816971cc8836010edc24cbb6e22bc0bda6')
    locked(T/'R10_LOCK.json','000b9450903892d5d5bb4f14b4d7d868715180562b8f0d5535512318739b5282')
    locked(T/'SPEC_LOCK.json','4a21b8b7ae0f1a202e9fe33cf545c45e2e4f2f58ce8c893c1a8fdbf067bc02de')
    locked(Q/'R14_LOCK.json',sys.argv[1])
    assert sha(current/'SHA256SUMS.txt')=='63a28a20eb6f14ca93f2591499c1df3fc47364d5ec0c53f6def761dec0fb1177'
    for line in (current/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
        h,k=line.split('  ',1)
        assert sha(current/k)==h,k
    locked(Q/'SPEC_LOCK.json',sys.argv[2])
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
paths['Spec/Decisions.lean']=F/'extension/Decisions.lean'
paths['Spec/Next.lean']=P/'Next.lean'
paths['Solution/Next.lean']=P/'NextProof.lean'
paths['NextAudit.lean']=P/'NextAudit.lean'
paths['Spec/Pair.lean']=U/'Pair.lean'
paths['Solution/Pair.lean']=U/'PairProof.lean'
paths['PairAudit.lean']=U/'PairAudit.lean'
paths['Spec/Local.lean']=V/'Local.lean'
paths['Solution/Local.lean']=V/'LocalProof.lean'
paths['LocalAudit.lean']=V/'LocalAudit.lean'
paths['Spec/Risk.lean']=T/'Risk.lean'
paths['Solution/Risk.lean']=T/'RiskProof.lean'
paths['RiskAudit.lean']=T/'RiskAudit.lean'
paths['Solution/Quant.lean']=J/'QuantProof.lean'
paths['QuantAudit.lean']=J/'QuantAudit.lean'
paths['Spec/Offset.lean']=K/'Offset.lean'
paths['Solution/Offset.lean']=K/'OffsetProof.lean'
paths['OffsetAudit.lean']=K/'OffsetAudit.lean'
paths['Spec/Load.lean']=X/'Load.lean'
paths['Solution/Load.lean']=X/'LoadProof.lean'
paths['LoadAudit.lean']=X/'LoadAudit.lean'
paths['Solution/Optimal.lean']=Q/'OptimalProof.lean'
paths['OptimalAudit.lean']=Q/'OptimalAudit.lean'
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
        modules=['Steps','Single','Shift','','Stability','Branches','Full','Next','Pair','Local','Risk','Quant','Offset','Load','Optimal']
        cmd='lake build '+' '.join('Solution.'+x for x in modules if x)
        assert call(cmd)[0]==0
        checkcopy()
        lines=[line for x in modules for line in (p/(x+'Audit.lean')).read_text(encoding='utf-8-sig').splitlines()]
        merged=[line for line in lines if line.startswith('import ')]+[line for line in lines if not line.startswith('import ')]
        (p/'Combined.lean').write_text('\n'.join(merged)+'\n',encoding='utf8')
        combined=sha(p/'Combined.lean')
        print('combined',combined,flush=True)
        names=['shape','symmRisk','ratio','root','single','shift','c039','branches','full','signBound','mix','bins','minimax','pairExample','pairOptimal','gaussianCost','posterior','constrained','endpoints','clipped','capped','quant','gaussianOffset','unimodal','globalLoad','optimum']+['c0'+str(i) for i in range(26,33)]
        code,s=call('lake env lean Combined.lean')
        assert combined==sha(p/'Combined.lean')
        assert not code and all(audit(s,n) for n in names)
        print('TYPED',names,flush=True)
        checkcopy()
        for f,a,b in [('Spec/Load.lean','b < 1','b ≤ 1'),('Solution/Load.lean','theorem unimodal','theorem otherLoad'),('LoadAudit.lean','Candidate.C006','True'),('Solution/Optimal.lean','theorem Proof.optimum','theorem Proof.otherOptimum'),('OptimalAudit.lean','Candidate.C007','True'),('Spec/Offset.lean','3/6976','3/6975'),('Solution/Offset.lean','theorem Proof.gaussianOffset','theorem Proof.otherOffset'),('OffsetAudit.lean','Offset.C044','True'),('QuantAudit.lean','Decisions.C015','True'),('Solution/Quant.lean','theorem quant','theorem otherQuant'),('Spec/Risk.lean','0 ≤ B','0 < B'),('RiskAudit.lean','Posterior.C004','True'),('Solution/Risk.lean','theorem capped','theorem otherCapped'),('Spec/Local.lean','0 < s','0 ≤ s'),('LocalAudit.lean','GaussianCost.C056','True'),('Solution/Local.lean','theorem gaussianCost','theorem otherGaussianCost'),('Spec/Pair.lean','≤ 1/20','< 1/20'),('PairAudit.lean','PairLaw.C002','True'),('Solution/Pair.lean','theorem pairExample','theorem otherExample'),('Spec/Decisions.lean','h ≤ 1/3','h < 1/3'),('Spec/Next.lean','p < 1','p ≤ 1'),('Solution/Next.lean','theorem bins','theorem otherBins'),('NextAudit.lean','Next.C014','True'),('FullAudit.lean','Candidate.C005','True'),('Solution/Full.lean','theorem full','theorem other'),('Spec/Steps.lean','u < v','u ≤ v'),('Spec/Single.lean','0 < m','0 ≤ m'),('Spec/Crossing.lean','0 < x ∧ x < y','0 ≤ x ∧ x < y'),('ShiftAudit.lean','Revision.C050','True')]:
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

        print('PASS local type and axiom checks including R14')
    finally:
        if j.is_junction(): j.rmdir()







