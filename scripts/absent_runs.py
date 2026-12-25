#!/usr/bin/env python3
"""List runs of printed pages that no French piece carries (reads raw/ia/page-map.json)."""
import sys; from page_map import *

def runs():
    M = json.load(open(IA + 'page-map.json')); site = collections.defaultdict(set)
    for f in glob.glob(ROOT + '/src/content/pieces/*.fr.md'):
        w = [x[0] for x in toks(body_of(f)[1])]; k = os.path.basename(f)[:-6]
        for i in range(len(w)-3): site[tuple(w[i:i+4])].add(k)
    out = []
    for v, P in sorted(M.items()):
        B = [p for p in P if p['words'] >= 30]
        for p in B:
            p['kind'] = 'here'
            if p['absent']:
                w = [x[0] for x in toks('\n'.join(p['lines']))]; n = max(len(w)-3, 1)
                c = collections.Counter(k for i in range(len(w)-3) for k in site.get(tuple(w[i:i+4]), ()))
                k, m = c.most_common(1)[0] if c else ('', 0)
                p['kind'] = 'elsewhere:' + k if m > .3 * n else 'nowhere'
        i = 0
        while i < len(B):
            if B[i]['kind'] != 'nowhere': i += 1; continue
            j = i
            while j+1 < len(B) and B[j+1]['kind'] == 'nowhere': j += 1
            a = next((p for p in B[i-1::-1] if not p['absent']), None) if i else None
            b = next((p for p in B[j+1:] if not p['absent']), None)
            out.append((v, a, b, B[i:j+1])); i = j+1
    return out

if __name__ == '__main__':
    R = runs(); print(len(R), 'runs', sum(len(r[3]) for r in R), 'pages', sum(p['words'] for r in R for p in r[3]), 'words')
    for v, a, b, r in R:
        w = sum(p['words'] for p in r)
        if w < 150: continue
        same = a and b and a['piece'] == b['piece']
        print(len(r), w, v.replace('cahiersdelaqui', '~'), r[0]['leaf'], r[-1]['leaf'], r[0]['num'], r[-1]['num'], '|',
              a and a['piece'][:30], '|', ('= %d' % (b['first']-a['last'])) if same else b and b['piece'][:30], '|',
              (r[0]['head'] or '')[:20], '|', ' '.join(r[0]['lines'])[:62], '..', ' '.join(r[-1]['lines'])[-28:])
