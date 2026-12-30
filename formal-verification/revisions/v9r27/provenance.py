from pathlib import Path
import hashlib,json,zipfile
if not __debug__: raise RuntimeError('optimization disabled for audit')
def sha(b): return hashlib.sha256(b).hexdigest()
v=Path('../release/first-return-v9')
zipfile_path=v.parent/'selectivestream-first-return-v9-tmlr.zip'
receipt=json.loads((v/'analysis-receipt.json').read_bytes())
records=json.loads((v/'v8-baseline-snapshot.json').read_bytes())
bad=[k for k,d in records.items() if not (Path('..')/k).is_file() or sha((Path('..')/k).read_bytes())!=d['sha256']]
print('snapshot',len(records),'mismatch',bad)
with zipfile.ZipFile(zipfile_path) as z:
    assert len(z.namelist())==len(set(z.namelist()))
    members={n:sha(z.read(n)) for n in z.namelist() if not n.endswith('/')}
    checks=receipt['artifact_sha256s']
    wrong=[k for k,h in checks.items() if members.get(k)!=h]
    extras=sorted(set(members)-set(checks))
    print('members',len(members),'checked by receipt',len(checks),'mismatch',wrong,'unlisted',extras)
    source=v.parent/'first-return-v6'
    archive={k[8:]:h for k,h in members.items() if k.startswith('archive/')}
    diff=[k for k,h in archive.items() if not (source/k).is_file() or sha((source/k).read_bytes())!=h]
    print('archive',len(archive),'disagree with package.py source',len(diff),diff[:3])
    print('manifest direct equality',members.get('analysis-audit.json')==receipt['manifest_sha256'])
    for n in ('trial/run.py','study/run.py'):
        print(n,'archive path tokens',z.read(n).lower().count(b'archive/'))
for file in (v/'review').glob('final-blind-*/input.json'):
    row=json.loads(file.read_bytes())
    print(file.parent.name,'pdf match',row['pdf_sha256']==sha((v/'paper/manuscript.pdf').read_bytes()),'zip match',row['zip_sha256']==sha(zipfile_path.read_bytes()),'extracts',len(row['included_extracts']))
print('Masks and timestamps cannot be authenticated by local file equality.')
