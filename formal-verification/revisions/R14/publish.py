from runner import Q,P,V,S,F,base,locked,sha
R=Q.parent/'R12'
import csv,json,ast,sys,re,graphlib,collections
if not __debug__:raise RuntimeError('no optimization')
anchor='1e8f9b8970c876d53f4431540062d42801840aad4dea15346c76065948596db7'
spec='2bed0884aa261c81f854da6bc53aed1c46d6b47ac4cb52b8b4a4c7b68febb92a'
assert sha(R/'SHA256SUMS.txt')=='ffb66ca634253823c78dcf841247aba27480261ae2425172317236ac01190cda'
base()
locked(Q/'R14_LOCK.json',anchor)
locked(Q/'SPEC_LOCK.json',spec)
for line in (R/'SHA256SUMS.txt').read_text().splitlines():
    h,k=line.split('  ',1)
    assert sha(R/k)==h,k
X=Q.parent/'R13'
locked(X/'SPEC_LOCK.json','240b9b0bd7c48ee1c36f24830543c565dd7f1f74f58bc8b16e6e9bb09c4d76e2')
new={6:['unimodal','globalLoad'],7:['optimum']}
prior={44:'gaussianOffset',15:'quant',3:'clipped',42:'endpoints',4:'posterior',63:'constrained',56:'gaussianCost',1:'signBound',2:'pairExample',14:'minimax',52:'mix',60:'bins',61:'pairOptimal'}
expected={'capped','single','shift','shape','symmRisk','ratio','root','c039','branches','full'}|{f'c0{i}' for i in range(26,33)}|{n for names in new.values() for n in names}|set(prior.values())
def read(p):return (Q/p).read_text(encoding='utf-8-sig')
def audit(p,receipt):
    s=read(p)
    assert any('\t0\t' in l and sha(Q/p) in l.lower() for l in read(receipt).splitlines())
    assert re.findall(r'^exit (\d+)',s,re.M)==['0']*4
    files=ast.literal_eval(s.splitlines()[4])
    old=ast.literal_eval((R/'clean.log').read_text(encoding='utf8').splitlines()[4])
    added={'Spec/Load':X/'Load.lean','Solution/Load':X/'LoadProof.lean','LoadAudit':X/'LoadAudit.lean','Solution/Optimal':Q/'OptimalProof.lean','OptimalAudit':Q/'OptimalAudit.lean'}
    assert files==old|{k+'.lean':sha(v) for k,v in added.items()}
    assert 'combined 1643c501e47300947869f6855d4177974ce20f551abd9cf251849e991626b4a4' in s
    good,bad=s.split('lake env lean Bad.lean')
    assert 'sorryAx' not in good and 'forged' not in good
    decls=re.findall(r"'Proof\.(\w+)' depends on axioms: \[([^\]]+)\]",good)
    assert {n for n,a in decls}==expected
    assert all(set(a.split(', '))<={'propext','Classical.choice','Quot.sound'} for n,a in decls)
    typed=[n for line in re.findall(r'^TYPED (.+)',good,re.M) for n in ast.literal_eval(line)]
    assert set(typed)==expected and len(typed)==len(expected)==33
    assert all('REJECT '+x in s for x in ('FullAudit.lean','Solution/Full.lean','Spec/Steps.lean','Spec/Single.lean','Spec/Crossing.lean','ShiftAudit.lean','sorryAx and forged','Spec/Local.lean','Solution/Local.lean','LocalAudit.lean','Spec/Next.lean','NextAudit.lean','Solution/Next.lean','Spec/Decisions.lean','Spec/Pair.lean','Solution/Pair.lean','PairAudit.lean','Spec/Risk.lean','Solution/Risk.lean','RiskAudit.lean','Solution/Quant.lean','QuantAudit.lean','Spec/Offset.lean','Solution/Offset.lean','OffsetAudit.lean',*[k+'.lean' for k in added]))
    assert 'Proof.bad' in bad and 'Proof.falseClaim' in bad and s.strip().endswith('PASS local type and axiom checks including R14')
    print(p,sha(Q/p),len(typed),'typed')
audit('clean.log','decision.tsv')
if sys.argv[1:]==['--preflight']:sys.exit()
audit('B/grade.log','B/replay.tsv')
for side,h in zip('AB',sys.argv[1:3],strict=True):
    path=side+'/final.md'
    assert sha(Q/path)==h
    assert 'ACCEPT C006 C007 '+anchor in read(path).splitlines()
    print('verdict',path,h)
rows=list(csv.DictReader((R/'CLAIM_TRACEABILITY.csv').open(encoding='utf-8-sig',newline='')))
reg=json.loads((R/'registry.json').read_bytes())
report=json.loads((R/'report.json').read_bytes())
dag={}
scope={6:'Two typed variants. Local density on (0,6) allowing atoms at 0, ±6 and beyond, and the separate global-density draft. Original wording AMBIGUOUS_SPEC. Missing derivative term for an atom at zero.',
7:'Candidate.C007 core only. Known M, two positive support values, binding cap, independent Gaussian return noise. Signed admissible competitors. No numerical figure, derivative formula or separate multiplier uniqueness claim.'}
for i,(row,d,item) in enumerate(zip(rows,reg,report,strict=True),1):
    cid=row['ID']
    assert cid==d['id']==item['id']==f'C{i:03}'
    dag[cid]=row['dependencies'].split()
    evidence='clean.log, B/grade.log, A/final.md, B/final.md' if i in new else ', '.join('../R12/'+x for x in row['R12_evidence'].split(', '))
    row['R14_evidence']=item['evidence']=evidence
    if i in new:
        row.update(declaration=', '.join('Proof.'+n for n in new[i]),SPEC_FIDELITY='VERIFIED',PROOF='KERNEL_VERIFIED',REVIEW='CLOSED',ORIGINAL_ARGUMENT='ALTERNATIVE_PROOF',required_or_actual_evidence=evidence,definitions_assumptions=scope[i])
        d['declarations']=['Proof.'+n for n in new[i]]
        item.update(fidelity='VERIFIED',proof='KERNEL_VERIFIED',original_argument='ALTERNATIVE_PROOF',review='CLOSED',overall='VERIFIED_FORMAL',material_findings_open=0,assurance='TRUSTED_TYPED_FALLBACK',axiom_audit='PASS',lock_match=True,declarations=d['declarations'],revision=anchor)
        for side in 'AB':item['review_'+side]=dict(revision=anchor,disposition='CLOSED',evidence=side+'/final.md')
        if i==6:
            source=F.parent/'release/first-return-v9/paper/crossing.tex'
            assert sha(source)=='3c3929eba6484820c6e4d50a60de8211b0aa50aa4724afa21cb503b954cbc617'
            row.update(location='Section 2.1 crossing.tex L36–43',verbatim='\n'.join(source.read_text(encoding='utf-8-sig').splitlines()[35:43]),SPEC_FIDELITY='AMBIGUOUS',REVIEW='OPEN',ORIGINAL_ARGUMENT='INVALID_STEP')
            item.update(fidelity='AMBIGUOUS',review='OPEN',original_argument='INVALID_STEP',overall='PARTIAL',material_findings_open=1)
            for side in 'AB':item['review_'+side]['disposition']='ACCEPT_TYPED_VARIANTS_ONLY'
    elif row['PROOF']=='KERNEL_VERIFIED':
        for side in 'AB':item['review_'+side]['evidence']='../R12/'+item['review_'+side]['evidence']
assert len(dag)==66 and set(graphlib.TopologicalSorter(dag).static_order())==set(dag)
assert collections.Counter(x['PROOF'] for x in rows)==dict(KERNEL_VERIFIED=27,REFUTED=2,NOT_APPLICABLE=37)
assert sum(x['REVIEW']=='CLOSED' for x in rows)==26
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
    print('digraph R14 { rankdir=LR',file=f)
    for row in rows:
        c=row['ID']
        print(c,'[label="'+c+' '+row['PROOF']+' '+row['REVIEW']+'"]',file=f)
        for dep in dag[c]: print(dep,'->',c,file=f)
    for lemma in ('shape','symmRisk','ratio','root'): print(lemma,'-> C005',file=f)
    print('}',file=f)
with (Q/'CLAIM_REGISTRY.md').open('x',encoding='utf8') as f:
    print('# SelectiveStream v9 · R14\n\n|ID|Source|Lean|Proof|Empirical|Review|Evidence|\n|---|---|---|---|---|---|---|',file=f)
    for r in rows:
        print('|'+ '|'.join(r[k].replace('|','\\|').replace('\n',' ') for k in ['ID','location','declaration','PROOF','EMPIRICAL','REVIEW','R14_evidence'])+'|',file=f)




