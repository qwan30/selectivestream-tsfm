"""Post hoc recomputation from released replication summaries only."""
import json, math, statistics as st
from pathlib import Path
import numpy as np
from scipy.special import stdtr, stdtrit
from scipy.optimize import brentq
from scipy.integrate import quad

src = Path(__file__).resolve().parents[2]/'release/first-return-v9'
def check(x):
    if not x: raise ValueError('recomputation mismatch')
def interval(v):
    mean=st.fmean(v)
    se=st.stdev(v)/math.sqrt(len(v))
    width=se*stdtrit(len(v)-1,.95)
    return [mean,mean-width,mean+width]
for name in ['trial','study']:
    data=np.load(src/name/'measurements.npy',allow_pickle=False).reshape(-1,256 if name=='trial' else 128,2,4,2)
    doc=json.loads((src/name/'results.json').read_bytes())
    rows=doc.get('cells',[doc])
    check(len(rows)==len(data))
    joint=[]
    for r,x in zip(rows,data):
        lo,hi,gap=[x[:,i,2,j]-x[:,i,1,j] for i,j in [(0,0),(0,1),(1,0)]]
        clip,lin=x[:,1,1,0],x[:,1,2,0]
        limit=r.get('budget',.035)+.015
        harms=r['harm'] if name=='trial' else [r['clip_harm_ci'],r['linear_harm_ci']]
        for v,ref in zip([lo,hi,gap,clip,lin],[r['low'],r['high'],r['harm_gap'],*harms]):
            check(max(abs(a-b) for a,b in zip(interval(v),ref))<1e-12)
        tests=[lo,-hi,gap+.005,.005-gap,limit-clip,limit-lin]
        ps=[float(stdtr(len(v)-1,-st.fmean(v)*math.sqrt(len(v))/st.stdev(v))) for v in tests]
        joint.append(max(ps))
        print(name,r.get('cell_idx'),*[interval(v) for v in [lo,hi,gap]],'upper',interval(clip)[2],interval(lin)[2],'counts',sum(lo>0),sum(hi<0),sum(clip>limit),sum(lin>limit),'six p',ps)
    adjusted=[min(1,max(p*sum(q>=p for q in joint) for p in joint if p<=v)) for v in joint]
    print('adjusted',adjusted,'maximum',max(adjusted),'literal <=3.02e-11',max(adjusted)<=3.02e-11)
    for a,r in zip(adjusted,rows):
        ref=r['holm_p'] if name=='study' else json.loads((src/name/'audit.json').read_bytes())['intersection_union_p']
        check(math.isclose(a,ref,rel_tol=1e-8) and a<.05)
c=brentq(lambda z:z*z-2*z**3/4.5-.42,0,1.5)
alpha=math.sqrt(.42/.75)
def risk(r,s):
    return s*math.sqrt(2/math.pi)*math.exp(-.5*(r/s)**2)+r*math.erf(r/s/math.sqrt(2))
def gap(s):
    return quad(lambda m:(risk(m*(1-alpha),s)-risk(max(m-c,0),s))/1.5,0,1.5,points=[c],epsabs=1e-13)[0]
print('c, K=2 bounds, root',c,c*c/144,c*c/96,brentq(gap,.01,.35))
print('two point gain',(.1+math.sqrt(1.19))/2)
import runpy
trial=runpy.run_path(str(src/'trial/run.py'))
sweep=runpy.run_path(str(src/'analysis/adaptation.py'))
sign=np.tile([-1.,1.],4096)
x=sign*np.repeat([.25,1.],[6144,2048])
u=sign*np.repeat([-1.,.8],[6144,2048])
y=np.vstack([x,x])
fit=trial['fit']((x,u,y))
sweep['fit'].__globals__['sample']=lambda *_:(x,u,y)
grid=sweep['fit'](0)
print('synthetic counterexample primary',fit,'sweep',grid[:,0])
check(abs(fit['cap']-.07)<1e-10 and abs(grid[0,0,1]-.99)<1e-10)
sweep=runpy.run_path(str(src/'analysis/adaptation.py'))
check(sweep['fit'].__globals__['sample'] is sweep['sample'])
def compare(i):
    x,u,y=sweep['sample'](i,1,8192)
    a=trial['fit']((x,u,y[:2]))['cap']
    b=sweep['fit'](i)[0,0,1]
    return abs(a-b)
errors=[compare(i) for i in range(128)]
print('observed cap differences >1e-10',sum(v>1e-10 for v in errors),'max',max(errors))

