from check import run,R,sha
import sys
if not __debug__: raise RuntimeError()
if sys.argv[1]=='freeze':
    sys.exit(run('freeze',['py','-3.12','-B','C:/Users/NITRO/.codex/skills/lean-paper-audit/scripts/spec_lock.py','create','.','revisions/R6/R6_LOCK.json',*['revisions/R6/'+s for s in ['SPEC_LOCK.json','Full.lean','grade.py','execute.py']]]))
sys.exit(run(sys.argv[1],['py','-3.12','-B','revisions/R6/grade.py',sys.argv[2]]))
