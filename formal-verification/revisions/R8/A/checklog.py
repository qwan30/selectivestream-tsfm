from verify import names,expected,sha,sha256,Path,re,ast
import sys
log,receipt=sys.argv[1:3]
assert any(sha(log) in line.lower() and '\t0\t' in line for line in Path(receipt).read_text().splitlines())
s=Path(log).read_text()
assert re.findall(r'^exit (\d+)',s,re.M)==['0']*4
stage=ast.literal_eval(s.splitlines()[4])
old=ast.literal_eval(Path('../R6/clean.log').read_text().splitlines()[4])
new={'Spec/Decisions.lean':'../../extension/Decisions.lean','Spec/Next.lean':'../R7/Next.lean','Solution/Next.lean':'../R7/NextProof.lean','NextAudit.lean':'../R7/NextAudit.lean','Spec/Pair.lean':'Pair.lean','Solution/Pair.lean':'PairProof.lean','PairAudit.lean':'PairAudit.lean'}
assert stage==old|{k:sha(v) for k,v in new.items()}
assert re.findall(r'^combined (\w+)',s,re.M)==[sha256(expected).hexdigest()]
good,bad=s.split('lake env lean Bad.lean')
assert 'sorryAx' not in good and 'forged' not in good
checks=good.split('lake env lean Combined.lean')[1]
typed=ast.literal_eval(re.findall('^TYPED (.+)',checks,re.M)[0])
assert sorted(typed)==sorted(names)
decls=re.findall(r"'Proof\.(\w+)' depends on axioms: \[([^\]]+)\]",checks)
assert [x for x,y in decls]==names and all(y=='propext, Classical.choice, Quot.sound' for _,y in decls)
assert set(re.findall('^REJECT (.+)',good,re.M))==set(new)|{'Spec/Steps.lean','Spec/Single.lean','FullAudit.lean','Solution/Full.lean','ShiftAudit.lean','Spec/Crossing.lean'}
assert 'sorryAx' in bad and 'forged' in bad and 'REJECT sorryAx and forged' in bad
assert s.strip().endswith('PASS local type and axiom checks including R7 and R8')
print(log,sha(log),len(stage),'staged',len(typed),'typed',len(decls),'named axiom lines, 13+2 controls')
