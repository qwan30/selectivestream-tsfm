from pathlib import Path
import subprocess,sys,hashlib,json,os,datetime
B=Path(__file__).resolve().parent
R=B.parent
a='f9168c7f6bef138048d16da9d548a1909d22ea7049a442e63197f177b641f6ca'
s='77969c7caa6a12a50e83db5830cd7730e8ac29a86c87157b2de65405b3f5522a'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(args,name,work):
    with (B/name).open('xb') as f:
        p=subprocess.run(args,cwd=work,stdout=f,stderr=subprocess.STDOUT)
    with (B/'replay.tsv').open('a',encoding='utf8') as r:
        print(subprocess.list2cmdline(args),p.returncode,name,sha(B/name),sep='\t',file=r)
    p.check_returncode()
run(['py','-3.12','-P','-B','B/prepare.py','--stage'],'stage.log',R)
work=Path((B/'stage.log').read_text(encoding='utf8').splitlines()[-1])
print('waiting 12136',datetime.datetime.now(),flush=True)
subprocess.run(['powershell','-NoProfile','-Command','$p=Get-Process -Id 12136 -ErrorAction SilentlyContinue; if ($p){$p.WaitForExit()}; exit 0'],check=True)
rows=[line.split('\t') for line in (R/'decision.tsv').read_text(encoding='utf-8-sig').splitlines() if line.startswith('clean\t')]
if len(rows)!=1 or rows[0][2]!='0' or rows[0][3].lower()!=sha(R/'clean.log') or a not in rows[0][1] or s not in rows[0][1]:raise RuntimeError('failed clean gate')
print('replay',datetime.datetime.now(),flush=True)
run(['py','-3.12','-B','revisions/R12/grade.py',a,s],'grade.log',work)
run(['py','-3.12','-P','-B','B/prepare.py'],'post.log',R)
print('end',datetime.datetime.now(),flush=True)


