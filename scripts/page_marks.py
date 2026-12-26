#!/usr/bin/env python3
"""Write the printed page numbers into the French pieces as `[p. 17] `, placed just before
the first word of that page, and the matching scan addresses into src/data/page-scans.json.

Needs raw/ia/page-map.json (scripts/page_map.py). A page whose number or starting place is not
certain gets NO mark: a gap in the numbers is honest, a guess is not. Safe to re-run: old marks
are taken out first. Taking the marks out gives back the text exactly; that is checked on disk.
Dry run by default; --apply writes.
"""
import sys
from page_map import *
PC = ROOT + '/src/content/pieces/'
MARK = re.compile(r'\[p\. (?:\d+|[IVXLC]+)\] ')

def roman(n):
    s = ''
    for v, r in ((100,'C'),(90,'XC'),(50,'L'),(40,'XL'),(10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')):
        while n >= v: s += r; n -= v
    return s
ROMAN = {roman(i): i for i in range(1, 300)}

def add_roman(M):
    """Prefaces numbered I, II, III: accept a page when two or more pages within six leaves agree with it."""
    for v in M:
        L = [p for p in M[v] if p['num'] is None]; val = {p['leaf']: ROMAN.get((p['raw'] or '').strip().upper()) for p in L}
        for p in L:
            votes = collections.Counter(val[q] - q for q in range(p['leaf']-6, p['leaf']+7) if val.get(q))
            if not votes: continue
            off, n = votes.most_common(1)[0]
            if n >= 3 and n > .7 * sum(votes.values()) and p['leaf'] + off > 0: p['num'], p['rom'] = p['leaf'] + off, roman(p['leaf'] + off)

def lis(v):
    best = [1]*len(v); prev = [-1]*len(v)
    for i in range(len(v)):
        for j in range(max(0, i-60), i):
            if v[j] < v[i] and best[j]+1 > best[i]: best[i], prev[i] = best[j]+1, j
    i = max(range(len(v)), key=best.__getitem__); out = []
    while i >= 0: out.append(i); i = prev[i]
    return out[::-1]

def spot(b, at):
    """Nearest safe place: never inside a word, a tag, a link target or before an opening mark's partner."""
    while 0 < at < len(b) and re.match(r"[\w'’\-]", b[at-1]) and re.match(r"[\w'’\-]", b[at]): at += 1
    while at < len(b) and not b[at-1:at].isspace() and at and not b[at].isspace() and b[at] in '.,;:!?»)*_”"': at += 1
    while at < len(b) and b[at].isspace(): at += 1
    while at and b[at-1] in '*_«"“‘(\u00a0\u202f—': at -= 1
    return at

# page numbers read by eye on the scans while proofreading: volume -> [(first image, last image, image minus number)]
SEEN = {'s4cahiersdelaquinz11pg': [(214, 387, 205)], 's1cahiersdelaqui05pg': [(6, 77, 5)], 's2cahiersdelaquinz11pg': [(346, 397, 345)], 's2cahiersdelaquinz05pg': [(366, 419, 365)], 's3cahiersdelaquinz01pg': [(6, 77, 5)], 's3cahiersdelaquinz12pg': [(6, 75, 5)], 's5cahiersdelaquinz16pg': [(10, 242, 9)]}
# Pages whose first words the scan's own text garbles: found by eye, (volume, n): (piece, first words).
SEEN_AT = {('s4cahiersdelaquinz11pg', 226): ('s05-c12--petites-garnisons', 'l’*Hôtel de Paris*'),
           ('s4cahiersdelaquinz11pg', 292): ('s05-c12--petites-garnisons', 'ORLÉANS VU DE MONTARGIS'),
           ('s4cahiersdelaquinz11pg', 310): ('s05-c12--petites-garnisons', 'OBSÈQUES DU DOCTEUR GEBAUER'),
           ('s4cahiersdelaquinz11pg', 341): ('s05-c12--petites-garnisons', 'la décadence, on ne s’est pas aperçu'),
           ('s4cahiersdelaquinz11pg', 349): ('s05-c12--petites-garnisons', '20 novembre où il sauva'),
           ('s4cahiersdelaquinz11pg', 379): ('s05-c12--petites-garnisons', 'aujourd’hui en apparaissent'),
           ('s3cahiersdelaquinz01pg', 39): ('s03-c01--compte-rendu-de-congres', 'série plusieurs lettres signées'),
           ('s3cahiersdelaquinz01pg', 58): ('s03-c01--compte-rendu-de-congres', 'et le travail d’autant plus libre'),
           ('s5cahiersdelaquinz16pg', 11): ('s05-c16--le-congres-de-dresde-edition-gaston-raphael', 'Ne sais quand finirai ; ne nous'),
           ('s5cahiersdelaquinz16pg', 12): ('s05-c16--le-congres-de-dresde-edition-gaston-raphael', 'À défaut de renseignement direct'),
           ('s5cahiersdelaquinz16pg', 13): ('s05-c16--le-congres-de-dresde-edition-gaston-raphael', 'rendu direct, nous avons eu'),
           ('s5cahiersdelaquinz16pg', 14): ('s05-c16--le-congres-de-dresde-edition-gaston-raphael', 'préparons pour être'),
           ('s5cahiersdelaquinz16pg', 15): ('s05-c16--le-congres-de-dresde-edition-gaston-raphael', 'allemand ; il a traduit'),
           ('s5cahiersdelaquinz16pg', 18): ('s05-c16--le-congres-de-dresde-edition-gaston-raphael', '« Depuis Halle (1)'),
           ('s5cahiersdelaquinz16pg', 26): ('s05-c16--le-congres-de-dresde-edition-gaston-raphael', "Je vais compléter le dossier de l'affaire"),
           ('s6cahiersdelaquinz04pg', 22): ('s06-c04--un-essai-de-monopole', 'Plus loin :\n\n« Il ne s’agit'),
           ('s6cahiersdelaquinz04pg', 25): ('s06-c04--un-essai-de-monopole', 'la laïcité absolue de l’État ne permet'),
           ('s6cahiersdelaquinz04pg', 29): ('s06-c04--un-essai-de-monopole', 'spécialise ainsi'),
           ('s6cahiersdelaquinz04pg', 32): ('s06-c04--un-essai-de-monopole', 'événements de France, —'),
           ('s6cahiersdelaquinz04pg', 33): ('s06-c04--un-essai-de-monopole', '« L’administration de Tananarive a'),
           ('s6cahiersdelaquinz04pg', 43): ('s06-c04--un-essai-de-monopole', '« Une des écoles qui ont'),
           ('s6cahiersdelaquinz04pg', 45): ('s06-c04--un-essai-de-monopole', 'instituteurs indigènes, fut'),
           ('s6cahiersdelaquinz04pg', 46): ('s06-c04--un-essai-de-monopole', '« Le personnel enseignant de'),
           ('s6cahiersdelaquinz04pg', 50): ('s06-c04--un-essai-de-monopole', 'l’étude. Je n’insiste'),
           ('s6cahiersdelaquinz04pg', 51): ('s06-c04--un-essai-de-monopole', 'magasins. Dès qu’un'),
           ('s6cahiersdelaquinz04pg', 52): ('s06-c04--un-essai-de-monopole', 'inconvénient, fallait-il')}

def main(apply):
    M = json.load(open(IA + 'page-map.json')); add_roman(M)
    for v in SEEN:
        for a, z, off in SEEN[v] if v in M else []:
            for p in M[v]:
                if a <= p['n'] <= z:
                    assert p['num'] in (None, p['n'] - off), (v, p['n']); p['num'] = p['n'] - off
    for (v, n), (k, words) in SEEN_AT.items():
        body = body_of(PC + k + '.fr.md')[1]; assert body.count(words) == 1, (k, words)
        for p in M.get(v, []):
            if p['n'] == n: p.update(piece=k, at=body.index(words), absent=False)
    by = collections.defaultdict(list)
    for v in M:
        for p in M[v]:
            if p['piece'] and p['at'] is not None and p['num'] is not None and not p['absent']: by[p['piece']].append(p)
    scans, n, dropped, odd = {}, 0, [], []
    for k, L in sorted(by.items()):
        L.sort(key=lambda p: p['leaf']); keep = set(lis([p['at'] for p in L]))
        dropped += [(k, p['num']) for i, p in enumerate(L) if i not in keep]; L = [p for i, p in enumerate(L) if i in keep]
        ok = []
        for i, p in enumerate(L):   # a number that agrees with neither neighbour is a stray
            near = [q for q in L[max(0, i-2):i] + L[i+1:i+3]]
            if not near or any(q['num']-p['num'] == q['leaf']-p['leaf'] for q in near) or len(L) < 3: ok.append(p)
            else: dropped.append((k, p['num']))
        f = PC + k + '.fr.md'; head, body = body_of(f)
        spots = {}
        for p in ok:
            s = spot(body, p['at'])
            if abs(s - p['at']) > 40 or s >= len(body) or s in spots: dropped.append((k, p['num'])); continue
            spots[s] = p
        out, last = [], 0
        for s in sorted(spots): out += [body[last:s], f"[p. {spots[s].get('rom') or spots[s]['num']}] "]; last = s
        new = ''.join(out) + body[last:]
        assert MARK.sub('', new) == body, k
        for m in MARK.finditer(new):
            if m.start() and not new[m.start()-1].isspace(): odd.append((k, new[max(0, m.start()-15):m.end()+15]))
        scans[k] = {'vol': ok[0]['vol'], 'n': [spots[s]['n'] for s in sorted(spots)]} if ok else None
        n += len(spots)
        if apply:
            open(f, 'w', encoding='utf-8').write(head + new)
            assert open(f, encoding='utf-8').read() == head + new and body_of(f)[1] == body, k
    scans = {k: v for k, v in scans.items() if v}
    if apply: open(ROOT + '/src/data/page-scans.json', 'w').write(json.dumps(scans, separators=(',', ':')).replace('},"', '},\n"') + '\n')
    print(f'{n} pages marked in {len(scans)} pieces; {len(dropped)} left unmarked as doubtful', dropped[:12])
    print('marks not after a space', len(odd), odd[:12])

if __name__ == '__main__': main('--apply' in sys.argv)
