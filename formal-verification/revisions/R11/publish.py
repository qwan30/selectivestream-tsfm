from runner import Q,P,V,S,F,base,locked,sha
R=Q.parent/'R10'
import csv,json,ast,sys,re,graphlib,collections
if not __debug__:raise RuntimeError('no optimization')
anchor='f8e2c4de2d920691ea076158186ba009b847cf4c1fcd13d55fc7ca74906595b5'
spec='ff1274eeb776dfccd9e9b8f8fad426816971cc8836010edc24cbb6e22bc0bda6'
assert sha(R/'SHA256SUMS.txt')=='e9bc075804767ad70f10976ffe629789bba819c58f0139f59460245433f465dc'
base()
locked(Q/'R11_LOCK.json',anchor)
locked(Q/'SPEC_LOCK.json',spec)
for line in (R/'SHA256SUMS.txt').read_text().splitlines():
    h,k=line.split('  ',1)
    assert sha(R/k)==h,k
new={15:['quant']}
prior={3:'clipped',42:'endpoints',4:'posterior',63:'constrained',56:'gaussianCost',1:'signBound',2:'pairExample',14:'minimax',52:'mix',60:'bins',61:'pairOptimal'}
expected={'capped','single','shift','shape','symmRisk','ratio','root','c039','branches','full'}|{f'c0{i}' for i in range(26,33)}|{n for names in new.values() for n in names}|set(prior.values())
def read(p):return (Q/p).read_text(encoding='utf-8-sig')
def audit(p,receipt):
    s=read(p)
    assert any('\t0\t' in l and sha(Q/p) in l.lower() for l in read(receipt).splitlines())
    assert re.findall(r'^exit (\d+)',s,re.M)==['0']*4
    files=ast.literal_eval(s.splitlines()[4])
    old=ast.literal_eval((R/'clean.log').read_text(encoding='utf8').splitlines()[4])
    added={'Solution/Quant':Q/'QuantProof.lean','QuantAudit':Q/'QuantAudit.lean'}
    assert files==old|{k+'.lean':sha(v) for k,v in added.items()}
    assert 'combined 9e014322ea1494f763e61d431263272cba7153e53e88225bcc8628f0edbc12dc' in s
    good,bad=s.split('lake env lean Bad.lean')
    assert 'sorryAx' not in good and 'forged' not in good
    decls=re.findall(r"'Proof\.(\w+)' depends on axioms: \[([^\]]+)\]",good)
    assert {n for n,a in decls}==expected
    assert all(set(a.split(', '))<={'propext','Classical.choice','Quot.sound'} for n,a in decls)
    typed=[n for line in re.findall(r'^TYPED (.+)',good,re.M) for n in ast.literal_eval(line)]
    assert set(typed)==expected and len(typed)==len(expected)==29
    assert all('REJECT '+x in s for x in ('FullAudit.lean','Solution/Full.lean','Spec/Steps.lean','Spec/Single.lean','Spec/Crossing.lean','ShiftAudit.lean','sorryAx and forged','Spec/Local.lean','Solution/Local.lean','LocalAudit.lean','Spec/Next.lean','NextAudit.lean','Solution/Next.lean','Spec/Decisions.lean','Spec/Pair.lean','Solution/Pair.lean','PairAudit.lean','Spec/Risk.lean','Solution/Risk.lean','RiskAudit.lean',*[k+'.lean' for k in added]))
    assert 'Proof.bad' in bad and 'Proof.falseClaim' in bad and s.strip().endswith('PASS local type and axiom checks including R11')
    print(p,sha(Q/p),len(typed),'typed')
audit('clean.log','decision.tsv')
if sys.argv[1:]==['--preflight']:sys.exit()
audit('B/grade.log','B/replay.tsv')
for side,h in zip('AB',sys.argv[1:3],strict=True):
    path=side+'/final.md'
    assert sha(Q/path)==h
    assert 'ACCEPT C015 '+anchor in read(path).splitlines()
    print('verdict',path,h)
rows=list(csv.DictReader((R/'CLAIM_TRACEABILITY.csv').open(encoding='utf-8-sig',newline='')))
reg=json.loads((R/'registry.json').read_bytes())
report=json.loads((R/'report.json').read_bytes())
dag={}
scope={15:'Known direction, uniform magnitude on [0,L], 0<c<L≤6, feasible [0,6] actions with at most K fixed levels, including random assignment. Upper grid for K≥2.'}
source=(F.parent/'release/first-return-v9/paper/manuscript.tex')
assert sha(source)=='0ab6ed49b0c2e0ad126beed102153f95a4b7ef455751348a277dcb203b300d89'
lines=source.read_text(encoding='utf-8-sig').splitlines()
for i,(row,d,item) in enumerate(zip(rows,reg,report,strict=True),1):
    cid=row['ID']
    assert cid==d['id']==item['id']==f'C{i:03}'
    dag[cid]=row['dependencies'].split()
    evidence='clean.log, B/grade.log, A/final.md, B/final.md' if i in new else ', '.join('../R10/'+x for x in row['R10_evidence'].split(', '))
    row['R11_evidence']=item['evidence']=evidence
    if i==15:
        row.update(location='manuscript.tex L164–171,175–180',verbatim='\n'.join(lines[163:171]+lines[174:180]),dependencies='C028 C029 C039')
        dag[cid]=row['dependencies'].split()
    if i in new:
        row.update(declaration=', '.join('Proof.'+n for n in new[i]),SPEC_FIDELITY='VERIFIED',PROOF='KERNEL_VERIFIED',REVIEW='CLOSED',ORIGINAL_ARGUMENT='ALTERNATIVE_PROOF',required_or_actual_evidence=evidence,definitions_assumptions=scope[i])
        d['declarations']=['Proof.'+n for n in new[i]]
        item.update(fidelity='VERIFIED',proof='KERNEL_VERIFIED',original_argument='ALTERNATIVE_PROOF',review='CLOSED',overall='VERIFIED_FORMAL',material_findings_open=0,assurance='TRUSTED_TYPED_FALLBACK',axiom_audit='PASS',lock_match=True,declarations=d['declarations'],revision=anchor)
        for side in 'AB':item['review_'+side]=dict(revision=anchor,disposition='CLOSED',evidence=side+'/final.md')
    elif row['PROOF']=='KERNEL_VERIFIED':
        for side in 'AB':item['review_'+side]['evidence']='../R10/'+item['review_'+side]['evidence']
assert len(dag)==66 and set(graphlib.TopologicalSorter(dag).static_order())==set(dag)
assert collections.Counter(x['PROOF'] for x in rows)==dict(KERNEL_VERIFIED=24,REFUTED=2,UNPROVED=3,NOT_APPLICABLE=37)
assert sum(x['REVIEW']=='CLOSED' for x in rows)==24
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
    print('digraph R11 { rankdir=LR',file=f)
    for row in rows:
        c=row['ID']
        print(c,'[label="'+c+' '+row['PROOF']+'"]',file=f)
        for dep in dag[c]: print(dep,'->',c,file=f)
    for lemma in ('shape','symmRisk','ratio','root'): print(lemma,'-> C005',file=f)
    print('}',file=f)
with (Q/'CLAIM_REGISTRY.md').open('x',encoding='utf8') as f:
    print('# SelectiveStream v9 · R11\n\n|ID|Source|Lean|Proof|Empirical|Review|Evidence|\n|---|---|---|---|---|---|---|',file=f)
    for r in rows:
        print('|'+ '|'.join(r[k].replace('|','\\|').replace('\n',' ') for k in ['ID','location','declaration','PROOF','EMPIRICAL','REVIEW','R11_evidence'])+'|',file=f)




