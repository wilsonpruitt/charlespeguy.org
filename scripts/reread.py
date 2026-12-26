"""reread.py PIECE [--prose all|p,p,…] [--head "running head|…"] [--from N] : rebuild a text from the Vision reading of its page images (scripts/fetch_read.py).
Lines, stanzas, paragraphs, titles and page marks come from the page itself. The text on the site is used only as a check: every place where
the reading stands alone against it (or against the archive's print text) is listed. Writes raw/proof/fix/PIECE.new.md; then hand_fix.py."""
import json,re,sys,glob,os,collections,difflib,statistics as st,argparse,unicodedata
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap=argparse.ArgumentParser(); ap.add_argument('piece'); ap.add_argument('--prose',default=''); ap.add_argument('--head',default=''); ap.add_argument('--start',type=int); ap.add_argument('--end',type=int); ap.add_argument('--skip',default=''); ap.add_argument('--names',default='',help='speakers in a play: never a running head'); o=ap.parse_args()
f=[x for x in glob.glob('src/content/pieces/*.fr.md') if '/'+o.piece in x]; assert len(f)==1,f; f=f[0]; k=os.path.basename(f)[:-6]
S=json.load(open('src/data/page-scans.json'))[k]; V=S['vol']; _,fm,old=open(f).read().split('---',2)
nk=lambda t:''.join(c for c in unicodedata.normalize('NFC',t.lower().replace('œ','oe').replace('æ','ae')) if c.isalnum())
mk=re.findall(r'\[p\. (\d+)\]',old); off=S['n'][-1]-int(mk[-1]) if mk else 0
lo=(o.start+off) if o.start else S['n'][0]; hi=(o.end+off) if o.end else S['n'][-1]; skip={int(x)+off for x in o.skip.split(',') if x}
def rows(n):
    p=f'raw/proof/vision/{V}-{n}.json'
    if not os.path.exists(p): print('NO READING',n); return []
    L=sorted(json.load(open(p)),key=lambda r:r[1]+r[3]/2); R=[]
    for x,y,w,h,t in L:
        c=y+h/2
        if R and abs(R[-1]['c']-c)<.009 : R[-1]['p'].append((x,w,h,t))
        else: R.append({'c':c,'p':[(x,w,h,t)]})
    for r in R: r['p'].sort(); r['x']=r['p'][0][0]; r['r']=r['p'][-1][0]+r['p'][-1][1]; r['t']=' '.join(q[3] for q in r['p']).strip(); r['h']=max(q[2] for q in r['p'])
    return [r for r in R if nk(r['t']) or r['t'].strip(' *.')=='' and '*' in r['t']]
P={n:rows(n) for n in range(lo,hi+1) if n not in skip}
tops=collections.Counter(nk(R[0]['t']) for R in P.values() if len(R)>1); H={h for h,c in tops.items() if c>=3 and h}|{nk(h) for h in o.head.split('|') if h}; NM={nk(h) for h in o.names.split('|') if h}; H-=NM
log=collections.defaultdict(list)
def clean(n):
    R=P[n]
    for _ in range(2):
        if len(R)>1 and R[0]['c']<.2 and nk(R[0]['t'].split(',')[0]) not in NM and (difflib.get_close_matches(nk(R[0]['t']),H,1,.8) or re.fullmatch(r'[\W\d]+',R[0]['t'])): R=R[1:]
    while R and R[-1]['c']>.5 and (re.fullmatch(r"\W*[\dIlOoSsgıбоІ]{1,3}\W*",R[-1]['t']) or re.search(r'^(\d{1,3}\s+)?[\w\' ]{3,30}\W{0,2}\s*[—–-]\s*[\dIa]{1,2}\W*(\d{1,3})?\W*$',R[-1]['t']) and R[-1]['c']>.85): log['foot'].append((n-off,R[-1]['t'])); R=R[:-1]
    return R
def fixt(t):
    t=t.replace('’',"'").replace('…','...').replace('“','«').replace('”','»')
    t=re.sub(r'«\s*','« ',t); t=re.sub(r'\s*»',' »',t); t=re.sub(r'\s+([:;!?])',r'\1',t); t=re.sub(r'\.{4,}(?!\.)','...',t) if not re.search(r'\.{6,}',t) else t
    t=re.sub(r'(\w)\s+([,.])(?=\s|$)',r'\1\2',t); t=re.sub(r"(\w)' (\w)",r"\1'\2",t)
    t=re.sub(r'(^| )[-–] (?=\S)',r'\1— ',t); t=re.sub(r'(?i)\bsou(?:fl|f|ffl|fll)le',lambda m:m[0][:3]+'ffle',t)
    return re.sub(r'\s+',' ',t).strip()
D0=collections.Counter()
for g in glob.glob('src/content/pieces/*.fr.md'):
    if g!=f: D0.update(set(nk(w) for w in re.findall(r'\w+',open(g).read())))
out=[]; half=''; carry=False
gapsall=[b['c']-a['c'] for n in P for a,b in zip(clean(n),clean(n)[1:])]; med=st.median([g for g in gapsall if g>.012] or [.02]); log.clear()
prose=o.prose.split(',')
for n in sorted(P):
    R=clean(n); pg=n-off
    if not R: log['empty'].append(pg); continue
    pr='all' in prose or str(pg) in prose; left=st.median(sorted(r['x'] for r in R)[:max(1,len(R)*2//3)]); s=''; title=None
    if len(R)>2 and R[1]['c']-R[0]['c']>1.35*med and R[0]['x']>left+.06 and len(R[0]['t'])<60 and not re.search(r'[,;]$',R[0]['t']): title=fixt(R[0]['t']); log['titles'].append((pg,title)); R=R[1:]
    if len(R)<=3 and all(len(r['t'])<50 for r in R): 
        L=[r['t'] for r in R if not re.search(r'[—–-] ?[\dIl\]]{1,2}\W*$',r['t'])]; log['half-title'].append((pg,' / '.join(L)))
        if L and all(x==x.upper() for x in L): half='. '.join(L); continue
    prev=None
    for i,r in enumerate(R):
        t=fixt(r['t'])
        if i==0: s=t
        elif pr:
            ind=r['x']-left; new=ind>.018 and ind<.09 or r['c']-prev['c']>1.45*med or prev['r']<max(q['r'] for q in R)-.12
            if new: s+='\n\n'+t
            elif re.search(r'\w-$',s): s=s[:-1]+t; log['hyph'].append((pg,re.search(r"[\w'-]+$",s[:-len(t)] or ' ')[0] if re.search(r"[\w'-]+$",s[:-len(t)] or ' ') else '',t.split()[0]))
            else: s+=' '+t
        else:
            if r['x']>left+.2 and t[:1].islower() or t[:1]=='[': log['turnover?'].append((pg,t))
            s+=('\n\n' if r['c']-prev['c']>1.45*med else '  \n')+t
        prev=r
    # a drop capital read as a line of its own, or stuck to the front of line two
    m=re.match(r"[^\w]*(\S[^\n]*?)(  \n| )(?:\W ?)?([A-ZÀÉ1])(  \n|$| (?=[^\n]{4,}))",s) if not pr else re.match(r"[^\w]*(\S[^\n]*?)( |\n\n)([A-ZÀÉ])(\n\n)",s) 
    l2=s.split('\n')
    if m and len(l2)>1:
        q=re.match(r"\W*([A-ZÀÉ])\s*$",l2[1].strip()); q2=re.match(r"\W*([A-ZÀÉ]) (?=[A-ZÀÉ(«])",l2[1])
        w0=re.match(r"\W*(\w+)",s); w0=w0[1] if w0 else ''
        if q or (q2 and q2[1]!='A' or q2 and nk(q2[1]+w0) and D0[nk(w0)]<2):
            c0=(q or q2)[1]; l1=re.sub(r'^[^\w]+','',l2[0]); w=re.match(r"\w+",l1)[0]
            l2[0]=(c0+("'" if c0 in 'L' and re.match(r"\W*'",s) else '')+w.lower() if nk(w[:1])!=nk(c0) or D0[nk(w)]<2 and D0[nk(c0+w)]>1 else w.capitalize())+l1[len(w):]
            l2[1]='' if q else l2[1][q2.end():]
            s='\n'.join(x for j,x in enumerate(l2) if not(j==1 and not x)); log['dropcap'].append((pg,l2[0][:40]))
    m=re.match(r"(L'|D'|J'|QU')?([A-ZÀÂÉÈÊŒ]{2,})\b(?=[ '])",s)
    if m and pg: s=(m[1] or '')+m[2].capitalize()+s[m.end():]; log['dropcap'].append((pg,s[:40]))
    out.append((pg,title,s,half)); half=''
b=''
for i,(pg,t,s,hf) in enumerate(out):
    cont='all' in prose and i and not t and not hf and not re.search(r'[.!?»:)]$',out[i-1][2]) 
    ind=False
    if cont and re.search(r'\w-$',b.rstrip()): 
        w=s.split(' ',1); b=b.rstrip()[:-1]+w[0]+f' [p. {pg}] '+(w[1] if len(w)>1 else '')
    elif cont: b=b.rstrip()+f' [p. {pg}] '+s
    else: b+=(f'\n\n## {hf}' if hf else '')+(f'\n\n### {t}' if t else '')+f'\n\n[p. {pg}] '+s
# merge: the site's word where the reading is no word, its circumflexes, and known c/e i/j slips; otherwise the page reading stands
D=collections.Counter()
for g in glob.glob('src/content/pieces/*.fr.md'):
    if g!=f: D.update(set(re.findall(r'\w+',open(g).read().split('---',2)[2].lower())))
bare=lambda w:''.join(c for c in unicodedata.normalize('NFD',w.lower()) if not unicodedata.combining(c))
b=re.sub(r"\b([ldnscjmtLDNSCJMT])(?=[A-ZÉÊÎ][a-zé])",r"\1'",b); b=re.sub(r'\bavee\b','avec',b); b=re.sub(r'\bAvee\b','Avec',b); b=b.replace('ě','é').replace('å','a').replace('ż','z')
b=re.sub(r'(?<=\d)[Iıl](?=\W)|(?<![\w])[Iıl](?=\d)','1',b)
TK=lambda s:[m for m in re.finditer(r'\w+',s) if m[0]!='_']
hide=lambda s:re.sub(r'\[p\. \d+\]',lambda m:' '*len(m[0]),s)
A=TK(hide(b)); B=TK(hide(re.sub(r'(\w)-\n(\w)',r'\1\2',old))); a=[x[0].lower() for x in A]; c=[x[0].lower() for x in B]
marks=[(m.start(),m[1]) for m in re.finditer(r'\[p\. (\d+)\]',b)]
def page(i):
    r='?'
    for q,g in marks:
        if q<=i: r=g
    return r
OK={('t','l'),('ta','la'),('tes','les'),('toi','loi'),('o','a'),('te','le'),('et','el'),('fis','lis'),('ta','ia'),('tu','lu'),('soufflait','souillait'),('souffle','souille')}
HW={nk(w) for h in H for w in [h]}|{nk(w) for R in P.values() if len(R)>1 and nk(R[0]['t']) in H for w in R[0]['t'].split()}
SL={('sortit','sortît'),('done','donc'),('mare','marc'),('are','arc'),('iour','jour'),('cing','cinq'),('h','il'),('i','l'),('bee','bec'),('see','sec'),('ees','ces'),('ee','ce'),('fail','fait'),('due','duc'),('pare','parc'),('jai',"j'ai"),('iours','jours'),('dono','donc'),('i','1'),('mais','maïs')}
ed=[]; cap=lambda w,o:w.capitalize() if o[:1].isupper() and w.islower() else w
def near(x,y): return difflib.SequenceMatcher(None,bare(x),bare(y)).ratio()>.55
for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,a,c,autojunk=False).get_opcodes():
    if op=='equal': continue
    x=[m[0] for m in A[i1:i2]]; y=[m[0] for m in B[j1:j2]]; pos=A[i1].start() if i1<len(A) else len(b); pg=page(pos); cx=re.sub(r'\s+',' ',b[max(0,pos-28):pos])
    if op=='insert' or not x:
        if sum(D[w.lower()]>8 and len(w)>1 for w in y)>max(1,len(y)*.4): log['LOST? site has more'].append((pg,cx,'<<',' '.join(y)[:220]))
        continue
    if op=='replace' and len(x)==len(y):
        for m,v,s in zip(A[i1:i2],x,y):
            dv,ds=D[v.lower()],D[s.lower()]
            if v.lower()==s.lower() or (bare(v),bare(s)) in OK: continue
            if bare(v)==bare(s) and any(ch in v for ch in 'âêîôû') and not any(ch in s for ch in 'âêîôû') and 'å' not in v: continue
            if bare(v)==bare(s) and v!=s:
                circ=lambda w:sum(ch in 'âêîôûÂÊÎÔÛ' for ch in unicodedata.normalize('NFC',w))
                if v.lower() in('a','à') : 
                    if v.lower()!=s.lower() and v!='A': log['differ'].append((pg,cx,v,'site:',s))
                    continue
                if circ(s)>circ(v) or ds>dv*4: ed.append((m,s)); log['auto'].append((pg,v,s)); continue
                log['differ'].append((pg,cx,v,'site:',s)); continue
            if (v.lower(),s.lower()) in SL or (dv<2 and ds>=2 and near(v,s)) or (dv<1 and bare(v).replace('c','e')==bare(s).replace('c','e') and v!=s) or (dv*40<ds and near(v,s) and len(v)>3): ed.append((m,s)); log['auto'].append((pg,v,s))
            elif dv<2: log['odd word'].append((pg,cx,v,'site:',s))
            elif ds>=2: log['differ'].append((pg,cx,v,'site:',s))
        continue
    y=[w for w in y if nk(w) not in HW]
    if not y and len(x)<=12: 
        if not re.search(r'###[^\n]*$',b[:pos][-60:]): log['only on page'].append((pg,cx,' '.join(x)[:120]))
        continue
    j=''.join(x).lower(); q=''.join(y).lower()
    if j==q: continue
    bad=[w for w in x if D[w.lower()]<2 and not w.isdigit()]
    if len(x)==1 and bad and len(y)==1: pass
    if bad: log['odd word'].append((pg,cx,' '.join(x)[:200],'site:',' '.join(y)[:120]))
    elif op=='replace' and len(y)>len(x)+4 and sum(D[w.lower()]>8 for w in y)>4: log['LOST? site has more'].append((pg,cx,' '.join(x)[:60],'<<',' '.join(y)[:220]))
    elif op=='delete' and len(x)>12: log['new on page'].append((pg,len(x),' '.join(x)[:90]))
    elif all(D[w.lower()]>=2 for w in y): log['differ'].append((pg,cx,' '.join(x)[:120],'site:',' '.join(y)[:120]))
for m,s in reversed(ed): b=b[:m.start()]+cap(s,m[0])+b[m.end():]
# words nobody else in the collection uses and the site does not confirm
print('words',len(A),'site',len(B),'marks',len(out),'was',len(mk),'auto',len(log['auto']))
CI=collections.defaultdict(collections.Counter)
for w,q in D.items():
    if any(ch in w for ch in 'âêîôû'): CI[''.join({'â':'a','ê':'e','î':'i','ô':'o','û':'u'}.get(ch,ch) for ch in w)][w]=q
E=TK(hide(b))
for m in reversed(E):   # a circumflex the reading dropped, where the bare form is hardly ever used
    w=m[0].lower()
    if w in CI:
        x,q=CI[w].most_common(1)[0]
        if q>6*max(1,D[w]) and len(w)>2: log['auto'].append((page(m.start()),m[0],x)); b=b[:m.start()]+cap(x,m[0])+b[m.end():]
b=re.sub(r'(?m)(^|\] )[•·] ?',r'\1',b)
E=TK(hide(b))
for m in reversed(E):   # the reading's commonest slip: e for c
    w=m[0]
    if D[w.lower()]<1 and 'e' in w:
        C=[w[:i]+'c'+w[i+1:] for i,ch in enumerate(w) if ch=='e']; C=[x for x in C if D[x.lower()]>=1]
        if C: x=max(C,key=lambda x:D[x.lower()]); log['auto'].append((page(m.start()),w,x)); b=b[:m.start()]+x+b[m.end():]
E=TK(hide(b))
for m in reversed(E):   # l' read as T, P, I, J ; ff read as fl
    w=m[0]
    if D[w.lower()]<1 and len(w)>3:
        x=None
        if w[0] in 'TPIJ' and w[1] in 'aeiouhéêâôîœy' and D[w[1:].lower()]>=2: x=("J'" if w[0]=='J' else "l'")+w[1:]
        elif 'fl' in w and D[w.replace('fl','ff',1).lower()]>=2: x=w.replace('fl','ff',1)
        if x: log['auto'].append((page(m.start()),w,x)); log['l apostrophe'].append((page(m.start()),w,x)); b=b[:m.start()]+x+b[m.end():]
E=TK(hide(b)); rare=[(page(m.start()),m[0]) for m in E if D[m[0].lower()]<1 and not m[0].isdigit()]; log['unknown words']=[(p,w) for p,w in rare if not re.fullmatch('[IVXLC]+',w)]
one=('only on page','odd word','differ','LOST? site has more','new on page')
for q in ('titles','half-title','turnover?','dropcap','l apostrophe','unknown words')+one:
    print('##',q,len(log[q]))
    for z in log[q] if q in one else [log[q]]: print('  ',*(z if q in one else [z]))
b=re.sub(r'(?ms)^\((\d+|bis)\) (.+?)(?=\n\n|\Z)',lambda m:f'[footnote: ({m[1]}) '+re.sub(r' *\n',' ',m[2]).strip()+']',b)
os.makedirs('raw/proof/fix',exist_ok=True); open(f'raw/proof/fix/{k}.new.md','w').write('---'+fm+'---\n'+b.rstrip()+'\n')
