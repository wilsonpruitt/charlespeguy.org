// Builds the search index from the finished pages: one index for the French texts, one for the English.
// Run after `astro build` (npm run build does both). Output: dist/pagefind/fr and dist/pagefind/en.
//
// French elisions are opened with a space before indexing (l'Arménie -> l' Arménie), so that the word itself
// is found and *j'aurais* is not taken for *Jaurès*. The search page does the same to what the reader types
// and closes the space again when it shows a passage (src/lib/search-client.ts).
import fs from 'node:fs';
import * as pagefind from 'pagefind';

const ELISION = /(?<![\p{L}\p{N}])((?:l|d|j|n|s|c|m|t|qu|jusqu|lorsqu|puisqu|quoiqu)['’])(?=(?:<[^>]+>|[«"“]\s?)*[\p{L}\p{N}])/giu;
const root = 'dist/cahiers';

async function build(lang) {
  const { index, errors } = await pagefind.createIndex({ forceLanguage: lang });
  if (!index) throw new Error(errors.join('\n'));
  let n = 0;
  for (const cahier of fs.readdirSync(root)) {
    if (!fs.statSync(`${root}/${cahier}`).isDirectory()) continue;
    for (const piece of fs.readdirSync(`${root}/${cahier}`)) {
      const file = `${root}/${cahier}/${piece}/${lang}/index.html`;
      if (!fs.existsSync(file)) continue;
      let html = fs.readFileSync(file, 'utf8');
      if (lang === 'fr') {
        const at = html.indexOf('data-pagefind-body');
        html = html.slice(0, at) + html.slice(at).replace(ELISION, '$1 ');
      }
      const r = await index.addHTMLFile({ url: `/cahiers/${cahier}/${piece}/${lang}`, content: html });
      if (r.errors.length) throw new Error(`${file}: ${r.errors.join('; ')}`);
      n++;
    }
  }
  if (n < 200) throw new Error(`only ${n} texts found for ${lang}: is dist/ complete?`);
  const w = await index.writeFiles({ outputPath: `dist/pagefind/${lang}` });
  if (w.errors.length) throw new Error(w.errors.join('\n'));
  console.log(`search index ${lang}: ${n} texts`);
}
await Promise.all(['fr', 'en'].map(build));
await pagefind.close();
