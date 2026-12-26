"""find_rules.py IMAGE_DIR_GLOB... : find the long printed dashes (thin dark bars) that Vision often drops from page images.
uv run --with numpy --with pillow python scripts/find_rules.py VOL FROM TO [OFFSET]
Prints page (scan - OFFSET), where the bar starts and ends across the page, and the text line at that height."""
import sys,glob,json,os
import numpy as np
from PIL import Image
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
v,a,z=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); off=int(sys.argv[4]) if len(sys.argv)>4 else 0
for n in range(a,z+1):
    p=[x for x in glob.glob(f'raw/proof/**/{v}-{n}.jpg',recursive=True)]
    if not p: continue
    g=np.asarray(Image.open(p[0]).convert('L')).astype(int); h,w=g.shape
    dark=g<np.median(g)*float(os.environ.get("DARK","0.85")); hits=[]
    for y in range(h):
        r=np.flatnonzero(np.diff(np.concatenate(([0],dark[y].view(np.int8),[0]))))
        for s,e in zip(r[::2],r[1::2]):
            if .045*w<e-s<.35*w: hits.append((y,s,e))
    G=[]
    for y,s,e in hits:
        for q in G:
            if y-q[1]<=2 and min(e,q[3])-max(s,q[2])>.5*(e-s): q[1]=y; q[2]=min(q[2],s); q[3]=max(q[3],e); break
        else: G.append([y,y,s,e])
    try: L=json.load(open(f'raw/proof/vision/{v}-{n}.json'))
    except Exception: L=[]
    for y0,y1,s,e in G:
        if y1-y0>.008*h or s<.03*w or e>.98*w or y0<.1*h: continue
        k=int(.006*h)+1; clear=lambda q:q.size and (q<np.median(g)*.7).mean()<.06
        if not(clear(g[max(0,y0-k-3):y0-3,s:e]) and clear(g[y1+4:y1+4+k,s:e])): continue
        c=(y0+y1)/2/h
        T=[l for l in L if min(abs(l[1]+l[3]/2-c),9)<.013]
        print(n-off,f'{s/w:.2f}-{e/w:.2f}',f'y{c:.2f}','|',' // '.join(l[4] for l in T) or '(no line)')
