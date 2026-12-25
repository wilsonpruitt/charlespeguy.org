#!/usr/bin/env python3
"""ONE-OFF (2026-12-25): put back printed pages that no French piece carried.

Text comes from archive.org's page text via page_map.py. Every placement below was
read at its seam. Dry run by default; --apply writes, after copying each touched file to
raw/ia/before-restore/. Do not run twice.
"""
import sys, shutil, html
from page_map import *

PC = ROOT + '/src/content/pieces/'; CD = ROOT + '/src/data/cahiers/'; BK = ROOT + '/raw/ia/before-restore/'
def V(s): return s.replace('~', 'cahiersdelaqui')
# (volume, first leaf, last leaf, piece, where, options)  where: before:<leaf> | end | start
OPS = [
 # inside a piece
 ('s6~nz01pg',153,408,'s06-c01--texte-sans-commentaires-catalogue-analytique-sommaire','before:409',{}),
 ('s2~nz05pg',405,412,'s02-c05--pour-moi','before:413',{'eat':r'\[\[LACUNE[^\n]*\]\]\s*'}),
 ('s2~nz12pg',127,127,'s02-c12--jean-coste-ou-l-instituteur-de-village','before:128',{}),
 ('s13~08pg',39,43,'s13-c08--dostoievski','text:* * *\n\nDès le début, il sait où',{}),
 ('s13~01pg',407,408,'s13-c02--a-new-theologian-m-fernand-laudet','before:409',{}),
 ('s13~01pg',85,85,'s13-c01--voyage-d-etudes-en-italie','before:86',{}),
 ('s13~09pg',68,69,'s13-c09--un-cas-de-conscience','before:70',{}),
 ('s9~nz09pg',418,419,'s09-c12--mes-cahiers-rouges','before:420',{}),
 ('s10~nz03pg',85,85,'s10-c03--la-peine-des-hommes-i-maree-fraiche','before:86',{}),
 ('s4~nz11pg',54,55,'s05-c11--le-monde-sans-dieu','before:56',{}),
 ('s15~nz04pg',751,751,'s15-c06--l-exode','text:territoire, i8yt>p3',{'glue':1}),
 ('s14~05pg',505,505,'s14-c08--les-chants-de-l-ame-reveillee','before:506',{'verse':1}),
 ('s5~nz16pg',11,12,'s05-c16--le-congres-de-dresde-edition-gaston-raphael','before:13',{}),
 ('s5~nz06pg',15,16,'s05-c06--histoire-de-quatre-ans-1997-2001','before:17',{}),
 # the opening is missing
 ('s9~nz01pg',181,237,'s09-c02--quarante-huit','before:238',{}),
 ('s8~nz11pg',205,246,'s08-c13--swift','before:247',{}),
 ('s9~nz09pg',223,263,'s09-c11--mes-cahiers-rouges','start',{}),
 ('s9~nz05pg',207,261,'s09-c07--par-le-chemin-des-souvenances','before:262',{'verse':1}),
 ('s9~13pg',33,47,'s09-c13--jean-christophe-a-paris-i-la-foire-sur-la-place-1','start',{}),
 ('s10~09pg',23,26,'s10-c09--dans-la-maison-1','start',{}),
 ('s8~nz04pg',23,23,'s08-c04--jean-christophe','start',{}),
 ('s7~nz12pg',13,16,'s07-c12--le-congo-francais','start',{}),
 ('s6~nz01pg',719,720,'s06-c03--chad-gadya','start',{}),
 ('s2~nz05pg',421,426,'s02-c05--contribution-aux-preuves','start',{'upto':'Le capitaine Alfred Dreyfus avait écrit'}),
 # the ending is missing
 ('s2~nz05pg',416,420,'s02-c05--pour-moi','end',{}),
 ('s1~05pg',76,80,'s01-c05--la-consultation-internationale-ouverte-a-la-petite-republique-sur-l-affaire-dreyfus-et-le-cas-millerand','end',{}),
 ('s2~nz12pg',301,308,'s02-c13--quelques-mots-sur-proudhon','end',{}),
 ('s2~nz12pg',680,689,'s02-c16--congres-socialiste-international-paris-1900','end',{}),
 ('s4~nz10pg',462,468,'s04-c16--les-vaincus-joseph-d-arimathee','end',{}),
 ('s4~nz11pg',214,214,'s05-c11--le-monde-sans-dieu','end',{}),
 ('s5~nz01pg',525,574,'s05-c04--le-theatre-du-peuple','text:tierre, et Desenne',{}),
 ('s5~nz01pg',355,355,'s05-c03--le-monument-de-renan','end',{}),
 ('s5~nz01pg',756,760,'s05-c05--discours-pour-la-liberte','end',{}),
 ('s6~07pg',379,381,'s06-c15--la-tragedie-de-tristan-et-iseut','end',{}),
 ('s8~nz01pg',175,202,'s08-c02--la-vie-de-michel-ange','end',{'verse':(181,196)}),
 ('s8~nz04pg',148,156,'s08-c04--jean-christophe','end',{}),
 ('s8~nz11pg',146,174,'s08-c12--polonais-et-prussiens','end',{}),
 ('s9~nz01pg',137,153,'s09-c01--de-la-situation-faite-au-parti-intellectuel-devant-les-accidents-de-la-gloire-temporelle','end',{}),
 ('s9~nz05pg',161,177,'s09-c06--un-episode','end',{}),
 ('s9~nz09pg',163,196,'s09-c10--mes-cahiers-rouges-i','end',{}),
 ('s9~16pg',153,199,'s09-c16--quand-panurge-ressuscita','end',{}),
 ('s14~01pg',455,460,'s14-c04--l-ordination','end',{}),
 ('s15~nz07pg',581,583,'s15-c10--nous','end',{}),
]
# texts the site never had: (volume, first, last, cahier, slug, French title, author, avertissement, position)
NEW = [
 ('s6~nz09pg',13,49,'s06-c09','textes-formant-dossier','Textes formant dossier','charles-peguy',True,0),
 ('ns~08pg',247,270,'s06-c08','librairie-des-cahiers','Librairie des cahiers','charles-peguy',False,None),
 ('s6~nz09pg',915,920,'s06-c12','reponse-a-yves-madec','Réponse de M. Chamain à Yves Madec','anonymous',False,None),
 ('s6~nz13pg',665,666,'s06-c14','la-delation-aux-droits-de-l-homme',"La délation aux Droits de l'Homme",'charles-peguy',False,None),
 ('s6~nz16pg',373,377,'s06-c16','libres-entretiens','Libres entretiens','charles-peguy',False,None),
 ('s6~nz16pg',527,529,'s06-c17','bibliotheques-publiques','Bibliothèques publiques','charles-peguy',False,None),
 ('s7~nz01pg',565,580,'s07-c04','cahiers-de-la-quinzaine','Cahiers de la Quinzaine','charles-peguy',False,None),
 ('s7~nz05pg',299,301,'s07-c05','cahiers-de-la-quinzaine','Cahiers de la Quinzaine','charles-peguy',False,None),
 ('s7~nz08pg',141,158,'s07-c08','cahiers-de-la-quinzaine','Cahiers de la Quinzaine','charles-peguy',False,None),
 ('s10~09pg',123,133,'s10-c09','la-voce','La Voce','romain-rolland',False,None),
 ('s10~09pg',135,138,'s10-c09','theatre-de-la-revolution','Théâtre de la Révolution','romain-rolland',False,None),
 ('s3~nz19pg',330,338,'s03-c20','rectification','Rectification','louise-levi',False,None),
 ('s3~nz12pg',399,400,'s03-c16','lundi-26-mai-1902','Lundi 26 mai 1902','charles-peguy',False,None),
 ('s5~nz11pg',250,256,'s04-c13','lettre-a-anatole-leroy-beaulieu','Lettre à Anatole Leroy-Beaulieu','bernard-lazare',False,None),
 ('s12~04pg',117,120,'s12-c04','lettre-de-georges-guy-grand','Lettre de Georges Guy-Grand','georges-guy-grand',False,None),
]
COLO = re.compile(r"(im?primerie|imprimeur|administrateur\)|rue pierre-du|rue du pont)", re.I)
SIG = re.compile(r"^.{0,45}[—\-]\s?[\w.]{1,4}[.,]?$|^[ivxlcmIVXLCM\d'^.\s]{1,9}\s?\w?$")

def xml_lines(vol, leaf, _c={}):
    if vol not in _c:
        _c[vol] = re.split(r'(?=<OBJECT )', open(IA + vol + '_djvu.xml', encoding='utf-8').read())[1:]
    for o in _c[vol]:
        if re.search(r'_0*%d\.djvu"' % leaf, o[:900]):
            out = []
            for para in re.findall(r'<PARAGRAPH.*?</PARAGRAPH>', o, re.S):
                L = [html.unescape(' '.join(re.findall(r'<WORD[^>]*>(.*?)</WORD>', l, re.S))) for l in re.findall(r'<LINE.*?</LINE>', para, re.S)]
                out.append([re.sub(r'\s+', ' ', x).strip() for x in L if x.strip()])
            return out
    raise SystemExit(f'no xml page {vol} {leaf}')

def esc(l):
    l = re.sub(r'^(\d+)([.)]) ', r'\1\\\2 ', l); l = re.sub(r'^([#>+*-])(?=\s)', r'\\\1', l)
    return l.replace('<', '\\<').replace('[', '\\[') if l else l

def render(pages, verse=None, before=(), cont=False):
    lastleaf = pages[-1]['leaf']; nb = len(before); allh = [norm(p['head'] or '') for p in list(before) + list(pages)]
    """Join pages; a paragraph cut by a page turn is rejoined (and a broken word mended)."""
    out, tail = [], cont
    for pi, p in enumerate(pages):
        L = list(p['lines'])
        while L and SIG.match(L[-1]) and len(L) > 1: L.pop()
        if L: L[-1] = re.sub(r"\s+/?\s*[IVXLCivxlc\d]{1,7}\s?[a-z]?\.?$", '', L[-1]) if re.search(r"[a-zà-ÿ,;-]\s+[IVXLCivxlc]{2,7}$", L[-1]) else L[-1]
        k = next((i for i, l in enumerate(L) if i >= len(L)-3 and COLO.search(l)), None) if p['leaf'] == lastleaf else None
        if k is not None: L = L[:k]
        if verse is True or (isinstance(verse, tuple) and verse[0] <= p['leaf'] <= verse[1]):
            B = xml_lines(p['vol'], p['leaf'])
            if B and p['head'] and norm(p['head'])[:5] == norm(' '.join(B[0]))[:5]:
                B[0] = B[0][1:]
            B = [[l for l in b if not re.fullmatch(r"[\W\d]*\w{0,2}[\W\d]*", l) and not (len(l) < 40 and re.search(r'\. ?[—-] ?\w{1,3}[.-]?$', l))] for b in B]
            out += ['  \n'.join(esc(l) for l in b) for b in B if b]; tail = False; continue
        if L: L[-1] = re.sub(r'(?<=[.,;»!?]) +/?\s*\d{1,3}$', '', L[-1])
        L = [l for l in L if len(re.findall(r'[^\W\d_]{2,}', l)) or re.fullmatch(r'[IVXLC\d]+[.]?', l)]
        L = [l for l in L if sum(c.isalpha() or c.isspace() for c in l) > .5 * len(l)]
        h = allh[nb+pi]; sim = lambda a, b: difflib.SequenceMatcher(None, a, b).ratio() > .75
        if (len(h) > 5 and not tail and not HEAD.search(p['head'])
                and p['head'].upper() == p['head'] and not any(x and sim(h, x) for x in allh[max(0, nb+pi-8):nb+pi])
                and (any(x and sim(h, x) for x in allh[nb+pi+1:nb+pi+4]) or pi == 0)):
            out.append('### ' + p['head'])
        for i, l in enumerate(L):
            l = esc(l)
            if i == 0 and tail and out and not out[-1].startswith('###'):
                if re.search(r'\w[-¬]$', out[-1]) and l[:1].islower(): out[-1] = out[-1][:-1] + l
                else: out[-1] += ' ' + l
            else: out.append(l)
        if L: tail = not re.search(r'[.!?»…:"]\s*$', L[-1]) and not L[-1].startswith('(') and len(L[-1]) > 60
    return '\n\n'.join(out)

def setwc(head, body):
    n = len(body.split()); return re.sub(r'(?m)^wordCount: \d+', f'wordCount: {n}', head)

def main(apply):
    M = json.load(open(IA + 'page-map.json')); P = {(v, p['leaf']): p for v in M for p in M[v]}
    rng = lambda v, a, b: [P[V(v), n] for n in range(a, b+1) if (V(v), n) in P and P[V(v), n]['lines']]
    files, orig = {}, {}
    def get(k):
        if k not in files: files[k] = list(body_of(PC + k + '.fr.md')); orig[k] = files[k][1]
        return files[k]
    problems = 0; ins = collections.defaultdict(list); tot = 0; eaten = {}; glue = set()
    for v, a, b, k, where, o in OPS:
        if not os.path.exists(PC + k + '.fr.md'):
            c = glob.glob(PC + k.split('--')[0] + '--*.fr.md'); print('NAME?', k, [os.path.basename(x)[:-6] for x in c]); problems += 1; continue
        head, body = get(k); vs = o.get('verse'); t = render(rng(v, a, b), True if vs == 1 else vs, rng(v, max(0, a-10), a-1), where == 'end' and not re.search(r'[.!?»…:*)]\s*$', body))
        if o.get('h'): t = f"## {o['h']}\n\n" + t
        if o.get('upto'): t = t[:t.rindex(o['upto'])].rstrip()
        if where == 'start': at = 0
        elif where == 'end': at = len(body)
        elif where.startswith('text:'): assert body.count(where[5:]) == 1, k; at = body.index(where[5:])
        else:
            q = P[V(v), int(where.split(':')[1])]
            n = q['leaf']
            while q is not None and q['piece'] != k and n < int(where.split(':')[1]) + 4: n += 1; q = P.get((V(v), n)) or q
            if q['piece'] != k: print('SEAM?', k, where, q['piece']); problems += 1; continue
            at = q['at'] if q['at'] is not None else q['first']
        if o.get('glue'): glue.add(k)
        if o.get('eat'):
            m = list(re.finditer(o['eat'], body)); assert len(m) == 1, k; print('   replaces placeholder:', m[0][0][:160]); eaten[k] = m[0].span(); at = m[0].start()
        ins[k].append((at, t)); tot += len(t.split())
        L, R = body[max(0, at-55):at], body[at:at+50]
        print(f"{k[:44]:44} {where:10} pp {a}-{b} {len(t.split()):6}w\n     {L!r} [[ {t[:55]!r} … {t[-55:]!r} ]] {R!r}")
    for k, L in ins.items():
        body = files[k][1]
        for at, t in sorted(L, reverse=True):
            a, b = body[:at].rstrip(), body[eaten.get(k, (0, at))[1]:].lstrip('\n')
            j1 = '\n\n' if not a or re.search(r'[.!?»…:*)"]$', a) or t.startswith('##') else (' ' if not re.search(r'\w-$', a) else '')
            if j1 == '': a = a[:-1]
            if k in glue: j1 = ''
            j2 = '\n\n' if re.search(r'[.!?»…:]$', t) or not b.strip() else ' '
            if re.search(r'\w-$', t) and b[:1].islower(): t, j2 = t[:-1], ''
            body = (a + j1 if a else '\n') + t + (j2 + b if b.strip() else '\n')
        files[k][1] = body
    new = {}
    for v, a, b, c, s, ti, au, av, pos in NEW:
        t = render(rng(v, a, b)); tot += len(t.split())
        new[f'{c}--{s}'] = (c, s, ti, au, av, pos, '\n' + t + '\n')
        print(f"NEW {c}--{s} {len(t.split())}w {t[:90]!r} … {t[-70:]!r}")
    # X-13's second half (pp. 51-70) had been filed under X-11; two pages of III-20 under III-21
    r = get('s10-c11--mes-cahiers-rouges'); a13 = get('s10-c13--a-nos-amis-a-nos-abonnes')
    moved13 = r[1]; a13[1] = a13[1].rstrip() + '\n\n' + moved13.lstrip('\n')
    r[1] = '\n' + render(rng('s10~11pg', 21, 94)) + '\n'; tot += len(r[1].split())
    f21 = get('s03-c21--pour-la-finlande'); cut = P[V('s3~nz19pg'), 339]['at']; moved21 = f21[1][:cut]; f21[1] = '\n' + f21[1][cut:]
    print('s10-c11 now', len(r[1].split()), repr(r[1][:200])); print('moved off III-21:', len(moved21.split()), repr(moved21[-120:]), '|', repr(f21[1][:80]))
    print('TOTAL words restored', tot, 'files touched', len(files), 'new', len(new))
    # proof: every original word sequence survives
    W = lambda s: re.findall(r'\w+', s)
    bad = 0
    for k, o in orig.items():
        if k.startswith('s10-c11'): o2, n2 = W(o), W(a13[1])
        elif k.startswith('s03-c21'): o2, n2 = W(o[cut:]), W(files[k][1])
        else: s, e = eaten.get(k, (0, 0)); o2, n2 = W(o[:s] + o[e:]), W(files[k][1])
        co, cn = collections.Counter(o2), collections.Counter(n2); lost = co - cn
        if sum(lost.values()) > 4: bad += 1; print('LOST', k, sum(lost.values()), list(lost.items())[:8])
    print('files that lost words:', bad)
    if problems: raise SystemExit(f'{problems} placement(s) not found: nothing written')
    if not apply: return
    os.makedirs(BK, exist_ok=True)
    if os.listdir(BK): raise SystemExit('already applied')
    for k, (h, b) in files.items():
        shutil.copy(PC + k + '.fr.md', BK); open(PC + k + '.fr.md', 'w').write(setwc(h, b) + b)
    for k, (c, s, ti, au, av, pos, b) in new.items():
        assert not os.path.exists(PC + k + '.fr.md')
        open(PC + k + '.fr.md', 'w').write(f'---\ncahier: {c}\npieceSlug: {s}\nlang: fr\ntitle: {json.dumps(ti, ensure_ascii=False)}\nauthor: {au}\nisAvertissement: {str(av).lower()}\nocrSource: archive.org page text, restored 2026-12-25\nwordCount: {len(b.split())}\n---\n{b}')
        f = CD + c + '.json'; raw = open(f).read(); j = json.loads(raw)
        if not os.path.exists(BK + c + '.json'): shutil.copy(f, BK)
        e = {'slug': s, 'titleFr': ti, 'author': au, 'isAvertissement': av}
        j['pieces'].insert(len(j['pieces']) if pos is None else pos, e)
        open(f, 'w').write(json.dumps(j, ensure_ascii=False, indent=2) + '\n')
    e = PC + 's10-c11--mes-cahiers-rouges.en.md'; shutil.move(e, BK + 'DISPLACED-s10-c11--mes-cahiers-rouges.en.md')
    # check what is on DISK, not what was in memory
    for k, (h, b) in files.items(): assert body_of(PC + k + '.fr.md')[1] == b, k
    for k, v in new.items(): assert body_of(PC + k + '.fr.md')[1] == v[-1], k
    def disk(k): return collections.Counter(W(body_of(PC + k + '.fr.md')[1]))
    for f in glob.glob(BK + '*.fr.md'):
        k = os.path.basename(f)[:-6]; was = collections.Counter(W(body_of(f)[1])); now = disk(k)
        if k.startswith('s10-c11'): now = disk('s10-c13--a-nos-amis-a-nos-abonnes')
        if k.startswith('s03-c21'): now += disk('s03-c20--rectification')
        n = sum((was - now).values())
        if n > 4: print('ON DISK, words not carried over:', k, n, list((was - now).items())[:12])
    print('APPLIED and checked on disk')

if __name__ == '__main__': main('--apply' in sys.argv)
