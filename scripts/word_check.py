"""word_check.py PIECE... : real-word differences between our French and archive.org's page text (both words exist in the collection), and words only one side has; numerals standing alone on a scan line."""
import re,json,sys,glob,difflib,os,collections
os.chdir('/Users/wilsonpruitt/charlespeguy.org')
M=json.load(open('raw/ia/page-map.json')); S=json.load(open('src/data/page-scans.json')); P={v:{p['n']:p for p in M[v]} for v in M}
T=re.compile(r"[A-Za-zÀ-ÿœŒæ]+"); df=collections.Counter()
for f in glob.glob('src/content/pieces/*.fr.md'): df.update({w.lower() for w in T.findall(open(f).read())})
W=lambda s:[w.lower() for w in T.findall(re.sub(r'[-­¬]\s*\n\s*','',s))]
for a in sys.argv[1:]:
    f=[x for x in glob.glob('src/content/pieces/*.fr.md') if '/'+a in x][0]; k=os.path.basename(f)[:-6]; a=re.split(r'\[p\. ([^\]]+)\]',open(f).read().split('---',2)[2]); sc=S.get(k)
    print('=====',k); 
    if not sc or sc['vol'] not in P: print('no scan'); continue
    for i,(m,n) in enumerate(zip(a[1::2],sc['n'])):
        p=P[sc['vol']].get(n); 
        if not p: continue
        x,y=W(a[2*i+2]),W('\n'.join(p['lines'])); o=[]
        for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
            if op=='equal': continue
            u,v=x[i1:i2],y[j1:j2]
            if ''.join(u)==''.join(v): continue
            if (j2>=len(y) or i2>=len(x)) and op!='replace' and len(u)+len(v)<3: continue
            if len(u)>12 or len(v)>12: o.append(f"[{len(u)}|{len(v)}: {' '.join(u[:6])}|{' '.join(v[:6])}]"); continue
            if v and all(df[w]>=8 or len(w)<3 for w in v) and any(len(w)>1 for w in v): o.append(f"{' '.join(x[max(0,i1-2):i1])} <{' '.join(u)}|{' '.join(v)}>")
            elif not v and sum(map(len,u))>3: o.append(f"{' '.join(x[max(0,i1-2):i1])} <{' '.join(u)}|>")
        r=[l for l in p['lines'] if re.fullmatch(r'\s*[IVXL]+\.?\s*',l)]
        rs=[z for z in r if not re.search(r'(?m)^[#* ]*'+re.escape(z.strip().strip('.'))+r'[.* ]*$',a[2*i+2])]
        if o or rs: print('p',m,' · '.join(o),('  NUMERAL '+' '.join(rs)) if rs else '')
