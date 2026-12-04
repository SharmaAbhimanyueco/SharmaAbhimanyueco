/* Take the website screenshots for Appendix 2, as listed in content/screenshots.json.
 *
 * Usage (from the internship-report folder):
 *   node tools/take_screenshots.js content/screenshots.json
 *
 * Needs Node.js with playwright and its Chromium. For each figure it opens `url` in a window of
 * `viewport` CSS pixels at device scale `scale`, waits for the page to settle, scrolls the
 * section whose heading contains `scroll_to` (if given) to the top of the window, and saves a
 * JPEG at `image`, relative to the JSON file's folder. fix_report.py then puts each image in the
 * box above its caption.
 */
'use strict';
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const spec = process.argv[2];
if (!spec) {
  console.error('usage: node take_screenshots.js <screenshots.json>');
  process.exit(2);
}
const cfg = JSON.parse(fs.readFileSync(spec, 'utf8'));
const base = path.dirname(path.resolve(spec));
const [width, height] = cfg.viewport;

(async () => {
  const browser = await chromium.launch();
  try {
    for (const fig of cfg.figures) {
      const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: cfg.scale });
      const page = await ctx.newPage();
      const failed = new Set();
      page.on('requestfailed', (r) => failed.add(`${r.resourceType()} ${new URL(r.url()).host}`));
      await page.goto(fig.url, { waitUntil: 'networkidle', timeout: 60000 });
      await page.waitForTimeout(4000); // let entrance animations finish
      if (fig.scroll_to) {
        const found = await page.evaluate((t) => {
          const h = [...document.querySelectorAll('h1, h2, h3')].find((n) => n.textContent.includes(t));
          if (!h) return false;
          const sec = h.closest('section') || h;
          window.scrollTo(0, sec.getBoundingClientRect().top + window.scrollY);
          return true;
        }, fig.scroll_to);
        if (!found) throw new Error(`no heading containing "${fig.scroll_to}" on ${fig.url}`);
        await page.waitForTimeout(3000);
      }
      const out = path.join(base, fig.image);
      fs.mkdirSync(path.dirname(out), { recursive: true });
      await page.screenshot({ path: out, type: 'jpeg', quality: cfg.jpeg_quality || 90 });
      const note = failed.size ? `  (failed requests: ${[...failed].join(', ')})` : '';
      console.log(`${fig.caption.split(':')[0]}: ${fig.url} -> ${out}${note}`);
      await ctx.close();
    }
  } finally {
    await browser.close();
  }
})().catch((err) => {
  console.error(err.message);
  process.exit(1);
});
