/* Gerald the Turkey in real 3D (three.js, rendered on the CPU - free, no GPU needed).
 * Same commands as gerald-kit.js, so a page can swap the 2D rig for this one:
 *
 *   <script src="three.min.js"></script><script src="gerald3d-kit.js"></script>
 *   const g = Gerald3D.create(K.$('sc-hook'));          // any positioned HTML element
 *   g.draw(t, { x: 540, y: 1450, size: 900, action: 'walk', mood: 'happy', t0: K.cue('hook', 'walks'), talk: true });
 *
 * x, y = where his FEET stand (page px). size = his height in px. facing = 1 (turned right) or -1 (left).
 * turn = extra turn in degrees (e.g. 160 = seen from behind). action/mood/fx/talk/look exactly as gerald-kit.js:
 * action = idle | walk | run | jump | flap | panic | dance | fall | proud | shiver | wave | point | sleep | sheepish | spin | celebrate
 * mood   = worried | happy | shock | proud | sad | angry | sleepy
 * fx     = any of 'sweat', 'stars', 'hearts', 'sparkle', 'zzz', 'dust', 'lines'
 * Gerald3D.move / Gerald3D.hop are the same helpers as Gerald.move / Gerald.hop.
 *
 * Everything is computed from t alone, so any frame renders correctly on its own (seek-safe).
 * All Geralds share one hidden WebGL renderer and are copied into their own 2D canvas.
 */
(function () {
  const T = window.THREE;
  if (!T) throw new Error('gerald3d-kit.js needs three.min.js loaded first');
  const PX = 1100;                               // internal render size (square)
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const sm = x => (x = clamp(x), x * x * (3 - 2 * x));
  const eo = x => 1 - Math.pow(1 - clamp(x), 3);
  const TAU = Math.PI * 2;
  const lin = c => new T.Color(c).convertSRGBToLinear();
  const hash = n => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

  // ---------- shared renderer, scene, camera ----------
  const glc = document.createElement('canvas'); glc.width = glc.height = PX;
  const R = new T.WebGLRenderer({ canvas: glc, antialias: true, alpha: true, preserveDrawingBuffer: true });
  R.setPixelRatio(1); R.setSize(PX, PX, false); R.setClearColor(0x000000, 0);
  R.outputEncoding = T.sRGBEncoding; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFSoftShadowMap;
  const scene = new T.Scene();
  const cam = new T.PerspectiveCamera(30, 1, .1, 100);
  cam.position.set(0, 2.3, 7.6); cam.lookAt(0, 1.45, 0); cam.updateMatrixWorld();
  scene.add(new T.HemisphereLight(0xffffff, 0x8a7a99, .75));
  const sun = new T.DirectionalLight(0xfff3e0, 1.25); sun.position.set(3, 8, 6); sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024); Object.assign(sun.shadow.camera, { left: -3, right: 3, top: 4, bottom: -2, near: 1, far: 20 });
  sun.shadow.radius = 4; scene.add(sun);
  const rim = new T.DirectionalLight(0xffd6f0, .8); rim.position.set(-4, 3, -5); scene.add(rim);
  const floor = new T.Mesh(new T.PlaneGeometry(8, 8), new T.ShadowMaterial({ opacity: .28 }));
  floor.rotation.x = -Math.PI / 2; floor.receiveShadow = true; scene.add(floor);

  // where his feet (y=0) and the top of his fan land on the square canvas, as fractions
  const prj = y => { const v = new T.Vector3(0, y, 0).project(cam); return (1 - v.y) / 2; };
  const FEET = prj(0), TOP = prj(3.0), SPAN = FEET - TOP;

  // ---------- Gerald model ----------
  const M = (c, o = {}) => new T.MeshStandardMaterial(Object.assign({ roughness: .5, metalness: .02 }, o, { color: lin(c) }));
  const mesh = (geo, mat, p) => { const m = new T.Mesh(geo, mat); m.castShadow = true; m.receiveShadow = true; p.add(m); return m; };
  const sph = (r, mat, x, y, z, p, s = 36) => { const m = mesh(new T.SphereGeometry(r, s, Math.max(8, s * .75 | 0)), mat, p); m.position.set(x, y, z); return m; };

  const G = new T.Group(); scene.add(G);
  const body = new T.Group(); G.add(body);
  const brown = M(0x7A4A2A), dark = M(0x5E361E), gold = M(0xF2B233, { roughness: .4 });
  const torso = sph(.75, brown, 0, 1.25, 0, body); torso.scale.set(1, 1.1, .9);
  const belly = sph(.5, M(0xC07A48), 0, 1.15, .35, body); belly.scale.set(1, 1.1, .5);
  const fan = new T.Group(); fan.position.set(0, 1.4, -.45); body.add(fan);
  [0xC8372D, 0xE08A1E, 0xF2B233, 0xE08A1E, 0xC8372D, 0xF2B233, 0xC8372D].forEach((c, i) => {
    const f = sph(.45, M(c), 0, 0, 0, fan, 24); f.scale.set(.55, 1.7, .22);
    const an = (-90 + i * 30) * Math.PI / 180; f.position.set(Math.sin(an) * 1.05, Math.cos(an) * .85, -(i % 2) * .05); f.rotation.z = -an;
  });
  const head = new T.Group(); head.position.set(0, 2.2, .15); body.add(head);
  sph(.44, M(0x8A5634), 0, 0, 0, head);
  const eyes = [], pupils = [], brows = [];
  for (const s of [-1, 1]) {
    const e = new T.Group(); e.position.set(s * .17, .08, .33); head.add(e);
    sph(.15, M(0xffffff, { roughness: .2 }), 0, 0, 0, e, 24);
    const pu = new T.Group(); e.add(pu);
    sph(.075, M(0x111111, { roughness: .2 }), 0, 0, .1, pu, 16); sph(.025, M(0xffffff), .03, .03, .17, pu, 8);
    eyes.push(e); pupils.push(pu);
    const b = mesh(new T.BoxGeometry(.22, .05, .05), M(0x3A1E0E), head); b.position.set(s * .17, .3, .38); brows.push(b);
  }
  const beakTop = mesh(new T.ConeGeometry(.1, .25, 16), gold, head); beakTop.rotation.x = Math.PI / 2; beakTop.position.set(0, -.04, .47);
  const jaw = new T.Group(); jaw.position.set(0, -.08, .4); head.add(jaw);
  const beakLow = mesh(new T.ConeGeometry(.07, .18, 16), M(0xD9961E), jaw); beakLow.rotation.x = Math.PI / 2; beakLow.position.set(0, -.01, .06);
  const wattle = sph(.075, M(0xE03A3A), .04, -.27, .37, head, 12); wattle.scale.set(.8, 1.8, .8);
  const bow = M(0x23C26A, { roughness: .35 });
  for (const s of [-1, 1]) { const c = mesh(new T.ConeGeometry(.13, .26, 16), bow, body); c.rotation.z = s * Math.PI / 2; c.position.set(s * .14, 1.72, .66); }
  sph(.065, M(0x1B8B52), 0, 1.72, .7, body, 12);
  const wings = [];
  for (const s of [-1, 1]) { const w = new T.Group(); w.position.set(s * .72, 1.5, .05); body.add(w); const wm = sph(.3, dark, 0, -.3, 0, w, 20); wm.scale.set(.45, 1.2, .8); wings.push(w); }
  const legs = [];
  for (const s of [-1, 1]) {
    const l = new T.Group(); l.position.set(s * .25, .5, 0); G.add(l);
    const sh = mesh(new T.CylinderGeometry(.045, .045, .5, 10), gold, l); sh.position.y = -.25;
    const ft = mesh(new T.BoxGeometry(.26, .05, .32), gold, l); ft.position.set(0, -.48, .1); legs.push(l);
  }
  // effect particles (re-placed every frame)
  const FX = new T.Group(); scene.add(FX);
  const pool = (n, geo, mat) => Array.from({ length: n }, () => { const m = new T.Mesh(geo, mat); m.visible = false; FX.add(m); return m; });
  const starGeo = (() => { const s = new T.Shape(); for (let k = 0; k < 10; k++) { const a = k * Math.PI / 5 - Math.PI / 2, r = k % 2 ? .045 : .11; k ? s.lineTo(Math.cos(a) * r, Math.sin(a) * r) : s.moveTo(Math.cos(a) * r, Math.sin(a) * r); } return new T.ExtrudeGeometry(s, { depth: .03, bevelEnabled: false }); })();
  const P = {
    stars: pool(5, starGeo, M(0xFFE14D, { emissive: lin(0xFFB01F), emissiveIntensity: .5 })),
    sparkle: pool(8, new T.OctahedronGeometry(.07), M(0xFFFFFF, { emissive: lin(0xFFF2A0), emissiveIntensity: .9 })),
    sweat: pool(3, new T.SphereGeometry(.06, 12, 10), M(0x6EC8FF, { roughness: .1 })),
    hearts: pool(4, new T.SphereGeometry(.08, 12, 10), M(0xFF3D7F, { emissive: lin(0xFF3D7F), emissiveIntensity: .3 })),
    dust: pool(6, new T.SphereGeometry(.12, 10, 8), M(0xE8DCCB, { transparent: true, opacity: .8 })),
    zzz: pool(3, new T.TorusGeometry(.07, .025, 8, 16), M(0x7C4DFF)),
  };

  // ---------- narration (beak moves with the words) ----------
  let WORDS = null;
  function words() {
    if (WORDS) return WORDS;
    const tl = window.TIMELINE || (window.K && window.K.TL);
    if (!tl || !tl.scenes) return [];
    WORDS = [];
    for (const sc of tl.scenes) for (const w of (sc.words || [])) WORDS.push([w.s, w.e]);
    return WORDS;
  }
  function talking(t) {
    for (const [s, e] of words()) if (t >= s && t <= e) return Math.abs(Math.sin((t - s) * 17)) * .9 + .1;
    return 0;
  }

  // ---------- pose ----------
  function pose(t, o) {
    const a = o.action || 'idle', lt = Math.max(0, t - (o.t0 || 0)), mood = o.mood || 'worried';
    const facing = o.facing === -1 ? -1 : 1;
    // reset
    G.position.set(0, 0, 0); G.rotation.set(0, facing * .45 + (o.turn || 0) * Math.PI / 180, 0);
    body.position.set(0, 0, 0); body.rotation.set(0, 0, 0); body.scale.set(1, 1, 1);
    head.rotation.set(0, 0, 0); fan.rotation.set(0, 0, 0); fan.scale.setScalar(1);
    wings[0].rotation.set(0, 0, .12); wings[1].rotation.set(0, 0, -.12);
    legs.forEach(l => l.rotation.set(0, 0, 0));
    const breathe = 1 + Math.sin(t * 2.4) * .02; body.scale.set(1 / Math.sqrt(breathe), breathe, 1 / Math.sqrt(breathe));
    fan.rotation.z = Math.sin(t * 1.7) * .05;
    const flap = (sp, amp, base = .2) => { const v = base + Math.abs(Math.sin(lt * sp)) * amp; wings[0].rotation.z = v; wings[1].rotation.z = -v; };
    const stride = (sp, amp) => { const s = Math.sin(lt * sp); legs[0].rotation.x = s * amp; legs[1].rotation.x = -s * amp; G.position.y = Math.abs(Math.cos(lt * sp)) * amp * .25; body.rotation.z = s * .06; };
    switch (a) {
      case 'walk': stride(7, .5); flap(7, .15); head.rotation.x = Math.sin(lt * 14) * .05; break;
      case 'run': stride(13, .8); flap(13, .5); body.rotation.x = .22; fan.rotation.x = -.2; break;
      case 'jump': case 'celebrate': {
        const ph = (lt % .7) / .7, up = Math.sin(ph * Math.PI);
        G.position.y = up * (a === 'jump' ? .9 : .6);
        const sq = ph < .12 || ph > .88 ? .85 : 1.08; body.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq));
        flap(a === 'celebrate' ? 14 : 9, a === 'celebrate' ? 1.0 : .6, a === 'celebrate' ? 1.4 : .3);
        legs.forEach((l, i) => l.rotation.x = up * (i ? -.4 : .4));
        if (a === 'celebrate') { G.rotation.y += Math.sin(lt * 3) * .35; fan.scale.setScalar(1.12); }
        break;
      }
      case 'flap': flap(18, 1.1, .5); G.position.y = .25 + Math.sin(lt * 9) * .12; break;
      case 'panic': {
        flap(24, 1.2, .6); body.rotation.z = Math.sin(lt * 31) * .09; G.position.x = Math.sin(lt * 23) * .06;
        stride(16, .35); fan.scale.setScalar(1.15 + Math.sin(lt * 20) * .04); head.rotation.y = Math.sin(lt * 9) * .35; break;
      }
      case 'dance': body.rotation.z = Math.sin(lt * 6) * .22; G.rotation.y += Math.sin(lt * 3) * .5; flap(6, .9, .6);
        legs.forEach((l, i) => l.rotation.z = Math.max(0, Math.sin(lt * 6 + i * Math.PI)) * .4); G.position.y = Math.abs(Math.sin(lt * 6)) * .15; break;
      case 'fall': { const k = eo(lt / .45); body.rotation.x = -k * 1.35; body.position.z = -k * .6; body.position.y = -k * .35; flap(20, .9 * (1 - sm(lt / 1.2)) + .2, .9); break; }
      case 'proud': body.scale.multiplyScalar(1.05); head.rotation.x = -.25; fan.scale.setScalar(1.25 + Math.sin(lt * 2) * .03); wings[0].rotation.z = .05; wings[1].rotation.z = -.05; break;
      case 'shiver': G.position.x = Math.sin(lt * 70) * .025; body.rotation.z = Math.sin(lt * 53) * .03; wings[0].rotation.z = -.15; wings[1].rotation.z = .15; fan.scale.setScalar(.85); break;
      case 'wave': wings[1].rotation.z = -2.3 - Math.sin(lt * 10) * .45; break;
      case 'point': wings[1].rotation.set(0, -.8, -1.55); head.rotation.y = .3; break;
      case 'sleep': body.rotation.z = .12; head.rotation.set(.35, 0, .25); G.position.y = Math.sin(t * 1.6) * .02; break;
      case 'sheepish': head.rotation.set(.3, -.25, .12); body.rotation.z = Math.sin(lt * 2) * .05; wings[0].rotation.z = -.2; wings[1].rotation.z = .2; break;
      case 'spin': G.rotation.y += eo(lt / .8) * TAU * 2; flap(12, .7, .9); G.position.y = Math.sin(clamp(lt / .8) * Math.PI) * .3; break;
      default: head.rotation.x = Math.sin(t * 1.3) * .05; flap(1.5, .06);
    }
    // mood: eyes, brows, beak
    let eyeS = 1, eyeY = 1, bA = 0, bY = .3, jawOpen = 0;
    if (mood === 'shock') { eyeS = 1.35; bY = .36; jawOpen = .5; }
    else if (mood === 'happy') { eyeY = .75; bY = .33; bA = .15; }
    else if (mood === 'proud') { eyeY = .7; bA = -.1; }
    else if (mood === 'sad') { eyeY = .9; bA = .35; bY = .29; head.rotation.x += .2; }
    else if (mood === 'angry') { bA = -.45; bY = .27; }
    else if (mood === 'sleepy') { eyeY = .3; }
    else { bA = .25; }                                  // worried
    if (a === 'sleep') eyeY = .12;
    if (a === 'panic' && mood !== 'happy') eyeS = Math.max(eyeS, 1.3);
    // blink every few seconds
    const bl = (t + .37) % 3.7; if (bl < .12 && eyeY > .2) eyeY *= .15;
    eyes.forEach(e => e.scale.set(eyeS, eyeS * eyeY, eyeS));
    brows.forEach((b, i) => { b.rotation.z = (i ? -1 : 1) * bA; b.position.y = bY + (eyeS - 1) * .15; });
    const look = o.look || [0, 0]; pupils.forEach(p => p.position.set(look[0] * .05, look[1] * .05, 0));
    if (o.talk) jawOpen = Math.max(jawOpen, talking(t) * .55);
    jaw.rotation.x = jawOpen;

    // effects
    for (const k in P) P[k].forEach(m => m.visible = false);
    const fx = new Set(o.fx || []);
    if (a === 'panic') fx.add('sweat');
    if (a === 'celebrate' || a === 'proud') fx.add('sparkle');
    if (a === 'sleep') fx.add('zzz');
    if (a === 'run' || a === 'fall') fx.add('dust');
    const hx = G.position.x, hy = G.position.y + 2.3;
    if (fx.has('stars')) P.stars.forEach((m, i) => { const an = t * 3 + i / 5 * TAU; m.visible = true; m.position.set(hx + Math.cos(an) * .65, hy + .55 + Math.sin(an * 2) * .05, Math.sin(an) * .4); m.rotation.set(0, an, t * 4); });
    if (fx.has('sparkle')) P.sparkle.forEach((m, i) => { const ph = (t * .8 + hash(i)) % 1; m.visible = true; const an = hash(i + 9) * TAU; m.position.set(hx + Math.cos(an) * (1 + ph * .5), .6 + hash(i + 3) * 2.4, Math.sin(an) * .6); m.scale.setScalar(Math.sin(ph * Math.PI) * 1.4 + .01); m.rotation.y = t * 5; });
    if (fx.has('sweat')) P.sweat.forEach((m, i) => { const ph = (t * 1.6 + i / 3) % 1; m.visible = true; m.position.set(hx + (i % 2 ? .5 : -.45) + ph * (i % 2 ? .3 : -.3), hy + .3 - ph * .9, .3); m.scale.set(.8, 1.3, .8); });
    if (fx.has('hearts')) P.hearts.forEach((m, i) => { const ph = (t * .7 + i / 4) % 1; m.visible = true; m.position.set(hx + Math.sin(ph * 6 + i) * .4 + (i - 1.5) * .3, hy + .3 + ph * 1.2, .2); m.scale.setScalar(Math.sin(ph * Math.PI) * 1.3 + .01); });
    if (fx.has('dust')) P.dust.forEach((m, i) => { const ph = (t * 1.5 + i / 6) % 1; m.visible = true; m.position.set(hx - .5 - ph * .8 * (i % 2 ? 1 : .6), .1 + ph * .25, (i - 3) * .12); m.scale.setScalar(.4 + ph * 1.2); m.material.opacity = .8 * (1 - ph); });
    if (fx.has('zzz')) P.zzz.forEach((m, i) => { const ph = (t * .5 + i / 3) % 1; m.visible = true; m.position.set(hx + .5 + ph * .5, hy + .2 + ph * .9, .2); m.scale.setScalar(.6 + ph); });
  }

  // ---------- public ----------
  function create(parent, opts = {}) {
    const c = document.createElement('canvas'); c.width = c.height = PX;
    c.setAttribute('data-safe-ignore', ''); c.classList.add('gerald-rig');   // layout_check.cjs finds Gerald by this class
    c.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;transform-origin:0 0;';
    if (opts.z != null) c.style.zIndex = opts.z;
    parent.appendChild(c);
    const ctx = c.getContext('2d');
    return {
      el: c,
      draw(t, o = {}) {
        const size = o.size || 900, x = o.x == null ? 540 : o.x, y = o.y == null ? 1450 : o.y;
        const S = size / SPAN;                         // css side of the square canvas
        c.style.width = c.style.height = S + 'px';
        c.style.left = (x - S / 2) + 'px'; c.style.top = (y - S * FEET) + 'px';
        c.style.opacity = o.opacity == null ? 1 : o.opacity;
        pose(t, o);
        R.render(scene, cam);
        ctx.clearRect(0, 0, PX, PX); ctx.drawImage(glc, 0, 0);
      },
      hide() { c.style.opacity = 0; },
    };
  }
  const move = (t, pts) => {
    if (t <= pts[0][0]) return pts[0][1];
    for (let i = 1; i < pts.length; i++) if (t <= pts[i][0]) { const [t0, a] = pts[i - 1], [t1, b] = pts[i]; return a + (b - a) * sm((t - t0) / (t1 - t0 || 1)); }
    return pts[pts.length - 1][1];
  };
  const hop = (t, t0, t1, h) => (t < t0 || t > t1) ? 0 : -Math.sin((t - t0) / (t1 - t0) * Math.PI) * h;
  window.Gerald3D = { create, move, hop };
})();
