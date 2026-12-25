#!/usr/bin/env python3
"""Find each cahier's real print date ("Nous avons donné le bon à tirer ... de ce
onzième cahier le jeudi 25 avril 1901") in the archive.org text already in raw/ia.
Prints one line per notice, and checks the weekday. Changes nothing."""
import collections, datetime, glob, gzip, json, os, re, sys, unicodedata
from multiprocessing import Pool
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); IA=ROOT+'/raw/ia/'
sys.path.insert(0,ROOT+'/scripts')
MON=['janvier','fevrier','mars','avril','mai','juin','juillet','aout','septembre','octobre','novembre','decembre']
DAY=['lundi','mardi','mercredi','jeudi','vendredi','samedi','dimanche']
ORD='premier deuxieme troisieme quatrieme cinquieme sixieme septieme huitieme neuvieme dixieme onzieme douzieme treizieme quatorzieme quinzieme seizieme dix-septieme dix-huitieme dix-neuvieme vingtieme vingt-et-unieme vingt-deuxieme'.split()
def flat(s):
    s=unicodedata.normalize('NFD',s.lower()); s=''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'\s+',' ',re.sub(r'[-¬\u00ad]\s*\n\s*','',s))
def notices(vol):
    t=gzip.open(IA+vol+'_hocr_searchtext.txt.gz').read().decode()
    ix=json.loads(gzip.open(IA+vol+'_hocr_pageindex.json.gz').read())
    pn=json.load(open(IA+vol+'_page_numbers.json'))['pages']; out=[]
    for n,p in enumerate(pn):
        if p['leafNum']>=len(ix): continue
        a=ix[p['leafNum']]; s=flat(t[a[0]:a[1]])
        for m in re.finditer(r'bon a tirer|donne le bon|a tirer apres|apres corrections? pour',s):
            if out and out[-1]['n']==n and m.start()-out[-1]['at']<60: continue
            q=s[m.start():m.start()+330]
            o=max((x for x in ORD if re.search(r'\b'+x.replace('-','[- ]*')+r' cahier',q)),key=len,default=None)
            d=re.search(r'(%s)?\W*(\d{1,2}|premier|1er|\S{1,3})\s+(%s)\s+(\S{4})'%('|'.join(DAY),'|'.join(MON)),q)
            iso=ok=None
            if d:
                day=1 if d[2] in('premier','1er') else int(d[2]) if d[2].isdigit() else None
                yr=int(d[4]) if re.fullmatch(r'19[01]\d',d[4]) else None
                try: x=datetime.date(yr,MON.index(d[3])+1,day); iso=x.isoformat(); ok=(d[1]==DAY[x.weekday()])
                except Exception: pass
            out.append(dict(vol=vol,n=n,at=m.start(),ord=ORD.index(o)+1 if o else None,date=iso,ok=ok,text=q[:230]))
    return out
if __name__=='__main__':
    vols=sorted(os.path.basename(f).split('_hocr')[0] for f in glob.glob(IA+'*_hocr_searchtext.txt.gz'))
    with Pool(6) as P: N=[x for l in P.map(notices,vols) for x in l]
    ps=json.load(open(ROOT+'/src/data/page-scans.json')); start=collections.defaultdict(dict)
    for k,v in ps.items():
        c=k.split('--')[0]; d=start[v['vol']]; r=d.setdefault(c,[9**9,0]); r[0]=min(r[0],min(v['n'])); r[1]=max(r[1],max(v['n']))
    json.dump([N,start],open(IA+'print-dates.json','w'))
    got=collections.defaultdict(list)
    for x in N:
        cs=[c for c,r in start[x['vol']].items() if r[0]<=x['n']]
        x['c']=max(cs,key=lambda c:start[x['vol']][c][0]) if cs else None
        got[x['c']].append(x)
    allc=sorted(os.path.basename(f)[:-5] for f in glob.glob(ROOT+'/src/data/cahiers/*.json'))
    for c in allc:
        cur=json.load(open(ROOT+f'/src/data/cahiers/{c}.json')).get('bonATirer')
        L=got.get(c,[]); print(c,cur,' | '.join(f"{x['vol'][:4]}{x['vol'][-4:]} n{x['n']} #{x['ord']} {x['date']} {'day ok' if x['ok'] else 'DAY?'}"+('' if x['ok'] and x['ord']==int(c[-2:]) else ' «'+x['text'][:150]+'»') for x in L) or '--')
    for x in got[None]: print('NO CAHIER',x)
