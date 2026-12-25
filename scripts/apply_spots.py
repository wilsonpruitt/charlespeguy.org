#!/usr/bin/env python3
"""Put the page-image readings (scripts/read-spots.mjs) into the French. Usage: apply_spots.py [--apply] DIR...
Undo log: raw/ia/spots-applied.json, [piece, at, old, new, printed, before, after, vol, n, page]; what was not applied, and why: raw/ia/spots-held.json."""
import sys, json, re, os, collections, subprocess, difflib
from page_map import body_of
PC, IA = 'src/content/pieces/', 'raw/ia/'
WD = re.compile(r"[^\W_]+(?:['’-][^\W_]+)*")
key = lambda s: re.sub(r"[^\w]", '', s.replace('ſ', 's')).lower()
def habits(t):
    return dict(curly=t.count('’') > t.count("'"), semi=len(re.findall(r'\w ;', t)) > len(re.findall(r'\w;', t)), guil=t.count('« ') * 2 >= t.count('«'), dots=t.count('…') > t.count('...'))
def house(s, h):
    s = re.sub(r'\s+', ' ', s.replace('\xa0', ' ').replace('\u202f', ' ').replace('ſ', 's')).strip()
    s = re.sub(r'[.…]{5,}|(?:\. ){4,}\.?', '........', s)
    s = s.replace("'", '’') if h['curly'] else s.replace('’', "'")
    s = re.sub(r'(?<=[\w)»*.]) ?([;:!?])', (r' \1' if h['semi'] else r'\1'), s)
    s = re.sub(r'« ?', '« ' if h['guil'] else '«', s); s = re.sub(r' ?»', ' »' if h['guil'] else '»', s)
    return re.sub(r'(?<!\.)\.\.\.(?!\.)', '…', s) if h['dots'] else re.sub(r'…', '...', s)
def breaks(o, n):
    """keep our line breaks: after the word of n that answers the last word before each break in o"""
    B = [m for m in re.finditer(r'\s*\n\s*', o)]
    if not B: return n
    a, b = [(m[0], m.start(), m.end()) for m in re.finditer(r'\S+', o)], [(m[0], m.start(), m.end()) for m in re.finditer(r'\S+', n)]
    sm = difflib.SequenceMatcher(None, [key(x[0]) for x in a], [key(x[0]) for x in b], False); to = {i + d: j + d for i, j, l in sm.get_matching_blocks() for d in range(l)}
    if len(a) == len(b): to = {i: i for i in range(len(a))}
    put = {}
    for m in B:
        i = max((i for i, x in enumerate(a) if x[2] <= m.start()), default=None)
        if i is None: continue
        j = to.get(i, to.get(i + 1, 0) - 1 if i + 1 in to else None)
        if j is not None and 0 <= j < len(b) - 1: put[j] = '\n\n' if '\n\n' in m[0] else '\n'
    return ''.join(x[0] + (put.get(j, ' ') if j < len(b) - 1 else '') for j, x in enumerate(b))
def trim(n, before, after):
    """words of the answer that our text already has next to the spot"""
    bw, aw = [key(w) for w in before.split()], [key(w) for w in after.split()]
    t = n.split(' ')
    for k in range(min(len(t), len(bw)), 0, -1):
        q = [key(w) for w in t[:k]]
        if q == bw[-k:] and len(''.join(q)) > 1 : t = t[k:]; break
    for k in range(min(len(t), len(aw)), 0, -1):
        q = [key(w) for w in t[-k:]]
        if after.startswith('\n') and re.search(r'[.!?]$', n) and k <= 2: break      # « … La parole est à M. Jaurès. » / « M. Jaurès. — »
        if q == aw[:k] and len(''.join(q)) > 1: t = t[:-k]; break
    return ' '.join(t)
def decide(s, x, b, h, words):
    o, at = s['ours'], s['at']; pre = re.match(r'(?:> )?', o)[0] if at == 0 or b[at-1] == '\n' else ''; post = (re.search(r'(?:\n>[ ]?)+$', o) or [''])[0]
    if pre or post:         # a quoted letter: keep the quotation marks of the lines, read what is between
        q = o[len(pre):len(o)-len(post)]
        if '\n>' in q or not q: return None, 'heading, table or quotation'
        n, w = decide(dict(s, ours=q, at=at + len(pre)), x, b, h, words); return (None, w) if n is None else (pre + n + post, '') if n else (None, 'empty quotation line')
    before, after = b[max(0, at-400):at], b[at+len(o):at+len(o)+400]
    if not x: return None, 'no answer'
    if not x['sure']: return None, 'unsure'
    p = x['printed']
    if re.search(r'[<>|#\[\]_]', p): return None, 'markup in answer'
    if o.count('|') > 1 or re.search(r'(?m)^(#+ |>|\|)', o) or re.search(r'(?m)^#[^\n]*$', b[b.rfind('\n', 0, at)+1:at+1] or ''): return None, 'heading, table or quotation'
    if re.search(r'[\u2070-\u209f\u1d2c-\u1d6a\u02b0-\u02ff]', p): return None, 'superscript'
    if re.search(r'[a-zà-ÿ]- (?=[\w(])', p): return None, 'two columns'
    if '^{' in o: return None, 'superscript'
    n = trim(house(p, h), before, after); so, sn = o.count('*'), n.count('*')
    if so % 2 != sn % 2:
        return None, 'italics'
    if so != sn:
        if sn and not so: n = n.replace('*', '')
        else: return None, 'italics'
    if re.sub(r'\s+', ' ', o).strip() == n: return None, 'already right'
    no, nn = WD.findall(o), WD.findall(n)
    if not n.strip():
        return (None, 'empty, but we have words') if any(len(w) > 3 and w.lower() in words for w in no) else ('', '')
    if len(nn) > len(no) + 1 and [w for w in nn if len(w) > 3 and w.isupper() and key(w) not in key(o)]: return None, 'restoration with a speaker or title'
    if len(no) - len(nn) > 3 and sum(w.lower() in words and len(w) > 2 for w in no) - sum(w.lower() in words and len(w) > 2 for w in nn) > 3: return None, 'would lose words'
    ext = [key(w) for w in nn if len(w) > 4 and key(w) not in key(o)]; near = {key(w) for w in WD.findall(before[-220:] + ' ' + after[:220])}
    if len(nn) > len(no) + 1 and ext and sum(e in near for e in ext) / len(ext) > .5: return None, 'already nearby'
    if len(nn) - len(no) > 60: return None, 'long restoration'
    grew = len(nn) > len(no) + 1
    if grew and re.search(r'\w- \(\d\)', n): return None, 'footnote inside a word'
    n = breaks(o, n)
    if grew: n = re.sub(r"(?<=[.!?)…»]) (?=(?:M\.|Le citoyen|Le président|Un membre|À droite|A droite|À gauche|A gauche|Au centre|Voix)[^.—()]{0,40}\.? — )", '\n\n', n)
    lead, tail = re.match(r'\s*', o)[0], re.search(r'\s*$', o)[0]
    return (lead + n + tail, '') if lead + n + tail != o else (None, 'already right')
def run(dirs, apply):
    words = json.load(open(IA + 'agreed-words.json')); out, held, why, B = [], [], collections.Counter(), {}
    for d in dirs:
        J = json.load(open(d + '/pages.json')); R = json.load(open(d + '/claude-opus-5-6.json'))
        for j in J:
            r = R.get(j.get('id', j['image'])) or R.get(j['image'])
            if r is None: why['page not read'] += len([s for s in j['spots'] if s['kind'] != 'control']); continue
            r = {x['id']: x for x in r}; pc = j['piece']
            if pc not in B: h, t = body_of(PC + pc + '.fr.md'); B[pc] = (h, t, habits(t))
            t, hb = B[pc][1], B[pc][2]; C = [s for s in j['spots'] if s['kind'] == 'control']
            lost = len(C) > 0 and all(key(s['truth']) not in key(r.get(s['id'], {}).get('printed', '')) for s in C)
            for s in j['spots']:
                if s['kind'] == 'control': continue
                assert t[s['at']:s['at']+len(s['ours'])] == s['ours'], (pc, s)
                n, w = (None, 'wrong page') if lost else decide(s, r.get(s['id']), t, hb, words); why[w or 'applied'] += 1
                row = [pc, s['at'], s['ours'], n, (r.get(s['id']) or {}).get('printed'), t[max(0, s['at']-40):s['at']], t[s['at']+len(s['ours']):s['at']+len(s['ours'])+30], j['vol'], j['n'], j['num']]
                (out if n is not None else held).append(row if n is not None else [w] + row)
    seen, keep = {}, []
    for x in sorted(out, key=lambda x: (x[0], x[1])):
        if x[1] < seen.get(x[0], -1): held.append(['overlap'] + x); continue
        seen[x[0]] = x[1] + len(x[2]); keep.append(x)
    print(dict(why)); json.dump(held, open(IA + 'spots-held.json', 'w'), ensure_ascii=False, indent=0)
    if not apply: json.dump(keep, open(IA + 'spots-dry.json', 'w'), ensure_ascii=False, indent=0); return keep, held
    assert not subprocess.run(['git', 'status', '--porcelain', '--', PC], capture_output=True, text=True).stdout, 'pieces have uncommitted changes'
    G = collections.defaultdict(list); [G[x[0]].append(x) for x in keep]; json.dump(keep, open(IA + 'spots-applied.json', 'w'), ensure_ascii=False, indent=0)
    for k, S in G.items():
        h, b, _ = B[k]; q, pos = [], 0
        for x in S:
            lo, hi, n = x[1], x[1] + len(x[2]), x[3]
            if n == '':
                l = re.search(r'\s*$', b[pos:lo])[0]; r = re.match(r'\s*', b[hi:])[0]
                if l and r: lo -= len(l); hi += len(r); n = max(l, r, key=lambda s: (s.count('\n'), len(s)))
            q += [b[pos:lo], n]; pos = hi
        new = ''.join(q) + b[pos:]; open(PC + k + '.fr.md', 'w', encoding='utf-8').write(h + new); assert body_of(PC + k + '.fr.md') == (h, new)
    print('written', len(keep), 'changes in', len(G), 'pieces'); return keep, held
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x[0] != '-']; run(a, '--apply' in sys.argv)
