import ast,hashlib,json,math,statistics as st
from zipfile import ZipFile
from pathlib import Path
import numpy as np
r=Path(__file__).resolve().parents[1]
v=r.parents[2]/'release/first-return-v9'
with ZipFile(v.parent/'selectivestream-first-return-v9-tmlr.zip') as z:
    raw=z.read('archive/study/amplitude/field/audit_metadata.py')
tree=ast.parse(raw)
files=next(ast.literal_eval(a.value) for a in tree.body if isinstance(a,ast.Assign) and a.targets[0].id=='FILES')
audit=(r/'field.log').read_text(encoding='utf8')
for name,(path,digest) in files.items():
    assert digest+' match True' in audit
    print(name,digest)
print('metadata static zero lines',*[raw.decode().splitlines()[i-1].strip() for i in (101,120,121,141)])
x=np.load(v/'study/measurements.npy',allow_pickle=False)
cells=json.loads((v/'study/results.json').read_bytes())['cells']
for policies in [(1,2),(2,2)]:
    means=[];ses=[]
    for i,row in enumerate(x):
        for j,k in enumerate(policies):
            paired=[float(rep[1,3,j])-float(rep[1,k,j]) for rep in row]
            mean=st.fmean(paired)
            se=st.stdev(paired)/math.sqrt(128)
            if policies==(1,2):
                ref=cells[i]['adaptive'][('low_harm_vs_clip','high_harm_vs_linear')[j]]
                assert abs(mean-ref['mean'])<1e-14 and abs(se-ref['se'])<1e-14
            means.append(mean);ses.append(se)
    print('comparators',policies,'minimum and maximum',min(means),max(means),'SE',min(ses),max(ses),'positive',sum(t>0 for t in means))
    assert (min(means)>0)==(policies==(1,2))
for i in (3,9):
    vct=[float(rep[0,3,1])-float(rep[0,2,1]) for rep in x[i]]
    print('C020 t3',i,st.fmean(vct),st.stdev(vct)/math.sqrt(128))
print('C002',(.1+math.sqrt(1.19))/2,'C045 ratio',4/math.sqrt(.15**2+.25**2/12))
