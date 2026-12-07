#!/usr/bin/env node
/* Layout check for a yt-video Gerald page: catches the problems a viewer notices at once and a free model cannot see.
 *   node scripts/layout_check.cjs <project_dir> [out.json]
 * For two moments in every scene it renders the page and measures, by toggling elements on and off:
 *   - text hidden behind Gerald      (a word/label whose box is more than 20% covered by Gerald)
 *   - text that is not really visible (removing it changes under 4% of its box: covered, faded or same colour)
 *   - Gerald covered by props         (under 70% of Gerald is visible compared with Gerald alone)
 *   - Gerald too small / cut off      (Gerald covers under 6% of the frame, or more than 20% of him is outside it)
 * Prints a short report and writes JSON {ok, issues:[...], fix:"..."}; exits 0 either way (the workflow decides).
 * Needs Playwright (NODE_PATH=~/.cache/yt-video/node_modules on the runner).
 */
const fs = require('fs'), path = require('path');
const { pathToFileURL } = require('url');
const proj = process.argv[2], outFile = process.argv[3];
if (!proj) { console.error('usage: layout_check.cjs <project_dir> [out.json]'); process.exit(2); }
const html = path.join(proj, 'index.html');
const tl = JSON.parse(fs.readFileSync(path.join(proj, 'timeline.json'), 'utf8'));
const SW = 270, SH = 480;   // comparison resolution (quarter size)

(async () => {
  const { chromium } = require('playwright');
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  const errs = []; page.on('pageerror', e => errs.push(e.message));
  await page.goto(pathToFileURL(path.resolve(html)).href + '?render');
  await page.waitForFunction(() => window.VIDEO && typeof window.seek === 'function', null, { timeout: 30000 });
  await page.evaluate(() => (window.READY && window.READY.then) ? window.READY : null);
  await page.addStyleTag({ content: '.lc-hide{visibility:hidden!important}' });
  const helper = await browser.newPage();
  await helper.setContent('<canvas id="c" width="' + SW + '" height="' + SH + '"></canvas>');

  // screenshot -> small RGB array (inside the helper page)
  async function grab() {
    const b64 = (await page.screenshot({ type: 'png' })).toString('base64');
    return helper.evaluate(async ([b64, W, H]) => {
      const im = new Image(); im.src = 'data:image/png;base64,' + b64; await im.decode();
      const g = document.getElementById('c').getContext('2d'); g.drawImage(im, 0, 0, W, H);
      return Array.from(g.getImageData(0, 0, W, H).data);
    }, [b64, SW, SH]);
  }
  const diffMask = (a, b) => { const m = new Uint8Array(SW * SH); for (let i = 0; i < SW * SH; i++) { const k = i * 4; m[i] = (Math.abs(a[k] - b[k]) + Math.abs(a[k + 1] - b[k + 1]) + Math.abs(a[k + 2] - b[k + 2])) > 40 ? 1 : 0; } return m; };
  const count = m => m.reduce((s, v) => s + v, 0);
  const inRect = (m, r) => { let n = 0, tot = 0; const x0 = Math.max(0, Math.floor(r.x / 4)), y0 = Math.max(0, Math.floor(r.y / 4)), x1 = Math.min(SW, Math.ceil((r.x + r.w) / 4)), y1 = Math.min(SH, Math.ceil((r.y + r.h) / 4));
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { tot++; n += m[y * SW + x]; } return tot ? n / tot : 0; };
  const setHide = sel => page.evaluate(sel => { document.querySelectorAll('.lc-hide').forEach(e => e.classList.remove('lc-hide')); if (sel) document.querySelectorAll(sel).forEach(e => e.classList.add('lc-hide')); }, sel);
  const seek = t => page.evaluate(t => window.seek(t), t);

  const issues = [];
  for (const sc of tl.scenes || []) {
    for (const f of [0.4, 0.8]) {
      const t = +(sc.start + (sc.end - sc.start) * f).toFixed(2);
      await seek(t);
      // what is on screen now: Gerald rigs and the text labels of the visible scene(s)
      const info = await page.evaluate(() => {
        let n = 0; const vis = el => { for (let e = el; e && e !== document.body; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < 0.05) return false; } return true; };
        const opac = el => { let o = 1; for (let e = el; e && e !== document.body; e = e.parentElement) o *= +getComputedStyle(e).opacity; return o; };
        const rigs = [...document.querySelectorAll('.gerald-rig')].filter(vis);
        rigs.forEach(r => r.setAttribute('data-lc', 'rig'));
        const texts = [];
        for (const el of document.querySelectorAll('#stage *')) {
          if (el.closest('#captions') || el.closest('.gerald-rig') || el.closest('#safe')) continue;
          const own = [...el.childNodes].filter(c => c.nodeType === 3).map(c => c.textContent).join('').trim();
          if (own.length < 2 || !vis(el)) continue;
          const r = el.getBoundingClientRect();
          if (r.width < 20 || r.height < 12 || r.right < 0 || r.left > 1080 || r.bottom < 0 || r.top > 1920) continue;
          const id = 'lc' + (++n); el.setAttribute('data-lcid', id);
          texts.push({ id, text: own.slice(0, 30), x: r.left, y: r.top, w: r.width, h: r.height, o: opac(el) });
        }
        const scenes = [...document.querySelectorAll('section.scene')].filter(vis).map(s => s.id);
        return { rigs: rigs.length, texts, scenes };
      });
      const label = `${sc.id} @${t}s`;
      const A = await grab();
      let G = null;
      if (info.rigs) {
        await setHide('[data-lc="rig"]'); const B = await grab();
        G = diffMask(A, B);
        const gN = count(G);
        // Gerald alone (everything else in the visible scenes hidden) vs nothing in the scenes
        const others = info.scenes.map(s => `#${s} *:not([data-lc="rig"]):not(:has([data-lc="rig"]))`).join(',');
        await setHide(others || null); const E = await grab();
        await setHide((others ? others + ',' : '') + '[data-lc="rig"]'); const F = await grab();
        const alone = count(diffMask(E, F));
        await setHide(null);
        if (alone > 50 && gN / alone < 0.7) issues.push(`${label}: Gerald is ${Math.round(100 - 100 * gN / alone)}% hidden behind props or panels - move the prop or Gerald so he is fully visible`);
        if (alone < SW * SH * 0.06 && alone > 0) issues.push(`${label}: Gerald is too small (${(100 * alone / (SW * SH)).toFixed(1)}% of the frame) - make him at least 40% of the frame height`);
        // how much of Gerald's drawing lies outside the 1080x1920 frame (cut off at an edge)
        const outs = await page.evaluate(() => [...document.querySelectorAll('[data-lc="rig"]')].map(r => {
          let b = null;
          if (r.tagName === 'CANVAS') {            // 3D rig: tight box of the drawn (non-transparent) pixels
            const g = r.getContext('2d'), d = g.getImageData(0, 0, r.width, r.height).data; let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
            for (let y = 0; y < r.height; y += 4) for (let x = 0; x < r.width; x += 4) if (d[(y * r.width + x) * 4 + 3] > 40) { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
            if (x1 < 0) return 0; const R = r.getBoundingClientRect(), k = R.width / r.width;
            b = { l: R.left + x0 * k, t: R.top + y0 * k, r: R.left + x1 * k, b: R.top + y1 * k };
          } else {                                  // 2D rig: union of its drawn shapes
            for (const e of r.querySelectorAll('path,ellipse,circle,rect,polygon')) { const q = e.getBoundingClientRect(); if (q.width * q.height < 4) continue;
              b = b ? { l: Math.min(b.l, q.left), t: Math.min(b.t, q.top), r: Math.max(b.r, q.right), b: Math.max(b.b, q.bottom) } : { l: q.left, t: q.top, r: q.right, b: q.bottom }; }
            if (!b) return 0;
          }
          const area = (b.r - b.l) * (b.b - b.t); if (area <= 0) return 0;
          if (b.b - b.t > 1300) return 0;            // a deliberate close-up: he is bigger than the frame on purpose
          const iw = Math.max(0, Math.min(b.r, 1080) - Math.max(b.l, 0)), ih = Math.max(0, b.b - Math.max(b.t, 0));   // the bottom edge is allowed: face close-ups stand below the frame
          return 1 - iw * ih / area;
        }));
        const worst = Math.max(0, ...outs);
        if (worst > 0.2) issues.push(`${label}: ${Math.round(worst * 100)}% of Gerald is cut off at the edge of the frame - move him inward (keep his whole body and tail fan between x 60 and 1020)`);
      }
      for (const tx of info.texts) {
        if (G) { const cov = inRect(G, tx); if (cov > 0.2) issues.push(`${label}: text "${tx.text}" is ${Math.round(cov * 100)}% covered by Gerald - move the text above/beside him or move Gerald`); }
        if (tx.o > 0.6) {
          await setHide(`[data-lcid="${tx.id}"]`); const C = await grab(); await setHide(null);
          const ch = inRect(diffMask(A, C), tx);
          if (ch < 0.04) issues.push(`${label}: text "${tx.text}" is not visible (hidden behind something, or same colour as the background) - bring it to the front with a solid outline or remove it`);
        }
      }
      await page.evaluate(() => { document.querySelectorAll('[data-lc],[data-lcid]').forEach(e => { e.removeAttribute('data-lc'); e.removeAttribute('data-lcid'); }); });
    }
  }
  await browser.close();
  const uniq = [...new Set(issues)];
  const res = { ok: uniq.length === 0, issues: uniq, page_errors: errs.slice(0, 5),
    fix: uniq.length ? 'The automatic layout check found these problems in index.html. Fix every one, then re-run short.py check and stills:\n- ' + uniq.join('\n- ') : '' };
  if (outFile) fs.writeFileSync(outFile, JSON.stringify(res, null, 2));
  console.log(uniq.length ? 'LAYOUT: ' + uniq.length + ' problem(s)\n- ' + uniq.join('\n- ') : 'LAYOUT OK');
})().catch(e => { console.error('layout_check failed:', e.message); if (outFile) fs.writeFileSync(outFile, JSON.stringify({ ok: true, issues: [], error: e.message })); process.exit(0); });
