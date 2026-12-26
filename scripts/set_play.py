#!/usr/bin/env python3
"""Set a verse play the same way throughout, in raw/proof/fix/PIECE*.new.md.
  ACTE … -> ## ; SCÈNE … -> ### ; a speaker's name stands on its own line right above the verse,
  and after the [p. N] mark when the name is the first thing on the page.
usage: set_play.py PIECE "NAME|NAME|…"     (names as printed, capitals)"""
import sys,re,glob,unicodedata
piece,names=sys.argv[1:3]
p=glob.glob(f'raw/proof/fix/{piece}*.new.md')[0]; t=open(p).read()
_,fm,b=t.split('---',2)
k=lambda s:re.sub(r'[^A-Z]','',unicodedata.normalize('NFD',s.upper()))
N={k(n):n for n in names.split('|')}
def head(s,top=False):
    if not re.sub(r'^#+\s*','',s.strip()).split(',')[0].isupper() and not (top and re.fullmatch(r"[\w' ]+:?",s.strip())): return None
    s=re.sub(r'^#+\s*','',s.strip()); s=re.sub(r'^[•.·\s]+','',s)
    m=re.match(r"^((?:LES? |LA |L'|UN |Les? |La |L')?[^\s,.:]+(?: [A-ZÀ-Ý']+)*)\s*([.,:]?)\s*(.*)$",s)
    if k(s.rstrip('.:')) in N: return N[k(s.rstrip('.:'))],''
    m=re.match(r'^([^,:]{3,30}?)\s*([,:])\s*(.*)$',s)
    if m and k(m[1]) in N and (m[1].isupper() or m[2]==':'): return N[k(m[1])]+(', '+m[3] if m[3] else ''),m[2]
out=[];mark='';glue=False
for l in b.split('\n'):
    s=l.strip()
    if glue and not s: continue
    m=re.match(r'^(\[p\. \d+\])\s*(.*)$',s)
    if glue and m:                       # name printed at the top of the page: mark goes before it
        i=len(out)-1; out[i]=m[1]+' '+out[i]; out.append(m[2]+'  ' if m[2] else ''); glue=False; continue
    pre=''
    if m: pre,s=m[1]+' ',m[2]
    u=re.sub(r'^#+\s*','',s)
    if re.match(r'^ACTE\s',u,re.I) and len(u)<20:
        if any(x=='## '+u.upper() for x in out[-8:]): mark=pre; continue
        out+=['','## '+u.upper(),'']; mark=pre; 
    elif re.match(r'^SC[ÈE]NE\s*[IVX]+\.?$',u,re.I):
        n=re.search(r'[IVX]+\.?$',u)[0].strip('.'); out+=['','### SCÈNE '+n,'']; mark=pre
    else:
        h=head(s,bool(pre)) if s else None
        if h:
            if out and out[-1].strip(): out.append('')
            out.append((mark or pre)+h[0]+'  '); mark=''; glue=True; continue
        if s and mark: out.append(mark+l.strip()+('  ' if l.endswith('  ') else '')); mark=''
        else: out.append(l)
    glue=False
b=re.sub(r'\n{3,}','\n\n','\n'.join(out))
open(p,'w').write('---'+fm+'---\n'+b.lstrip('\n').join(['\n','']))
print(len(re.findall(r'(?m)^## ACTE',b)),'acts',len(re.findall(r'(?m)^### SC',b)),'scenes',len(re.findall(r'\[p\. ',b)),'marks')
print('left as headings:',[x for x in re.findall(r'(?m)^#+ .*',b) if not re.match(r'#+ (ACTE|SCÈNE)',x)])
print('capital lines not known:',sorted({x for x in re.findall(r"(?m)^(?:\[p\. \d+\] )?([A-ZÀ-Ý' ,.•]{4,})\s*$",b) if k(x) not in N}))
