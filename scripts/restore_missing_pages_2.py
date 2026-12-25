#!/usr/bin/env python3
"""ONE-OFF (2026-12-25): six more printed pages, found on the re-check. Do not run twice.
Run page_map.py and page_marks.py --apply afterwards (this writes the files without page marks)."""
from restore_missing_pages import *
T = [('s1~nz1pg',165,165,'s01-c02--du-second-provincial-reponse-provisoire-la-preparation-du-congres-socialiste-national','bombes; il y a pourtant',0),
     ('s1~nz1pg',173,173,'s01-c02--du-second-provincial-reponse-provisoire-la-preparation-du-congres-socialiste-national','Eugène Tomas, conseiller',0),
     ('s1~nz1pg',175,175,'s01-c02--du-second-provincial-reponse-provisoire-la-preparation-du-congres-socialiste-national','Prétendront-ils que quand',0),
     ('s10~nz06pg',117,118,'s10-c06--plus-pres-des-choses','Sa pensée vers des bois, des collines',1),
     ('s9~nz05pg',412,412,'s09-c08--der-professor-ist-die-deutsche-nationalkrankheit','à Berlin, 1890.\n\n— Die neue',0)]
M = json.load(open(IA + 'page-map.json')); P = {(v, p['leaf']): p for v in M for p in M[v]}
for v, a, b, k, before, verse in T:
    f = PC + k + '.fr.md'; h, body = body_of(f); assert body.count(before) == 1, (k, body.count(before))
    t = render([P[V(v), n] for n in range(a, b+1)], True if verse else None); at = body.index(before)
    assert t[:60] not in body
    L = body[:at].rstrip(); new = L + ('\n\n' if verse or re.search(r'[.!?;:]$', L) else ' ') + t + ('\n\n' if verse or re.search(r'[.!?;:]$', t) else ' ') + body[at:]
    assert not collections.Counter(re.findall(r'\w+', body)) - collections.Counter(re.findall(r'\w+', new))
    open(f, 'w', encoding='utf-8').write(setwc(h, new) + new); assert body_of(f)[1] == new
    print(k[:40], len(t.split()), repr(t[:80]), '…', repr(t[-60:]))
