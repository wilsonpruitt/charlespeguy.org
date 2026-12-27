#!/usr/bin/env python3
# english-queue.py : which texts have missing, shortened or unchecked English -> ENGLISH-QUEUE.md  (re-run after each one is done)
import json,re,glob,os
b=lambda x:re.sub(r'\[p\. [^\]]+\]','',re.sub(r'^---\n.*?\n---\n','',x,flags=re.S)).strip()
R=[]
for f in sorted(glob.glob('src/data/cahiers/*.json')):
    d=json.load(open(f))
    for p in d['pieces']:
        k=f"src/content/pieces/{d['slug']}--{p['slug']}"
        if not os.path.exists(k+'.fr.md'): continue
        F=b(open(k+'.fr.md').read()); E=open(k+'.en.md').read() if os.path.exists(k+'.en.md') else ''; e=b(E)
        par=[x for x in re.split(r'\n\s*\n',F) if len(x)>200]; raw=sum(bool(re.search(r'[^\s]\n[^\s]',x)) for x in par)/max(1,len(par))
        summ=bool(re.search(r'\[[^\]]{150,}\]\s*$',e)) and '[footnote' not in e[-900:]
        R.append(dict(c=d['label'],s=d['series'],i=d['issue'],t=p['titleFr'],a=p.get('author') or '',n=len(F),r=len(e)/max(1,len(F)),pm='[p. ' in E or ('[p. ' not in F and 'translationDate:' in E and 'checked against the French' in E),raw=raw>.3,summ=summ,slug=d['slug']+'--'+p['slug']))
def pri(x):
    if x['slug'].startswith('s04-c12'): return 0
    if x['s']==4: return 1
    return 2 if x['a']=='charles-peguy' else 3
A=[x for x in R if x['r']<.5]; B=[x for x in R if .5<=x['r']<.85]; C=[x for x in R if x['r']>=.85 and not x['pm']]; D=[x for x in R if x['r']>=.85 and x['pm']]
def tab(L):
    o='| | Cahier | Text | Author | French, characters | English | French text |\n|---|---|---|---|---:|---|---|\n'
    for x in L: o+=f"| ☐ | {x['c']} | {x['t'].replace('|','/')} | {x['a'].replace('-',' ').title()} | {x['n']:,} | {'none' if x['r']<.001 else f'{x['r']:.0%}'}{', ends in a summary' if x['summ'] else ''} | {'raw scan text: proof first' if x['raw'] else 'set in paragraphs'} |\n"
    return o
key=lambda x:(pri(x),x['s'],x['i'])
M=lambda L:f"{sum(x['n'] for x in L)/1e6:.1f} million characters of French"
open('ENGLISH-QUEUE.md','w').write(f"""# English queue

Made by `python3 scripts/english-queue.py`, which measures every text; run it again after finishing one and it leaves the list by itself. "English" is its length against the French: a full translation runs from about 90 to 105 %.

**How each is done** (as with the finished ones): French read against the scan first where it is still raw; then a complete new English with the French page numbers in it, following `TRANSLATION-CONVENTIONS.md`. A shortened English is **replaced whole, never extended**. In session, no API. Report after each.

**Order:** Bergson (IV-12), the rest of the fourth series, Péguy's own texts, then by series.

## 1. Missing or less than half there: {len(A)} texts, {M(A)}

{tab(sorted(A,key=key))}
## 2. Between half and 85 %: {len(B)} texts, {M(B)}

Some may be complete but terse; look before replacing.

{tab(sorted(B,key=key))}
## 3. Full length, but never checked page by page: {len(C)} texts, {M(C)}

These need page numbers put into the English and a read against the French, not a new translation.

{tab(sorted(C,key=key))}
## Done: {len(D)} texts

Full length, with page numbers.
""")
print(len(A),M(A),'|',len(B),M(B),'|',len(C),M(C),'|',len(D)); print('raw',sum(x['raw'] for x in A),'summary endings',sum(x['summ'] for x in A), 'peguy',sum(x['a']=='charles-peguy' for x in A))
