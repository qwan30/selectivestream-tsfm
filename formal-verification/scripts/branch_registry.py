"""Record the reviewed C005 intermediate statement without promoting C005."""
from pathlib import Path
import json
from extend_registry import digest, require

def apply_branches(rows,source):
    lock='cd6c6a669ea8677af949c1b9fc35d712d6b31c645f57c8b3eb2dab95a77bd935'
    proof='4daa22060a838fda21f7c2cdb2f5ec867c75709cf65de396170feb0ac2e6726d'
    require(digest('crossing/LOCK_V2.json')==lock,'branch lock')
    require(digest('crossing/Proof.lean')==proof,'branch proof')
    for k,v in json.loads(Path('crossing/LOCK_V2.json').read_bytes())['files'].items():
        require(digest(k)==v,k)
    for name in ['branches.log','reviewer_B/branches.log']:
        data=(Path('evidence')/name).read_text(encoding='utf8')
        for value in [lock,proof,'REJECT Spec/Targets.lean','REJECT BranchesAudit.lean',
                      'REJECT Spec/Crossing.lean','REJECT sorryAx','PASS C005Branches',
                      "'Proof.branches' depends on axioms: [propext, Classical.choice, Quot.sound]"]:
            require(value in data,(name,value))
    for letter in 'AB':
        review=Path(f'reviews/{letter}_branches_final.md').read_text(encoding='utf8').lower()
        require(proof in review and lock in review,'final branch review '+letter)
    rows.append(dict(ID='C066',location='§2.1 crossing.tex L3–19',
        verbatim='\n'.join(source.splitlines()[2:19]),kind='mathematics',
        definitions_assumptions='M a.s. in [0,6], two distinct positive support points. C=min(M,c), L=αM, α=√(E[C²]/E[M²]). Independent standard Gaussian return noise, true center, uniform novel load.',
        quantifiers='All such probability laws. Binding 0<c<ess sup M or nonbinding c≥ess sup M. Noise s≥0.',
        conclusion='Binding gives 0<α<1, equal action energy, strictly lower clipping MAE at zero and strictly smaller linear residual energy. Nonbinding gives α=1 and identical actions and risks.',
        dependencies='C039',importance='primary',
        required_or_actual_evidence='crossing/Proof.lean, evidence/branches.log, evidence/reviewer_B/branches.log, reviews/A_branches_final.md and B_branches_final.md',
        declaration='Proof.branches',SPEC_FIDELITY='VERIFIED',PROOF='KERNEL_VERIFIED',
        ORIGINAL_ARGUMENT='ALTERNATIVE_PROOF',EMPIRICAL='NOT_TESTABLE',REVIEW='CLOSED'))
    rows[4]['dependencies']='C066'
    rows[4]['required_or_actual_evidence']+=' See C066 for the exact verified subset.'
