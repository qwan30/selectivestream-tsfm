"""Apply the separately pinned C039 certificate and the reviewed candidate mappings."""
import hashlib
import json
from pathlib import Path

def digest(file):
    return hashlib.sha256(Path(file).read_bytes()).hexdigest()

def require(test, label):
    if not test:
        raise ValueError(label)

def apply_extension(rows):
    anchor='040132c7ba2755042ed26dd50960a741e4e07f8ba8a9a756e419fe01b375f3e8'
    proof='dd570ff646943aebe56b4416aa15fdb79ddd7d8b04df58b973796c699a313d20'
    require(digest('extension/SPEC_LOCK.json')==anchor,'stability lock')
    require(digest('extension/Proof.lean')==proof,'stability solution')
    lock=json.loads(Path('extension/SPEC_LOCK.json').read_bytes())
    for k,v in lock['files'].items():
        require(digest(k)==v,k)
    for name in ['stability.log','reviewer_B/stability.log']:
        log=(Path('evidence')/name).read_text(encoding='utf8')
        for token in [anchor,proof,'PASS C039','REJECT Spec/Stability.lean','REJECT StabilityAudit.lean',
                      'REJECT sorryAx',"'Proof.c039' depends on axioms: [propext, Classical.choice, Quot.sound]"]:
            require(token in log,(name,token))
    for letter in 'AB':
        review=Path(f'reviews/{letter}_stability_final.md').read_text(encoding='utf8').lower()
        require(anchor in review and proof in review,letter+' revision')
    require([r['ID'] for r in rows]==[f'C{i:03}' for i in range(1,66)],'IDs')
    rows[38].update(declaration='Proof.c039',SPEC_FIDELITY='VERIFIED',PROOF='KERNEL_VERIFIED',
        REVIEW='CLOSED',ORIGINAL_ARGUMENT='ALTERNATIVE_PROOF',importance='primary',
        definitions_assumptions='Joint probability law. M,d a.e. measurable in [0,6]. 0<c≤6. C=min(M,c). E[d²]≤E[C²]. Independent uniform novel variable drops out once the moment constraint is given.',
        quantifiers='Every such law, cap and action including randomization',
        conclusion='E[|M−d|−|M−C|] ≥ E[(d−C)²]/(2c)',
        required_or_actual_evidence='extension/Proof.lean, evidence/stability.log, evidence/reviewer_B/stability.log, reviews/A_stability_final.md, reviews/B_stability_final.md')
    for i in (1,2,3,4,5,6,7,14,15):
        row=rows[i-1]
        name='Crossing' if i in (5,6,7) else 'Decisions'
        path='extension/'+name+'.lean'
        for letter in 'AB':
            require(digest(path) in Path(f'reviews/{letter}_stability.md').read_text(encoding='utf8'),path)
        prefix='Candidate' if name=='Crossing' else name
        row['declaration']=prefix+'.'+row['ID']+' (Prop only)'
        row['required_or_actual_evidence']=path+', evidence/expanded.log, reviews/A_stability_cross.md and B_stability_cross.md. See extension/README.md for scope. Proof outstanding.'
        if i==6: row['SPEC_FIDELITY']='AMBIGUOUS'
        if i in (1,5,15): row['SPEC_FIDELITY']='VERIFIED'
    rows[61]['required_or_actual_evidence']='evidence/sign.txt'
    rows[48]['required_or_actual_evidence']='evidence/metrics.log'
    rows[37]['required_or_actual_evidence']='evidence/reviewer_B/fit-failure.log and evidence/metrics.log'
