from pathlib import Path
import sys,os,hashlib,json,subprocess,time,shutil
if not __debug__: raise RuntimeError('no -O')
R=Path(__file__).resolve().parent
F=R.parents[1]
S=R.parent/'v9r27'
os.chdir(F)
os.environ.update(LEAN_NUM_THREADS='1',PYTHONUTF8='1')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify():
    assert sha(S/'R5_LOCK.json')=='ef084800007a33a99836e4dd01e3317147de03871f23dd8d54d232c304db5103'
    for k in ['R5_LOCK','PARTIAL_LOCK','SPEC_LOCK']:
        for f,d in json.loads((S/(k+'.json')).read_bytes())['files'].items(): assert sha(f)==d,f
    assert sha(S/'SHA256SUMS.txt')=='20696cce4cc5f009027b399ea360dcf97d5ff73488e19aac4a21687ff7bdf046'
    for l in (S/'SHA256SUMS.txt').read_text().splitlines():
        h,k=l.split('  ',1)
        assert sha(S/k)==h,k
def run(tag,cmd,cwd=F):
    verify()
    log=R/(tag+'.log')
    with log.open('xb') as fp:
        p=subprocess.run(cmd,cwd=cwd,stdout=fp,stderr=subprocess.STDOUT)
    with (R/'decision.tsv').open('a',encoding='utf8') as fp:
        print(tag,subprocess.list2cmdline(cmd),p.returncode,sha(log),str(cwd),sep='\t',file=fp)
    verify()
    print(tag,p.returncode,flush=True)
    return p.returncode
if __name__=='__main__':
    verify()
    if sys.argv[1]=='probe':
        assert sha('Spec/Crossing.lean')==sha('extension/Crossing.lean')
        sys.exit(run('probe',['lake','env','lean',str(R/'Probe.lean')]))
    if sys.argv[1]=='dev':
        tag=sys.argv[2]
        p=R/(tag+'.lean')
        with p.open('x',encoding='utf8') as fp:
            fp.write('import Spec.Targets\nimport Solution.Stability\nimport Mathlib.Analysis.SpecialFunctions.Integrals\n')
            for f in [S/'Steps.lean',S/'StepsProof_R5.lean',F/'crossing/Proof.lean',R/'Full.lean']:
                fp.write('\n'.join(l for l in f.read_text(encoding='utf-8-sig').splitlines() if not l.startswith('import '))+'\n')
            fp.write(''.join(l+'\n' for l in (S/'FullAudit.lean').read_text().splitlines() if not l.startswith('import ')))
        print(sha(p),sha(R/'Full.lean'),flush=True)
        sys.exit(run(tag,['lake','env','lean',str(p)]))
