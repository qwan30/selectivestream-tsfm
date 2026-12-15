"""Independent check from the committed matrices and receipts, with no simulator imports."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.stats import t

root = Path(__file__).resolve().parents[2]
run = root / "results/resolution"
results = json.loads((run/"metrics.json").read_bytes())
policies = json.loads((run/"policies.json").read_bytes())
for record in [results, json.loads((run/"commit.json").read_bytes())]:
    for rel, expected in record["files"].items():
        assert hashlib.sha256((root/rel).read_bytes()).hexdigest() == expected


def check(delta, stats, confidence=.95):
    left, right = np.split((delta[::2]+delta[1::2])/2, 2)
    n = len(left)
    v, w = left.var(ddof=1)/n, right.var(ddof=1)/n
    se = np.sqrt(v+w)/2
    mean = delta.mean()
    if se == 0:
        lo = hi = mean
        df = None
    else:
        df = (n-1)*(v+w)**2/(v*v+w*w)
        lo,hi = t.interval(confidence, df, loc=mean, scale=se)
    np.testing.assert_allclose([mean,lo,hi,se],[stats[k] for k in ("mean","lower","upper","se")],
                               atol=1e-12, rtol=0)
    return mean,se,df


assert set(results["cells"]) == set(map(str,range(85,92)))
for cell, report in results["cells"].items():
    data = np.load(run/f"forecast-{cell}.npy")
    b, s, two, clip = data.T[:4]
    x = data[:, -1]
    a, z = np.load(run/f"targets-{cell}.npy").T
    p = policies["binary" if 86 <= int(cell) <= 89 else "continuous"]
    assert len(x) == 2 * (65536 if int(cell) <= 86 else 32768)
    assert np.array_equal(b[::2], b[1::2])
    np.testing.assert_array_equal(s, b + np.sign(x)*p["sign"])
    np.testing.assert_array_equal(two, b + np.sign(x)*np.where(abs(x)>=p["threshold"],p["high"],p["low"]))
    np.testing.assert_allclose(clip,b+np.clip(x,-p["cap"],p["cap"]),rtol=0,atol=1e-14)
    if data.shape[1] == 6:
        np.testing.assert_array_equal(data[:,4], b+np.sign(x)*np.where(abs(x)>=.5,np.sqrt(.83),.1))
    for key, y in zip(("anchor","sign","two","clip","fixed"), data.T[:-1]):
        row = report["methods"][key]
        np.testing.assert_allclose([abs(y-a).mean(),abs(y-z).mean()],[row["aba"],row["abc"]],rtol=1e-11)
        h = abs(y-z)-abs(b-z)
        check(h,row["harm"])
        for k,mask in [("below",abs(x)<p["cap"]),("at",abs(x)>=p["cap"])]:
            assert mask.sum()==report["groups"][k]["members"]
            np.testing.assert_allclose(h[mask].mean(),report["groups"][k]["harm"][key],atol=1e-12)
        if key in ("sign","two"):
            for endpoint,target in (("aba",a),("abc",z)):
                check(abs(clip-target)-abs(y-target),report["clip_minus"][key][endpoint])
    if cell == "85":
        mean,se,df=check(abs(clip-z)-abs(two-z),report["tost"]["interval90"],.9)
        assert abs(t.sf((.005-abs(mean))/se,df)-report["tost"]["p_tost"])<1e-12
        print(report["tost"],report["checks"])
    print(cell, "PASS", report["pairs"],[(k,round(v["aba"],6),round(v["harm"]["mean"],6))
          for k,v in report["methods"].items()])
