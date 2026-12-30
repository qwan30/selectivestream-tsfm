import hashlib, json, os, re, shutil, subprocess, tempfile, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
os.chdir(root)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def require(ok,msg):
    if not ok: raise ValueError(msg)
anchor=sys.argv[1]
lock=root/'SPEC_LOCK.json'
require(sha(lock)==anchor,'lock')
config=json.loads(lock.read_bytes())
def verify(base):
    require(sha(lock)==anchor,'lock')
    for f,v in config['files'].items():
        require(sha(base/f)==v,'hash '+f)
    for pkg in json.loads((base/'lake-manifest.json').read_bytes())['packages']:
        d=base/'.lake/packages'/pkg['name']
        require(subprocess.check_output(['git','rev-parse','HEAD'],cwd=d,text=True).strip()==pkg['rev'],'revision')
        subprocess.run(['git','diff','--quiet','HEAD','--'],cwd=d,check=True)
def run(base,*cmd):
    r=subprocess.run(cmd,cwd=base,capture_output=True)
    print(cmd,'exit',r.returncode,flush=True)
    for data in [r.stdout,r.stderr]: print(data.decode('utf8','replace'),flush=True)
    r.check_returncode()
    return r.stdout.decode()
def audit(output):
    for _,name in config['claims'].values():
        m=re.findall("'"+re.escape(name)+r"' depends on axioms: \[([^\]]*)\]",output)
        require(len(m)==1 and set(m[0].split(', '))<=set(config['permitted']),'axioms '+name)
verify(root)
run(root,'lean','--version')
run(root,'lake','--version')
with tempfile.TemporaryDirectory(dir=root) as tmp:
    base=Path(tmp)
    for f in [*config['files'],'Solution.lean']:
        (base/f).parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(root/f,base/f)
    (base/'.lake').mkdir()
    junction=base/'.lake/packages'
    subprocess.run(['powershell','-NoProfile','-Command','New-Item -ItemType Junction -Path .lake/packages -Target (Resolve-Path ../.lake/packages).Path | Out-Null'],cwd=base,check=True)
    try:
        verify(base)
        source=(base/'Solution.lean').read_text(encoding='utf8')
        require(not re.search(r'sorry|admit|axiom|native|unsafe|macro|elab|Challenge|set_option|#',source),'source')
        run(base,'lake','build')
        audit(run(base,'lake','env','lean','Audit.lean'))
        verify(base)
        for f in ['Challenge.lean','Spec/Claims.lean']:
            p=base/f
            p.write_text(p.read_text(encoding='utf8').replace('Paper.TwoPoint','Paper.Anchor').replace('1/10','1/11'),encoding='utf8')
            try: verify(base)
            except ValueError as e: require(str(e)=='hash '+f,'control')
            else: raise ValueError('mutation accepted')
            print('REJECT',f)
            shutil.copyfile(root/f,p)
        (base/'Bad.lean').write_text('import Spec.Claims\ntheorem Proof.c026 : Paper.TwoPoint := by sorry\n#print axioms Proof.c026\n')
        bad=run(base,'lake','env','lean','Bad.lean')
        require('sorryAx' in bad,'missing control')
        try: audit(bad)
        except ValueError as e: require(str(e)=='axioms Proof.c026','wrong rejection')
        else: raise ValueError('unsafe proof accepted')
        print('REJECT sorryAx')
        verify(base)
    finally:
        if junction.is_junction(): junction.rmdir()
verify(root)
print('PASS seven local propositions only')
