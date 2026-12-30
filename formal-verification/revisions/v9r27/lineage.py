from pathlib import Path
import csv, json, hashlib, statistics as st, math, zipfile
import fitz
if not __debug__: raise RuntimeError('optimization disabled for audit')
v=Path('../release/first-return-v9')
def doc(s): return json.loads((v/s).read_bytes())
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def tsv(s):
    with (v/s).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f,delimiter='\t'))
for arm,n,cells,prefix in [('trial',256,1,'plateau-8260417'),('study',128,12,'sens-9410723')]:
    frozen=doc(arm+'/freeze.json')['frozen_files']
    for f,h in frozen.items(): assert sha(v/arm/f)==h,f
    rows=tsv(arm+'/lineage.tsv')
    exp={(s,prefix+'-'+str(k)+'-'+(str(c)+'-' if cells>1 else '')+str(i))
         for k,s in enumerate(['train_dev','calibration_val','sealed_heldout'])
         for c in range(cells) for i in range(n if k else 1)}
    assert len(rows)==len(exp) and {(r['split'],r['block_id']) for r in rows}==exp
    assert all(r['block_id']==r['source_group_id'] and r['usage_role']=='unit' for r in rows)
    print(arm,len(frozen),'freeze matches',len(rows),'distinct expected keys')
fits=doc('trial/fits.json')
alpha=[f['alpha'] for f in fits]
print('C016',len(alpha),st.median(alpha),sum(a<.75 for a in alpha),sum(f['selected'][1][0]==.75 for f in fits))
cells=doc('study/results.json')['cells']
pairs={}
for c in cells:
    key=(c['return_dist'],c['budget'])
    pairs.setdefault(key,{})[c['novel_dist']]=abs(c['high'][0])
    m=c['mean']
    print('C020',c['cell_idx'],key,c['novel_dist'],m[0][3][1]-m[0][2][1],m[1][3][1]-m[1][2][1])
assert len(pairs)==6
print('C036',[(k,d) for k,d in pairs.items() if d['laplace']>=d['gaussian']])
p=doc('analysis/population.json')
reps=p['refits']
assert [r[0] for r in reps]==list(range(64))
sd=[st.stdev(z) for z in list(zip(*reps))[1:]]
assert max(abs(a-b) for a,b in zip(sd,p['refit_sd']))<1e-12
gaps=[r[3]-r[4] for r in reps]
print('C046',sd,min(gaps),max(gaps))
print('C047 summaries only',doc('analysis/decisions.json')['fixed_estimates'])
print('C048',min(doc('analysis/optimal_rule.json')['reported'],key=lambda r:abs(r['linear_minus_clip'])))
print('C021 local review ledger',[(r['phase'],r['reviewer'],r['outcome']) for r in tsv('review/decision.tsv')])
with fitz.open(v/'paper/manuscript.pdf') as pdf:
    print('pdf',sha(v/'paper/manuscript.pdf'),len(pdf))
    for page in pdf:
        s=page.get_text()
        print(page.number+1,len(s),s[:60].replace('\n',' '),hashlib.sha256(s.encode()).hexdigest())
with zipfile.ZipFile(v.parent/'selectivestream-first-return-v9-overleaf.zip') as z:
    for f in (v/'paper').glob('*.tex'):
        matches=[n for n in z.namelist() if Path(n).name==f.name]
        assert len(matches)==1 and z.read(matches[0])==f.read_bytes()
    print('C022 overleaf matches',len(list((v/'paper').glob('*.tex'))))
with zipfile.ZipFile(v.parent/'selectivestream-first-return-v9-tmlr.zip') as z:
    print('C023 archive member count',sum('archive' in Path(n).parts for n in z.namelist()))
    print('field-related filenames',[n for n in z.namelist() if any(w in n.lower() for w in ['robotshop','bizitobs','eligibil'])][:15])
