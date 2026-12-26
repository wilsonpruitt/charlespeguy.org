"""fetch_read.py PIECE… or VOLUME:from-to : page images of each piece (its scans, the gaps between, 8 before) from archive.org into raw/proof/cache, then macOS Vision reading into raw/proof/vision."""
import json,sys,os,subprocess
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S=json.load(open('src/data/page-scans.json')); J=[]
for a in sys.argv[1:]:
    if ':' in a: v,r=a.split(':'); x,y=map(int,r.split('-')); J+=[(v,n) for n in range(x,y+1)]; continue
    k=[x for x in S if x.startswith(a)]; assert len(k)==1,(a,k); s=S[k[0]]; J+=[(s['vol'],n) for n in range(max(1,s['n'][0]-8),s['n'][-1]+2)]
J=sorted(set(J))
def get(j):
    f=f'raw/proof/cache/{j[0]}-{j[1]}.jpg'
    for t in range(4):
        if os.path.exists(f) and os.path.getsize(f)>5000: return f
        subprocess.run(['curl','-sfL','--max-time','40','-o',f,f'https://archive.org/download/{j[0]}/page/n{j[1]}_w1000.jpg'])
    return None
R=list(ThreadPoolExecutor(8).map(get,J)); print('pages',len(R),'failed',[J[i] for i,x in enumerate(R) if not x])
F=[x for x in R if x]
for i in range(0,len(F),40): subprocess.run(['raw/proof/vision_ocr','raw/proof/vision']+F[i:i+40])
print('read',sum(os.path.exists('raw/proof/vision/'+os.path.basename(x)[:-4]+'.json') for x in F))
