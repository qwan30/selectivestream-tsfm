from pathlib import Path
import hashlib,zipfile,json
base=Path(__file__).resolve().parents[4]/'release'
v=base/'first-return-v9'
archive=base/'selectivestream-first-return-v9-tmlr.zip'
def sha(b):return hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(archive) as z:
    scripts={n:z.read(n).decode().replace('\r\n','\n') for n in z.namelist() if n.endswith('.py') and n.startswith(('analysis/','trial/','study/'))}
    assert len(scripts)==12
    receipt=json.loads(z.read('analysis-receipt.json'))
    checked=receipt['artifact_sha256s']
    assert all(sha(z.read(n))==d for n,d in checked.items())
    print('receipt',len(checked),'unlisted',[i.filename for i in z.infolist() if not i.is_dir() and i.filename not in checked])
    for f in sorted((v/'review').glob('final-blind-*/*.prompt.txt')):
        t=f.read_text(encoding='utf8')
        meta=json.loads(f.with_name('input.json').read_bytes())
        missing=[k for k,code in scripts.items() if code not in t]
        print(f.parent.name,'missing in normalized full prompts',missing,'listed',len(meta['included_extracts']),'filename mentions',t.count('analysis/figure.py'))
        assert missing==['analysis/figure.py']
        assert meta['zip_sha256']==sha(archive.read_bytes())
        assert meta['pdf_sha256']==sha((v/'paper/manuscript.pdf').read_bytes())
