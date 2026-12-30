import numpy as np, scipy.stats as st, json, pathlib, hashlib
P=pathlib.Path('release/first-return-v9')
A=pathlib.Path(__file__).parent
for name in ['trial/measurements.npy','study/measurements.npy','study/results.json']:
    b=hashlib.sha256((P/name).read_bytes()).hexdigest()
    assert b in (A/'../B/statistics.log').read_text()
    print(name,b)
for f in ['Single.lean','FullAudit.lean','SingleAudit.lean','Shift.lean','ShiftAudit.lean']:
    h=hashlib.sha256((A.parent/f).read_bytes()).hexdigest().upper()
    assert h in (A.parent/'B'/('shift-prefreeze.md' if f.startswith('Shift') else 'prefreeze.md')).read_text()
    print(f,h)
def check(x,h):
    y=x[:,0,2]-x[:,0,1]
    c,l=x[:,1,1,0],x[:,1,2,0]
    vals=np.stack([y[:,0],-y[:,1],.005+l-c,.005+c-l,h+.015-c,h+.015-l])
    t=st.ttest_1samp(vals,0,axis=1,alternative='greater')
    assert (t.pvalue>0).all() and (t.pvalue<.05).all()
    if len(x)==256:
        print('trial',st.t.ppf(.95,255),[z.mean()+st.sem(z)*st.t.ppf(.95,255) for z in [c,l]],(c>.05).sum(),(l>.05).sum())
    return max(t.pvalue)
check(np.load(P/'trial/measurements.npy'),.035)
saved=json.loads((P/'study/results.json').read_bytes())['cells']
raw=[check(x,row['budget']) for x,row in zip(np.load(P/'study/measurements.npy'),saved,strict=True)]
for i,j in enumerate(np.argsort(raw)):
    v=max(p*sum(q>=p for q in raw) for p in raw if p<=raw[j])
    assert abs(v/saved[j]['holm_p']-1)<1e-10 and v<.05
    print(j,v)
assert len(raw)==12 and v>3.02e-11
