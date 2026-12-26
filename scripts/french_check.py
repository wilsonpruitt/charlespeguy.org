"""french_check.py PIECE... : before a batch, our French against archive.org's text of the same page.
Reports runs of words only we have, runs only the print has, and pages whose footnotes and calls differ."""
import re,json,sys,glob,difflib,unicodedata,os
os.chdir('/Users/wilsonpruitt/charlespeguy.org')
M=json.load(open('raw/ia/page-map.json')); S=json.load(open('src/data/page-scans.json'))
P={v:{p['n']:p for p in M[v]} for v in M}
fl=lambda s:unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode()
W=lambda s:re.findall(r'[a-z0-9]+',fl(re.sub(r'-\s*\n\s*','',s).replace('’',"'").replace('œ','oe')))
for a in sys.argv[1:]:
    f=[x for x in glob.glob('src/content/pieces/*.fr.md') if '/'+a in x][0]; k=os.path.basename(f)[:-6]; t=open(f).read().split('---',2)[2]
    a=re.split(r'\[p\. ([^\]]+)\]',t); sc=S.get(k); marks=a[1::2]
    print('=====',k,'words',len(t.split()),'marks',len(marks),'scan pages',len(sc['n']) if sc else None,'before first mark:',len(a[0].split()),'odd chars',len(re.findall(r'[\\<>|~^■•]',t)),'mid-line breaks',len(re.findall(r'[a-zà-ÿ,]\n[a-zà-ÿ]',t)))
    if not sc or sc['vol'] not in P: print('  no scan text'); continue
    for i,(m,n) in enumerate(zip(marks,sc['n'])):
        body=a[2*i+2]; p=P[sc['vol']].get(n); 
        if not p: print('  p',m,'no scan page'); continue
        x=W(body); y=W('\n'.join(p['lines'])); o=[]
        for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
            if op=='equal': continue
            p1,p2=''.join(x[i1:i2]),''.join(y[j1:j2])
            if len(p1)-len(p2)>=14 : o.append('OURS '+' '.join(x[i1:i2])[:150]+(' <> '+' '.join(y[j1:j2])[:50] if p2 else ''))
            if len(p2)-len(p1)>=14 and j1>9: o.append('PRINT '+' '.join(y[j1:j2])[:150]+(' <> '+' '.join(x[i1:i2])[:50] if p1 else ''))
        nn=re.findall(r'(?m)^(?:\[footnote: )?\((\d+)\) ',body); c=re.findall(r'(?<!^)\((\d+)\)',re.sub(r'(?m)^(?:\[footnote: )?\(\d+\) .*','',body))
        if sorted(nn)!=sorted(c) and (nn or c): o.append(f'NOTES calls {c} notes {nn}')
        for l in o: print('  p',m,l)
