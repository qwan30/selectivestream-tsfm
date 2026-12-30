from pathlib import Path
import json,hashlib,zipfile
r=Path('../../../release')
v=r/'first-return-v9'
z=r/'selectivestream-first-return-v9-tmlr.zip'
def sha(b):return hashlib.sha256(b).hexdigest()
def txt(b):return b.decode().replace('\r\n','\n')
with zipfile.ZipFile(z) as f:
    files={n:sha(f.read(n)) for n in f.namelist() if not n.endswith('/')}
    check=json.loads(f.read('analysis-receipt.json'))
    assert check['artifact_sha256s'].items()<=files.items()
    assert files['analysis-audit.json']==check['manifest_sha256']
    print('receipt artifact entries / members',len(check['artifact_sha256s']),len(files))
    scripts={n for n in files if n.endswith('.py') and not n.startswith('archive/')}
    print('all nonarchive scripts',sorted(scripts))
    assert f.read('analysis/figure.py')==(v/'analysis/figure.py').read_bytes()
    for m in sorted(v.glob('review/final-blind-*/input.json')):
        data=json.loads(m.read_bytes())
        assert data['zip_sha256']==sha(z.read_bytes()) and data['pdf_sha256']==sha((v/'paper/manuscript.pdf').read_bytes())
        ps=list(m.parent.glob('*.prompt.txt'))
        assert len(ps)==1
        text=txt(ps[0].read_bytes())
        extracts=set(data['included_extracts'])
        assert all(txt(f.read(n)) in text for n in extracts)
        absent={n for n in scripts if txt(f.read(n)) not in text}
        print(m.parent.name,sha(ps[0].read_bytes()),'extracts',len(extracts),'script text absent',absent)
        assert absent==scripts-extracts=={'analysis/figure.py'}
