from pathlib import Path
import re,html,urllib.request,hashlib
for l in Path('revisions/v9r27/abstracts.log').read_text().splitlines():
    if ' https://' not in l or 'HTTP Error' in l: continue
    k,url,digest=l.split()
    with urllib.request.urlopen(url,timeout=15) as r: b=r.read()
    s=b.decode('utf8','replace')
    m=re.search(r'<blockquote[^>]*class="abstract[^>]*>(.*?)</blockquote>|<div[^>]*id="abstract"[^>]*>(.*?)</div>',s,re.S|re.I)
    print(k,url,hashlib.sha256(b).hexdigest(),flush=True)
    if m: print(' '.join(html.unescape(re.sub('<[^>]*>',' ',next(v for v in m.groups() if v))).split())[:1800])
    else: print('NO ABSTRACT')
