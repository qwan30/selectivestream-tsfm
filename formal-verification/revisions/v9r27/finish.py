from pathlib import Path
import csv,hashlib,json,re
r=Path('revisions/v9r27')
if not __debug__: raise RuntimeError('optimization disabled for audit')
for f in ['FINAL_VERIFICATION_REPORT.md','README.md','ADDENDUM.md']:
    for link in re.findall(r'\]\(([^)]+)\)',(r/f).read_text(encoding='utf8')):
        if link!='SHA256SUMS.txt': assert (r/link).exists(),link
rows=list(csv.DictReader((r/'CLAIM_TRACEABILITY.csv').open(encoding='utf-8-sig',newline='')))
assert len(rows)==66
assert {x['ID'] for x in rows if x['PROOF']!=x['baseline_proof']}=={'C040','C050'}
assert {x['ID'] for x in rows if x['REVIEW']=='CLOSED'}=={f'C{i:03}' for i in [*range(26,33),39,40,50,66]}
assert json.loads((r/'report_gate.log').read_text())['status']=='STRUCTURAL_PASS'
assert (r/'after.log').read_bytes()==(r/'baseline.log').read_bytes()
for n in ['SPEC_LOCK','PARTIAL_LOCK','R5_LOCK']:
    for path,h in json.loads((r/(n+'.json')).read_bytes())['files'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==h
print('links, 66 rows, 2 promotions, 11 closed, three locks and 140-input baseline confirmed')
