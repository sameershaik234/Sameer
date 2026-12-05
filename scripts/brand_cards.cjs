#!/usr/bin/env node
/* Series graphics for a Short, drawn as transparent PNGs (brand.py lays them over the video with ffmpeg).
 *   node scripts/brand_cards.cjs <out_dir> <episode|0> "<watermark name>"
 * -> watermark.png (avatar + channel name), episode.png (EPISODE N badge), endcard.png (EPISODE N+1 COMING SOON + SUBSCRIBE)
 * Sizes are for a 1080x1920 video. Needs Playwright (NODE_PATH=~/.cache/yt-video/node_modules on the runner).
 */
const fs = require('fs'), path = require('path');
const [outDir, epArg, nameArg] = process.argv.slice(2);
if (!outDir) { console.error('usage: brand_cards.cjs <out_dir> <episode|0> "<name>"'); process.exit(2); }
const ep = parseInt(epArg || '0', 10) || 0, name = (nameArg || 'Gerald the Turkey').slice(0, 32);
const repo = path.resolve(__dirname, '..');
const b64 = (p, type) => 'data:' + type + ';base64,' + fs.readFileSync(path.join(repo, p)).toString('base64');
const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const bell = `<svg viewBox="0 0 64 64" width="74" height="74"><path fill="#fff" stroke="#1B0F08" stroke-width="4" stroke-linejoin="round"
  d="M32 6c-2.8 0-5 2.2-5 5v1.6C18.6 14.8 13 22.4 13 31v11l-5 7v3h48v-3l-5-7V31c0-8.6-5.6-16.2-14-18.4V11c0-2.8-2.2-5-5-5z"/>
  <path fill="#fff" stroke="#1B0F08" stroke-width="4" d="M25 54a7 7 0 0 0 14 0z"/>
  <path fill="none" stroke="#FFE14D" stroke-width="5" stroke-linecap="round" d="M7 22c1-5 3.5-9 7-12M57 22c-1-5-3.5-9-7-12"/></svg>`;

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:'Baloo 2';src:url(${b64('branding/fonts/Baloo2-800.woff2', 'font/woff2')});font-weight:800}
html,body{margin:0;background:transparent}
body{width:1080px;font-family:'Baloo 2',sans-serif;font-weight:800}
.pad{display:inline-block;padding:28px 34px 40px}
/* watermark: Gerald avatar + channel name on a soft dark pill */
#wm{display:inline-flex;align-items:center;gap:14px;background:rgba(27,15,8,.5);border-radius:999px;padding:7px 26px 7px 7px}
#wm img{width:70px;height:70px;border-radius:50%;border:4px solid #fff;object-fit:cover;object-position:50% 30%}
#wm span{color:#fff;font-size:40px;line-height:1;padding-top:6px;text-shadow:0 3px 0 rgba(0,0,0,.45)}
/* episode badge */
#ep{display:inline-flex;align-items:baseline;gap:18px;transform:rotate(-3deg);background:linear-gradient(#FFB01F,#FF7A1A);
  border:9px solid #1B0F08;border-radius:44px;padding:4px 46px 0;box-shadow:0 14px 0 rgba(0,0,0,.35)}
#ep .k,#ep .n{color:#fff;-webkit-text-stroke:12px #1B0F08;paint-order:stroke fill;line-height:1.15}
#ep .k{font-size:84px;letter-spacing:2px}
#ep .n{font-size:128px;color:#FFE14D}
/* end card */
#end{width:780px;box-sizing:border-box;background:#FFF6E5;border:9px solid #1B0F08;border-radius:46px;padding:22px 30px 30px;
  text-align:center;box-shadow:0 16px 0 rgba(0,0,0,.35);transform:rotate(-1.5deg)}
#end .next{font-size:60px;line-height:1.1;color:#1B0F08}
#end .next b{color:#FF7A1A}
#end .soon{font-size:40px;color:#566878;line-height:1.1;margin-bottom:16px}
#end .sub{display:inline-flex;align-items:center;gap:16px;background:#FF0033;border:7px solid #1B0F08;border-radius:30px;
  padding:6px 40px 2px 26px;color:#fff;font-size:82px;line-height:1.15;letter-spacing:2px;box-shadow:0 10px 0 rgba(0,0,0,.3)}
</style></head><body>
<div class="pad" id="p_wm"><div id="wm"><img src="${b64('branding/avatar.png', 'image/png')}"><span>${esc(name)}</span></div></div><br>
${ep ? `<div class="pad" id="p_ep"><div id="ep"><span class="k">EPISODE</span><span class="n">${ep}</span></div></div><br>
<div class="pad" id="p_end"><div id="end"><div class="next">NEXT: <b>EPISODE ${ep + 1}</b></div><div class="soon">coming soon on ${esc(name)}</div>
<div class="sub">${bell}<span>SUBSCRIBE</span></div></div></div>` : ''}
</body></html>`;

(async () => {
  const { chromium } = require('playwright');
  fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(html, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  const shots = [['#p_wm', 'watermark.png']].concat(ep ? [['#p_ep', 'episode.png'], ['#p_end', 'endcard.png']] : []);
  for (const [sel, file] of shots) await p.locator(sel).screenshot({ path: path.join(outDir, file), omitBackground: true });
  await b.close();
  console.log('brand cards ->', outDir, shots.map(s => s[1]).join(', '));
})().catch(e => { console.error('brand cards failed:', e.message); process.exit(1); });
