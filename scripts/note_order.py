"""note_order.py PIECE...: does each footnote follow its call, in order? do FR and EN carry the same page marks?"""
import re,glob,sys
for k in sys.argv[1:]:
    T={}
    for l in ('fr','en'):
        t=open([f for f in glob.glob('src/content/pieces/*.%s.md'%l) if '/'+k in f][0]).read().split('---',2)[2]; T[l]=t
        q=[];pg='0';bad=0
        for m in re.finditer(r'\[p\. (\d+)\]|(?m:^)(?:\[footnote: )?\((\d)\) (.{0,40})|\((\d)\)',t):
            if m[1]: pg=m[1]
            elif m[2]:
                if q and q[0][0]==m[2]: q.pop(0)
                else: bad+=1; print(k,l,'p',pg,'note',m[2],m[3],'expected',q[:2])
            else: q.append((m[4],pg))
        print(k,l,'marks',len(re.findall(r'\[p\. \d+\]',t)),'illeg',t.count('[illegible'),'calls left',q,'bad',bad,'words',len(t.split()))
    a,b=[re.findall(r'\[p\. \d+\]',T[l]) for l in('fr','en')]; print(' marks equal',a==b,set(a)^set(b))
