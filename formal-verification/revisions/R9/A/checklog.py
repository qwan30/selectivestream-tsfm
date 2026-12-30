from verify import names, expected, sha, sha256, Path, ast
import re
import sys

if not __debug__:
    raise RuntimeError('no optimization')

log,receipt=sys.argv[1:3]
receipt_rows=Path(receipt).read_text().lower().splitlines()
assert sum(sha(log) in line and '\t0\t' in line and sha('R9_LOCK.json') in line and sha('SPEC_LOCK.json') in line for line in receipt_rows)==1
s=Path(log).read_text()
assert re.findall(r'^exit (\d+)',s,re.M)==['0']*4
stage=ast.literal_eval(s.splitlines()[4])
old=ast.literal_eval(Path('../R8/clean.log').read_text().splitlines()[4])
new={'Spec/Local.lean':'Local.lean','Solution/Local.lean':'LocalProof.lean','LocalAudit.lean':'LocalAudit.lean'}
assert len(stage)==35 and stage==old|{k:sha(v) for k,v in new.items()}
assert re.findall(r'^combined (\w+)',s,re.M)==[sha256(expected).hexdigest()]
good,bad=s.split('lake env lean Bad.lean')
assert 'sorryAx' not in good and 'forged' not in good
_,checks=good.split('lake env lean Combined.lean')
typed,=re.findall('^TYPED (.+)',checks,re.M)
assert sorted(ast.literal_eval(typed))==sorted(names)
decls=re.findall(r"'Proof\.(\w+)' depends on axioms: \[([^\]]+)\]",checks)
assert [x for x,y in decls]==names and all(y=='propext, Classical.choice, Quot.sound' for _,y in decls)
rejects=re.findall('^REJECT (.+)',good,re.M)
assert len(rejects)==16 and set(rejects)==set(new)|{'Spec/Steps.lean','Spec/Single.lean','FullAudit.lean','Solution/Full.lean','ShiftAudit.lean','Spec/Crossing.lean','Spec/Pair.lean','PairAudit.lean','Solution/Pair.lean','Spec/Decisions.lean','Spec/Next.lean','Solution/Next.lean','NextAudit.lean'}
assert "'Proof.bad' depends on axioms: [propext, sorryAx, Classical.choice, Quot.sound]" in bad
assert "'Proof.falseClaim' depends on axioms: [forged, propext, Classical.choice, Quot.sound]" in bad
assert 'REJECT sorryAx and forged' in bad and s.strip().endswith('PASS local type and axiom checks including R9')
print(log,sha(log),len(stage),'staged',len(names),'typed',len(decls),'named axiom lines, 16+2 controls')
