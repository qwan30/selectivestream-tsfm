import zipfile,json,hashlib
from pathlib import Path
v=Path('../release/first-return-v9')
with zipfile.ZipFile(v.parent/'selectivestream-first-return-v9-tmlr.zip') as z:
    print('receipt byte parity',z.read('analysis-receipt.json')==(v/'analysis-receipt.json').read_bytes())
    code={n for n in z.namelist() if n.endswith('.py') and n.startswith(('trial/','study/','analysis/'))}
    for file in (v/'review').glob('final-blind-*/input.json'):
        names=json.loads(file.read_bytes())['included_extracts']
        print(file.parent.name,'non-archive analysis/trial/study code',len(code),'not in extract list',sorted(code-set(names)))
        for prompt in file.parent.glob('*.prompt.txt'):
            text=prompt.read_text(encoding='utf8')
            missing=[n for n in names if z.read(n).decode('utf8').replace('\r\n','\n') not in text]
            print('normalized text missing',missing)
