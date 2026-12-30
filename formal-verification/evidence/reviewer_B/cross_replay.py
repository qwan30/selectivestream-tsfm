from fractions import Fraction as F
import hashlib
import json
import math
from pathlib import Path
import runpy
import sys
import numpy as np
base, work = map(Path,sys.argv[1:])
trial = runpy.run_path(str(base / "trial" / "run.py"))
sweep = runpy.run_path(str(base / "analysis" / "adaptation.py"))
sgn = np.tile((-1.,1.),4096)
x = sgn * np.repeat((.25,1.),(6144,2048))
for second in (.8,1.):
    u = sgn * np.repeat((-1.,second),(6144,2048))
    data = (x,u,np.vstack([x,x]))
    fit = trial["fit"](data)
    sweep["fit"].__globals__["sample"] = lambda *args: data
    print("novel2",second,"primary alpha/cap",fit["alpha"],fit["cap"])
    try:
        cap = sweep["fit"](0)[0,0,1]
    except AssertionError:
        assert second == 1.
        print("exploratory fit raised AssertionError")
    else:
        print("exploratory slope-one cap",cap)
        assert second == .8 and abs(cap-.99)<1e-10 and abs(fit["cap"]-.07)<1e-10
harm = lambda d: sum(n*(abs(u-min(x,d))-abs(u)) for n,x,u in ((F(3,4),F(1,4),F(-1)),(F(1,4),F(1),F(4,5))))
print("exact harm at two roots",harm(F(7,100)),harm(F(99,100)))
assert harm(F(7,100)) == harm(F(99,100)) == F(7,200)
lock = json.loads((work / "SPEC_LOCK.json").read_bytes())
sha=lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
assert all(sha(work/f)==v for f,v in lock["files"].items())
print("lock",sha(work/"SPEC_LOCK.json"),"solution",sha(work/"Solution.lean"),len(lock["files"]),"locked inputs",len(lock["claims"]),"declarations")
print("A7 W=1 M=2 h=2 max attainable gain <=W=1; bound =",math.sqrt(2*1*2))
