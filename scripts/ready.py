"""ready.py : of the texts still lacking English and already set in paragraphs, how clean is the French? misread words per 1,000, stray characters, pages with notes adrift."""
import re,glob,json,os,collections,subprocess,sys
os.chdir('/Users/wilsonpruitt/charlespeguy.org')
cur={os.path.basename(f)[:-6]:open(f).read().split('---',2)[2] for f in glob.glob('src/content/pieces/*.fr.md')}
W=re.compile(r"[A-Za-zÀ-ÿœŒ]+"); df=collections.Counter()
for t in cur.values(): df.update({w.lower() for w in W.findall(t)})
R=[]
for k,t in cur.items():
    e='src/content/pieces/'+k+'.en.md'; E=open(e).read() if os.path.exists(e) else ''
    if len(E)>.5*len(t): continue
    par=[x for x in re.split(r'\n\s*\n',t) if len(x)>200]
    if sum(bool(re.search(r'[^\s]\n[^\s]',x)) for x in par)>.3*max(1,len(par)): continue
    ws=W.findall(t); bad=[w for w in ws if w[0].islower() and len(w)>3 and df[w.lower()]<2]
    odd=re.findall(r'[\\<>|~^■•]|\bigo|\bi[89]\d|[a-z]\d[a-z]|\(i\)|\bcpi|\bim\b|\bime\b',t)
    R.append((1000*(len(set(bad))+len(odd))/max(1,len(ws)),k,len(ws),len(odd),collections.Counter(bad).most_common(9)))
for r in sorted(R): print(f'{r[0]:6.1f} {r[2]:6d} odd {r[3]:3d} {r[1][:58]:58s}',' '.join(w for w,_ in r[4]))
