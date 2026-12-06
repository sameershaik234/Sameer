#!/usr/bin/env node
/* Party-popper confetti burst as transparent PNG frames (fx.py lays it over the punchline).
 *   node scripts/confetti.cjs <out_dir> [fps=30] [seconds=1.8] [seed=7]
 * -> out_dir/c_000.png ... (1080x1920, RGBA). Two cannons fire from the bottom corners, pieces flutter down.
 * Needs Playwright (NODE_PATH=~/.cache/yt-video/node_modules on the runner).
 */
const fs = require('fs'), path = require('path');
const [outDir, fpsArg, secArg, seedArg] = process.argv.slice(2);
if (!outDir) { console.error('usage: confetti.cjs <out_dir> [fps] [seconds] [seed]'); process.exit(2); }
const fps = parseFloat(fpsArg || '30'), secs = parseFloat(secArg || '1.8'), seed = parseInt(seedArg || '7', 10);

const page = `<!doctype html><html><body style="margin:0;background:transparent"><canvas id="c" width="1080" height="1920"></canvas><script>
let s=${seed}>>>0; const R=()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296;};
const COL=['#FF3D7F','#FFB01F','#3EC1F3','#7C4DFF','#00C48C','#FF7A1A','#FFE14D','#FFFFFF'];
const P=[];
for(const side of [-1,1]) for(let i=0;i<110;i++){
  const ang=(side<0? -62: -118)+(R()-.5)*38, sp=1900+R()*1500;           // degrees from +x, up is negative y
  P.push({x:side<0?-20:1100,y:1500+R()*120,vx:Math.cos(ang*Math.PI/180)*sp,vy:Math.sin(ang*Math.PI/180)*sp,
    c:COL[(R()*COL.length)|0],w:16+R()*20,h:9+R()*12,kind:R()<.18?'circle':(R()<.25?'star':'rect'),
    rot:R()*6.28,vr:(R()-.5)*16,flip:R()*6.28,vf:6+R()*10,delay:R()*.12});
}
const ctx=document.getElementById('c').getContext('2d');
function star(r){ctx.beginPath();for(let k=0;k<10;k++){const a=k*Math.PI/5-Math.PI/2,rr=k%2?r*.45:r;ctx.lineTo(Math.cos(a)*rr,Math.sin(a)*rr);}ctx.closePath();ctx.fill();}
window.draw=t=>{ctx.clearRect(0,0,1080,1920);
  for(const p of P){const tt=Math.max(0,t-p.delay); if(t<p.delay)continue;
    const drag=2.2, k=(1-Math.exp(-drag*tt))/drag;                     // air drag, then gravity takes over
    const x=p.x+p.vx*k, y=p.y+p.vy*k+0.5*1700*tt*tt*0.55;
    const fade=Math.min(1,Math.max(0,(${secs}-t)/0.35));
    ctx.save();ctx.globalAlpha=fade;ctx.translate(x,y);ctx.rotate(p.rot+p.vr*tt);ctx.scale(Math.cos(p.flip+p.vf*tt),1);
    ctx.fillStyle=p.c; if(p.kind==='circle'){ctx.beginPath();ctx.arc(0,0,p.h*.75,0,6.28);ctx.fill();}
    else if(p.kind==='star'){star(p.w*.75);} else ctx.fillRect(-p.w/2,-p.h/2,p.w,p.h);
    ctx.restore();}
};
</script></body></html>`;

(async () => {
  const { chromium } = require('playwright');
  fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.setContent(page, { waitUntil: 'load' });
  const n = Math.round(fps * secs);
  for (let i = 0; i < n; i++) {
    await p.evaluate(t => window.draw(t), i / fps);
    await p.locator('#c').screenshot({ path: path.join(outDir, 'c_' + String(i).padStart(3, '0') + '.png'), omitBackground: true });
  }
  await b.close();
  console.log('confetti ->', outDir, n, 'frames');
})().catch(e => { console.error('confetti failed:', e.message); process.exit(1); });
