from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import json, math, statistics
import numpy as np
if not __debug__: raise RuntimeError('optimization disabled for audit')
v=Path('../release/first-return-v9')
study=np.load(v/'study/measurements.npy',allow_pickle=False).reshape(12,128,2,4,2)
cells=json.loads((v/'study/results.json').read_bytes())['cells']
drift=np.stack([study[:,:,1,3,0]-study[:,:,1,1,0],study[:,:,1,3,1]-study[:,:,1,2,1]],axis=-1)
for i,c in enumerate(cells):
    for j,key in enumerate(('low_harm_vs_clip','high_harm_vs_linear')):
        expected=c['adaptive'][key]
        assert abs(drift[i,:,j].mean()-expected['mean'])<1e-12
        assert abs(drift[i,:,j].std(ddof=1)/math.sqrt(128)-expected['se'])<1e-12
print('C020 low vs clip, high vs linear, all 24 pairs checked')
means=drift.mean(axis=1)
ses=drift.std(axis=1,ddof=1)/math.sqrt(128)
print('C020 24 means and SE ranges',means.min(),means.max(),ses.min(),ses.max())
assert means.shape==(12,2) and means.min()>0
for i in (3,9):
    gap=study[i,:,0,3,1]-study[i,:,0,2,1]
    print('C020 t3',i,gap.mean(),gap.std(ddof=1)/math.sqrt(128))
# Fixed development policies only. Pair members share E and U, not eta.
ref=json.loads((v/'analysis/population.json').read_bytes())['full']
summary=json.loads((v/'analysis/decisions.json').read_bytes())['fixed_estimates']
batches=[]
for seed in range(512):
    g=np.random.Generator(np.random.PCG64([718103,seed]))
    a=g.random((1024,2))*[1.5,-1.5]
    x=a+g.standard_normal(a.shape)*(.30/math.sqrt(48))
    e=g.standard_normal((1024,1))*(.25/math.sqrt(12))
    u=12*g.random((1024,1))-6
    y=u+.15*g.standard_normal(a.shape)
    shifts=np.array([np.sign(x)*math.sqrt(.42),np.sign(x)*np.minimum(ref['cap'],abs(x)),x*ref['alpha']])
    change=np.stack([((e+shifts)**2-e**2)/12,abs(y-(e+shifts))-abs(y-e)],axis=-1)
    batches.append(change.mean(axis=(1,2)))
for key,calc in [('mean',np.mean(batches,axis=0)),('sd',np.std(batches,axis=0,ddof=1))]:
    err=abs(calc-summary[key]).max()
    print('C047',key,calc.tolist(),err)
    assert err<1e-12
# lower bound from Chebyshev in regression_R5, and a rational bound on log(2).
from fractions import Fraction as Q
assert 2*(Q(1,3)+Q(1,3)**3/3)>Q(69,100)
print('C035 log 2 = 2 atanh(1/3) > 56/81 > .69')

