import urllib.request,hashlib,re,json,html
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
src=Path('../release/first-return-v9/paper/manuscript.tex').read_text(encoding='utf8')
urls=re.findall(r'\\url\{(https://[^}]+)\}',src)
urls=[s.replace('https://doi.org/','https://api.crossref.org/works/').replace('https://ieeexplore.ieee.org/document/1056489/','https://api.crossref.org/works/10.1109/TIT.1982.1056489') for s in urls]
def check(u):
    try:
        with urllib.request.urlopen(u,timeout=18) as response:
            b=response.read()
            s=b.decode('utf-8','replace')
            if 'api.crossref' in u:
                x=json.loads(s)['message']
                return u,response.status,hashlib.sha256(b).hexdigest(),x['title'],x.get('published'),x.get('container-title'),re.sub('<[^>]+>',' ',x.get('abstract',''))[:450]
            t=re.search('<title[^>]*>(.*?)</title>',s,re.I|re.S)
            p=re.search(r'(?:<blockquote[^>]*class="abstract[^>]*>|<div id="abstract"[^>]*>|<meta name="description" content=")(.{1,2400}?)</',s,re.I|re.S)
            return u,response.status,hashlib.sha256(b).hexdigest(),html.unescape(' '.join(t[1].split())) if t else 'NO_TITLE',' '.join(re.sub('<[^>]+>',' ',p[1]).split())[:400] if p else 'NO_ABSTRACT'
    except Exception as e:
        return u,str(e)
with ThreadPoolExecutor(3) as pool:
    for record in pool.map(check,urls): print(json.dumps(record,ensure_ascii=False),flush=True)
