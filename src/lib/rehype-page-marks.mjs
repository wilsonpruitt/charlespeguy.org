// Turns the `[p. 17]` marks in a piece into small margin numbers that open the scanned page.
// Marks are written by scripts/page_marks.py; the scan addresses are in src/data/page-scans.json.
import fs from 'node:fs';

const scans = JSON.parse(fs.readFileSync(new URL('../data/page-scans.json', import.meta.url), 'utf8'));
const MARK = /\[p\. (\d+|[IVXLC]+)\] ?/g;

export default function rehypePageMarks() {
  return (tree, file) => {
    const name = String(file.path ?? '').split('/').pop().replace(/\.(fr|en)\.md$/, '');
    const scan = scans[name];
    const seen = new Set();
    let i = 0;
    const split = (node) => {
      if (node.type !== 'text' || !node.value.includes('[p. ')) return [node];
      const out = [];
      let last = 0;
      for (const m of node.value.matchAll(MARK)) {
        if (m.index > last) out.push({ type: 'text', value: node.value.slice(last, m.index) });
        const n = scan?.n[i++];
        const id = seen.has(m[1]) ? undefined : `p${m[1]}`;
        seen.add(m[1]);
        const properties = { className: ['pg'], id, title: `p. ${m[1]}`, ariaLabel: `page ${m[1]}` };
        // The number itself is kept out of the search index; the address on the outer tag stays.
        const number = [{ type: 'element', tagName: 'span', properties: { 'data-pagefind-ignore': '' }, children: [{ type: 'text', value: m[1] }] }];
        out.push(n == null
          ? { type: 'element', tagName: 'span', properties, children: number }
          : { type: 'element', tagName: 'a',
              properties: { ...properties, href: `https://archive.org/details/${scan.vol}/page/n${n}`, target: '_blank', rel: ['noopener'] },
              children: number });
        last = m.index + m[0].length;
      }
      if (last < node.value.length) out.push({ type: 'text', value: node.value.slice(last) });
      return out;
    };
    const walk = (parent) => {
      if (!parent.children) return;
      parent.children = parent.children.flatMap((c) => { walk(c); return split(c); });
    };
    walk(tree);
  };
}
