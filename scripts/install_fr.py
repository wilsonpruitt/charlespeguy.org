"""install_fr.py PIECE "how it was read" : put raw/proof/fix/PIECE.new.md on the site as the French, with word count, note, and one page image per page mark."""
import sys,re,glob,json,os,datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
f=glob.glob(f'raw/proof/fix/{sys.argv[1]}*.new.md'); assert len(f)==1,f; k=os.path.basename(f[0])[:-7]; d=f'src/content/pieces/{k}.fr.md'
_,fm,b=open(f[0]).read().split('---',2); _,_,old=open(d).read().split('---',2)
J=json.load(open('src/data/page-scans.json')); s=J[k]; om=re.findall(r'\[p\. (\d+)\]',old); off=s['n'][-1]-int(om[-1]) if om else (int(sys.argv[3]) if len(sys.argv)>3 else 0)
m=[int(x) for x in re.findall(r'\[p\. (\d+)\]',b)]; assert m==sorted(set(m)),'marks out of order'
def rn(t):
    q=[dict(I=1,V=5,X=10,L=50,C=100)[c] for c in t]
    return sum(-v if v<w else v for v,w in zip(q,q[1:]+[0]))
al=re.findall(r'\[p\. (\d+|[IVXLC]+)\]',b)  # roman pages: 4th argument = scan minus roman page number
if len(al)>len(m): assert len(sys.argv)>4,'roman marks: give their offset as 4th argument'
s['n']=[int(x)+off if x.isdigit() else rn(x)+int(sys.argv[4]) for x in al]; assert s['n']==sorted(set(s['n'])),'scans out of order'
open('src/data/page-scans.json','w').write('{'+',\n'.join(json.dumps(q)+':'+json.dumps(v,ensure_ascii=False,separators=(',',':')) for q,v in J.items())+'}\n')
w=len(re.sub(r'\[p\. \d+\]|[#*]','',b).split()); fm=re.sub(r'wordCount: \d+',f'wordCount: {w}',fm); note=f'"{sys.argv[2]}"'
fm=re.sub(r'\n(ocrSource|translationNotes|proofNotes): .*','',fm).rstrip('\n')+f'\ntranslationNotes: {note}\n'
open(d,'w').write('---'+fm+'---\n\n'+b.strip()+'\n'); print(k,'words',w,'marks',len(m))
