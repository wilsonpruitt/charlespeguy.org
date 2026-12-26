"""common_slips.py PIECE… : in raw/proof/fix/PIECE.new.md, mend the slips the Vision reading makes everywhere, listing each one:
lost apostrophes (léglise → l'église, Thôpital → l'hôpital), glued hyphens (audessus), printer's sheet marks at the foot, bullets for full stops, spaces and dashes.
A word is changed only if it is unknown to the rest of the French corpus and the mended form is common there."""
import re,sys,glob,os,collections
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W=re.compile(r"[A-Za-zÀ-ÿœŒ]+(?:-[A-Za-zÀ-ÿœŒ]+)*"); df=collections.Counter(); ap=collections.Counter(); T={}
for f in glob.glob('src/content/pieces/*.fr.md'):
    t=open(f).read().replace('’',"'"); T[f]=t; df.update({w.lower() for w in W.findall(t)}); ap.update({w.lower() for w in re.findall(r"\b[lLdDnNsSmMcCjJtT]'[A-Za-zÀ-ÿœ]+|\bqu'[A-Za-zà-ÿœ]+",t)})
for a in sys.argv[1:]:
    f=glob.glob(f'raw/proof/fix/{a}*.new.md'); assert len(f)==1,f; h,fm,b=open(f[0]).read().split('---',2); log=[]
    def w(m):
        x=m[0]; l=x.lower()
        if df[l]>4: return x
        c=[]
        g=re.match(r"([ldnsmcjt]|qu)([aeiouyhàâéèêîôûœ].+)",l)
        if g: c.append((ap[g[1]+"'"+g[2]],x[:len(g[1])]+"'"+x[len(g[1]):]))
        if re.match(r"[TP][a-zà-ÿœ]{2,}",x) and x[1] in 'aeiouhéèêîôœâ': c.append((ap["l'"+l[1:]],"l'"+x[1:]))
        for i in range(2,len(x)-1): c.append((df[l[:i]+'-'+l[i:]]*(1 if l[:i] in('au','ci','peut','sous','grand','là','par','moi','lui','elle','eux','toi','vous','nous','demi','avant','après','petit','arrière','matin','celui','celle','ce','quelques','vingt','trente','quarante','cinquante','soixante','saint','sainte') or l[i:] in('là','ci','même','mêmes','nous','vous','il','elle','on','je','ils','elles') else 0),x[:i]+'-'+x[i:]))
        c=[q for q in c if q[0]>max(5,3*df[l])]
        if not c: return x
        n=max(c)[1]; log.append(f'{x}→{n}'); return n
    b=W.sub(w,b)
    def s(r,n,q=b,fl=re.M):
        global B
        B=re.sub(r,lambda m:(log.append(repr(m[0][-24:])+'→'+repr(m.expand(n)[-24:])),m.expand(n))[1],B,flags=fl)
    B=b
    s(r"(?<=[a-zà-ÿ,;-]) (?:\d{1,3} )?(?:[A-Z][\w'-]+(?: [\w'-]+){0,3}\. — \d+|\d{0,3}\W? ?[IVX]{1,4})\.?(?:\n\n| (?=\[p\. ))(\[p\. \d+\])",r" \1")
    s(r"\n\n\d{1,3}\n\n(?:[IVX]{1,4}\.? )?(\[p\. \d+\])",r"\n\n\1"); s(r"[•·]+(?=\n)",lambda:0) if 0 else None
    s(r"•••","..."); s(r"(?<=[a-zà-ÿ])[•·](?=\s)","."); s(r" [•·>] "," "); s(r"(?m)^(—|-)(?=[A-ZÀ-Þ])","— "); s(r"\.\.\.(?=[A-ZÀ-Þ])","... "); s(r"(?<=[!?;,:])(?=[A-Za-zÀ-ÿ])"," "); s(r"(?m)^\. (?=[A-ZÀ-Þ])",""); s(r"\bII(?= [a-zà-ÿ])","Il"); s(r"([!?]) ?\.\.\.",r"\1...") if 0 else None; s(r"\b(\w+)ofliciel","officiel"); s(r"\b([Dd]i|[Ss]u|[Oo]|[Ee])fl(?=ici|is[ae]|ec|et)",r"\1ff")
    open(f[0],'w').write('---'.join((h,fm,B))); print('##',a,len(log)); print('; '.join(log))
