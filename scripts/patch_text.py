"""patch_text.py PIECE FIXFILE : exact replacements in the site's French text (old<TAB>new, \\n for a line break). Every `old` must occur exactly once; writes only if all do."""
import sys,glob
f=[x for x in glob.glob('src/content/pieces/*.fr.md') if '/'+sys.argv[1] in x]; assert len(f)==1,f
t=open(f[0]).read(); bad=0
for l in open(sys.argv[2]).read().split('\n'):
    if not l: continue
    a,b=(x.replace('\\n','\n') for x in l.split('\t')); n=t.count(a)
    if n!=1: print(f'{n}x',repr(a)); bad+=1
    else: t=t.replace(a,b)
if bad: sys.exit(f'{bad} not applied; nothing written')
open(f[0],'w').write(t); print('patched',f[0])
