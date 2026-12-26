#!/usr/bin/env python3
"""rhyme_check.py FILE : in a play or poem in rhyming couplets, find the lines left without a partner (= a line lost, or a stage direction left among the verse).
Broken lines shared between speakers are joined first. The pairing that rhymes best over the whole text is used, so one stray line does not upset the rest."""
import sys,re,unicodedata
t=open(sys.argv[1]).read(); t=t.split('---',2)[2] if t.startswith('---') else t
N=lambda s:''.join(c for c in unicodedata.normalize('NFD',s.lower().replace('œ','oe')) if c.isalpha())
def syl(s):
    s=re.sub(r"e[\s,;:!?.»—-]+(?=[aeiouyhâêîôûéèœ])",'',s.lower()); s=re.sub(r'(e|es|ent)\W*$','',s); s=s.replace('qu','q').replace('gu','g')
    return len(re.findall(r'[aeiouyâêîôûéèëïùàœ]+',s))
V=[];cur='';cp=page=''
for l in t.split('\n'):
    s=l.strip(); m=re.match(r'\[p\. (\w+)\]\s*',s)
    if m: page=m[1]; s=s[m.end():]
    if not s or s.startswith(('#','*')) or re.split('[, ]',s)[0].isupper() and len(re.split('[, ]',s)[0])>1: continue
    if not cur: cp=page
    cur=(cur+' '+s).strip()
    if syl(cur)>=10: V.append((cp,cur)); cur=''
def end(s):
    w=N(re.findall(r"\w+",s)[-1]); w=re.sub(r'(?<=..)(ent|es|e|s|x|t|z|d)$','',w); w=re.sub(r'(?<=..)[stxzdpc]$','',w)
    for a,b in (('eau','o'),('au','o'),('ai','e'),('ei','e'),('oeu','eu'),('ph','f')): w=w.replace(a,b)
    return w
def sc(a,b):
    a,b=end(a),end(b); return 2 if a[-2:]==b[-2:] else 1 if a[-1:]==b[-1:] else -1
n=len(V); B=[0]*(n+2); C=[0]*(n+2)
for i in range(n-1,-1,-1):
    B[i],C[i]=B[i+1]-3,1
    if i+1<n:
        x=B[i+2]+sc(V[i][1],V[i+1][1])
        if x>=B[i]: B[i],C[i]=x,2
i=0;k=0
while i<n:
    if C[i]==1: print('alone  p.',V[i][0],'|',V[i][1]); i+=1; k+=1
    else:
        if sc(V[i][1],V[i+1][1])<0: print('weak   p.',V[i][0],'|',V[i][1][-50:],'/',V[i+1][1][-50:]); k+=1
        i+=2
print(n,'lines,',k,'to look at')
