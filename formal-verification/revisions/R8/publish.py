from runner import Q,P,R,S,F,base,locked,sha
import csv,json,ast,sys,re,graphlib,collections
if not __debug__:raise RuntimeError('no optimization')
anchor='96b146b87688e459b494dde3d650b46473bfa29902cfe35b421127473e6f041e'
spec='79a5a5c2d8d0cb9d874e79c77b104328e96aafde61f2ff51a53c2503b2e30e35'
base()
locked(Q/'R8_LOCK.json',anchor)
locked(Q/'SPEC_LOCK.json',spec)
for line in (R/'SHA256SUMS.txt').read_text().splitlines():
    h,k=line.split('  ',1)
    assert sha(R/k)==h,k
new={1:'signBound',2:'pairExample',14:'minimax',52:'mix',60:'bins',61:'pairOptimal'}
expected={'single','shift','shape','symmRisk','ratio','root','c039','branches','full'}|{f'c0{i}' for i in range(26,33)}|set(new.values())
def read(p):return (Q/p).read_text(encoding='utf-8-sig')
def audit(p,receipt):
    s=read(p)
    assert any('\t0\t' in l and sha(Q/p) in l.lower() for l in read(receipt).splitlines())
    assert re.findall(r'^exit (\d+)',s,re.M)==['0']*4
    files=ast.literal_eval(s.splitlines()[4])
    old=ast.literal_eval((R/'clean.log').read_text(encoding='utf8').splitlines()[4])
    added={'Spec/Decisions':F/'extension/Decisions.lean','Spec/Next':P/'Next.lean','Solution/Next':P/'NextProof.lean','NextAudit':P/'NextAudit.lean','Spec/Pair':Q/'Pair.lean','Solution/Pair':Q/'PairProof.lean','PairAudit':Q/'PairAudit.lean'}
    assert files==old|{k+'.lean':sha(v) for k,v in added.items()}
    assert 'combined a13ccd9f4bc3b514ed6a22ed884145c5c02795a45eaa3af20573966755cb1076' in s
    good,bad=s.split('lake env lean Bad.lean')
    assert 'sorryAx' not in good and 'forged' not in good
    decls=re.findall(r"'Proof\.(\w+)' depends on axioms: \[([^\]]+)\]",good)
    assert {n for n,a in decls}==expected
    assert all(set(a.split(', '))<={'propext','Classical.choice','Quot.sound'} for n,a in decls)
    typed=[n for line in re.findall(r'^TYPED (.+)',good,re.M) for n in ast.literal_eval(line)]
    assert set(typed)==expected and len(typed)==len(expected)==22
    assert all('REJECT '+x in s for x in ('FullAudit.lean','Solution/Full.lean','Spec/Steps.lean','Spec/Single.lean','Spec/Crossing.lean','ShiftAudit.lean','sorryAx and forged',*[k+'.lean' for k in added]))
    assert 'Proof.bad' in bad and 'Proof.falseClaim' in bad and s.strip().endswith('PASS local type and axiom checks including R7 and R8')
    print(p,sha(Q/p),len(typed),'typed')
audit('clean.log','decision.tsv')
if sys.argv[1:]==['--preflight']:sys.exit()
audit('B/grade.log','B/replay.tsv')
for side,h in zip('AB',sys.argv[1:3],strict=True):
    path=side+'/final.md'
    assert sha(Q/path)==h
    assert 'ACCEPT C001 C002 C014 C052 C060 C061 '+anchor in read(path).splitlines()
    print('verdict',path,h)
rows=list(csv.DictReader((R/'CLAIM_TRACEABILITY.csv').open(encoding='utf-8-sig',newline='')))
reg=json.loads((R/'registry.json').read_bytes())
report=json.loads((R/'report.json').read_bytes())
dag={}
scope={
1:'Uniform independent novel as a normalized inner integral. General upper bound, sign-only attainment W=6, h in [0,1/3].',
2:'Two equiprobable magnitudes times a common seed for sign and private randomness. Bounded signed actions, exact uniform price.',
14:'Common observed seed, hidden return coordinate only varies with scale. Random choice between two fixed rules before independent evaluation. Transport is separate C043.',
52:'Constant prefix-independent mixture, integrable losses, common baseline. Ordering and minimizers for 0<=p<1.',
60:'Finite nested K to K*r magnitude bins, ties right, common scoring and budget, nonempty and bounded below. No finite-sample claim.',
61:'Clipping sign sufficiency, uniform budget identity and two-point optimality against signed bounded randomized competitors.'}
for i,(row,d,item) in enumerate(zip(rows,reg,report,strict=True),1):
    cid=row['ID']
    assert cid==d['id']==item['id']==f'C{i:03}'
    if i==61:row['dependencies']='C001 C002 C039'
    if i==2:row['dependencies']='C001 C026 C031'
    dag[cid]=row['dependencies'].split()
    evidence='clean.log, B/grade.log, A/final.md, B/final.md' if i in new else ', '.join('../R6/'+x for x in row['R6_evidence'].split(', '))
    row['R8_evidence']=item['evidence']=evidence
    if i in new:
        row.update(declaration='Proof.'+new[i],SPEC_FIDELITY='VERIFIED',PROOF='KERNEL_VERIFIED',REVIEW='CLOSED',ORIGINAL_ARGUMENT='ALTERNATIVE_PROOF',required_or_actual_evidence=evidence,definitions_assumptions=scope[i])
        if i==14:row['conclusion']='Identical observed training laws and positive minimax regret bound for the two policies on opposite sides.'
        d['declarations']=[row['declaration']]
        item.update(fidelity='VERIFIED',proof='KERNEL_VERIFIED',original_argument='ALTERNATIVE_PROOF',review='CLOSED',overall='VERIFIED_FORMAL',material_findings_open=0,assurance='TRUSTED_TYPED_FALLBACK',axiom_audit='PASS',lock_match=True,declarations=d['declarations'],revision=anchor)
        for side in 'AB':item['review_'+side]=dict(revision=anchor,disposition='CLOSED',evidence=side+'/final.md')
    elif row['PROOF']=='KERNEL_VERIFIED':
        for side in 'AB':item['review_'+side]['evidence']='../R6/'+item['review_'+side]['evidence']
assert len(dag)==66 and set(graphlib.TopologicalSorter(dag).static_order())==set(dag)
assert collections.Counter(x['PROOF'] for x in rows)==dict(KERNEL_VERIFIED=18,REFUTED=2,UNPROVED=9,NOT_APPLICABLE=37)
assert sum(x['REVIEW']=='CLOSED' for x in rows)==18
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
    print('digraph R8 { rankdir=LR',file=f)
    for row in rows:
        c=row['ID']
        print(c,'[label="'+c+' '+row['PROOF']+'"]',file=f)
        for dep in dag[c]: print(dep,'->',c,file=f)
    for lemma in ('shape','symmRisk','ratio','root'): print(lemma,'-> C005',file=f)
    print('}',file=f)
with (Q/'CLAIM_REGISTRY.md').open('x',encoding='utf8') as f:
    print('# SelectiveStream v9 · R8\n\n|ID|Source|Lean|Proof|Empirical|Review|Evidence|\n|---|---|---|---|---|---|---|',file=f)
    for r in rows:
        print('|'+ '|'.join(r[k].replace('|','\\|').replace('\n',' ') for k in ['ID','location','declaration','PROOF','EMPIRICAL','REVIEW','R8_evidence'])+'|',file=f)




