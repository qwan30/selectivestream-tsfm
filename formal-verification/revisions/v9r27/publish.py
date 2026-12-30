"""Publish a versioned view after reading both independent dispositions."""
if not __debug__: raise RuntimeError('optimization disabled for audit')
from run import R,F,sha,verify
import ast,csv,json,re,collections,graphlib,sys
anchor='ef084800007a33a99836e4dd01e3317147de03871f23dd8d54d232c304db5103'
verify()
assert sha(R/'R5_LOCK.json')==anchor
locked=set()
for file in ['SPEC_LOCK.json','PARTIAL_LOCK.json','R5_LOCK.json']:
    for name,digest in json.loads((R/file).read_bytes())['files'].items():
        assert sha(name)==digest,name
        locked.add(digest)
expected={'single','shift','shape','symmRisk','ratio','root','c039','branches'}|{f'c0{i}' for i in range(26,33)}
def check(path):
    s=path.read_text(encoding='utf-8-sig')
    assert re.findall(r'^exit (\d+)',s,re.M)==['0']*13
    assert set(ast.literal_eval(s.splitlines()[4]).values())<=locked
    good,bad=s.split('lake env lean Bad.lean')
    assert 'sorryAx' not in good and 'forged' not in good
    decls=re.findall(r"'Proof\.(\w+)' depends on axioms: \[([^\]]+)\]",good)
    assert {n for n,a in decls}==expected
    assert all(set(a.split(', '))=={'propext','Classical.choice','Quot.sound'} for n,a in decls)
    typed=[n for line in re.findall(r'^TYPED (.+)',good,re.M) for n in ast.literal_eval(line)]
    assert set(typed)==expected and len(typed)==len(expected)
    assert all('REJECT '+x in s for x in ('Spec/Steps.lean','Spec/Single.lean','Spec/Crossing.lean','ShiftAudit.lean','sorryAx and forged'))
    assert 'Proof.bad' in bad and 'Proof.falseClaim' in bad and s.strip().endswith('PASS local type and axiom checks only, no C005')
    print(path.name,sha(path),'typed',len(typed))
check(R/'R5.log')
assert (R/'R5.exit').read_text().strip()=='0'
if '--preflight' in sys.argv:
    print('single log inspected, no publication')
    sys.exit(0)
check(R/'B/R5-grade.log')
receipt=(R/'B/R5-grade.tsv').read_text(encoding='utf-8-sig').lower()
assert '\t0\t' in receipt and sha(R/'B/R5-grade.log') in receipt
for side,digest in zip('AB',sys.argv[1:3],strict=True):
    p=R/side/'final.md'
    assert sha(p)==digest
    content=p.read_text(encoding='utf-8-sig').lower()
    assert all(term in content for term in (anchor,'c040','c050','accept','c005'))
    print('manual verdict read',side,digest)
rows=list(csv.DictReader(open('CLAIM_TRACEABILITY.csv',encoding='utf-8-sig',newline='')))
registry=[]; report=[]; dag={}
for row in rows:
    cid=row['ID']
    i=int(cid[1:])
    row['baseline_dependencies']=row['dependencies']
    row['baseline_proof']=row['PROOF']
    if i in (40,50):
        row.update(SPEC_FIDELITY='VERIFIED',PROOF='KERNEL_VERIFIED',REVIEW='CLOSED',ORIGINAL_ARGUMENT='ALTERNATIVE_PROOF',dependencies='')
        if i==40:
            row.update(declaration='Proof.single',definitions_assumptions='M in {0,m} a.s., 0<m<=6, P(M=m)>0, c>=0',quantifiers='All such laws and all s>=0',conclusion='slope=min(m,c)/m, equal actions a.s. and equal risks. Second sentence is C041.')
        else:
            row.update(declaration='Proof.shift',definitions_assumptions='Both primary rules, exact real residual arrays, fit on its success domain',quantifiers='All sample index types, translations, residual fits and shift functions',conclusion='Unchanged fitted parameter, translated forecast, unchanged excess.')
        row['required_or_actual_evidence']='R5.log + B/R5-grade.log + A/final.md + B/final.md'
    if i==52:
        row['definitions_assumptions']='0<=p<1 independent of prefix, same baseline, finite branch risks'
        row['dependencies']='C032'
    if i==60: row['dependencies']=''
    if i==5: row['declaration']='Candidate.C005 unproved. Partial Proof.shape, Proof.symmRisk, Proof.ratio, Proof.root and C066'
    if i==6: row['SPEC_FIDELITY']='AMBIGUOUS'
    if i==61: row['dependencies']='C002 C039'
    dag[cid]=row['dependencies'].split()
    formal=row['PROOF']=='KERNEL_VERIFIED'
    refuted=row['PROOF']=='REFUTED'
    evidence='R5.log, B/R5-grade.log, A/final.md, B/final.md' if formal else 'CORRECTED_SPEC.md, regression_R5.log' if refuted else 'ANALYSIS.md' if i in [5,6] else 'DAG_AUDIT.md' if row['PROOF']=='UNPROVED' else 'EMPIRICAL.md'
    row['v9r27_evidence']=evidence
    status='VERIFIED_FORMAL' if formal else 'REFUTED' if refuted else 'PARTIAL' if i in (5,6) or row['EMPIRICAL'] in ('PARTIALLY_REPRODUCED','REPRODUCED') else 'BLOCKED'
    declarations=[row['declaration']] if formal else []
    registry.append(dict(id=cid,declarations=declarations))
    item=dict(id=cid,fidelity=row['SPEC_FIDELITY'],proof=row['PROOF'],original_argument=row['ORIGINAL_ARGUMENT'],empirical={'PARTIALLY_REPRODUCED':'PARTIAL','NOT_TESTABLE':'INCONCLUSIVE'}.get(row['EMPIRICAL'],row['EMPIRICAL']),review=row['REVIEW'],overall=status,evidence=evidence)
    if formal:
        item.update(revision=anchor,material_findings_open=0,assurance='TRUSTED_TYPED_FALLBACK',axiom_audit='PASS',lock_match=True,declarations=declarations)
        for s in 'AB': item['review_'+s]=dict(revision=anchor,disposition='CLOSED',evidence=s+'/final.md')
    if refuted: item.update(counterexample_evidence='../../counterexamples/README.md + regression_R5.log',original_premises_checked=True)
    report.append(item)
assert set(dag)==set(graphlib.TopologicalSorter(dag).static_order())
print('DAG',list(graphlib.TopologicalSorter(dag).static_order()))
for key in ['PROOF','REVIEW','EMPIRICAL']: print(key,collections.Counter(r[key] for r in rows))
with (R/'CLAIM_TRACEABILITY.csv').open('x',encoding='utf-8-sig',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
for name,obj in [('registry',registry),('report',report)]:
    with (R/(name+'.json')).open('x',encoding='utf8') as f: json.dump(obj,f,indent=2)
with (R/'dependencies.dot').open('x',encoding='utf8') as f:
    print('digraph v9r27 { rankdir=LR',file=f)
    for row in rows:
        c=row['ID']
        print(c,'[label="'+c+' '+row['PROOF']+'"]',file=f)
        for dep in dag[c]: print(dep,'->',c,file=f)
    for lemma in ('shape','symmRisk','ratio','root'): print(lemma,'-> C005 [style=dashed]',file=f)
    print('}',file=f)
with (R/'CLAIM_REGISTRY.md').open('x',encoding='utf8') as f:
    print('# SelectiveStream v9 · R5\n\n|ID|Source|Lean|Proof|Empirical|Review|Evidence|\n|---|---|---|---|---|---|---|',file=f)
    for r in rows:
        print('|'+ '|'.join(r[k].replace('|','\\|').replace('\n',' ') for k in ['ID','location','declaration','PROOF','EMPIRICAL','REVIEW','v9r27_evidence'])+'|',file=f)
