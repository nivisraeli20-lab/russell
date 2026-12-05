// Checks a landing page for bad line breaks at common phone and desktop widths.
// Usage: node check-lines.js <path-to-index.html> [outdir-for-screenshots]
// Flags: (1) a word left alone on the last line of a multi-line block (orphan),
//        (2) a <br>-separated line that itself wrapped (a "line cut in the middle"),
//        (3) horizontal overflow (page wider than the screen).
const { chromium } = require('playwright');
const path = require('path');

const file = path.resolve(process.argv[2] || 'index.html');
const out = process.argv[3];
const widths = [360, 375, 390, 414, 430, 768, 1280, 1440];

(async () => {
  const browser = await chromium.launch();
  let problems = 0;
  for (const w of widths) {
    const page = await browser.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: 1 });
    await page.goto('file://' + file);
    await page.evaluate(() => document.fonts.ready);
    const res = await page.evaluate(() => {
      const issues = [];
      const sel = 'h1,h2,h3,p,li,summary,.btn,.eyebrow,.d span,.scarcity,.sticky small';
      for (const el of document.querySelectorAll(sel)) {
        if (!el.offsetParent && getComputedStyle(el).position !== 'fixed') continue;
        // collect word boxes, split by <br> segments
        const segs = [[]];
        const walk = n => {
          for (const c of n.childNodes) {
            if (c.nodeName === 'BR') { segs.push([]); continue; }
            if (c.nodeType === 3) {
              const re = /\S+/g; let m;
              while ((m = re.exec(c.data))) {
                const r = document.createRange(); r.setStart(c, m.index); r.setEnd(c, m.index + m[0].length);
                const rects = r.getClientRects(); if (!rects.length) continue;
                segs[segs.length - 1].push({ w: m[0], top: Math.round(rects[0].top) });
              }
            } else if (c.nodeType === 1 && getComputedStyle(c).display !== 'none' && c.tagName !== 'svg') walk(c);
          }
        };
        walk(el);
        const hasBr = segs.length > 1;
        for (const seg of segs) {
          if (!seg.length) continue;
          const lines = [];
          for (const x of seg) {
            const last = lines[lines.length - 1];
            if (last && Math.abs(last.top - x.top) < 6) last.words.push(x.w); else lines.push({ top: x.top, words: [x.w] });
          }
          const text = seg.map(x => x.w).join(' ');
          if (hasBr && lines.length > 1) issues.push(`WRAPPED <br> line: "${text}" -> ${lines.map(l => '[' + l.words.join(' ') + ']').join(' ')}`);
          else if (lines.length > 1 && lines[lines.length - 1].words.length === 1) issues.push(`ORPHAN: "${text.slice(0, 60)}..." last line = "${lines[lines.length - 1].words[0]}"`);
        }
      }
      if (document.documentElement.scrollWidth > innerWidth) issues.push(`OVERFLOW: page ${document.documentElement.scrollWidth}px > screen ${innerWidth}px`);
      return issues;
    });
    if (res.length) { problems += res.length; console.log(`\n== ${w}px: ${res.length} issue(s)`); res.forEach(r => console.log('  ' + r)); }
    else console.log(`== ${w}px: OK`);
    if (out) await page.screenshot({ path: path.join(out, `w${w}.png`), fullPage: true });
    await page.close();
  }
  await browser.close();
  console.log(problems ? `\nTOTAL: ${problems} issue(s)` : '\nALL CLEAN');
  process.exit(problems ? 1 : 0);
})();
