// Render every sticker SVG in a folder to a transparent 3x PNG.
// Usage: node render.js <svg-dir> <out-dir>
// A kiss-cut SVG (one with id="backing") also gets <name>.backing.png and
// <name>.sticker.png, so finish.py can peel the sticker off its backing.
const fs = require('fs');
const path = require('path');

// Find Playwright next to this script, in the working folder, or on NODE_PATH.
function loadPlaywright() {
  for (const name of ['playwright', 'playwright-core']) {
    try {
      return require(require.resolve(name, { paths: [__dirname, process.cwd()] }));
    } catch {}
  }
  console.error('Playwright not found. Install it in the working folder (npm install playwright, or bun add playwright) and run this script from there.');
  process.exit(1);
}
const { chromium } = loadPlaywright();

const FONTS = 'https://fonts.googleapis.com/css2?family=Anton&family=Black+Han+Sans' +
  '&family=JetBrains+Mono:wght@600&family=Space+Grotesk:wght@500;700&display=swap';

// Use Playwright's own Chromium if it is installed, else an installed Chrome or Edge.
async function launchBrowser() {
  const errors = [];
  for (const channel of [undefined, 'chrome', 'msedge']) {
    try {
      return await chromium.launch(channel ? { channel } : {});
    } catch (error) {
      errors.push(`${channel || 'playwright chromium'}: ${error.message.split('\n')[0]}`);
    }
  }
  console.error('No browser found. Install Chrome or Edge, or run: npx playwright install chromium\n' + errors.join('\n'));
  process.exit(1);
}

(async () => {
  const [src, out] = process.argv.slice(2);
  if (!src || !out) { console.error('usage: node render.js <svg-dir> <out-dir>'); process.exit(1); }
  fs.mkdirSync(out, { recursive: true });
  const browser = await launchBrowser();
  const page = await browser.newPage({ viewport: { width: 600, height: 600 }, deviceScaleFactor: 3 });
  for (const file of fs.readdirSync(src).filter((f) => f.endsWith('.svg')).sort()) {
    const svg = fs.readFileSync(path.join(src, file), 'utf8');
    const name = file.replace(/\.svg$/, '');
    await page.setContent(`<!doctype html><html><head><meta charset="utf-8">
      <link rel="stylesheet" href="${FONTS}">
      <style>html,body{margin:0;background:transparent}svg{display:block}</style></head>
      <body>${svg}</body></html>`, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    const shot = (p) => page.locator('svg').first().screenshot({ path: p, omitBackground: true });
    await shot(path.join(out, `${name}.png`));
    if (svg.includes('id="backing"')) {
      for (const [hide, suffix] of [['#sticker', 'backing'], ['#backing', 'sticker']]) {
        await page.addStyleTag({ content: `${hide}{visibility:hidden}` });
        await shot(path.join(out, `${name}.${suffix}.png`));
        await page.evaluate((sel) => {
          document.querySelectorAll('style').forEach((s) => { if (s.textContent.startsWith(sel)) s.remove(); });
        }, hide);
      }
    }
    console.log('rendered', name);
  }
  await browser.close();
})();
