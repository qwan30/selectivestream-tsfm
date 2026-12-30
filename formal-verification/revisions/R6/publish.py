from check import R,S,F,sha,verify
import csv,json,ast,sys,re,graphlib,collections
if not __debug__: raise RuntimeError('no optimization')
anchor='9246e6edefa6b0f8cf13a9041128633b084be8e1de5a265936b10aaa9d187989'
assert sha(R/'R6_LOCK.json')==anchor
verify()
locked=set()
for p in [R/'R6_LOCK.json',R/'SPEC_LOCK.json',S/'R5_LOCK.json',S/'PARTIAL_LOCK.json',S/'SPEC_LOCK.json']:
    for f,h in json.loads(p.read_bytes())['files'].items():
        assert sha(f)==h,f
        locked.add(h)
expected={'single','shift','shape','symmRisk','ratio','root','c039','branches','full'}|{f'c0{i}' for i in range(26,33)}
def read(p):return (R/p).read_text(encoding='utf-8-sig')
def audit(p,receipt):
    s=read(p)
    assert any('\t0\t' in l and sha(R/p) in l.lower() for l in read(receipt).splitlines())
    assert re.findall(r'^exit (\d+)',s,re.M)==['0']*15
    files=ast.literal_eval(s.splitlines()[4])
    assert set(files.values())<=locked
    assert files['Solution/Full.lean']==sha(R/'Full.lean')
    assert files['FullAudit.lean']==sha(S/'FullAudit.lean')
    good,bad=s.split('lake env lean Bad.lean')
    assert 'sorryAx' not in good and 'forged' not in good
    decls=re.findall(r"'Proof\.(\w+)' depends on axioms: \[([^\]]+)\]",good)
    assert {n for n,a in decls}==expected
    assert all(set(a.split(', '))<={'propext','Classical.choice','Quot.sound'} for n,a in decls)
    typed=[n for line in re.findall(r'^TYPED (.+)',good,re.M) for n in ast.literal_eval(line)]
    assert set(typed)==expected and len(typed)==len(expected)
    assert all('REJECT '+x in s for x in ('FullAudit.lean','Solution/Full.lean','Spec/Steps.lean','Spec/Single.lean','Spec/Crossing.lean','ShiftAudit.lean','sorryAx and forged'))
    assert 'Proof.bad' in bad and 'Proof.falseClaim' in bad and s.strip().endswith('PASS local type and axiom checks including full C005')
    print(p,sha(R/p),len(typed),'typed')
audit('clean.log','decision.tsv')
if sys.argv[1:]==['--preflight']:sys.exit()
audit('B/grade.log','B/replay.tsv')
for side,h in zip('AB',sys.argv[1:3],strict=True):
    path=side+'/final.md'
    assert sha(R/path)==h
    assert 'ACCEPT C005 '+anchor in read(path).splitlines()
    print('verdict',path,h)
rows=list(csv.DictReader((S/'CLAIM_TRACEABILITY.csv').open(encoding='utf-8-sig',newline='')))
reg=json.loads((S/'registry.json').read_bytes())
report=json.loads((S/'report.json').read_bytes())
dag={}
for i,(row,d,item) in enumerate(zip(rows,reg,report,strict=True),1):
    cid=row['ID']
    assert cid==d['id']==item['id']==f'C{i:03}'
    dag[cid]=row['dependencies'].split()
    formal=i==5 or row['PROOF']=='KERNEL_VERIFIED'
    evidence='clean.log, B/grade.log, A/final.md, B/final.md' if formal else ', '.join('../v9r27/'+x for x in row['v9r27_evidence'].split(', '))
    row['R6_evidence']=item['evidence']=evidence
    if i==5:
        row.update(definitions_assumptions='M a.e. in [0,6] with two distinct positive support values. Independent standard Gaussian return noise. Binding 0<c<ess sup M or nonbinding c>=ess sup M.',conclusion='Unique positive reversal and strict MAE order on either side for binding. Slope one, actions equal a.s. and MAE equal at every nonnegative scale for nonbinding.',declaration='Proof.full',SPEC_FIDELITY='VERIFIED',PROOF='KERNEL_VERIFIED',REVIEW='CLOSED',ORIGINAL_ARGUMENT='ALTERNATIVE_PROOF',required_or_actual_evidence=evidence)
        d['declarations']=['Proof.full']
        item.update(fidelity='VERIFIED',proof='KERNEL_VERIFIED',original_argument='ALTERNATIVE_PROOF',review='CLOSED',overall='VERIFIED_FORMAL',material_findings_open=0,assurance='TRUSTED_TYPED_FALLBACK',axiom_audit='PASS',lock_match=True,declarations=d['declarations'],revision=anchor)
        for side in 'AB':item['review_'+side]=dict(revision=anchor,disposition='CLOSED',evidence=side+'/final.md')
    elif formal:
        for side in 'AB':item['review_'+side]['evidence']='../v9r27/'+side+'/final.md'
    elif row['PROOF']=='REFUTED':
        item['counterexample_evidence']='../../counterexamples/README.md + ../v9r27/regression_R5.log'
assert len(dag)==66 and set(graphlib.TopologicalSorter(dag).static_order())==set(dag)
assert collections.Counter(x['PROOF'] for x in rows)==dict(KERNEL_VERIFIED=12,REFUTED=2,UNPROVED=15,NOT_APPLICABLE=37)
assert sum(x['REVIEW']=='CLOSED' for x in rows)==12
print('order',list(graphlib.TopologicalSorter(dag).static_order()))
if '--check' in sys.argv:
    assert json.loads((R/'report.json').read_bytes())==report
    assert json.loads((R/'registry.json').read_bytes())==reg
    assert list(csv.DictReader((R/'CLAIM_TRACEABILITY.csv').open(encoding='utf-8-sig',newline='')))==rows
    sys.exit()
with (R/'CLAIM_TRACEABILITY.csv').open('x',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
for name,obj in [('registry',reg),('report',report)]:
    with (R/(name+'.json')).open('x',encoding='utf8') as f: json.dump(obj,f,indent=2)
with (R/'dependencies.dot').open('x',encoding='utf8') as f:
    print('digraph R6 { rankdir=LR',file=f)
    for row in rows:
        c=row['ID']
        print(c,'[label="'+c+' '+row['PROOF']+'"]',file=f)
        for dep in dag[c]: print(dep,'->',c,file=f)
    for lemma in ('shape','symmRisk','ratio','root'): print(lemma,'-> C005',file=f)
    print('}',file=f)
with (R/'CLAIM_REGISTRY.md').open('x',encoding='utf8') as f:
    print('# SelectiveStream v9 · R6\n\n|ID|Source|Lean|Proof|Empirical|Review|Evidence|\n|---|---|---|---|---|---|---|',file=f)
    for r in rows:
        print('|'+ '|'.join(r[k].replace('|','\\|').replace('\n',' ') for k in ['ID','location','declaration','PROOF','EMPIRICAL','REVIEW','R6_evidence'])+'|',file=f)



