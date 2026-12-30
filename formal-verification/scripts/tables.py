"""Cross-check displayed entries directly against the released replication arrays."""
from pathlib import Path
import json, re, math
import numpy as np
from scipy.stats import t
root=Path(__file__).resolve().parents[2]/'release/first-return-v9'
def require(test, label):
    if not test: raise ValueError(label)
def match(x,y):
    return math.isfinite(x) and x>0 and math.isclose(x,y,rel_tol=1e-8,abs_tol=0)
def compare(actual,printed,places):
    require(len(actual)==len(printed),'table length')
    for a,p in zip(actual,printed):
        require(f'{a:.{places}f}'==f'{float(p):.{places}f}',(a,p))
def lines(file):
    return [line for line in (root/'paper'/file).read_text(encoding='utf8').splitlines() if '&' in line]
def decimals(line):
    return re.findall(r'[+-]?\d*\.\d+',line)
trial=np.load(root/'trial/measurements.npy',allow_pickle=False)
table=lines('empirical-results.tex')
for i,line in enumerate(table[2:5]):
    vals=trial.mean(0)[:,i].flatten()
    compare(vals[:2] if i==0 else vals,decimals(line),5)
    if i==0:require((vals[2:]==0).all(),'baseline harm')
print('Table 1 matched')
sweep=json.loads((root/'analysis/adaptation.json').read_bytes())
for line,vals in zip(table[-4:],[sweep['levels'],*sweep['mae']],strict=True):
    compare(vals,decimals(line),4)
print('Table 2 matched')
cells=json.loads((root/'study/results.json').read_bytes())['cells']
study=np.load(root/'study/measurements.npy',allow_pickle=False)
joint=[]
for x,c,line in zip(study,cells,lines('sensitivity-results.tex')[1:],strict=True):
    lo,hi=(x[:,0,2]-x[:,0,1]).T
    a,b=x[:,1,1,0],x[:,1,2,0]
    g=b-a
    h=c['budget']
    def se(v):return v.std(ddof=1)/math.sqrt(len(v))
    def ci(v):
        w=t.ppf(.95,127)*se(v)
        return [v.mean(),v.mean()-w,v.mean()+w]
    checks=[lo,-hi,g+.005,.005-g,h+.015-a,h+.015-b]
    ps=[t.sf(v.mean()/se(v),127) for v in checks]
    for val,k in zip(ps,['low','high','equivalence_lower','equivalence_upper','clip_limit','linear_limit'],strict=True):
        require(match(c['one_sided_p'][k],val),k)
    joint.append(max(ps))
    vals=[h,*ci(lo),*ci(hi),g.mean(),max(ci(a)[2],ci(b)[2])]
    compare(vals,decimals(line)[:-1],5)
for p,c,line in zip(joint,cells,lines('sensitivity-results.tex')[1:],strict=True):
    adj=max(v*sum(u>=v for u in joint) for v in joint if v<=p)
    require(match(c['holm_p'],adj),'adjusted p')
    exp=int(re.search(r'10\^\{(-\d+)\}',line)[1])
    compare([adj/10**exp],decimals(line)[-1:],2)
require(not match(0,cells[7]['holm_p']),'zero accepted')
print('Table 3 matched to printed precision, 72 positive component p-values and 12 adjusted values matched. False zero rejected.')
print('The displayed rounded maximum is not a strict upper bound.')
d=json.loads((root/'analysis/decisions.json').read_bytes())
pop=json.loads((root/'analysis/population.json').read_bytes())
t=lines('population.tex')
rules=['clip','linear','hybrid']
for line,k in zip(t[1:6],['restricted','known','unknown','normal','binary'],strict=True):
    compare([d[k][r]['aba'] for r in rules],decimals(line),5)
compare([row['clip']['harm'] for row in d['known_curve']],decimals(t[6]),3)
for line,r in zip(t[7:10],rules,strict=True):
    compare([row[r]['aba'] for row in d['known_curve'] if row[r]],decimals(line),5)
require(not d['known_curve'][-1]['hybrid'] and '---' in t[9],'missing match')
for line,bins in zip(t[11:13],[d['known_bins'],pop['levels']],strict=True):
    compare([bins[k]['aba'] for k in ['1','2','4','8','16','continuous']],decimals(line),5)
print('Tables 4, 5 and 6 match the replayed population and decision outputs.')
