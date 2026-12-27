# page_openings.py PIECE… : does each French page begin and end with the words printed there?
# Compares the words around every [p. N] with the page readings in raw/proof/vision.
import re,json,glob,sys,unicodedata,difflib
from collections import Counter
S=json.load(open('src/data/page-scans.json'))
def nz(s): return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower().replace('œ','oe').replace('æ','ae')))
def lines(vol,s):
    try: d=json.load(open(f'raw/proof/vision/{vol}-{s}.json'))
    except Exception: return None
    L=d['lines'] if isinstance(d,dict) else d
    return [l[4] for l in L if len(l)>4 and nz(l[4])]
SHORT='--short' in sys.argv   # only pages where a word or two at the top seems to be missing
for k in [a for a in sys.argv[1:] if a!='--short']:
  for f in glob.glob(f'src/content/pieces/{k}*.fr.md'):
    key=f.split('/')[-1][:-6]
    if key not in S: continue
    vol=S[key]['vol']; t=open(f).read().split('---',2)[2]; M=list(re.finditer(r'\[p\. (\w+)\]',t)); n=S[key]['n']
    if len(n)!=len(M): print('!!',key,'marks',len(M),'scans',len(n))
    pg=[lines(vol,s) for s in n]; H=Counter(nz(l) for p in pg if p for l in p[:2]); HK=[h for h,c in H.items() if c>2]
    bad=0
    for m,s,L in zip(M,n,pg):
        if not L: continue
        while len(L)>1 and (nz(L[0]).isdigit() or any(difflib.SequenceMatcher(None,nz(L[0]),h).ratio()>.8 for h in HK)): L=L[1:]
        aft=nz(re.sub(r'\[footnote.*?\]|\[p\. \w+\]|</?\w+>','',t[m.end():m.end()+260]))
        bef=nz(re.sub(r'\[footnote[^\n]*|\[p\. \w+\]|</?\w+>|^#.*$|\* \* \*','',t[max(0,m.start()-3000):m.start()],flags=re.M))
        body=nz(''.join(L[:4])); i=body.find(aft[:8])
        if i==0 or (0<i<14 and bef.endswith(body[:i])): continue
        # allow a misread letter at the start
        if difflib.SequenceMatcher(None,body[:22],aft[:22]).ratio()>.86 and body[:2]==aft[:2]: continue
        q=next((j for j in range(1,14) if bef.endswith(body[:j]) and difflib.SequenceMatcher(None,body[j:j+18],aft[:18]).ratio()>.8),0)
        if q: continue
        if SHORT and not (0<i<26): continue
        bad+=1; print(f'{k} p.{m[1]} scan {s}: PAGE «{" / ".join(L[:2])[:75]}» OURS «…{t[max(0,m.start()-28):m.start()]}|{t[m.end():m.end()+45]}»'.replace('\n','¶'))
    if bad or not SHORT: print('==',key,'pages',len(M),'to look at',bad)
