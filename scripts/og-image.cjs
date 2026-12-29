// public/og.png, the picture of a shared link: our drawing of the shopfront, 1200 by 630. Run it again when the front changes:
//   node scripts/og-image.cjs <folder of node_modules with playwright-core>      (after npm run shop)
const { chromium } = require(process.argv[2] + '/playwright-core');
const fs = require('node:fs');
const page = fs.readFileSync('src/generated/shop.html', 'utf8');
const svg = page.slice(page.indexOf('<!--front-->') + 12, page.indexOf('<!--/front-->'))
  .replace(/viewBox="[^"]*"/, 'viewBox="-60 296 1100 577.5"')
  .replace(/href="assets\/([^"]+)"/g, (_, f) => `href="data:image/webp;base64,${fs.readFileSync(`public/boutique/app/assets/${f}`).toString('base64')}"`);
const font = fs.readFileSync('public/boutique/app/fonts/folio-serif.woff2').toString('base64');
(async () => {
  const b = await chromium.launch({ channel: 'chrome' });
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  await p.setContent(`<style>@font-face{font-family:'Folio Serif';src:url(data:font/woff2;base64,${font})}body{margin:0;width:1200px;height:630px;overflow:hidden;position:relative}svg#front-art{width:1200px;height:630px;display:block}
  p{position:absolute;left:0;right:0;bottom:0;margin:0;padding:19px 40px 21px;background:#143a2f;color:#f7f4ea;font:31px/1.2 'Folio Serif';display:flex;justify-content:space-between}</style>${svg}<p><span>Charles Péguy · Cahiers de la Quinzaine, 1900–1914</span><span>charlespeguy.org</span></p>`);
  await p.evaluate(() => document.fonts.ready);
  await p.waitForTimeout(400);
  await p.screenshot({ path: 'public/og.png' });
  await b.close();
})();
