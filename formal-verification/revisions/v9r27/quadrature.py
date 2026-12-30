from math import sqrt,pi,exp,erf
from pathlib import Path
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import ndtr
import json
if not __debug__: raise RuntimeError('optimization disabled for audit')
folder=Path('../release/first-return-v9/analysis')
d=json.loads((folder/'decisions.json').read_bytes())
g=json.loads((folder/'optimal_rule.json').read_bytes())
def loss(x,s):
    return s*sqrt(2/pi)*exp(-.5*(x/s)**2)+x*erf(x/(sqrt(2)*s))
L=1.5
sx=.30/sqrt(48)
tau=sqrt(.15**2+.25**2/12)
print('C044 q',sqrt(sx*sx+4*.25**2/12),'tail derivative bound',tau/3*exp(-8/tau**2)/sqrt(2*pi))
def evaluate(row):
    cut=row['cut']
    a,b=row['steps']
    assert 0<a<b<2 and row['penalty']>0
    def mass(x,j):
        upper=ndtr((x-cut)/sx)
        return (upper if j else ndtr(x/sx)-upper)/L
    def avg(j,f):
        return quad(lambda x:mass(x,j)*f(x),-L,L,epsabs=2e-13,epsrel=2e-13,points=[0,cut])[0]
    costs=[]; grads=[]; harms=[]
    for j,v in enumerate([a,b]):
        prob=avg(j,lambda x:1.)
        costs.append(avg(j,lambda x:loss(x-v,tau)))
        grads.append(avg(j,lambda x:erf((v-x)/(sqrt(2)*tau)))/prob+row['penalty']*v/6)
        harms.append(prob*quad(lambda u:loss(u-v,tau)-loss(u,tau),-6,6,points=[0,v],epsabs=1e-13)[0]/12)
    return sum(costs),max(map(abs,grads)),sum(harms)
rows=d['restricted_two_steps']
assert [r['cut'] for r in rows]==[i/40 for i in range(1,61)]
vals=[evaluate(r) for r in rows]
print('C059 maximum absolute errors: MAE, stationarity, harm vs target',max(abs(x[0]-r['aba']) for x,r in zip(vals,rows)),max(x[1] for x in vals),max(abs(x[2]-.035) for x in vals))
print('C059 best two',sorted((v[0],r['cut']) for v,r in zip(vals,rows))[:2])
for (v,grad,h),r in zip(vals,rows):
    assert max(abs(v-r['aba']),grad,abs(h-.035))<1e-8
r=min(g['reported'],key=lambda z:abs(z['linear_minus_clip']))
s=r['s']
def opt(m,a):
    return brentq(lambda v:v-a*erf((m-v)/(sqrt(2)*s)),0,m,xtol=1e-14)
def mean(f):
    return quad(f,0,L,epsabs=1e-13,epsrel=1e-13)[0]/L
a=brentq(lambda w:mean(lambda m:opt(m,w)**2)-.42,.1,10,xtol=1e-14)
risk=mean(lambda m:loss(m-opt(m,a),s))
print('C048 s, a, MAE, residuals',s,a,risk,a-r['a_s'],risk-r['mae_opt'])
assert abs(a-r['a_s'])<1e-8 and abs(risk-r['mae_opt'])<1e-8
