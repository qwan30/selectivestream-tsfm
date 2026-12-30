import urllib.request,hashlib,re,html
from pathlib import Path
for k,url in {
    'fsnet':'https://arxiv.org/abs/2202.11672v1',
    'cep':'https://arxiv.org/abs/2506.14790v3',
    'onenet':'https://arxiv.org/abs/2309.12659',
    'memcast':'https://proceedings.mlr.press/v306/tao26a.html',
    'altt':'https://proceedings.mlr.press/v267/zecchin25a.html',
    'adaptivecrc':'https://proceedings.mlr.press/v258/blot25a.html',
    'dyname':'https://dl.acm.org/doi/10.1145/3774904.3792731',
    'saraf':'https://dl.acm.org/doi/10.1145/3770855.3817813',
}.items():
    try:
        with urllib.request.urlopen(url,timeout=15) as r: b=r.read()
        s=b.decode('utf8','replace')
        m=re.search(r'<blockquote[^>]*class="abstract[^>]*>(.*?)</blockquote>|<div id="abstract"[^>]*>(.*?)</div>|<meta name="description" content="(.*?)"',s,re.S|re.I)
        print(k,url,hashlib.sha256(b).hexdigest(),flush=True)
        if not m: print('NO ABSTRACT'); continue
        clean=' '.join(html.unescape(re.sub('<[^>]*>',' ',next(v for v in m.groups() if v))).split())
        print(clean[:1700])
    except OSError as e: print(k,url,str(e))
