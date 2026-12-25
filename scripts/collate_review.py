#!/usr/bin/env python3
"""Side-by-side reading file for collate.py: raw/review/french-samples.html (local, gitignored)."""
from collate import *
import html
J = {'s09-c02--quarante-huit': 'One of the noisiest', 's08-c10--polonais-et-prussiens-i': 'Middling, with many foreign names',
     's01-c03--pour-ou-contre-le-socialisme-la-preparation-du-congres-socialiste-national': 'Already fairly clean'}
by = pages(); lex = lexicon(by); E = html.escape; nav, out, T = [], [], []
br = lambda s: re.sub(r'\n{2,}', '<br><br>', E(s)).replace('\n', ' ')
for i, (k, say) in enumerate(J.items()):
    fm = body_of(ROOT + f'/src/content/pieces/{k}.fr.md')[0]; ti = re.search(r'(?m)^title: "?(.*?)"?$', fm)[1]; R = collate(k, by, lex)
    c = collections.Counter(q[0] for _, P in R for q in P); w = sum(p['words'] for p, _ in R); T.append((k, w, c))
    nav.append(f'<a href="#t{i}">{E(ti)}</a>')
    out.append(f'<h2 id="t{i}">{E(ti)}</h2><p class="say">{say}. {len(R)} pages, {w:,} words: {c["fix"]:,} words mended, {c["drop"]:,} stray marks removed, {c["add"]:,} missing words or lines put back, <b>{c["ask"]:,} left alone for a person to settle</b>.</p>')
    for p, P in R:
        if all(q[0] == 'same' for q in P) and p['words'] < 60: continue
        L = ''.join(br(o) if d == 'same' else f'<s class="{d}">{br(o) or "&#8248;"}</s>' for d, o, n in P)
        N = ''.join(br(o) if d == 'same' else '' if d == 'drop' else f'<mark class="{d}">{br(n)}</mark>' if d != 'ask' else f'<mark class="ask">{br(o)}<small>{E(n) or "nothing there"}</small></mark>' for d, o, n in P)
        a = p['num'] and f'page {p["num"]}' or 'unnumbered page'
        out.append(f'<section><h3><a href="https://archive.org/details/{p["vol"]}/page/n{p["n"]}" target="_blank">{a} &#8599;</a></h3><div>{L}</div><div>{N}</div></section>')
os.makedirs(ROOT + '/raw/review', exist_ok=True)
open(ROOT + '/raw/review/french-samples.html', 'w').write('''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>French correction: three samples</title><style>
body{font:17px/1.6 "EB Garamond",Georgia,serif;background:#f5f0e4;color:#1d1a16;max-width:78rem;margin:0 auto;padding:1.5rem}
header{position:sticky;top:0;background:#f5f0e4;border-bottom:1px solid #cbbf9f;padding:.5rem 0;z-index:2}nav a{margin-right:1.5rem}a{color:#8a1f2b}
h1{font-weight:400;margin:0 0 .3rem;font-size:1.5rem}h2{font-weight:400;margin:3rem 0 0;scroll-margin-top:8rem}.say{max-width:46rem}
section{display:grid;grid-template-columns:1fr 1fr;gap:0 2.5rem;border-top:1px solid #ddd2b6;padding:.6rem 0 1.2rem}h3{grid-column:1/-1;font-size:.85rem;font-weight:400;margin:0}
s{text-decoration:none;background:#f2cfca}s.ask{background:#f6e3a1}s.add{background:none;color:#b33}mark{color:inherit;background:#cfe6c8}mark.add{background:#bcd9ee}mark.ask{background:#f6e3a1}
small{font-size:.75em;color:#6b5a1e;margin-left:.3em}small::before{content:"["}small::after{content:"]"}
@media(max-width:700px){section{grid-template-columns:1fr;gap:1rem}}</style><body><header><h1>French correction: three samples</h1>
<div>Left: our text today. Right: corrected. <mark>mended</mark> <mark class="add">put back</mark> <mark class="ask">unsettled<small>archive.org's reading</small></mark></div><nav>''' + ''.join(nav) + '</nav></header>' + ''.join(out))
for k, w, c in T: print(k[:30], w, {x: c[x] for x in ('fix', 'drop', 'add', 'ask')})
tot = collections.Counter(); W_ = 0
