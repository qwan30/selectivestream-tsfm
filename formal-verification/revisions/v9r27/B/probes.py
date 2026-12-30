import hashlib, runpy, math
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.special import erf
for p in ['analysis/adaptation.py','trial/run.py']:
    print(p,hashlib.sha256(Path(p).read_bytes()).hexdigest())
trial = runpy.run_path('trial/run.py')['fit']
adapt = runpy.run_path('analysis/adaptation.py')['fit']
x=np.tile([.25,.25,.25,1,-.25,-.25,-.25,-1],1024)
u=np.tile([-1,-1,-1,.8,1,1,1,-.8],1024)
y=np.zeros((2,x.size))
adapt.__globals__['sample']=lambda *args:(x,u,y)
p=trial((x,u,y))
q=adapt(0)
print('alpha, trial cap, adaptation cap',p['alpha'],p['cap'],q[0,0,1])
assert math.isclose(p['alpha'],174/175) and math.isclose(p['cap'],.07) and math.isclose(q[0,0,1],.99)
for m,c,weight in [([1,3],2,[.5,.5]),([0,1,3],1,[.75,.125,.125]),([1,3],.1,[.5,.5]),([5.999,6],5,[.99,.01])]:
    M=np.array(m)
    C=np.minimum(M,c)
    a=math.sqrt(np.dot(C*C,weight)/np.dot(M*M,weight))
    L=M*(1-a)
    R=M-C
    def gap(s):
        def g(r):
            return r*erf(r/(s*math.sqrt(2)))+s*math.sqrt(2/math.pi)*np.expm1(-.5*(r/s)**2)
        return np.dot(g(L)-g(R),weight)
    t=brentq(gap,1e-8,1e3)
    print('M,c,alpha,zero gap, second moment gap, root, signs',m,c,a,np.dot(L-R,weight),np.dot(L*L-R*R,weight),t,gap(.8*t),gap(1.2*t))
    assert gap(.8*t)>0>gap(1.2*t)
