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
SEEN = {'s4cahiersdelaquinz11pg': [(214, 387, 205)], 's1cahiersdelaqui05pg': [(6, 77, 5)], 's2cahiersdelaquinz11pg': [(346, 397, 345)], 's2cahiersdelaquinz05pg': [(366, 419, 365)], 's3cahiersdelaquinz01pg': [(6, 77, 5)], 's3cahiersdelaquinz12pg': [(6, 75, 5)], 's5cahiersdelaquinz16pg': [(10, 242, 9)], 's6cahiersdelaquinz04pg': [(60, 226, 57)], 's6cahiersdelaquinz09pg': [(12, 48, 5), (52, 161, 49)]}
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
           ('s6cahiersdelaquinz04pg', 52): ('s06-c04--un-essai-de-monopole', 'inconvénient, fallait-il'),
           ('s6cahiersdelaquinz04pg', 60): ('s06-c04--l-enseignement-primaire-a-madagascar', 'M. Étienne, vice-président de la Chambre des députés, écrivait'),
           ('s6cahiersdelaquinz04pg', 61): ('s06-c04--l-enseignement-primaire-a-madagascar', 'grande île, il n’y avait'),
           ('s6cahiersdelaquinz04pg', 62): ('s06-c04--l-enseignement-primaire-a-madagascar', 'la trahison méditée'),
           ('s6cahiersdelaquinz04pg', 68): ('s06-c04--l-enseignement-primaire-a-madagascar', 'témoignent de dispositions'),
           ('s6cahiersdelaquinz04pg', 70): ('s06-c04--l-enseignement-primaire-a-madagascar', 'On discutait, le 21 mars'),
           ('s6cahiersdelaquinz04pg', 76): ('s06-c04--l-enseignement-primaire-a-madagascar', 'Je me propose d’étudier'),
           ('s6cahiersdelaquinz04pg', 79): ('s06-c04--l-enseignement-primaire-a-madagascar', 'Il y a mieux encore. Avant'),
           ('s6cahiersdelaquinz04pg', 83): ('s06-c04--l-enseignement-primaire-a-madagascar', 'menacée par personne à Madagascar. Il y a'),
           ('s6cahiersdelaquinz04pg', 88): ('s06-c04--l-enseignement-primaire-a-madagascar', 'sont surtout matériels'),
           ('s6cahiersdelaquinz04pg', 89): ('s06-c04--l-enseignement-primaire-a-madagascar', 'ne peut, en conséquence'),
           ('s6cahiersdelaquinz04pg', 93): ('s06-c04--l-enseignement-primaire-a-madagascar', 'appeler à ce principe'),
           ('s6cahiersdelaquinz04pg', 94): ('s06-c04--l-enseignement-primaire-a-madagascar', 'Je trouve dans le *Journal Officiel de Madagascar*, à la date'),
           ('s6cahiersdelaquinz04pg', 95): ('s06-c04--l-enseignement-primaire-a-madagascar', 'gouvernement de la colonie et pour les résultats'),
           ('s6cahiersdelaquinz04pg', 97): ('s06-c04--l-enseignement-primaire-a-madagascar', 'ne peut l’empêcher d’exagérer'),
           ('s6cahiersdelaquinz04pg', 98): ('s06-c04--l-enseignement-primaire-a-madagascar', 'soient ruineuses pour'),
           ('s6cahiersdelaquinz04pg', 99): ('s06-c04--l-enseignement-primaire-a-madagascar', 'marquer leur bonne volonté'),
           ('s6cahiersdelaquinz04pg', 102): ('s06-c04--l-enseignement-primaire-a-madagascar', 'Le 25 janvier 1904, un arrêté du général Gallieni a'),
           ('s6cahiersdelaquinz04pg', 103): ('s06-c04--l-enseignement-primaire-a-madagascar', 'L’administration de Tananarive a dû'),
           ('s6cahiersdelaquinz04pg', 108): ('s06-c04--l-enseignement-primaire-a-madagascar', 'Un autre local, moins grand'),
           ('s6cahiersdelaquinz04pg', 109): ('s06-c04--l-enseignement-primaire-a-madagascar', 'une école pour enfants malgaches. Mais'),
           ('s6cahiersdelaquinz04pg', 111): ('s06-c04--l-enseignement-primaire-a-madagascar', 'Prenons l’arrêté du 25 janvier'),
           ('s6cahiersdelaquinz04pg', 113): ('s06-c04--l-enseignement-primaire-a-madagascar', 'pourtant son intérêt'),
           ('s6cahiersdelaquinz04pg', 114): ('s06-c04--l-enseignement-primaire-a-madagascar', 'achat, ils accourent'),
           ('s6cahiersdelaquinz04pg', 115): ('s06-c04--l-enseignement-primaire-a-madagascar', 'mal plus grand ?'),
           ('s6cahiersdelaquinz04pg', 123): ('s06-c04--l-enseignement-primaire-a-madagascar', 'Le général Gallieni n’a jamais favorisé'),
           ('s6cahiersdelaquinz04pg', 124): ('s06-c04--l-enseignement-primaire-a-madagascar', 'combattues. Dans bien'),
           ('s6cahiersdelaquinz04pg', 125): ('s06-c04--l-enseignement-primaire-a-madagascar', 'certains personnages. C’est'),
           ('s6cahiersdelaquinz04pg', 126): ('s06-c04--l-enseignement-primaire-a-madagascar', 'Mais, à force de vivre'),
           ('s6cahiersdelaquinz04pg', 127): ('s06-c04--l-enseignement-primaire-a-madagascar', 'Qu’il l’ait voulu ou non'),
           ('s6cahiersdelaquinz04pg', 128): ('s06-c04--l-enseignement-primaire-a-madagascar', 'Dans un bureau de l’administration, à Tananarive, un chef de service fait la philosophie de la race malgache. C’est'),
           ('s6cahiersdelaquinz04pg', 132): ('s06-c04--l-enseignement-primaire-a-madagascar', 'raison pour élever l’interdiction'),
           ('s6cahiersdelaquinz04pg', 135): ('s06-c04--l-enseignement-primaire-a-madagascar', 'L’article 45 de l’arrêté du 25 janvier 1904 est'),
           ('s6cahiersdelaquinz04pg', 140): ('s06-c04--l-enseignement-primaire-a-madagascar', 'J’arrive à une des plus'),
           ('s6cahiersdelaquinz04pg', 145): ('s06-c04--l-enseignement-primaire-a-madagascar', 'J’ai déjà fait allusion à l’enseignement'),
           ('s6cahiersdelaquinz04pg', 147): ('s06-c04--l-enseignement-primaire-a-madagascar', 'permets, — encore que'),
           ('s6cahiersdelaquinz04pg', 148): ('s06-c04--l-enseignement-primaire-a-madagascar', 'concitoyens exerçant dans'),
           ('s6cahiersdelaquinz04pg', 150): ('s06-c04--l-enseignement-primaire-a-madagascar', 'en quelque sorte administrative'),
           ('s6cahiersdelaquinz04pg', 153): ('s06-c04--l-enseignement-primaire-a-madagascar', 'Il faut que je revienne sur'),
           ('s6cahiersdelaquinz04pg', 159): ('s06-c04--l-enseignement-primaire-a-madagascar', 'Revenons à l’arrêté du 25 janvier 1904. L’article 3'),
           ('s6cahiersdelaquinz04pg', 168): ('s06-c04--l-enseignement-primaire-a-madagascar', 'croirait. Qu’on ne parle'),
           ('s6cahiersdelaquinz04pg', 182): ('s06-c04--l-enseignement-primaire-a-madagascar', 'prises avec une civilisation'),
           ('s6cahiersdelaquinz04pg', 184): ('s06-c04--l-enseignement-primaire-a-madagascar', '*[Je rappelle que l’auteur'),
           ('s6cahiersdelaquinz04pg', 196): ('s06-c04--l-enseignement-primaire-a-madagascar', '2° Le montant des allocations'),
           ('s6cahiersdelaquinz04pg', 215): ('s06-c04--l-enseignement-primaire-a-madagascar', 'M. le ministre des colonies; ce qui est arrivé'),
           ('s6cahiersdelaquinz04pg', 178): ('s06-c04--l-enseignement-primaire-a-madagascar', 'ANNEXES'),
           ('s6cahiersdelaquinz04pg', 226): ('s06-c04--l-enseignement-primaire-a-madagascar', 'III. — *Arrêté organisant'),
           ('s6cahiersdelaquinz09pg', 48): ('s06-c09--textes-formant-dossier', 'parlementaire, me mettre'),
           ('s6cahiersdelaquinz09pg', 52): ('s06-c09--la-delation-aux-droits-de-l-homme', 'Après un échange de'),
           ('s6cahiersdelaquinz09pg', 70): ('s06-c09--la-delation-aux-droits-de-l-homme', 'que ce soit à l’État, on a le droit de dire : « Je veux vous connaître, savoir ce que vous pensez.'),
           ('s6cahiersdelaquinz09pg', 71): ('s06-c09--la-delation-aux-droits-de-l-homme', 'notre collègue. Je considère, en effet, que la femme, et en particulier la Française, exerce une très grande influence sur son mari.\n\n« Cette'),
           ('s6cahiersdelaquinz09pg', 74): ('s06-c09--la-delation-aux-droits-de-l-homme', '**M. Lavertujon.** — « ... renseignements'),
           ('s6cahiersdelaquinz09pg', 85): ('s06-c09--la-delation-aux-droits-de-l-homme', '**M. le président du conseil.** — « … Je veux'),
           ('s6cahiersdelaquinz09pg', 86): ('s06-c09--la-delation-aux-droits-de-l-homme', '**M. le président du conseil.** — Il est vrai'),
           ('s6cahiersdelaquinz09pg', 87): ('s06-c09--la-delation-aux-droits-de-l-homme', '**M. le président du conseil.** — A vrai dire'),
           ('s6cahiersdelaquinz09pg', 89): ('s06-c09--la-delation-aux-droits-de-l-homme', '**M. le président du conseil.** — Nous allons'),
           ('s6cahiersdelaquinz09pg', 93): ('s06-c09--la-delation-aux-droits-de-l-homme', 'qu’une personne appartenant à une certaine religion fût envoyée dans un département plutôt que dans un autre.\n\nMais'),
           ('s6cahiersdelaquinz09pg', 95): ('s06-c09--la-delation-aux-droits-de-l-homme', '**M. Lavertujon.** — La question'),
           ('s6cahiersdelaquinz09pg', 132): ('s06-c09--la-delation-aux-droits-de-l-homme', '3° Dans quels cas ce'),
           ('s6cahiersdelaquinz09pg', 139): ('s06-c09--la-delation-aux-droits-de-l-homme', 'G. DE ROUVILLE, professeur'),
           ('s6cahiersdelaquinz09pg', 150): ('s06-c09--la-delation-aux-droits-de-l-homme', 'E. BATAILLON, professeur'),
           ('s6cahiersdelaquinz09pg', 157): ('s06-c09--la-delation-aux-droits-de-l-homme', 'L. MAURY, Professeur')}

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
