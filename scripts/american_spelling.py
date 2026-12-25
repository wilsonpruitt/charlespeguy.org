"""British -> American spelling in the English pieces (Wilson's decision, 2026-12-25).
  python3 scripts/american_spelling.py            report only
  python3 scripts/american_spelling.py --apply [name-part ...]   change the files (all, or those named)
Leaves alone: frontmatter, French words in *italics*, words not on the lists (never guesses)."""
import re,sys,glob,os,collections
OUR='col hon lab fav neighb behavi harb hum rum vig val sav splend rig ard cand clam od arm parl endeav ferv ranc tum vap demean mis-dem'.split()
ISE='organ real recogn civil general author special central social critic apolog sympath symbol moral minim maxim mobil immobil ideal character colon modern national natural neutral penal popular rational revolution scandal secular stabil steril subsid summar terror tyrann util visual vulgar agon anathemat antagon baptis cathol catech christian crystall demoral democrat disorgan dogmat dramat econom emphas epitom equal evangel familiar fertil formal fratern galvan harmon human hypnot immortal improv individual industrial italic jeopard legal liberal local material memor monopol moderniz normal ostrac parliamentar patron personal philosoph plagiar polar polem prophet propagand pulver regular reorgan romantic satir scrutin sensational sentimental solemn standard synthes systemat theor total tranquill universal urban victim vocal bourgeois americ hellen german gallic latin canon capital categor concret demon energ eternal external internal fanatic feudal fossil idol infantil jacobin journal lion magnet mechan mesmer militar mineral municipal mythologi optim organ oxid paralys particular pasteur pauper poet pressur proletarian protestant random ritual roman sermon singular solidar spiritual subjectiv tantal temporal traumat trivial unionis vapor verbal versatil westerni woman'.split()
ISE=[s for s in ISE if s not in('baptis','paralys','improv','bourgeois','propagand','unionis','moderniz','mythologi','westerni')]+['baptis'[:-2]+'t','propagand','mythologi'[:-1],'western']
W={'centre':'center','centres':'centers','centred':'centered','theatre':'theater','theatres':'theaters','sombre':'somber','meagre':'meager','spectre':'specter','spectres':'specters','lustre':'luster','sceptre':'scepter','sabre':'saber','sabres':'sabers','calibre':'caliber','fibre':'fiber','fibres':'fibers','sepulchre':'sepulcher','sepulchres':'sepulchers','litre':'liter','litres':'liters','metre':'meter','metres':'meters','kilometre':'kilometer','kilometres':'kilometers','centimetre':'centimeter','centimetres':'centimeters','millimetre':'millimeter','millimetres':'millimeters','manoeuvre':'maneuver','manoeuvres':'maneuvers','manoeuvred':'maneuvered','manoeuvring':'maneuvering',
'defence':'defense','defences':'defenses','defenceless':'defenseless','offence':'offense','offences':'offenses','pretence':'pretense','pretences':'pretenses','practise':'practice','practises':'practices','practised':'practiced','practising':'practicing',
'grey':'gray','greyer':'grayer','greyish':'grayish','greys':'grays','greyness':'grayness','plough':'plow','ploughs':'plows','ploughed':'plowed','ploughing':'plowing','ploughman':'plowman','ploughmen':'plowmen','mould':'mold','moulds':'molds','moulded':'molded','moulding':'molding','mouldy':'moldy','smoulder':'smolder','smouldering':'smoldering','smouldered':'smoldered',
'scepticism':'skepticism','sceptic':'skeptic','sceptics':'skeptics','sceptical':'skeptical','sceptically':'skeptically','programme':'program','programmes':'programs','cheque':'check','cheques':'checks','gaol':'jail','kerb':'curb','pyjamas':'pajamas','storey':'story','storeys':'stories','saviour':'savior','saviours':'saviors','tricolour':'tricolor','enamoured':'enamored','shrivelled':'shriveled','shrivelling':'shriveling','revictualling':'revictualing','parasitising':'parasitizing','cosy':'cozy','moustache':'mustache','moustaches':'mustaches','judgement':'judgment','judgements':'judgments','acknowledgement':'acknowledgment','fulfil':'fulfill','fulfils':'fulfills','fulfilment':'fulfillment','skilful':'skillful','skilfully':'skillfully','wilful':'willful','wilfully':'willfully','enrol':'enroll','enrolment':'enrollment','instalment':'installment','instalments':'installments','appal':'appall','instil':'instill','distil':'distill','jewellery':'jewelry','woollen':'woolen','marvellous':'marvelous','marvellously':'marvelously','councillor':'councilor','councillors':'councilors','counsellor':'counselor','counsellors':'counselors',
'analyse':'analyze','analysed':'analyzed','analysing':'analyzing','analyses_v':'','paralyse':'paralyze','paralysed':'paralyzed','paralyses':'paralyzes','paralysing':'paralyzing','towards':'toward','afterwards':'afterward','whilst':'while','amongst':'among','connexion':'connection','artefact':'artifact','artefacts':'artifacts','aeroplane':'airplane','aeroplanes':'airplanes','mediaeval':'medieval','encyclopaedia':'encyclopedia','anaemia':'anemia','anaemic':'anemic','orthopaedic':'orthopedic','diarrhoea':'diarrhea','learnt':'learned','spelt':'spelled','burnt_v':'','dreamt':'dreamed','unrecognisable':'unrecognizable','recognisable':'recognizable','behove':'behoove','sulphur':'sulfur','waggon':'wagon','waggons':'wagons','carcase':'carcass','whisky_v':'','ageing':'aging','likeable':'likable','sizeable':'sizable','unpropagandisable':'unpropagandizable','majorising':'majorizing','majorise':'majorize','cognisance':'cognizance','cognisant':'cognizant','aggrandisement':'aggrandizement','chastise_v':''}
W={k:v for k,v in W.items() if v}
LL='travel marvel counsel quarrel cancel level model label signal rival equal jewel libel shovel tunnel unravel panel fuel duel revel grovel kneel_ initial total pencil channel tinsel dishevel bevel chisel cudgel funnel snivel swivel drivel gambol carol pummel apparel enamel imperil peril trammel untrammel'.split()
R=[(re.compile(r'\b((?:un|dis|mis|well-|en)?(?:%s))our(?=(?:s|ed|ing|er|ers|able|ably|ful|fully|less|ite|ites|hood|hoods|ly|y|ies|ism|al|ist)?\b)'%'|'.join(OUR),re.I),r'\1or'),
   (re.compile(r'\b((?:un|dis|de|re|over|anti-?)?(?:%s))is(?=(?:e|es|ed|er|ers|ing|ation|ations|ational|able|ability|ator|ators)\b)'%'|'.join(ISE),re.I),r'\1iz'),
   (re.compile(r'\b((?:un|dis)?(?:%s))l(?=(?:ed|ing|er|ers|ings|or|ors)\b)'%'|'.join(x for x in LL if not x.endswith('_')),re.I),r'\1'),
   (re.compile(r'(?<!\bdu )(?<!Cirque-)(?<!Sir G\. )\b(%s)\b(?! de l|(?<=Theatre) d[eu])'%'|'.join(W),re.I),None)]
R.append((re.compile(r'(?<=\bthe )licence(?= of)|(?<=extreme )licence|licences(?= of war)|(?<=whatever )licence|(?<=terrible )draughts'),None)); W.update({'licence':'license','licences':'licenses','draughts':'drafts'})  # the degree, *licence*, and draughts of drink stay
KEEP=re.compile(r'\*[^*\n]+\*')
FR=re.compile(r"[àâçéèêëîïôûùœ]|\b(?:le|la|les|des|du|une|et|sur|au|aux)\b|\b[dlLD]'",re.I)
def case(o,n): return n.upper() if o.isupper() and len(o)>1 else n[0].upper()+n[1:] if o[0].isupper() else n
def conv(t,C):
    h=re.match(r'---\n.*?\n---\n',t,re.S); h=h.group(0) if h else ''; b=t[len(h):]
    def seg(s):
        for rx,rep in R:
            def f(m):
                o=m.group(0); n=m.expand(rep) if rep else case(o,W[o.lower()])
                if o!=n: 
                    a=re.match(r'\w*',m.string[m.end():]).group(0); C[(o+a).lower(),(n+a).lower()]+=1
                return n
            s=rx.sub(f,s)
        return s
    out=[];i=0
    for m in KEEP.finditer(b):
        out.append(seg(b[i:m.start()])); s=m.group(0); out.append(s if FR.search(s) else seg(s)); i=m.end()
    out.append(seg(b[i:])); return h+''.join(out)
if __name__=='__main__':
    ap='--apply' in sys.argv; names=[a for a in sys.argv[1:] if a[0]!='-']; T=collections.Counter(); n=0
    for p in sorted(glob.glob('src/content/pieces/*.en.md')):
        if names and not any(x in p for x in names): continue
        t=open(p).read(); C=collections.Counter(); u=conv(t,C)
        if C: n+=1; T+=C
        if ap and u!=t: open(p,'w').write(u)
    print(sum(T.values()),'words in',n,'files',len(T),'different'); print(' '.join(f'{a}>{b}:{c}' for (a,b),c in T.most_common()))
