import runpy
import sys
from pathlib import Path
import numpy as np
base=Path(sys.argv[1])
primary=runpy.run_path(str(base/"trial"/"run.py"))
sign=np.tile((-1.,1.),4096)
x=.009*sign
residual=np.zeros_like(x)
try:
    primary["fit"]((x,residual,np.vstack([x,x])))
except ValueError as e:
    print("n",len(x),"range",float(x.min()),float(x.max()),"cap max harm <=",float(np.abs(x).mean()),"linear max harm <=",float(3*np.abs(x).mean()),"h=.035",type(e).__name__,str(e))
    assert str(e) == "missing primary fit"
else:
    raise AssertionError("Expected unbracketable calibration")
