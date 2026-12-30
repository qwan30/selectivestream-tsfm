"""Independent post hoc stress tests of the crossing under discrete laws."""
from fractions import Fraction as F
from itertools import combinations, product
from math import sqrt, pi, exp, erf, fsum
from scipy.optimize import brentq

def require(test, context):
    if not test: raise ValueError(context)

def excess(r,s):
    if s==0: return r
    x=r/s
    if x<.01:
        return sqrt(2/pi)*r*x*(.5-x*x/24+x**4/240-x**6/2688)
    return sqrt(2/pi)*s*(exp(-.5*x*x)-1)+r*erf(x/sqrt(2))

def scan(m,w,c,a):
    left=[float(x-min(x,c)) for x in m]
    right=[float(x)*(1-a) for x in m]
    def delta(s):
        return fsum(float(p)*(excess(v,s)-excess(u,s)) for p,u,v in zip(w,left,right))
    grid=[0.]+[2.**(i/4) for i in range(-48,49)]
    values=list(map(delta,grid))
    require(values[0]>0 and values[-1]<0,(m,w,c,a))
    switches=[i for i in range(1,len(grid)) if (values[i-1]>0)!=(values[i]>0)]
    require(len(switches)==1,(m,w,c,values))
    i=switches[0]
    root=brentq(delta,grid[i-1],grid[i],xtol=1e-13)
    require(abs(delta(root))<1e-12 and delta(.99*root)>0>delta(1.01*root),root)
    return root

roots=[[],[],[]]
nonbinding=0
for (x,y),p,t,c in product(combinations(map(F,['1/4','1','2','3','6']),2),
        map(F,['0','1/4','1/2']),map(F,['1/3','1/2','2/3']),
        map(F,['1/8','1/4','1/2','1','3/2','2','3','6','7'])):
    m=[F(0),x,y]
    w=[p,(1-p)*t,(1-p)*(1-t)]
    def E(f):return sum(u*f(z) for z,u in zip(m,w))
    C=lambda z:min(z,c)
    m2=E(lambda z:z*z)
    c2=E(lambda z:C(z)**2)
    if c>=y:
        require(m2==c2 and all(C(v)==v for v in m),m)
        nonbinding+=1
        continue
    require(E(C)**2*m2>c2*E(lambda z:z)**2 and E(lambda z:z*C(z))**2<m2*c2,(m,w,c))
    a=sqrt(c2/m2)
    roots[0].append(scan(m,w,c,a))
    for j,cost in enumerate([lambda d:sqrt(24/pi)*(exp(-d*d/24)-1)+d*erf(d/sqrt(24)),
                            lambda d:.5*d+d*d/24],1):
        h=E(lambda z:cost(float(C(z))))
        b=brentq(lambda r:E(lambda z:cost(r*float(z)))-h,0.,1.,xtol=1e-14)
        require(a-1e-12<=b<1,(a,b))
        roots[j].append(scan(m,w,c,b))
require(nonbinding==279 and len(roots[0])==531,'coverage')
print('Exact rational comparisons: 531 binding, 279 nonbinding. All passed.')
for name,r in zip(['Uniform','Gaussian novel','Half atom at zero + half uniform (exploratory only)'],roots):
    print(name,len(r),'sampled single sign changes, root range',min(r),max(r))
print('No inference about unsampled noise levels or laws.')
