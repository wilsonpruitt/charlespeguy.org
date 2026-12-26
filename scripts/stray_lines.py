"""stray_lines.py: lines put into our French by commit fbf3abf that are not in that cahier's own scan but are in another text."""
import re,subprocess,glob,os,collections,json,unicodedata
J=lambda s:re.sub(r'[^a-z]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
M=json.load(open('raw/ia/page-map.json')); vt={}; pv=collections.defaultdict(set)
for v in M:
    vt[v]=J(re.sub(r'-\n','',"\n".join('\n'.join(p['lines']) for p in M[v] if p.get('lines'))))
    for p in M[v]:
        if p['piece']: pv[p['piece']].add(v)
cur={os.path.basename(f)[:-6]:open(f).read() for f in glob.glob('src/content/pieces/*.fr.md')}
own={k:''.join(vt[v] for v in pv[k]) for k in cur if pv[k]}
# 12-letter shingles per volume set
def cov(s,t):
    n=J(s); q=[n[i:i+9] for i in range(0,len(n)-8,3)]; return sum(x in t for x in q)/max(1,len(q))
d=subprocess.run(['git','show','fbf3abf','-U0','--format=','--','src/content/pieces'],capture_output=True,text=True).stdout
f=None; hit=[]; n=0
for l in d.split('\n'):
    if l.startswith('+++ '): f=os.path.basename(l[4:])[:-6]
    elif l.startswith('+') and f in own:
        s=l[1:].strip()
        if len(J(s))<24 or len(s)>400 or s not in cur[f]: continue
        n+=1
        if cov(s,own[f])<.25: hit.append((f,s))
print('lines tested',n,'not in own volume',len(hit),'pieces',len({h[0] for h in hit}),'pieces without scan text',len(cur)-len(own))
al={k:J(t) for k,t in cur.items()}; T=[]
for f,s in hit:
    b=[k for k in al if k!=f and cov(s,al[k])>.75]
    if b: T.append((f,b[0],s))
print('of these, found in another text',len(T)); print(collections.Counter((a[:7],b[:7]) for a,b,_ in T).most_common(40))
for a,b,s in T[:45]: print(a[:16],'<-',b[:16],'|',s[:110])
