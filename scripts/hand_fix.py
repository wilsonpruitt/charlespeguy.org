"""hand_fix.py PIECE FIXFILE : apply hand corrections (page<TAB>old<TAB>new, read from the page images) to raw/proof/fix/PIECE.new.md.
Each `old` must occur exactly once on its page. page may be 'head' (before the first mark). '\\n' in old/new is a line break. Prints failures; writes only with no failure."""
import sys,re,glob,os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
f=glob.glob(f'raw/proof/fix/{sys.argv[1]}*.new.md')[0]; t=open(f).read(); h,fm,b=t.split('---',2)
a=re.split(r'((?:#{2,3} [^\n]*\n\n)*\[p\. \d+\])',b); P={'head':0}
for i in range(1,len(a),2): P[re.search(r'\[p\. (\d+)\]',a[i])[1]]=i
bad=0
for n,l in enumerate(open(sys.argv[2]),1):
    l=l.rstrip('\n')
    if not l or l[0]=='#': continue
    pg,o,w=(l.split('\t')+[''])[:3]; o=o.replace('\\n','\n'); w=w.replace('\\n','\n')
    if pg not in P: print('no page',l); bad+=1; continue
    i=P[pg]
    if o=='@title': a[i]=re.sub(r'### [^\n]*\n\n','',a[i]); a[i]=(f'### {w}\n\n' if w else '')+a[i]; continue
    if o=='@section': a[i]=(f'## {w}\n\n' if w else '')+re.sub(r'(?m)^## [^\n]*\n\n','',a[i]); continue
    if o=='@all': a[i+1 if i else 0]=' '+w+'\n\n' if i else '\n\n'+w+'\n\n'; continue
    if o=='@start': a[i+1]=' '+w+a[i+1].lstrip(); continue
    k=i+1 if i else 0; c=a[k].count(o)
    if c!=1: print(f'{c}x p.{pg}',repr(o)); bad+=1; continue
    a[k]=a[k].replace(o,w)
if bad: sys.exit(f'{bad} not applied; nothing written')
b=re.sub(r'\n{3,}','\n\n',''.join(a)); b=re.sub(r"''",'’' if '’' in b else "'",b)
b=re.sub(r'[ ]+([,.])(?=\s)',r'\1',b); b=re.sub(r'  \n\n','\n\n',b); open(f,'w').write('---'.join([h,fm,b])); print('written',f)
