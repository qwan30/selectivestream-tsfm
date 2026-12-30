from verify import names, expected, sha, sha256, Path, ast
import re
import sys

if not __debug__:
    raise RuntimeError('no optimization')

log,receipt=sys.argv[1:3]
receipt_rows=Path(receipt).read_text().lower().splitlines()
assert sum(sha(log) in line and '\t0\t' in line and sha('R14_LOCK.json') in line and sha('SPEC_LOCK.json') in line for line in receipt_rows)==1
s=Path(log).read_text()
assert re.findall(r'^exit (\d+)',s,re.M)==['0']*4
stage=ast.literal_eval(s.splitlines()[4])
old=ast.literal_eval(Path('../R12/clean.log').read_text().splitlines()[4])
new={'Spec/Load.lean':'../R13/Load.lean','Solution/Load.lean':'../R13/LoadProof.lean','LoadAudit.lean':'../R13/LoadAudit.lean','Solution/Optimal.lean':'OptimalProof.lean','OptimalAudit.lean':'OptimalAudit.lean'}
assert len(stage)==48 and stage==old|{k:sha(v) for k,v in new.items()}
assert re.findall(r'^combined (\w+)',s,re.M)==[sha256(expected).hexdigest()]
good,bad=s.split('lake env lean Bad.lean')
assert 'sorryAx' not in good and 'forged' not in good
_,checks=good.split('lake env lean Combined.lean')
typed,=re.findall('^TYPED (.+)',checks,re.M)
assert sorted(ast.literal_eval(typed))==sorted(names)
decls=re.findall(r"'Proof\.(\w+)' depends on axioms: \[([^\]]+)\]",checks)
assert [x for x,y in decls]==names and all(y=='propext, Classical.choice, Quot.sound' for _,y in decls)
rejects=re.findall('^REJECT (.+)',good,re.M)
assert len(rejects)==29 and set(rejects)==set(new)|{'Spec/Offset.lean','Solution/Offset.lean','OffsetAudit.lean','Solution/Quant.lean','QuantAudit.lean','Spec/Risk.lean','Solution/Risk.lean','RiskAudit.lean','Spec/Local.lean','Solution/Local.lean','LocalAudit.lean','Spec/Steps.lean','Spec/Single.lean','FullAudit.lean','Solution/Full.lean','ShiftAudit.lean','Spec/Crossing.lean','Spec/Pair.lean','PairAudit.lean','Solution/Pair.lean','Spec/Decisions.lean','Spec/Next.lean','Solution/Next.lean','NextAudit.lean'}
assert "'Proof.bad' depends on axioms: [propext, sorryAx, Classical.choice, Quot.sound]" in bad
assert "'Proof.falseClaim' depends on axioms: [forged, propext, Classical.choice, Quot.sound]" in bad
assert 'REJECT sorryAx and forged' in bad and s.strip().endswith('PASS local type and axiom checks including R14')
print(log,sha(log),len(stage),'staged',len(names),'typed',len(decls),'named axiom lines, 29+2 controls')




