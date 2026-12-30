from pathlib import Path
import numpy as np
import runpy,hashlib
from scipy.optimize import brentq
src=Path(__file__).resolve().parents[4]/'release/first-return-v9'
sampler=runpy.run_path(str(src/'analysis/adaptation.py'))['sample']
errors=[]
for i in range(128):
    x,u,_=sampler(i,1,8192)
    def excess(c):
        return np.mean(abs(u-np.clip(x,-c,c))-abs(u))-.035
    lo=0.
    for hi in np.arange(1,31)/10:
        if excess(hi)>=0:
            break
        lo=hi
    else:
        raise ValueError('missing bracket')
    for j in range(45):
        mid=(lo+hi)/2
        if excess(mid)<0: lo=mid
        else: hi=mid
    assert excess(max(abs(x)))>0
    root=brentq(excess,0,max(abs(x)))
    errors.append(abs(hi-root))
print('only calibration split 1',len(errors),'max',max(errors),'argmax',np.argmax(errors))
assert max(errors)==4.639622019908529e-13
