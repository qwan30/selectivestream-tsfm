import csv,json,re,os,hashlib
from pathlib import Path
os.chdir(Path(__file__).resolve().parents[1])
src=Path('../release/first-return-v9')
matrix=list(csv.DictReader((src/'claim-evidence-matrix.tsv').open(encoding='utf8'),delimiter='\t'))
lock=json.loads(Path('SPEC_LOCK.json').read_bytes())
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
anchor='af8933678f64d78082736e0b615b2b1fafbe9ec6bc16a487fcc4cc15c4a1289a'
solution='d136d635d04b78892bda6e82d0b514fdb9764f3de478cce69ae3e785afbe8c92'
if digest('SPEC_LOCK.json')!=anchor or digest('Solution.lean')!=solution or any(digest(f)!=v for f,v in lock['files'].items()):
    raise ValueError('Revision not reviewed')
for letter in 'AB':
    review=Path('reviews/final_review_'+letter+'.md').read_text(encoding='utf8').lower()
    if solution not in review or anchor not in review:raise ValueError('Stale review')
for log in ['evidence/kernel.log','evidence/reviewer_B/lean-final.log']:
    data=Path(log).read_text(encoding='utf8')
    for token in ['PASS seven local propositions only','REJECT sorryAx','REJECT Challenge.lean','REJECT Spec/Claims.lean']:
        if token not in data:raise ValueError(token)
rows=[]
def key(i):return f'C{i:03}'
deps={1:[31],2:[26,31],3:[],4:[3],5:[28,39],6:[3,5],7:[5,39],8:[],9:[33],10:[30,35],11:[10],12:[10],13:[10],14:[5,27],15:[28,29],16:[8],18:[],19:[],20:[18,19],39:[28]}
quotes=['Then every policy','For a sign-only','An optimal action','At a differentiable','There is exactly','The same unique','neither comparator','All fits completed','In Table','For any shift','With noisy history we also','A finer partition','Keeping the restricted','Their training data','Any feasible rule','At high noise 249','Zero events qualified','All 12 cells','heavy-tailed $t_3','optimizing across']
def add(i,loc,quote,kind,claim,assum,evidence,emp='NOT_TESTABLE',quant='as stated in source',level='supporting',dep=None):
    cid=key(i)
    local=cid in lock['claims']
    math=kind in ['theorem','algebra','algorithm','mathematics']
    proof='UNPROVED' if math else 'NOT_APPLICABLE'
    if i in [33,35]: proof='REFUTED'
    ok=Path('evidence/kernel.log').exists() and Path('evidence/kernel.log').read_text(encoding='utf8').strip().endswith('PASS seven local propositions only')
    if local and ok:proof='KERNEL_VERIFIED'
    rows.append(dict(ID=cid,location=loc,verbatim=quote,kind=kind,definitions_assumptions=assum,quantifiers=quant,conclusion=claim,dependencies=' '.join(map(key,deps.get(i,[]) if dep is None else dep)),importance=level,required_or_actual_evidence=evidence,declaration=lock['claims'].get(cid,['','—'])[1],SPEC_FIDELITY='VERIFIED' if local else 'AMBIGUOUS' if i in [33,34,35,36,38] else 'NOT_REVIEWED',PROOF=proof,ORIGINAL_ARGUMENT='ALTERNATIVE_PROOF' if local and ok else 'NOT_CHECKED',EMPIRICAL=emp,REVIEW='CLOSED' if local and ok else 'BLOCKED'))
texts={p.stem:p.read_text(encoding='utf8') for p in (src/'paper').glob('*.tex')}
def find(needle):
    for file,s in texts.items():
        for n,line in enumerate(s.splitlines(),1):
            if needle in line:
                lines=s.splitlines()
                a=b=n-1
                while a and lines[a-1].strip(): a-=1
                while b+1<len(lines) and lines[b+1].strip(): b+=1
                if needle=='neither comparator': b=next(j-1 for j in range(b,len(lines)) if 'begin{figure}' in lines[j])
                return f'{file}.tex L{a+1}–{b+1}',chr(10).join(lines[a:b+1])
    raise ValueError(needle)
for i,r in enumerate(matrix,1):
    loc,q=find(quotes[i-1]) if i<=20 else ('claim-evidence-matrix.tsv row '+str(i),r['claim_summary'])
    empir='REPRODUCED' if i in [8,16,20] else 'PARTIALLY_REPRODUCED' if i in [9,10,11,12,13,18,19,22,24] else 'NOT_TESTABLE'
    ev='reviews/reviewer_A_round1.md + B round 1; full kernel proof missing' if r['inference_type']=='theorem' else 'evidence/metrics.log + reviewer_B/recomputed.json + trial/study audit logs' if i in [8,16,18,19,20] else 'evidence/finish.log and analysis logs' if i in range(9,14) else 'reviewer B findings B07–08 or independent provenance required'
    add(i,r['section']+' '+loc,q,r['inference_type'],r['claim_summary'],r['assumptions']+' / '+r['limitation'],ev,empir,'universal within assumptions' if r['inference_type']=='theorem' else 'reported design only','primary' if i in [5,6,7,8,18,19] else 'supporting')
for i,(needle,desc,variables) in enumerate([
('For a sign-only','Two-point conditional gain ≤ .1, equal on [.1,2]','d signed action toward return'),
('The larger is at least','Positive harmonic regret floor','a=g−, b=g+ positive, q probability of clipping'),
('strongly concave','Penalized pointwise loss gap ≥ squared distance / (2c)','m=M, c binding scale, d correction, each bounded by 6'),
('For \\(M\\le c/2','Half-cap pointwise L1 penalty bound','0≤m≤c/2, 0<c≤6, d in [0,6]'),
('Before saturation','Expand the unsaturated unknown-anchor forecast','b maintenance, y historical mean, a slope'),
('integrating $|u-d|','Simplify the integrated uniform polynomial','d signed shift of absolute size ≤6'),
('misleading-cue probability','Positive rescaling plus a rule-independent constant','p novel probability in [0,1), r return MAE, h harm, base novel baseline loss')],26):
    loc,q=find(needle)
    add(i,loc,q,'algebra',desc,variables,'Spec/Claims.lean, Audit.lean, evidence/kernel.log',quant='all real values subject to listed constraints')
for i,(needle,claim,kind,dep) in enumerate([
('The set includes','Both primary fits always in adaptive grid','algorithm',9),
('simulator penalty slope','λ≈6 prices empirical plateau harm','interpretation',8),
('For any shift','Strict improvement for arbitrary measurable shift','mathematics',10),
('with smaller high-noise margins under heavy-tailed','Laplace reduces every matched margin if read universally','numerical',19),
('All 12 cells','Literal Holm maximum ≤ 3.02e−11','numerical',19),
('upper harm bounds guarantee','Expected harm guarantee','statistical',8),
('Lemma (quadratic','Expected quadratic stability','mathematics',5),
('With a single positive','Single-magnitude coincidence','mathematics',5),
('With noisy history the residuals','Possible failure of survival order','interpretation',5),
('For a positive budget','Interior cap existence and endpoint rules','mathematics',3),
('The two predictions','Identification from separate groups','assumption',14),
('The proxy SD','Conditional Gaussian offset and variance','mathematics',10),
('For the noisy posterior','Tail truncation approximation','numerical',10),
('Across these fits','64 refit dispersion','numerical',10),
('For 512 independent','Sampled vs integrated harm dispersion','numerical',10),
('maximum quadrature difference','Optimal-rule crossing and numerical precision','numerical',7),
('For \\(L=1.5','Two quantizer lower bounds at K=2','numerical',15),
('Both rules are translation','Translation equivariance','mathematics',8),
('The last condition uses','IUT and one-sided t assumptions','statistical',8),
('For a misleading','Mixture optimization equivalence','mathematics',14),
('All results are theoretical','External validity boundary','interpretation',17),
('Online forecasters','Prior work descriptions','literature',17),
('Classic quantization','Quantization and risk control comparisons','literature',15),
('Gaussian noise makes','Local quadratic loss description','mathematics',5),
('All draws are independent','Pairing and shared noise law','assumption',8),
('At a known center','Parameter values and mixture shift','numerical',10),
('We searched 60','Cut search and optimum','numerical',12),
('A finer partition','Nested partitions cannot worsen optimum','mathematics',12),
('The preceding two-point','Attained two-point optimum','mathematics',2),
('At the population harm','Sign oracle numerical value','numerical',1),
('A common','Constrained posterior optimality','mathematics',4),
('We fixed the protocol','Historical freeze chronology','provenance',8),
('The supplement contains','Independent artifact validation','provenance',22)],33):
    loc,q=find(needle)
    add(i,loc,q,kind,claim,rows[dep-1]['definitions_assumptions'],'reviews/reviewer_B_round1.md, evidence/metrics.log' if i<=38 else 'analysis/check.py, metrics.log or full derivation required', 'NOT_REPRODUCED' if i in [36,37] else 'REPRODUCED' if i in [49,62] else 'PARTIALLY_REPRODUCED' if i in [45,46,47,48,51,58,59,64,65] else 'NOT_TESTABLE',dep=deps.get(i,[] if i in [33,35] else [dep]))
from extend_registry import apply_extension
apply_extension(rows)
from branch_registry import apply_branches
apply_branches(rows,texts['crossing'])
with open('CLAIM_TRACEABILITY.csv','w',newline='',encoding='utf-8-sig') as out:
    w=csv.DictWriter(out,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
graph={r['ID']:r['dependencies'].split() for r in rows}
from graphlib import TopologicalSorter
list(TopologicalSorter(graph).static_order())
Path('dependencies.dot').write_text('digraph Claims {\n'+''.join(f'{i};\n'+''.join(f'{j} -> {i};\n' for j in ds) for i,ds in graph.items())+'}\n')
Path('CLAIM_REGISTRY.md').write_text('# v9 claim register\n\nRows C001–025 follow the release matrix. Local obligations and overlapping subclaims are counted separately. Quotes, domains, evidence requirements and separate verdict axes are in CLAIM_TRACEABILITY.csv. An em dash means no declaration. Numerical reproduction refers to the estimates only. All manuscript findings remain open pending author action.\n\n|ID|Source|Claim|Lean|Proof|Empirical|\n|---|---|---|---|---|---|\n'+''.join('|'+ '|'.join(r[k].replace('|','\\|') for k in ['ID','location','conclusion','declaration','PROOF','EMPIRICAL'])+'|\n' for r in rows),encoding='utf8')
from collections import Counter
print(len(rows),Counter(r['kind'] for r in rows),Counter(r['EMPIRICAL'] for r in rows))






