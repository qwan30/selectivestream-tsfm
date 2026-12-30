from pathlib import Path
import csv, json, hashlib, collections, subprocess, sys, os
R=Path(__file__).resolve().parent
F=R.parents[1]
os.chdir(F)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify():
    lock='crossing/LOCK_V2.json'
    assert sha(lock)=='cd6c6a669ea8677af949c1b9fc35d712d6b31c645f57c8b3eb2dab95a77bd935'
    for p,d in json.loads(Path(lock).read_bytes())['files'].items(): assert sha(p)==d,p
    inputs=json.loads(Path('evidence/inputs.json').read_bytes())
    for p,d in inputs.items(): assert sha(Path('../release')/p)==d,p
    rows=list(csv.DictReader(open('CLAIM_TRACEABILITY.csv',encoding='utf-8-sig',newline='')))
    assert [x['ID'] for x in rows]==[f'C{i:03}' for i in range(1,67)]
    for status,expected in [('KERNEL_VERIFIED',[*range(26,33),39,66]),('REFUTED',[33,35]),('UNPROVED',[*range(1,8),14,15,40,42,44,50,52,56,60,61,63])]:
        assert [int(x['ID'][1:]) for x in rows if x['PROOF']==status]==expected
    assert all((x['REVIEW']=='CLOSED')==(x['PROOF']=='KERNEL_VERIFIED') for x in rows)
    assert sum(x['PROOF']=='NOT_APPLICABLE' for x in rows)==37
    print('inputs',len(inputs),'registry',sha('CLAIM_TRACEABILITY.csv'),'branches',sha('crossing/Proof.lean'))
    for k in ['PROOF','EMPIRICAL','REVIEW']: print(k,collections.Counter(x[k] for x in rows))
def run(name,cmd):
    out=R/(name+'.log')
    with out.open('xb') as fp:
        ret=subprocess.run(cmd.split(),stdout=fp,stderr=subprocess.STDOUT)
    with (R/'decision.tsv').open('a',encoding='utf8') as fp:
        print(name,cmd,ret.returncode,sha(out),'inspect' if ret.returncode else 'ran',sep='\t',file=fp)
    print(name,ret.returncode,flush=True)
if __name__=='__main__':
    if len(sys.argv)>1: verify()
    else:
        run('baseline','py -3.12 revisions/v9r27/run.py check')
        verify()
        run('comparator','lake comparator --paranoid')
        for s in ('tables','metrics'): run(s,'py -3.12 -B scripts/'+s+'.py')
        for name,script,lock in [('base','scripts/check.py','SPEC_LOCK.json'),('stability','extension/check.py','extension/SPEC_LOCK.json'),('branches','crossing/check_v2.py','crossing/LOCK_V2.json')]:
            run(name,'py -3.12 '+script+' '+sha(lock))
        run('after','py -3.12 revisions/v9r27/run.py check')
