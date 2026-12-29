// Brings the Boutique (the 3D shop, its own repository and licence: GPL-3.0) into this site's build.
//   npm run shop            from ~/charlespeguy-boutique/site, or BOUTIQUE=/path/to/site
// Copies what the browser needs to public/boutique/app, its page to src/generated/shop.html, and writes
// src/generated/shop.json (the cahiers) and books/places.json (which text holds which page). None of it is in git.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';

const from = process.env.BOUTIQUE || path.join(os.homedir(), 'charlespeguy-boutique/site');
const to = 'public/boutique/app';
if (!fs.existsSync(`${from}/books/shelf.json`)) throw new Error(`no Boutique at ${from}`);
// Each cover is also in its series' pack (covers-*.bin): the single files stay behind.
const skip = (p) => /\/(cover|back)\.webp$|\.DS_Store$|^index\.html$/.test(path.relative(from, p));
fs.rmSync(to, { recursive: true, force: true });
fs.cpSync(from, to, { recursive: true, filter: (p) => !skip(p) });

const shelf = JSON.parse(fs.readFileSync(`${from}/books/shelf.json`, 'utf8'));
const places = {};
for (const c of shelf) {
  places[c.id] = c.pieces.map((k) => {
    const marks = new Set();
    for (const lang of ['fr', 'en']) {
      const f = `src/content/pieces/${k}.${lang}.md`;
      if (fs.existsSync(f)) for (const m of fs.readFileSync(f, 'utf8').matchAll(/\[p\. (\d+|[IVXLC]+)\]/g)) marks.add(m[1]);
    }
    return [k.replace('--', '/'), [...marks]];
  });
}
fs.writeFileSync(`${to}/books/places.json`, JSON.stringify(places));
fs.mkdirSync('src/generated', { recursive: true });
fs.copyFileSync(`${from}/index.html`, 'src/generated/shop.html');
fs.writeFileSync('src/generated/shop.json', JSON.stringify(shelf.map(({ id, no, title, en, author, date, year, pieces }) => ({ id: id.slice(7), no, title, en, author, date, year, pieces }))));
const size = (d) => fs.readdirSync(d, { withFileTypes: true }).reduce((n, e) => n + (e.isDirectory() ? size(`${d}/${e.name}`) : fs.statSync(`${d}/${e.name}`).size), 0);
console.log(`${shelf.length} cahiers, ${(size(to) / 1e6).toFixed(0)} MB in ${to}`);
