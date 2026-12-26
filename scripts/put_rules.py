"""put_rules.py PIECE RULES : end lines of raw/proof/fix/PIECE.new.md with ' —' where find_rules.py measured a long dash at the end of the printed line."""
import sys,re,glob,os,difflib,unicodedata
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
f=glob.glob(f'raw/proof/fix/{sys.argv[1]}*.new.md')[0]; L=open(f).read().split('\n'); pg='';P=[]
for l in L:
    m=re.search(r'\[p\. (\d+)\]',l); pg=m[1] if m else pg; P.append(pg)
nk=lambda s:re.sub(r'\W|_','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
seen=set(); n=0
for r in open(sys.argv[2]):
    a,t=r.rstrip('\n').split(' | ',1); p,x=a.split()[:2]; s,e=map(float,x.split('-')); t=t.split(' // ')[0]
    if (p,t) in seen: continue
    seen.add((p,t)); C=[i for i,l in enumerate(L) if P[i]==p and not l.startswith('#') and nk(l)]
    b=max(C,key=lambda i:difflib.SequenceMatcher(None,nk(re.sub(r'\[p\. \d+\]','',L[i])),nk(t)).ratio(),default=None)
    q=difflib.SequenceMatcher(None,nk(re.sub(r'\[p\. \d+\]','',L[b])),nk(t)).ratio() if b is not None else 0
    if q<.85 or s<.5: print('look',p,x,t); continue
    two=L[b].endswith('  '); L[b]=re.sub(r'[\s.]*[-–—_]*[\s.]*$','',L[b])+' —'+('  ' if two else ''); n+=1
open(f,'w').write('\n'.join(L)); print(n,'dashes set')
