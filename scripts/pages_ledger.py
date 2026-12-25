#!/usr/bin/env python3
"""Every printed page of 30+ words that is not on the site, with the reason -> PAGES-NOT-ON-SITE.tsv.
Reasons are assigned by the words on the page; anything that fits none is `to decide`."""
import absent_runs
from page_map import *
R = [('table of contents', r'table de c|catalogue analytique sommaire|table analytique|supplément a la table|^table'),
 ('index', r'index\s+(alph|bibl)|r[ée]pertoire'),
 ('notice to subscribers / printer', r'souscriptions|nos abonn|nos anciens abonn|abonnement|paraissent par s[ée]rie|administrateur|imprimerie|bon à tirer|pierre-du|rue du pont|cahiers de leur|cahiers de la .{4,12}s[ée]rie|petit index|ces cahiers|cahier qu.on vient'),
 ('advertisement / list of books', r'librairie|vient de para[iî]tre|[ée]diteur|en vente|francs?\b.*francs?\b|du m[eêk]+me auteur|[ée]ditions'),
 ('vote list', r'scrutin|invalidation|ont vot[ée]|intervention jaur')]
# `kind`: is the page's text anywhere on the site? Pages photographed twice, or whose words sit in
# their own cahier at a spot the matcher could not tie down, are on the site and are left out.
_load = json.load; M = _load(open(IA + 'page-map.json')); json.load = lambda f: M; absent_runs.runs(); json.load = _load
rows = []; twice = 0; c = collections.Counter(); w = collections.Counter()
for v in M:
    prev = None
    for p in M[v]:
        if not p['absent'] or p['words'] < 30: prev = p['piece'] or prev; continue
        el = p['kind'][10:] if p['kind'].startswith('elsewhere:') else None
        near = {q['piece'][:7] for q in M[v] if q['piece'] and abs(q['leaf'] - p['leaf']) < 400}
        if el and el[:7] in near: twice += 1; continue
        t = ((p['head'] or '') + ' ' + ' '.join(p['lines'])).strip(); low = t.lower()
        digits = sum(x.isdigit() for x in t) / max(1, len(t)); real = re.findall(r"\b[a-zà-ÿ]{4,}\b", t)
        why = next((n for n, r in R if re.search(r, low)), None)
        if not why and (digits > .08): why = 'index' if re.search(r'— \d', t) else 'figures / tabulated matter'
        if not why and len(real) < .25 * p['words']: why = 'unreadable by machine (picture, facsimile, diagram)'
        if el: why = 'same words are in ' + el.split('--')[0] + ' (standing notice or reprint)'
        why = why or 'to decide'; c[why] += 1; w[why] += p['words']
        rows.append([why, prev or '', v, p['leaf'], p['num'] or '', p['words'], f"https://archive.org/details/{v}/page/n{p['n']}", t[:110].replace('\t', ' ')])
rows.sort(key=lambda r: (r[0] != 'to decide', r[0], -r[5]))
open(ROOT + '/PAGES-NOT-ON-SITE.tsv', 'w').write('\n'.join('\t'.join(map(str, r)) for r in [['reason','after piece','volume','leaf','page','words','scan','begins']] + rows) + '\n')
print(twice, 'pages are on the site after all (scanned twice, or placed loosely)')
for k in sorted(c, key=c.get, reverse=True)[:14]: print(f'{c[k]:5} pages {w[k]:7} words  {k}')
for r in rows:
    if r[0] == 'to decide' and r[5] > 60: print(r[1][:34], r[2], r[3], r[5], '|', r[7][:95])
