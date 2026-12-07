/* Gerald the Turkey: an animated, time-pure character rig for yt-video pages.
 *
 *   const g = Gerald.create(K.$('world'));          // any positioned HTML element (e.g. a scene section)
 *   g.draw(t, { x: 540, y: 1450, size: 900, action: 'walk', mood: 'happy', t0: K.cue('beat', 'walks') });
 *
 * x, y   = where his FEET stand, in page pixels.   size = his height in pixels (900 = about half the frame).
 * facing = 1 (looks right) or -1 (looks left).     t0   = when the action starts (most actions loop from there).
 * action = idle | walk | run | jump | flap | panic | dance | fall | proud | shiver | wave | point | sleep | sheepish | spin | celebrate
 * mood   = worried (default) | happy | shock | proud | sad | angry | sleepy
 * talk   = true: beak moves with the narration words.   look = [dx, dy] pupils (-1..1).
 * fx     = extra effects: any of 'sweat', 'lines', 'stars', 'hearts', 'zzz', 'dust', 'sparkle' (actions add their own).
 *
 * Everything is computed from t alone (no timers, no Math.random): any frame renders correctly on its own.
 * Helpers: Gerald.move(t, [[t0, x0], [t1, x1], ...]) eased path; Gerald.hop(t, t0, t1, height) arc offset.
 */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const INK = '#3A1E0E';
  const el = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; };
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const ease = x => (x = clamp(x), x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
  const eo = x => 1 - Math.pow(1 - clamp(x), 3);
  const TAU = Math.PI * 2;
  const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const f2 = n => n.toFixed(2);

  function words() {
    const tl = window.TIMELINE || (window.K && window.K.TL);
    if (!tl || !tl.scenes) return [];
    const out = [];
    for (const sc of tl.scenes) for (const w of (sc.words || [])) out.push([w.s, w.e]);
    return out;
  }

  let UID = 0;
  function create(parent, opts = {}) {
    const uid = 'gk' + (++UID);
    const root = el('svg', { viewBox: '-300 -300 1000 1060', width: 1000, height: 1060, 'data-safe-ignore': '' });
    root.style.cssText = 'position:absolute;left:0;top:0;overflow:visible;pointer-events:none;transform-origin:500px 740px;';
    root.classList.add('gerald-rig');   // layout_check.cjs finds Gerald by this class
    parent.appendChild(root);
    const shadow = el('ellipse', { cx: 200, cy: 438, rx: 110, ry: 16, fill: 'rgba(0,0,0,.22)' }, root);
    const fxBack = el('g', {}, root);
    const bounce = el('g', {}, root);          // squash / stretch around the feet
    const lean = el('g', {}, bounce);          // whole-body tilt
    // tail feathers fan
    const tail = el('g', { stroke: INK, 'stroke-width': 7, 'stroke-linejoin': 'round' }, lean);
    const feathers = [-60, -30, 0, 30, 60].map((a, i) => el('ellipse', { cx: 200, cy: 190, rx: 60, ry: 150, fill: i % 2 ? '#F5A524' : '#E8542B' }, tail));
    // legs (pivot at the hips)
    const legs = [[170, -1], [230, 1]].map(([hx, s]) => {
      const g = el('g', {}, lean);
      el('path', { d: `M${hx} 370 L${hx} 425 M${hx} 425 L${hx - 17} 432 M${hx} 425 L${hx + 7} 436`, stroke: '#F2A900', 'stroke-width': 11, 'stroke-linecap': 'round', fill: 'none' }, g);
      return { g, hx };
    });
    // body
    const body = el('g', {}, lean);
    el('ellipse', { cx: 200, cy: 300, rx: 105, ry: 95, fill: '#8B4A23', stroke: INK, 'stroke-width': 8 }, body);
    el('ellipse', { cx: 200, cy: 320, rx: 60, ry: 55, fill: '#B8693A' }, body);
    // wings (pivot at the shoulders)
    const wingL = el('g', {}, lean), wingR = el('g', {}, lean);
    el('path', { d: 'M100 290 C70 320 85 365 125 360 C120 335 118 310 100 290 Z', fill: '#6E3818', stroke: INK, 'stroke-width': 7, 'stroke-linejoin': 'round' }, wingL);
    el('path', { d: 'M300 290 C330 320 315 365 275 360 C280 335 282 310 300 290 Z', fill: '#6E3818', stroke: INK, 'stroke-width': 7, 'stroke-linejoin': 'round' }, wingR);
    // bow tie
    const bow = el('g', {}, lean);
    el('path', { d: 'M178 262 L200 272 L178 284 Z M222 262 L200 272 L222 284 Z', fill: '#2BB673', stroke: INK, 'stroke-width': 5, 'stroke-linejoin': 'round' }, bow);
    el('circle', { cx: 200, cy: 273, r: 7, fill: '#2BB673', stroke: INK, 'stroke-width': 4 }, bow);
    // head (pivot at the neck)
    const head = el('g', {}, lean);
    el('circle', { cx: 200, cy: 185, r: 70, fill: '#9C5A2E', stroke: INK, 'stroke-width': 8 }, head);
    const eyes = [176, 224].map(cx => {
      const g = el('g', {}, head);
      const white = el('ellipse', { cx, cy: 172, rx: 20, ry: 24, fill: '#fff', stroke: INK, 'stroke-width': 5 }, g);
      const pupil = el('circle', { cx: cx + 4, cy: 176, r: 10, fill: '#1A0E08' }, g);
      const glint = el('circle', { cx: cx + 7, cy: 172, r: 3.5, fill: '#fff' }, g);
      const cid = uid + 'e' + cx, clip = el('clipPath', { id: cid }, g);
      const clipE = el('ellipse', { cx, cy: 172, rx: 20, ry: 24 }, clip);
      const lid = el('rect', { x: cx - 30, y: 140, width: 60, height: 0, fill: '#9C5A2E', 'clip-path': `url(#${cid})` }, g);
      const lidLine = el('path', { stroke: INK, 'stroke-width': 4, 'stroke-linecap': 'round', fill: 'none' }, g);
      g.appendChild(white.cloneNode()); g.lastChild.setAttribute('fill', 'none'); const rim = g.lastChild;
      return { cx, white, pupil, glint, lid, lidLine, clipE, rim };
    });
    const browL = el('path', { stroke: INK, 'stroke-width': 7, 'stroke-linecap': 'round', fill: 'none' }, head);
    const browR = el('path', { stroke: INK, 'stroke-width': 7, 'stroke-linecap': 'round', fill: 'none' }, head);
    const beakLow = el('path', { d: 'M190 206 L210 206 L200 222 Z', fill: '#D98E00', stroke: INK, 'stroke-width': 5, 'stroke-linejoin': 'round' }, head);
    const mouth = el('ellipse', { cx: 200, cy: 207, rx: 9, ry: 0, fill: '#5A1408' }, head);
    const beakTop = el('path', { d: 'M186 198 L214 198 L200 212 Z', fill: '#F2A900', stroke: INK, 'stroke-width': 5, 'stroke-linejoin': 'round' }, head);
    const wattle = el('path', { d: 'M206 210 C222 222 222 250 208 256 C198 240 200 224 206 210 Z', fill: '#E0312B', stroke: INK, 'stroke-width': 5 }, head);
    const fxFront = el('g', {}, root);
    const W = words();

    const BROWS = { // [left, right] as [x1,y1,x2,y2]
      worried: [[158, 152, 190, 138], [242, 152, 210, 138]],
      happy:   [[160, 140, 190, 134], [240, 140, 210, 134]],
      shock:   [[158, 122, 190, 116], [242, 122, 210, 116]],
      proud:   [[160, 146, 192, 146], [240, 146, 208, 146]],
      sad:     [[158, 140, 190, 152], [242, 140, 210, 152]],
      angry:   [[160, 136, 192, 152], [240, 136, 208, 152]],
      sleepy:  [[160, 150, 190, 150], [240, 150, 210, 150]],
    };

    function fxDraw(group, list, lt, size) {
      // effects in Gerald's local coordinates; rebuilt each frame (a handful of shapes)
      while (group.firstChild) group.removeChild(group.firstChild);
      for (const f of list) {
        if (f === 'sweat') for (let i = 0; i < 3; i++) {
          const p = ((lt * 1.6 + i / 3) % 1);
          const x = 120 + i * 85 + (i === 1 ? 40 : 0), y = 110 + p * 120;
          el('path', { d: `M${x} ${y} q-11 18 0 24 q11 -6 0 -24z`, fill: '#7FD3FF', stroke: INK, 'stroke-width': 3, opacity: f2(1 - p) }, group);
        }
        if (f === 'lines') for (let i = 0; i < 4; i++) {
          const p = (lt * 3 + i * .25) % 1;
          el('path', { d: `M${-20 - p * 120} ${200 + i * 50} h${-90 + p * 40}`, stroke: INK, 'stroke-width': 8, 'stroke-linecap': 'round', opacity: f2(1 - p) }, group);
        }
        if (f === 'stars') for (let i = 0; i < 4; i++) {
          const a = lt * 4 + i * TAU / 4, x = 200 + Math.cos(a) * 95, y = 92 + Math.sin(a) * 22;
          el('path', { d: star(x, y, 16, 7), fill: '#FFD23F', stroke: INK, 'stroke-width': 3 }, group);
        }
        if (f === 'hearts' || f === 'sparkle') for (let i = 0; i < 5; i++) {
          const p = (lt * .7 + i / 5) % 1, x = 60 + hash(i) * 280 + Math.sin(p * 9 + i) * 15, y = 120 - p * 260;
          const o = f2(Math.sin(p * Math.PI));
          if (f === 'hearts') el('path', { d: `M${x} ${y + 8} c-18 -14 -18 -32 0 -24 c18 -8 18 10 0 24z`, fill: '#FF5C8A', stroke: INK, 'stroke-width': 3, opacity: o }, group);
          else el('path', { d: star(x, y, 15, 5), fill: '#FFF3A0', opacity: o }, group);
        }
        if (f === 'zzz') for (let i = 0; i < 3; i++) {
          const p = (lt * .5 + i / 3) % 1;
          const zx = 300 + p * 90, zy = 110 - p * 140, z = 18 + p * 18;   // a drawn Z (no font needed)
          el('path', { d: `M${f2(zx)} ${f2(zy)} h${f2(z)} l${f2(-z)} ${f2(z)} h${f2(z)}`, stroke: INK, 'stroke-width': 6, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', fill: 'none', opacity: f2(Math.sin(p * Math.PI)) }, group);
        }
        if (f === 'dust') for (let i = 0; i < 5; i++) {
          const p = (lt * 1.4 + i / 5) % 1;
          el('circle', { cx: 200 + (i - 2) * 55 * (0.6 + p), cy: 430 - p * 30, r: 12 + p * 26, fill: '#E9DCC7', opacity: f2((1 - p) * .9) }, group);
        }
      }
      function star(x, y, R, r) { let d = ''; for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, q = k % 2 ? r : R; d += (k ? 'L' : 'M') + f2(x + Math.cos(a) * q) + ' ' + f2(y + Math.sin(a) * q); } return d + 'Z'; }
    }

    function draw(t, o = {}) {
      const x = o.x ?? 540, y = o.y ?? 1450, size = o.size ?? 820, facing = o.facing ?? 1;
      const action = o.action || 'idle', t0 = o.t0 ?? 0, lt = Math.max(0, t - t0);
      let mood = o.mood || ({ panic: 'shock', fall: 'shock', proud: 'proud', celebrate: 'happy', dance: 'happy', sleep: 'sleepy', sheepish: 'sad', wave: 'happy', shiver: 'worried' }[action]) || 'worried';
      const fx = new Set(o.fx || []);
      // pose values
      let bx = 0, by = 0, sx = 1, sy = 1, rot = 0, headRot = 0, headY = 0, wl = 0, wr = 0, tailSpread = 1, tailRot = 0, legA = [0, 0], spin = 1;
      const breathe = Math.sin(t * 2.4);
      sy += breathe * .012; sx -= breathe * .008; tailRot = Math.sin(t * 1.3) * 3; headRot = Math.sin(t * .9) * 3;
      switch (action) {
        case 'walk': case 'run': {
          const sp = action === 'run' ? 9 : 5.5, ph = lt * sp;
          legA = [Math.sin(ph) * (action === 'run' ? 38 : 26), -Math.sin(ph) * (action === 'run' ? 38 : 26)];
          by = -Math.abs(Math.sin(ph)) * (action === 'run' ? 26 : 14);
          rot = action === 'run' ? 10 : Math.sin(ph) * 3;
          wl = Math.sin(ph) * 14; wr = -Math.sin(ph) * 14;
          headRot += Math.sin(ph * 2) * 4; tailRot += Math.sin(ph) * 6;
          if (action === 'run') { fx.add('lines'); fx.add('dust'); wl = -25 + Math.sin(ph * 2) * 20; wr = 25 - Math.sin(ph * 2) * 20; }
          break;
        }
        case 'jump': case 'celebrate': {
          const per = action === 'celebrate' ? .9 : 1.3, p = (lt % per) / per;
          if (p < .2) { const q = p / .2; sy -= .18 * Math.sin(q * Math.PI / 2); sx += .14 * Math.sin(q * Math.PI / 2); }
          else if (p < .8) { const q = (p - .2) / .6; by = -Math.sin(q * Math.PI) * 260; sy += .12 * (1 - Math.abs(q - .5) * 2) ; sx -= .08 * (1 - Math.abs(q - .5) * 2); legA = [-20, 20]; wl = -50; wr = 50; }
          else { const q = (p - .8) / .2; sy -= .14 * Math.sin(q * Math.PI); sx += .1 * Math.sin(q * Math.PI); }
          if (action === 'celebrate') { fx.add('sparkle'); tailSpread = 1.25; }
          break;
        }
        case 'flap': {
          const f = Math.sin(lt * 26); wl = -35 + f * 40; wr = 35 - f * 40; by = -60 - Math.sin(lt * 3) * 25; legA = [10, -10]; tailSpread = 1.15; break;
        }
        case 'panic': {
          const j = Math.sin(lt * 47) * 7; bx = j; rot = Math.sin(lt * 31) * 5; const f = Math.sin(lt * 30);
          wl = -70 + f * 35; wr = 70 - f * 35; tailSpread = 1.3; headRot = Math.sin(lt * 23) * 6; by = -Math.abs(Math.sin(lt * 9)) * 30;
          legA = [Math.sin(lt * 20) * 25, -Math.sin(lt * 20) * 25]; fx.add('sweat'); break;
        }
        case 'shiver': { bx = Math.sin(lt * 70) * 5; sx -= .05; sy -= .03; wl = 10; wr = -10; tailSpread = .7; fx.add('sweat'); break; }
        case 'dance': {
          const b = lt * 5.2; rot = Math.sin(b) * 12; bx = Math.sin(b) * 30; by = -Math.abs(Math.cos(b)) * 40;
          wl = -60 + Math.sin(b * 2) * 45; wr = 60 + Math.sin(b * 2) * 45; headRot = -Math.sin(b) * 12; tailRot = Math.sin(b) * 15; legA = [Math.sin(b) * 25, Math.sin(b) * 25];
          fx.add('hearts'); break;
        }
        case 'fall': {
          const p = eo(lt / .45); rot = -95 * p; by = 0; sy -= .1 * Math.sin(clamp(lt / .45) * Math.PI); legA = [30 * p, 45 * p]; wl = -40 * p; wr = 60 * p;
          if (lt > .4) fx.add('stars'); tailSpread = .8; break;
        }
        case 'proud': { sx += .08; sy += .04; tailSpread = 1.35; headRot = -8; headY = -10; wl = 25; wr = -25; fx.add('sparkle'); break; }
        case 'wave': { wr = -175 + Math.sin(lt * 10) * 25; headRot += 5; break; }
        case 'point': { wr = -95; headRot = 6; break; }
        case 'sleep': { sy -= .05; headRot = 14 + Math.sin(t * 1.2) * 3; headY = 10; tailSpread = .75; fx.add('zzz'); break; }
        case 'sheepish': { headRot = 12; headY = 8; wl = 30 + Math.sin(lt * 6) * 8; wr = -60 + Math.sin(lt * 8) * 15; tailSpread = .8; break; }
        case 'spin': { spin = Math.cos(lt * 9); by = -Math.abs(Math.sin(lt * 4.5)) * 60; wl = -60; wr = 60; fx.add('lines'); break; }
      }
      // shock pop: brief stretch when a shock action starts
      if (mood === 'shock' && lt < .35) { const k = Math.sin(clamp(lt / .35) * Math.PI); sy += .15 * k; sx -= .08 * k; by -= 40 * k; }

      const s = size / 440;
      root.style.transform = `translate(${f2(x - 500)}px, ${f2(y - 740)}px) scale(${f2(s * facing * spin)}, ${f2(s)})`;
      root.style.opacity = o.opacity ?? 1;
      shadow.setAttribute('rx', f2(110 * (1 - Math.min(.5, -by / 600))));
      bounce.setAttribute('transform', `translate(${f2(bx)} ${f2(by)}) translate(200 436) scale(${f2(sx)} ${f2(sy)}) translate(-200 -436)`);
      lean.setAttribute('transform', `rotate(${f2(rot)} 200 436)`);
      feathers.forEach((fe, i) => fe.setAttribute('transform', `rotate(${f2((-60 + i * 30) * tailSpread + tailRot)} 200 260)`));
      legs.forEach((L, i) => L.g.setAttribute('transform', `rotate(${f2(legA[i])} ${L.hx} 370)`));
      wingL.setAttribute('transform', `rotate(${f2(wl)} 104 292)`);
      wingR.setAttribute('transform', `rotate(${f2(wr)} 296 292)`);
      head.setAttribute('transform', `translate(0 ${f2(headY)}) rotate(${f2(headRot)} 200 250)`);
      // face
      const big = mood === 'shock' ? 1.25 : 1;
      const blinkP = (t + 1.7 * (o.seed || 0)) % 3.3, blink = blinkP < .14 ? Math.sin(blinkP / .14 * Math.PI) : 0;
      const lidBase = mood === 'sleepy' || action === 'sleep' ? 1 : mood === 'proud' ? .35 : mood === 'angry' ? .25 : 0;
      const lk = o.look || [Math.sin(t * .7) * .3, 0];
      eyes.forEach(E => {
        for (const e of [E.white, E.clipE, E.rim]) { e.setAttribute('rx', f2(20 * big)); e.setAttribute('ry', f2(24 * big)); }
        const pr = mood === 'shock' ? 6.5 : 10;
        E.pupil.setAttribute('r', pr); E.pupil.setAttribute('cx', f2(E.cx + lk[0] * 8)); E.pupil.setAttribute('cy', f2(176 + lk[1] * 8));
        E.glint.setAttribute('cx', f2(E.cx + 3 + lk[0] * 8)); E.glint.setAttribute('cy', f2(172 + lk[1] * 8));
        const lid = clamp(Math.max(lidBase, blink));
        const top = 172 - 24 * big, ly = top + lid * 48 * big;
        E.lid.setAttribute('y', f2(top - 6)); E.lid.setAttribute('height', f2(Math.max(0, ly - top + 6)));
        E.lidLine.setAttribute('d', lid > .05 ? `M${f2(E.cx - 19 * big)} ${f2(Math.min(ly, 172 + 23 * big))} Q${E.cx} ${f2(Math.min(ly, 172 + 23 * big) + 4)} ${f2(E.cx + 19 * big)} ${f2(Math.min(ly, 172 + 23 * big))}` : '');
      });
      const br = BROWS[mood] || BROWS.worried, wig = mood === 'shock' ? Math.sin(t * 20) * 2 : 0;
      browL.setAttribute('d', `M${br[0][0]} ${br[0][1] + wig} L${br[0][2]} ${br[0][3] + wig}`);
      browR.setAttribute('d', `M${br[1][0]} ${br[1][1] + wig} L${br[1][2]} ${br[1][3] + wig}`);
      // beak: open with narration words when talking, wide when shocked
      let open = mood === 'shock' ? .9 : 0;
      if (o.talk) for (const [ws, we] of W) if (t >= ws && t <= we) { open = Math.max(open, .35 + .65 * Math.sin(clamp((t - ws) / Math.max(.08, we - ws)) * Math.PI)); break; }
      if (typeof o.talk === 'number') open = Math.max(open, o.talk);
      beakLow.setAttribute('transform', `translate(0 ${f2(open * 16)})`);
      mouth.setAttribute('ry', f2(open * 10)); mouth.setAttribute('cy', f2(207 + open * 7));
      wattle.setAttribute('transform', `rotate(${f2(Math.sin(t * 6) * 4 + (open * 6))} 206 212)`);
      fxDraw(fxFront, [...fx].filter(f => f !== 'dust'), lt, size);
      fxDraw(fxBack, fx.has('dust') ? ['dust'] : [], lt, size);
    }
    return { draw, el: root };
  }

  // eased path through [[t, x], ...] (hold before first / after last)
  function move(t, keys) {
    if (t <= keys[0][0]) return keys[0][1];
    for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [ta, a] = keys[i - 1], [tb, b] = keys[i]; return a + (b - a) * ease((t - ta) / (tb - ta)); }
    return keys[keys.length - 1][1];
  }
  // vertical offset of a hop between t0 and t1 (negative = up)
  const hop = (t, t0, t1, h = 200) => (t < t0 || t > t1) ? 0 : -Math.sin((t - t0) / (t1 - t0) * Math.PI) * h;

  window.Gerald = { create, move, hop };
})();
