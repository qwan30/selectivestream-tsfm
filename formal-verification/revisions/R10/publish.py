from runner import Q,P,V as R,S,F,base,locked,sha
import csv,json,ast,sys,re,graphlib,collections
if not __debug__:raise RuntimeError('no optimization')
anchor='000b9450903892d5d5bb4f14b4d7d868715180562b8f0d5535512318739b5282'
spec='4a21b8b7ae0f1a202e9fe33cf545c45e2e4f2f58ce8c893c1a8fdbf067bc02de'
assert sha(R/'SHA256SUMS.txt')=='2233637d6adbf97c18a4d19e2487e143c8b46492d8e05e628c23c550e13dd296'
base()
locked(Q/'R10_LOCK.json',anchor)
locked(Q/'SPEC_LOCK.json',spec)
for line in (R/'SHA256SUMS.txt').read_text().splitlines():
    h,k=line.split('  ',1)
    assert sha(R/k)==h,k
new={3:['clipped','capped'],4:['posterior'],42:['endpoints','clipped'],63:['constrained']}
prior={56:'gaussianCost',1:'signBound',2:'pairExample',14:'minimax',52:'mix',60:'bins',61:'pairOptimal'}
expected={'single','shift','shape','symmRisk','ratio','root','c039','branches','full'}|{f'c0{i}' for i in range(26,33)}|{n for names in new.values() for n in names}|set(prior.values())
def read(p):return (Q/p).read_text(encoding='utf-8-sig')
def audit(p,receipt):
    s=read(p)
    assert any('\t0\t' in l and sha(Q/p) in l.lower() for l in read(receipt).splitlines())
    assert re.findall(r'^exit (\d+)',s,re.M)==['0']*4
    files=ast.literal_eval(s.splitlines()[4])
    old=ast.literal_eval((R/'clean.log').read_text(encoding='utf8').splitlines()[4])
    added={'Spec/Risk':Q/'Risk.lean','Solution/Risk':Q/'RiskProof.lean','RiskAudit':Q/'RiskAudit.lean'}
    assert files==old|{k+'.lean':sha(v) for k,v in added.items()}
    assert 'combined 07313d5903374abb84a6a589020488c1636a6a3ca48271aaf5dd7d0723a951df' in s
    good,bad=s.split('lake env lean Bad.lean')
    assert 'sorryAx' not in good and 'forged' not in good
    decls=re.findall(r"'Proof\.(\w+)' depends on axioms: \[([^\]]+)\]",good)
    assert {n for n,a in decls}==expected
    assert all(set(a.split(', '))<={'propext','Classical.choice','Quot.sound'} for n,a in decls)
    typed=[n for line in re.findall(r'^TYPED (.+)',good,re.M) for n in ast.literal_eval(line)]
    assert set(typed)==expected and len(typed)==len(expected)==28
    assert all('REJECT '+x in s for x in ('FullAudit.lean','Solution/Full.lean','Spec/Steps.lean','Spec/Single.lean','Spec/Crossing.lean','ShiftAudit.lean','sorryAx and forged','Spec/Local.lean','Solution/Local.lean','LocalAudit.lean','Spec/Next.lean','NextAudit.lean','Solution/Next.lean','Spec/Decisions.lean','Spec/Pair.lean','Solution/Pair.lean','PairAudit.lean',*[k+'.lean' for k in added]))
    assert 'Proof.bad' in bad and 'Proof.falseClaim' in bad and s.strip().endswith('PASS local type and axiom checks including R10')
    print(p,sha(Q/p),len(typed),'typed')
audit('clean.log','decision.tsv')
if sys.argv[1:]==['--preflight']:sys.exit()
audit('B/grade.log','B/replay.tsv')
for side,h in zip('AB',sys.argv[1:3],strict=True):
    path=side+'/final.md'
    assert sha(Q/path)==h
    assert 'ACCEPT C003 C004 C042 C063 '+anchor in read(path).splitlines()
    print('verdict',path,h)
rows=list(csv.DictReader((R/'CLAIM_TRACEABILITY.csv').open(encoding='utf-8-sig',newline='')))
reg=json.loads((R/'registry.json').read_bytes())
report=json.loads((R/'report.json').read_bytes())
dag={}
scope={
3:'Independent symmetric continuous-CDF novel law, integrable magnitudes, signed integrable actions, with or without ceiling.',
4:'Conditional law at a prefix, integrable signed deviation, nonnegative penalty. Interior equation plus interval criterion at atoms and endpoints.',
42:'Cap existence and full recall, with zero-budget optimality from clipped. At a ceiling apply to truncated admissible magnitude.',
63:'Given conditional signed laws with continuous CDF a.e., measurable actions in [0,2], integrable risks and common binding multiplier. No numeric inference.'}
for i,(row,d,item) in enumerate(zip(rows,reg,report,strict=True),1):
    cid=row['ID']
    assert cid==d['id']==item['id']==f'C{i:03}'
    dag[cid]=row['dependencies'].split()
    evidence='clean.log, B/grade.log, A/final.md, B/final.md' if i in new else ', '.join('../R9/'+x for x in row['R9_evidence'].split(', '))
    row['R10_evidence']=item['evidence']=evidence
    if i==4:row['conclusion']='Interior FOC where differentiable. One-sided optimality criterion on closed intervals, including atoms and singleton.'
    if i==63:row['conclusion']='Optimality for supplied conditional laws and a common nonnegative multiplier with binding budget.'
    if i in new:
        row.update(declaration=', '.join('Proof.'+n for n in new[i]),SPEC_FIDELITY='VERIFIED',PROOF='KERNEL_VERIFIED',REVIEW='CLOSED',ORIGINAL_ARGUMENT='ALTERNATIVE_PROOF',required_or_actual_evidence=evidence,definitions_assumptions=scope[i])
        d['declarations']=['Proof.'+n for n in new[i]]
        item.update(fidelity='VERIFIED',proof='KERNEL_VERIFIED',original_argument='ALTERNATIVE_PROOF',review='CLOSED',overall='VERIFIED_FORMAL',material_findings_open=0,assurance='TRUSTED_TYPED_FALLBACK',axiom_audit='PASS',lock_match=True,declarations=d['declarations'],revision=anchor)
        for side in 'AB':item['review_'+side]=dict(revision=anchor,disposition='CLOSED',evidence=side+'/final.md')
    elif row['PROOF']=='KERNEL_VERIFIED':
        for side in 'AB':item['review_'+side]['evidence']='../R9/'+item['review_'+side]['evidence']
assert len(dag)==66 and set(graphlib.TopologicalSorter(dag).static_order())==set(dag)
assert collections.Counter(x['PROOF'] for x in rows)==dict(KERNEL_VERIFIED=23,REFUTED=2,UNPROVED=4,NOT_APPLICABLE=37)
assert sum(x['REVIEW']=='CLOSED' for x in rows)==23
print('order',list(graphlib.TopologicalSorter(dag).static_order()))
if '--check' in sys.argv:
    assert json.loads((Q/'report.json').read_bytes())==report
    assert json.loads((Q/'registry.json').read_bytes())==reg
    assert list(csv.DictReader((Q/'CLAIM_TRACEABILITY.csv').open(encoding='utf-8-sig',newline='')))==rows
    sys.exit()
with (Q/'CLAIM_TRACEABILITY.csv').open('x',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
for name,obj in [('registry',reg),('report',report)]:
    with (Q/(name+'.json')).open('x',encoding='utf8') as f: json.dump(obj,f,indent=2)
with (Q/'dependencies.dot').open('x',encoding='utf8') as f:
    print('digraph R10 { rankdir=LR',file=f)
    for row in rows:
        c=row['ID']
        print(c,'[label="'+c+' '+row['PROOF']+'"]',file=f)
        for dep in dag[c]: print(dep,'->',c,file=f)
    for lemma in ('shape','symmRisk','ratio','root'): print(lemma,'-> C005',file=f)
    print('}',file=f)
with (Q/'CLAIM_REGISTRY.md').open('x',encoding='utf8') as f:
    print('# SelectiveStream v9 · R10\n\n|ID|Source|Lean|Proof|Empirical|Review|Evidence|\n|---|---|---|---|---|---|---|',file=f)
    for r in rows:
        print('|'+ '|'.join(r[k].replace('|','\\|').replace('\n',' ') for k in ['ID','location','declaration','PROOF','EMPIRICAL','REVIEW','R10_evidence'])+'|',file=f)




