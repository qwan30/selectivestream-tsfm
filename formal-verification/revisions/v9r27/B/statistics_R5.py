import hashlib, json, math, sys
from pathlib import Path
import numpy as np
import mpmath as mp
mp.mp.dps = 50
print(sys.version,np.__version__,mp.__version__)
for p in ['trial/measurements.npy','study/measurements.npy','study/results.json','study/protocol.md','trial/protocol.md','study/run.py','trial/run.py','study/audit.py']:
    print(p,hashlib.sha256(Path(p).read_bytes()).hexdigest())
def right255(t):
    return mp.betainc(mp.mpf(255)/2,mp.mpf('.5'),0,255/(255+t*t),regularized=True)/2
critical=mp.findroot(lambda z:right255(z)-mp.mpf('.05'),(mp.mpf('1.6'),mp.mpf('1.7')))
assert abs(right255(critical)-mp.mpf('.05'))<mp.mpf('1e-45')
print('t255 quantile at .95',critical)
def tests(rows,h):
    n=len(rows)
    assert np.isfinite(rows).all() and np.array_equal(rows[:,1,:3,0],rows[:,1,:3,1])
    clip,lin = (rows[:,:,j,:] for j in (1,2))
    low,high=(lin[:,0,:]-clip[:,0,:]).T
    hc,hl=clip[:,1,0],lin[:,1,0]
    gap=hl-hc
    tails=[]
    for x,threshold,direction in [(low,0,1),(high,0,-1),(gap,-.005,1),(gap,.005,-1),(hc,h+.015,-1),(hl,h+.015,-1)]:
        m=mp.fsum(x.tolist())/n
        se=mp.sqrt(mp.fsum((mp.mpf(a)-m)**2 for a in x)/(n*(n-1)))
        t=(m-threshold)*direction/se
        assert t>0
        tails.append(mp.betainc(mp.mpf(n-1)/2,mp.mpf('.5'),0,(n-1)/(n-1+t*t),regularized=True)/2)
        if n==256:
            print('mean, se, upper95',float(m),float(se),float(m+se*critical))
    print('R, limit exceedances C L, low+, high-, six tails',n,sum(hc>h+.015),sum(hl>h+.015),sum(low>0),sum(high<0),[mp.nstr(p,10) for p in tails])
    return max(tails)
assert tests(np.load('trial/measurements.npy'),.035)<.05
study=np.load('study/measurements.npy')
ps=[tests(row,[.020,.035,.050][j%3]) for j,row in enumerate(study)]
saved=json.loads(Path('study/results.json').read_bytes())['cells']
adj=mp.mpf(0)
for i,j in enumerate(sorted(range(12),key=ps.__getitem__)):
    adj=max(adj,(12-i)*ps[j])
    raw=saved[j]['holm_p']
    print('holm',j,mp.nstr(adj,18),raw)
    assert adj<.05 and abs(raw/adj-1)<1e-10
    if adj<1e-14:
        assert np.isclose(raw,0,atol=1e-14,rtol=0) and not math.isclose(raw,0,abs_tol=0,rel_tol=1e-10)
assert adj>mp.mpf('3.02e-11')

