#!/usr/bin/env node
/* Agent 6 helper: draw an eye-catching thumbnail for a Gerald Short.
 *   node scripts/thumbnail.cjs <metadata.json> <out.jpg> [fonts_dir]
 * Uses metadata.thumb_text (2-4 punchy words) and metadata.thumb_pose (panic|shock|proud|celebrate|dance|sleep|run|fall|wave),
 * falling back to words from the title. 1080x1920 JPEG (under YouTube's 2 MB limit).
 * Needs Playwright (the yt-video setup installs it in ~/.cache/yt-video; set NODE_PATH to its node_modules).
 */
const fs = require('fs'), path = require('path');
const [metaPath, outPath, fontsDirArg] = process.argv.slice(2);
if (!metaPath || !outPath) { console.error('usage: thumbnail.cjs <metadata.json> <out.jpg> [fonts_dir]'); process.exit(2); }
const meta = JSON.parse(fs.readFileSync(metaPath, 'utf8'));
const repo = path.resolve(__dirname, '..');
const fontsDir = fontsDirArg || path.join(repo, '.claude/skills/yt-video/assets/fonts');
const kit = fs.readFileSync(path.join(repo, 'branding/gerald-kit.js'), 'utf8');
const font = f => { const p = path.join(fontsDir, f); return fs.existsSync(p) ? 'data:font/woff2;base64,' + fs.readFileSync(p).toString('base64') : ''; };

const title = String(meta.title || '');
const emoji = (title.match(/\p{Extended_Pictographic}/gu) || []).filter(e => e !== '🦃')[0] || '';
let words = String(meta.thumb_text || '').trim();
if (!words) words = title.replace(/\p{Extended_Pictographic}|️/gu, '').replace(/^Gerald('s)?\s+/i, '').replace(/[:!?]|[.,](?!\d)/g, ' ').split(/\s+/).filter(Boolean).slice(0, 4).join(' ');
words = words.toUpperCase().slice(0, 40);
// lines of up to ~11 characters
const lines = []; for (const w of words.split(/\s+/)) { const l = lines[lines.length - 1]; if (l && (l + ' ' + w).length <= 11) lines[lines.length - 1] = l + ' ' + w; else lines.push(w); }
const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const lineHtml = lines.slice(0, 3).map(l => '<div class="ln">' + l.split(' ').map(w => /\d/.test(w) ? `<span class="hi">${esc(w)}</span>` : esc(w)).join(' ') + '</div>').join('');
const longest = Math.max(...lines.slice(0, 3).map(l => l.length));
const fs1 = Math.round(Math.min(230, 1000 / Math.max(4, longest) * 1.75));

// colour pairs for the sunburst; picked from the title so each video looks different
const PAL = [['#FF7A1A', '#FFB01F'], ['#1FA2FF', '#5BD1FF'], ['#FF3D7F', '#FF8DB0'], ['#7C4DFF', '#B39DFF'], ['#00B87A', '#5FE3A8'], ['#FF4B2B', '#FF9A3D']];
let h = 0; for (const c of title) h = (h * 31 + c.codePointAt(0)) >>> 0;
const [c1, c2] = PAL[h % PAL.length];
const POSES = {
  panic: { action: 'panic', mood: 'shock', t: 0.55 }, shock: { action: 'idle', mood: 'shock', t: 0.6, fx: ['sweat'] },
  proud: { action: 'proud', mood: 'proud', t: 0.5 }, celebrate: { action: 'celebrate', mood: 'happy', t: 0.42 },
  dance: { action: 'dance', mood: 'happy', t: 0.4 }, sleep: { action: 'sleep', mood: 'sleepy', t: 1.2 },
  run: { action: 'run', mood: 'shock', t: 0.5 }, fall: { action: 'fall', mood: 'shock', t: 0.9 }, wave: { action: 'wave', mood: 'happy', t: 0.3 },
};
const pose = POSES[String(meta.thumb_pose || '').toLowerCase()] || POSES.panic;

const html = `<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{font-family:Anton;src:url(${font('Anton-Regular.woff2')})}
@font-face{font-family:'Baloo 2';src:url(${font('Baloo2-800.woff2')});font-weight:800}
@font-face{font-family:Nunito;src:url(${font('Nunito-Variable.woff2')});font-weight:200 1000}
html,body{margin:0}
#s{position:relative;width:1080px;height:1920px;overflow:hidden;background:${c1}}
#rays{position:absolute;inset:0}
#title{position:absolute;left:0;right:0;top:150px;text-align:center;transform:rotate(-4deg);font-family:Anton,'Baloo 2',Impact,sans-serif;
  font-size:${fs1}px;line-height:1.02;color:#fff;-webkit-text-stroke:16px #1B0F08;paint-order:stroke fill;letter-spacing:1px;
  text-shadow:0 14px 0 rgba(0,0,0,.35)}
.hi{color:#FFE14D}
#emoji{position:absolute;right:70px;top:${150 + lines.slice(0, 3).length * fs1 * 1.02 + 30}px;font-size:230px;transform:rotate(12deg);
  font-family:"Noto Color Emoji","Apple Color Emoji",sans-serif;filter:drop-shadow(0 12px 0 rgba(0,0,0,.3))}
#badge{position:absolute;left:60px;bottom:90px;font-family:Nunito,'Baloo 2',sans-serif;font-weight:900;font-size:58px;color:#1B0F08;
  background:#FFE14D;border:8px solid #1B0F08;border-radius:26px;padding:6px 26px;transform:rotate(-3deg)}
#g{position:absolute;inset:0}
</style></head><body><div id="s"><canvas id="rays" width="1080" height="1920"></canvas><div id="g"></div>
<div id="title">${lineHtml}</div>${emoji ? `<div id="emoji">${emoji}</div>` : ''}<div id="badge">${meta.episode ? `EP ${meta.episode} · ` : ''}GERALD 🦃</div></div>
<script>${kit}</script><script>
const cv=document.getElementById('rays'),x=cv.getContext('2d'),cx=540,cy=1250;
for(let i=0;i<28;i++){const a0=i/28*Math.PI*2,a1=(i+.5)/28*Math.PI*2;x.beginPath();x.moveTo(cx,cy);x.arc(cx,cy,2600,a0,a1);x.closePath();x.fillStyle='${c2}';x.fill();}
const gr=x.createRadialGradient(cx,cy,60,cx,cy,900);gr.addColorStop(0,'rgba(255,255,255,.75)');gr.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=gr;x.fillRect(0,0,1080,1920);
const vg=x.createRadialGradient(540,960,700,540,960,1300);vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,0,0,.35)');x.fillStyle=vg;x.fillRect(0,0,1080,1920);
const g=Gerald.create(document.getElementById('g'));
g.draw(${pose.t},{x:560,y:1830,size:1250,action:'${pose.action}',mood:'${pose.mood}',t0:0,talk:${pose.mood === 'shock' ? 0.9 : 0.4},fx:${JSON.stringify(pose.fx || [])},look:[0,-0.2]});
</script></body></html>`;

(async () => {
  const { chromium } = require('playwright');
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(html, { waitUntil: 'load' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: outPath, type: 'jpeg', quality: 88, clip: { x: 0, y: 0, width: 1080, height: 1920 } });
  await b.close();
  console.log('thumbnail ->', outPath, Math.round(fs.statSync(outPath).size / 1024) + ' KB', '|', words, '|', pose.action);
})().catch(e => { console.error('thumbnail failed:', e.message); process.exit(1); });
