#!/usr/bin/env python3
"""Make src/data/page-scans.json agree with the [p. N] marks in the French pieces.
The site pairs marks and scan addresses by order, so a piece whose marks changed needs its list rebuilt.
Distance scan - printed page comes from the last committed version in which the two lists had the same length.
Dry run by default; --apply writes."""
import json,re,glob,os,subprocess,sys
from collections import Counter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; J='src/data/page-scans.json'
git=lambda *a:subprocess.run(['git','-C',R,*a],capture_output=True,text=True).stdout
marks=lambda t:re.findall(r'\[p\. (\d+|[IVXLC]+)\]',t)
d=json.load(open(R+J)); bad=0
for f in sorted(glob.glob(R+'src/content/pieces/*.fr.md')):
    k=os.path.basename(f)[:-6]; m=marks(open(f).read()); s=d.get(k)
    if not m or not s or len(s['n'])==len(m): continue
    rel=f[len(R):]
    for c in git('log','--format=%h','--',rel).split():
        o=marks(git('show',f'{c}:{rel}'))
        if len(o)==len(s['n']): break
    else: print('NO OLD VERSION',k); bad+=1; continue
    D={p:n for p,n in zip(o,s['n'])}; off=Counter(n-int(p) for p,n in zip(o,s['n']) if p.isdigit())
    new=[]
    for i,p in enumerate(m):
        if p in D: new.append(D[p]); continue
        near=min((q for q in D if q.isdigit()),key=lambda q:abs(int(q)-int(p)))
        new.append(D[near]+int(p)-int(near))
    print(k,len(o),'->',len(m),'distances',dict(off),'rising',all(a<b for a,b in zip(new,new[1:])))
    s['n']=new
if '--apply' in sys.argv: open(R+J,'w').write(json.dumps(d,separators=(',',':')).replace('},"','},\n"')+'\n')
