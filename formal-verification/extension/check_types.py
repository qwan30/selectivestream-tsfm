from pathlib import Path
import subprocess,sys,hashlib
for path in [Path('extension') / name for name in ['Crossing.lean','Decisions.lean','Spec.lean']]:
    print(path,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
    r=subprocess.run(['lake','env','lean',str(path)],capture_output=True)
    print('stdout',r.stdout.decode(),'stderr',r.stderr.decode(),'exit',r.returncode,flush=True)
    if r.returncode:sys.exit(r.returncode)
print('Candidate types only. No proof or independent review implied.')

