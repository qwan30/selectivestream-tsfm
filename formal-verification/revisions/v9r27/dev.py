from pathlib import Path
import hashlib, json, subprocess, sys
if not __debug__:
    raise RuntimeError('optimization disabled for audit')
from run import R,F,sha,run,verify
verify()
for name,d in [('SPEC_LOCK','fff55ba1ca8b52faaea9823ef40554c6a04ae40ee033e492bc6935b47961e587'),('PARTIAL_LOCK','2800a5b62348d6186029bd3c95a7fec42c0972311011504bfbb441b2734af99e')]:
    lock=R/(name+'.json')
    assert sha(lock)==d
    for f,h in json.loads(lock.read_bytes())['files'].items(): assert sha(f)==h,f
assert sha('Spec/Crossing.lean')==sha('extension/Crossing.lean')
target=R/'StepsDev.lean'
with target.open('x',encoding='utf8') as fp:
    for x in ['Steps','StepsProof','StepsAudit']:
        src=(R/(x+'.lean')).read_text(encoding='utf-8-sig')
        fp.write(src if x=='Steps' else src.split('\n',1)[1])
        fp.write('\n')
print(sha(target))
run('steps-dev','lake env lean revisions/v9r27/StepsDev.lean')
