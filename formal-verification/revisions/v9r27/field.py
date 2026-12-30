from pathlib import Path
from zipfile import ZipFile
import ast,csv,io,re,hashlib,urllib.request,urllib.parse,collections
if not __debug__: raise RuntimeError('optimization disabled for audit')
with ZipFile('../release/selectivestream-first-return-v9-tmlr.zip') as z:
    raw=z.read('archive/study/amplitude/field/audit_metadata.py')
tree=ast.parse(raw)
fields={a.targets[0].id:ast.literal_eval(a.value) for a in tree.body if isinstance(a,ast.Assign) and a.targets[0].id in ('FILES','REVISION')}
assert fields['REVISION']=='fec39821ee492aa4874e562d03695ce2e64a39a1'
base='https://raw.githubusercontent.com/BizITObs/BizITObservabilityData/'+fields['REVISION']+'/'
print('Declared fields only, no scoring, no identity inference or linking by temporal proximity.')
for name,(path,expected) in fields['FILES'].items():
    url=base+urllib.parse.quote(path)
    try:
        with urllib.request.urlopen(url,timeout=60) as response: data=response.read()
    except OSError as e:
        print('UNAVAILABLE',name,str(e))
        continue
    digest=hashlib.sha256(data).hexdigest()
    print(name,len(data),digest,'match',digest==expected,flush=True)
    if digest!=expected or not path.endswith('.csv'): continue
    rows=csv.reader(io.TextIOWrapper(io.BytesIO(data),encoding='utf-8-sig',newline=''))
    header=next(rows)
    other=[i for i,k in enumerate(header) if not re.search(r':(calls\.sum|erroneousCalls\.sum|latency\.(sum|mean))$',k)]
    print('non-KPI columns',[header[i] for i in other])
    count=0
    occurrences=collections.Counter()
    if name in ['application','service']:
        alerts=[i for i in other if header[i]!='timestamp']
        for row in rows:
            assert len(row)==len(header)
            count+=1
            occurrences.update(row[i] for i in alerts)
        print(name,count,'non-timestamp/non-KPI value counts',occurrences.most_common(10),'support size',len(occurrences))
    else:
        for row in rows:
            assert len(row)==len(header)
            count+=1
            occurrences['robotshop']+=any(re.search('robot[ _-]?shop',v,re.I) is not None for v in row)
        print(name,count,'rows with explicit RobotShop token',occurrences['robotshop'])
