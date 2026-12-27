# lost_lines.py PIECE… : printed lines (from the page readings) that are nowhere in our French text.
import re,json,glob,sys,unicodedata
from collections import Counter
S=json.load(open('src/data/page-scans.json'))
def nz(s): return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFD',s.lower().replace('œ','oe').replace('æ','ae')))
def grams(z,n=7): return {z[i:i+n] for i in range(len(z)-n+1)}
for key in sys.argv[1:]:
    f=f'src/content/pieces/{key}.fr.md'
    try: t=open(f).read().split('---',2)[2]
    except FileNotFoundError: continue
    G=nz(re.sub(r'\[p\. \w+\]|</?\w+>','',t)); GG=grams(G); vol=S[key]['vol']; P=[]
    for s in S[key]['n']:
        try: d=json.load(open(f'raw/proof/vision/{vol}-{s}.json'))
        except Exception: continue
        L=d['lines'] if isinstance(d,dict) else d
        P.append((s,[l[4] for l in L if len(l)>4]))
    H=Counter(nz(l) for _,p in P for l in p); out=[]
    for s,p in P:
        for q,l in enumerate(p):
            z=nz(l)
            if len(z)<24 or H[z]>1: continue
            g=grams(z); r=len(g&GG)/len(g)
            if r<.35: out.append((s,round(r,2),l))
    if out: print('==',key,len(out)); [print('  ',*o) for o in out]
