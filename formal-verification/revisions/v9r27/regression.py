from fractions import Fraction as Q
from math import isclose, log, sqrt, pi
import numpy as np
import runpy
from pathlib import Path
from scipy.special import ndtr

assert __debug__
src = Path(__file__).resolve().parents[3]/'release/first-return-v9'
trial = runpy.run_path(str(src/'trial/run.py'))
grid = runpy.run_path(str(src/'analysis/adaptation.py'))
sign = np.tile([-1., 1.], 4096)
x = sign*np.repeat([.25,1.],[6144,2048])
u = sign*np.repeat([-1.,.8],[6144,2048])
y = np.vstack([x,x])
grid['fit'].__globals__['sample'] = lambda *_: (x,u,y)
primary = trial['fit']((x,u,y))
sweep = grid['fit'](0)
for c in (Q(7,100), Q(99,100)):
    cost = (3*min(Q(1,4),c)+abs(Q(4,5)-c)-Q(4,5))/4
    assert cost == Q(7,200)
assert abs(primary['alpha']-174/175)<1e-12
assert abs(primary['cap']-.07)<1e-12 and abs(sweep[0,0,1]-.99)<1e-12
print('C033 distinct roots', primary['cap'],sweep[0,0,1])
# On |x|<=1 the convolution density is at least P(|xi|<=0.5)/3.
sigma = .30/sqrt(48)
lower = (2*ndtr(.5/sigma)-1)/3
assert lower > .32
for n in (1,16,64,256):
    bound = 2*lower*n*log(2)
    assert bound > .44*n
    print('C035 lower bound on E[1/|x|; 2^-n <= |x| <= 1]',n,bound)
assert sqrt(2/pi)*.25/sqrt(12)>0
for p in [5.472997630201906e-22,3.024044095483378e-11]:
    assert not isclose(0,p,rel_tol=1e-8,abs_tol=0)
print('positive tail vs zero rejected')
