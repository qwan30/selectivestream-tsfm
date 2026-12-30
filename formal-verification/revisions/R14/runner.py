from pathlib import Path
import os,sys,hashlib,json,subprocess
if not __debug__:raise RuntimeError('no optimization')
Q=Path(__file__).resolve().parent
V=Q.parent/'R9'
U=Q.parent/'R8'
P=Q.parent/'R7'
R=Q.parent/'R6'
S=Q.parent/'v9r27'
F=Q.parents[1]
sys.path.insert(0,str(R))
from check import sha,verify as previous
os.chdir(F)
os.environ.update(LEAN_NUM_THREADS='1',PYTHONUTF8='1')
def locked(path,h):
    assert sha(path)==h,path
    for f,k in json.loads(path.read_bytes())['files'].items():assert sha(f)==k,f
def base():
    previous()
    locked(V/'R9_LOCK.json','1cba9b56293256937343f253e02815aad1a83ba44e5659d0e015a5e0b66b6b5c')
    locked(V/'SPEC_LOCK.json','2e3a3fc2277e0e77ee49584ff2559de8de29635ba9d93027a1f9b1ee5b949e38')
    locked(U/'R8_LOCK.json','96b146b87688e459b494dde3d650b46473bfa29902cfe35b421127473e6f041e')
    locked(U/'SPEC_LOCK.json','79a5a5c2d8d0cb9d874e79c77b104328e96aafde61f2ff51a53c2503b2e30e35')
    locked(P/'SPEC_LOCK.json','37ac0945956e1133d33740fce8167ab12fb11497cd5ca33602a5e9934ab2cc77')
    locked(R/'R6_LOCK.json','9246e6edefa6b0f8cf13a9041128633b084be8e1de5a265936b10aaa9d187989')
    locked(R/'SPEC_LOCK.json','58d5ccffc11cf2b9eccf83b80251b7c2df60079d7c6326475e69256e3b5349de')
def run(tag,cmd):
    base()
    log=Q/(tag+'.log')
    with log.open('xb') as fp:
        proc=subprocess.run(cmd,stdout=fp,stderr=subprocess.STDOUT)
    with (Q/'decision.tsv').open('a',encoding='utf8') as fp:
        print(tag,subprocess.list2cmdline(cmd),proc.returncode,sha(log),sep='\t',file=fp)
    base()
    return proc.returncode
if __name__=='__main__':
    tag=sys.argv[1]
    if tag=='freeze':
        paths=['OptimalAudit.lean','map.md','gates.txt','runner.py','A/source.md','B/source.md','A/prefreeze.md','B/prefreeze.md','A/audit.md','B/audit.md']
        sys.exit(run(tag,['py','-3.12','-B','C:/Users/NITRO/.codex/skills/lean-paper-audit/scripts/spec_lock.py','create','.','revisions/R14/SPEC_LOCK.json','revisions/R9/R9_LOCK.json','revisions/R8/R8_LOCK.json','revisions/R7/SPEC_LOCK.json','extension/Crossing.lean','revisions/R10/R10_LOCK.json','revisions/R10/SPEC_LOCK.json','revisions/R6/R6_LOCK.json',*['revisions/R14/'+p for p in paths]]))
    locked(Q/'SPEC_LOCK.json',sys.argv[2])
    if tag.startswith('dev'):
        p=Q/(tag+'.lean')
        with p.open('x',encoding='utf8') as fp:
            fp.write('import Spec.Targets\nimport Solution.Stability\nimport Solution\nimport Mathlib.Analysis.SpecialFunctions.Integrals\nimport Mathlib.Analysis.Calculus.Deriv.Basic\n')
            for f in [F/'extension/Decisions.lean',S/'Steps.lean',S/'StepsProof_R5.lean',F/'crossing/Proof.lean',R/'Full.lean',V/'Local.lean',V/'LocalProof.lean',Q.parent/'R10/Risk.lean',Q.parent/'R10/RiskProof.lean',Q/'OptimalProof.lean',Q/'OptimalAudit.lean']:
                fp.write('\n'.join(l for l in f.read_text(encoding='utf-8-sig').splitlines() if not l.startswith('import '))+'\n')
        print(sha(p),sha(Q/'OptimalProof.lean'),flush=True)
        code=run(tag,['lake','env','lean',str(p)])
    else:code=run(tag,sys.argv[3:])
    locked(Q/'SPEC_LOCK.json',sys.argv[2])
    sys.exit(code)



