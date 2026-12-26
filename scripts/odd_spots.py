"""odd_spots.py PIECE… : in raw/proof/fix/PIECE.new.md (or, with --site, the site's French), every place that looks misread: page, what, context.
Broken or joined paragraphs, stray marks and figures, unbalanced « », lost apostrophes, l'/il slips, sheet signatures."""
import re,sys,glob,os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); site='--site' in sys.argv
P=[('stray mark',r"(?m)^(?:\[p\. \d+\] )?[ ]*[,.;:·•'*]\s*(?=[A-Za-zÀ-ÿ«—])(?!\*)"),('dash in word',r"\w — (?:vous|tu|il|elle|je|nous|on|moi|toi|ce|là|ci|le|la|les|t)\b(?=[ ,.?!:])"),("il/l' slip",r"\b(?:ill|qull|Jai|jai|Cest|cest|Ii|1l|I1|11 |lls?|Iis?|Il'|mol|tol|sol|lui-meme|mème|méme|tète|étre|ètre|à'|dun|quil|quelle est|sil|nétait|navait|cétait|sétait|lon|quon|davoir|détre)\b"),
('joined',r"\b(?:où|et|de|la|le|les|un|une|à)(?=[A-ZÀÉ])\w+"),('figure',r"(?<!\[p\. )(?<![\d.])\b\d+\b[^\n]{0,8}"),('symbol',r"[<>|~^■•\\{}=_\[](?!p\. )"),('sheet mark',r"(?m)(?:^| )\d{0,2}\W? ?[IVX]{1,5}\.?$"),
('space',r" [,.](?!\.)|\w[;:!?](?=\w)|,(?=[A-Za-zÀ-ÿ])|\.(?=[A-ZÀ-Þ][a-z])"),('caps in word',r"\b[a-zà-ÿ]+[A-ZÀ-Þ]\w*"),('dots',r"(?<!\.)\.\.(?!\.)"),('hyphen',r"\w- \w|\w -\w|­|¬"),('doubled',r"\b(\w{2,}) \1\b(?!-)")]
for a in [x for x in sys.argv[1:] if x[0]!='-']:
    f=glob.glob(f'src/content/pieces/{a}*.fr.md' if site else f'raw/proof/fix/{a}*.new.md'); assert len(f)==1,f; t=open(f[0]).read().split('---',2)[2]; print('#####',os.path.basename(f[0]))
    pg=lambda i:(re.findall(r'\[p\. (\d+)\]',t[:i+9]) or ['head'])[-1]; O=[]
    for n,r in P:
        for m in re.finditer(r,t): O.append((m.start(),n,t[max(0,m.start()-32):m.end()+26]))
    i=0
    for b in re.split(r'(\n\s*\n)',t):
        s=re.sub(r'^\[p\. \d+\] ?','',b.strip())
        if s and s[0] not in '#[*(' and '  \n' not in b:
            if s[0].islower(): O.append((i,'begins low',s[:60]))
            if not re.search(r'[.!?:;»…)*]$',s) and len(s)>25: O.append((i+len(b)-9,'no end',s[-60:]))
        if b.count('«')!=b.count('»'): O.append((i,'« »',s[:70]))
        i+=len(b)
    for i,n,c in sorted(O): print(pg(i),n,'|',c.replace('\n','⏎'))
