/* Gerald team meeting room in 3D (three.js r128). Uses globals from meet.html: AG, NAME, D, LANG, speaking, slotTxt, nextSlot.
   M3.init(stageEl) -> true if 3D started.  M3.screen() redraws the wall screen.  M3.labels() redraws name tags. */
window.M3 = (function () {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let T, r, scene, cam, canvas, stage, labelsEl, people = {}, screenTex, screenCanvas, spot, spotTarget, focusId = null;
  const camPos = { x: 0, y: 6.2, z: 10.5 }, look = { x: 0, y: 1.2, z: -1.5 };
  const M = (c, o = {}) => new T.MeshStandardMaterial(Object.assign({ color: c, roughness: .7, metalness: .05 }, o));
  const add = (g, p) => { (p || scene).add(g); return g; };
  function mesh(geo, mat, x, y, z, p) { const m = new T.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; return add(m, p); }
  const box = (w, h, d, mat, x, y, z, p) => mesh(new T.BoxGeometry(w, h, d), mat, x, y, z, p);
  const cyl = (rt, rb, h, mat, x, y, z, p, s = 24) => mesh(new T.CylinderGeometry(rt, rb, h, s), mat, x, y, z, p);
  const sph = (rad, mat, x, y, z, p, s = 20) => mesh(new T.SphereGeometry(rad, s, s * .75 | 0), mat, x, y, z, p);
  const hex = c => parseInt(c.slice(1), 16);
  const istHour = () => +new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Kolkata", hour: "2-digit", hour12: false }).format(new Date());

  function tex(w, h, draw) { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.encoding = T.sRGBEncoding; t.anisotropy = 4; return t; }

  function room() {
    // floor: warm wood planks
    const floorT = tex(512, 512, (x, w, h) => {
      for (let i = 0; i < 8; i++) { x.fillStyle = ["#8A5A3B", "#94643F", "#7E5235", "#9A6A45"][i % 4]; x.fillRect(0, i * 64, w, 64); x.fillStyle = "rgba(0,0,0,.18)"; x.fillRect(0, i * 64, w, 2); x.fillRect(((i * 197) % 400) + 40, i * 64, 2, 64); }
    });
    floorT.wrapS = floorT.wrapT = T.RepeatWrapping; floorT.repeat.set(4, 4);
    const fl = mesh(new T.PlaneGeometry(24, 24), M(0xffffff, { map: floorT, roughness: .55 }), 0, 0, 0); fl.rotation.x = -Math.PI / 2;
    // rug under the table
    const rug = mesh(new T.CircleGeometry(1, 48), M(0x3B2A6B, { roughness: 1 }), 0, .01, -.6); rug.rotation.x = -Math.PI / 2; rug.scale.set(4.4, 6.8, 1);
    // walls
    const wallM = M(0xEDE6F5, { roughness: .9 }), accentM = M(0x2E2459, { roughness: .8 });
    box(24, 7, .2, wallM, 0, 3.5, -8);           // back
    box(24, 3.2, .22, accentM, 0, 1.6, -7.95);    // wainscot band
    box(.2, 7, 24, wallM, -8.5, 3.5, 0);          // left
    box(.2, 7, 24, wallM, 8.5, 3.5, 0);           // right
    // big screen on the back wall
    screenCanvas = document.createElement("canvas"); screenCanvas.width = 1024; screenCanvas.height = 560;
    screenTex = new T.CanvasTexture(screenCanvas); screenTex.encoding = T.sRGBEncoding;
    box(6.6, 3.7, .18, M(0x111318, { roughness: .3, metalness: .4 }), 0, 3.9, -7.8);
    const scr = mesh(new T.PlaneGeometry(6.3, 3.45), new T.MeshBasicMaterial({ map: screenTex, toneMapped: false }), 0, 3.9, -7.69);
    const glow = new T.PointLight(0x8FB6FF, .5, 9); glow.position.set(0, 3.9, -6.5); add(glow);
    // window with a city skyline (day or night by IST hour)
    const hr = istHour(), night = hr < 6 || hr >= 19, dusk = hr >= 17 && hr < 19;
    const skyT = tex(1024, 512, (x, w, h) => {
      const g = x.createLinearGradient(0, 0, 0, h);
      if (night) { g.addColorStop(0, "#0B1030"); g.addColorStop(1, "#2B2A5E"); } else if (dusk) { g.addColorStop(0, "#5B4B9B"); g.addColorStop(1, "#FF9E6B"); } else { g.addColorStop(0, "#6EC6FF"); g.addColorStop(1, "#D6F0FF"); }
      x.fillStyle = g; x.fillRect(0, 0, w, h);
      if (night) for (let i = 0; i < 60; i++) { x.fillStyle = "rgba(255,255,255,.8)"; x.fillRect((i * 173) % w, (i * 97) % (h * .5), 2, 2); }
      else { x.fillStyle = dusk ? "#FFD27A" : "#FFF3B0"; x.beginPath(); x.arc(w * .78, h * .25, 40, 0, 7); x.fill(); }
      for (let b = 0; b < 26; b++) {
        const bw = 30 + (b * 37) % 50, bh = 120 + (b * 71) % 260, bx = (b * 41) % w;
        x.fillStyle = night ? "#161A3A" : dusk ? "#3E3466" : "#6F86A6"; x.fillRect(bx, h - bh, bw, bh);
        for (let wy = h - bh + 10; wy < h - 8; wy += 18) for (let wx = bx + 6; wx < bx + bw - 6; wx += 12)
          if (((wx * 7 + wy * 13 + b) % 5) < (night ? 2 : 1)) { x.fillStyle = night ? "#FFD979" : "rgba(255,255,255,.55)"; x.fillRect(wx, wy, 6, 9); }
      }
    });
    const win = mesh(new T.PlaneGeometry(9, 4.2), new T.MeshBasicMaterial({ map: skyT, toneMapped: false }), -8.38, 3.6, -.5); win.rotation.y = Math.PI / 2;
    const frameM = M(0x2E2459);
    box(.25, .18, 9.3, frameM, -8.33, 1.45, -.5); box(.25, .18, 9.3, frameM, -8.33, 5.75, -.5);
    for (const z of [-5, -2, 1, 4]) box(.25, 4.4, .14, frameM, -8.33, 3.6, z);
    const sun = new T.DirectionalLight(night ? 0x8FA2FF : 0xFFE6C4, night ? .35 : .9); sun.position.set(-12, 9, 2); sun.castShadow = true;
    sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -10, right: 10, top: 10, bottom: -10, near: 1, far: 40 }); sun.shadow.bias = -.0006; add(sun);
    // right wall: Gerald poster + YouTube play shelf
    const posterT = tex(512, 640, (x, w, h) => {
      const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, "#FF7A1A"); g.addColorStop(1, "#FF3D7F"); x.fillStyle = g; x.fillRect(0, 0, w, h);
      x.font = "260px serif"; x.textAlign = "center"; x.fillText("🦃", w / 2, 380);
      x.font = "800 64px 'Baloo 2',sans-serif"; x.fillStyle = "#fff"; x.fillText("GERALD", w / 2, 500); x.font = "700 34px 'Baloo 2',sans-serif"; x.fillText("the Turkey", w / 2, 550);
    });
    const poster = mesh(new T.PlaneGeometry(2.4, 3), M(0xffffff, { map: posterT, roughness: .6 }), 8.38, 3.7, -3); poster.rotation.y = -Math.PI / 2;
    box(.1, 3.2, 2.6, M(0x1B1B1B), 8.42, 3.7, -3);
    const playT = tex(256, 256, (x, w, h) => { x.fillStyle = "#FF0033"; x.beginPath(); x.roundRect ? x.roundRect(20, 50, 216, 156, 40) : x.rect(20, 50, 216, 156); x.fill(); x.fillStyle = "#fff"; x.beginPath(); x.moveTo(100, 90); x.lineTo(170, 128); x.lineTo(100, 166); x.fill(); });
    const play = mesh(new T.PlaneGeometry(1.6, 1.6), new T.MeshBasicMaterial({ map: playT, transparent: true }), 8.38, 3.9, 2.2); play.rotation.y = -Math.PI / 2;
    // plants
    const pot = M(0xF4EFE8), leaf = M(0x3F9F5F, { flatShading: true }), leaf2 = M(0x2F7F4A, { flatShading: true });
    for (const [x, z] of [[-7.3, -7], [7.3, -7], [7.3, 5.5], [-7.3, 5.5]]) {
      cyl(.5, .38, .9, pot, x, .45, z);
      for (let k = 0; k < 3; k++) { const l = mesh(new T.IcosahedronGeometry(.7 - k * .12, 0), k % 2 ? leaf2 : leaf, x + Math.sin(k * 2) * .2, 1.3 + k * .45, z + Math.cos(k * 2) * .2); l.rotation.set(k, k * 2, 0); }
    }
    // pendant lamps over the table
    const lampM = M(0x222222, { roughness: .4, metalness: .6 }), bulbM = new T.MeshBasicMaterial({ color: 0xFFE7B0 });
    for (const z of [-3.2, -.6, 2]) {
      cyl(.01, .01, 2.4, lampM, 0, 5.8, z, null, 6);
      const shade = cyl(.15, .55, .45, lampM, 0, 4.5, z); shade.castShadow = false;
      sph(.16, bulbM, 0, 4.28, z, null, 12);
      const pl = new T.PointLight(0xFFD9A0, .55, 8, 2); pl.position.set(0, 4.1, z); add(pl);
    }
  }

  function table() {
    const top = cyl(1, 1, .14, M(0x3A2418, { roughness: .25, metalness: .15 }), 0, 1.02, -.6, null, 64); top.scale.set(2.05, 1, 4.1);
    const edge = cyl(1, 1, .05, M(0xC9A24A, { roughness: .3, metalness: .7 }), 0, .93, -.6, null, 64); edge.scale.set(2.08, 1, 4.13);
    for (const z of [-2.6, 1.4]) { cyl(.18, .3, .95, M(0x222222, { metalness: .6, roughness: .3 }), 0, .47, z); cyl(.7, .7, .05, M(0x222222, { metalness: .6, roughness: .3 }), 0, .03, z); }
    // centre piece: glowing play-button hologram
    const holo = new T.Group(); holo.position.set(0, 1.5, -.6); add(holo);
    const hm = new T.MeshStandardMaterial({ color: 0xFF2D55, emissive: 0xFF2D55, emissiveIntensity: .9, transparent: true, opacity: .85 });
    const tri = mesh(new T.ConeGeometry(.28, .5, 3), hm, 0, 0, 0, holo); tri.rotation.z = -Math.PI / 2;
    const ring = mesh(new T.TorusGeometry(.5, .025, 8, 48), new T.MeshBasicMaterial({ color: 0xFFB23F }), 0, 0, 0, holo); ring.rotation.x = Math.PI / 2;
    const hl = new T.PointLight(0xFF5D7F, .7, 4); holo.add(hl);
    return holo;
  }

  function chair(p, x, z, rotY, col) {
    const g = new T.Group(); g.position.set(x, 0, z); g.rotation.y = rotY; add(g, p);
    const cm = M(col, { roughness: .6 }), legM = M(0x333333, { metalness: .6, roughness: .3 });
    cyl(.05, .05, .45, legM, 0, .25, 0, g, 8); cyl(.35, .35, .04, legM, 0, .04, 0, g, 16);
    box(.8, .14, .75, cm, 0, .55, 0, g); box(.8, .85, .12, cm, 0, 1.02, -.36, g);
    return g;
  }

  function person(a, i, x, z, rotY) {
    const skin = hex(a.skin), hair = hex(a.hair), shirt = hex(a.c);
    const seat = chair(null, x, z, rotY, 0x2A2F45);
    const g = new T.Group(); g.position.set(x, 0, z); g.rotation.y = rotY; add(g);
    const body = new T.Group(); g.add(body);
    const torso = cyl(.3, .36, .78, M(shirt), 0, 1.05, -.08, body); torso.scale.z = .8;
    box(.3, .08, .06, M(0xffffff), 0, 1.38, .17, body); // collar
    const head = new T.Group(); head.position.set(0, 1.72, -.05); body.add(head);
    sph(.3, M(skin), 0, 0, 0, head, 28);
    for (const s of [-1, 1]) sph(.07, M(skin), s * .29, -.02, 0, head, 10);
    const hm = M(hair, { roughness: .8 });
    const cap = mesh(new T.SphereGeometry(.315, 28, 14, 0, Math.PI * 2, 0, Math.PI * .52), hm, 0, .02, -.02, head); cap.rotation.x = -.25;
    if (a.style === 1) { const lh = box(.62, .5, .2, hm, 0, -.2, -.2, head); lh.castShadow = false; }
    if (a.style === 2) sph(.17, hm, 0, .3, -.12, head, 12);
    if (a.style === 4) { mesh(new T.TorusGeometry(.33, .04, 8, 24, Math.PI), M(0x222222), 0, .03, 0, head).rotation.z = 0; for (const s of [-1, 1]) sph(.1, M(0x222222), s * .32, 0, 0, head, 10); }
    const eyes = [];
    for (const s of [-1, 1]) { const e = new T.Group(); e.position.set(s * .11, .04, .26); head.add(e); sph(.065, M(0xffffff, { roughness: .3 }), 0, 0, 0, e, 12); sph(.035, M(0x1B1020, { roughness: .2 }), 0, 0, .04, e, 10); eyes.push(e); }
    if (a.id === "qa") for (const s of [-1, 1]) { const gl = mesh(new T.TorusGeometry(.085, .012, 6, 20), M(0x111111), s * .11, .04, .3, head); }
    for (const s of [-1, 1]) { const b = box(.12, .025, .03, M(hair), s * .11, .14, .27, head); b.rotation.z = s * -.12; }
    const mouth = box(.12, .03, .04, M(0x5A1E1E), 0, -.12, .27, head);
    const arms = [];
    for (const s of [-1, 1]) { const arm = new T.Group(); arm.position.set(s * .36, 1.3, -.05); body.add(arm); const a1 = box(.13, .13, .55, M(shirt), 0, -.12, .25, arm); a1.rotation.x = .5; sph(.08, M(skin), 0, -.27, .5, arm, 10); arms.push(arm); }
    // laptop in front, screen in the agent's colour
    const lap = new T.Group(); lap.position.set(0, 1.1, .72); g.add(lap);
    box(.62, .03, .42, M(0xC9CED6, { metalness: .7, roughness: .3 }), 0, 0, 0, lap);
    const lid = new T.Group(); lid.position.set(0, .01, -.2); lap.add(lid); lid.rotation.x = -.35;
    box(.62, .4, .02, M(0xC9CED6, { metalness: .7, roughness: .3 }), 0, .2, 0, lid);
    const scrM = new T.MeshBasicMaterial({ color: shirt }); const sc = mesh(new T.PlaneGeometry(.56, .34), scrM, 0, .2, .012, lid); sc.rotation.y = Math.PI;
    // mug
    cyl(.06, .055, .14, M(shirt), .45, 1.16, .55, g, 12);
    // glow ring on the floor
    const ringM = new T.MeshBasicMaterial({ color: shirt, transparent: true, opacity: 0 });
    const ring = mesh(new T.RingGeometry(.55, .72, 40), ringM, 0, .02, 0, g); ring.rotation.x = -Math.PI / 2;
    people[a.id] = { a, g, body, head, eyes, mouth, arms, ringM, scrM, anchor: new T.Vector3(), facing: new T.Vector3(Math.sin(rotY), 0, Math.cos(rotY)), i };
  }

  function gerald(a, x, z) {
    const G = new T.Group(); G.position.set(x, 0, z); add(G);
    const body = new T.Group(); G.add(body);
    const brown = M(0x7A4A2A), dark = M(0x5E361E);
    const b = sph(.75, brown, 0, 1.25, 0, body, 28); b.scale.set(1, 1.1, .9);
    const belly = sph(.5, M(0xB06A3E), 0, 1.15, .35, body, 20); belly.scale.set(1, 1.1, .5);
    const fan = new T.Group(); fan.position.set(0, 1.4, -.45); body.add(fan);
    [0xC8372D, 0xE08A1E, 0xF2B233, 0xE08A1E, 0xC8372D].forEach((c, i) => { const f = sph(.45, M(c), 0, 0, 0, fan, 16); f.scale.set(.6, 1.6, .25); const an = (-64 + i * 32) * Math.PI / 180; f.position.set(Math.sin(an) * 1.0, Math.cos(an) * .8, 0); f.rotation.z = -an; });
    const head = new T.Group(); head.position.set(0, 2.2, .15); body.add(head);
    sph(.42, M(0x8A5634), 0, 0, 0, head, 24);
    const eyes = [];
    for (const s of [-1, 1]) { const e = new T.Group(); e.position.set(s * .16, .08, .33); head.add(e); sph(.13, M(0xffffff, { roughness: .3 }), 0, 0, 0, e, 14); sph(.065, M(0x111111), 0, 0, .09, e, 10); eyes.push(e); }
    const beakTop = mesh(new T.ConeGeometry(.09, .22, 12), M(0xF2B233), 0, -.06, .45, head); beakTop.rotation.x = Math.PI / 2;
    const beakLow = mesh(new T.ConeGeometry(.07, .16, 12), M(0xE09A20), 0, -.12, .42, head); beakLow.rotation.x = Math.PI / 2;
    const wattle = sph(.07, M(0xE03A3A), .04, -.24, .38, head, 10); wattle.scale.set(.8, 1.8, .8);
    const bowM = M(0x23935A); for (const s of [-1, 1]) { const c = mesh(new T.ConeGeometry(.12, .24, 12), bowM, s * .13, 1.72, .66, body); c.rotation.z = s * Math.PI / 2; } sph(.06, M(0x1B6B42), 0, 1.72, .7, body, 10);
    const wings = [];
    for (const s of [-1, 1]) { const w = new T.Group(); w.position.set(s * .7, 1.5, .05); body.add(w); const wm = sph(.3, dark, 0, -.3, 0, w, 14); wm.scale.set(.45, 1.2, .8); wings.push(w); }
    for (const s of [-1, 1]) { cyl(.04, .04, .5, M(0xF2B233), s * .25, .25, 0, G, 8); box(.25, .04, .3, M(0xF2B233), s * .25, .02, .1, G); }
    const ringM = new T.MeshBasicMaterial({ color: 0xF2A541, transparent: true, opacity: 0 });
    const ring = mesh(new T.RingGeometry(.9, 1.1, 48), ringM, 0, .02, 0, G); ring.rotation.x = -Math.PI / 2;
    // little podium
    box(1.1, .9, .6, M(0x2E2459), 1.25, .45, .2, G); box(1.2, .06, .7, M(0xC9A24A, { metalness: .6, roughness: .3 }), 1.25, .93, .2, G);
    people[a.id] = { a, g: G, body, head, eyes, beakLow, wings, fan, ringM, gerald: true, anchor: new T.Vector3(), facing: new T.Vector3(0, 0, 1), i: 7 };
  }

  function ownerChair() {
    const c = chair(null, 2.75, 1.9, -Math.PI / 2, 0x6B4FD6);
    const crown = new T.Group(); crown.position.set(2.75, 1.85, 1.9); add(crown);
    const gm = M(0xFFC531, { metalness: .8, roughness: .25, emissive: 0x332200 });
    cyl(.22, .22, .16, gm, 0, 0, 0, crown, 20);
    for (let k = 0; k < 5; k++) { const an = k / 5 * Math.PI * 2; const sp = mesh(new T.ConeGeometry(.06, .18, 6), gm, Math.sin(an) * .2, .16, Math.cos(an) * .2, crown); }
    people.you = { crown };
  }

  function drawScreen() {
    if (!screenCanvas) return;
    const x = screenCanvas.getContext("2d"), w = screenCanvas.width, h = screenCanvas.height, hi = LANG === "hi";
    const g = x.createLinearGradient(0, 0, w, h); g.addColorStop(0, "#1B1446"); g.addColorStop(1, "#5A1F6E"); x.fillStyle = g; x.fillRect(0, 0, w, h);
    x.fillStyle = "rgba(255,255,255,.06)"; for (let i = 0; i < 12; i++) x.fillRect(i * 90 - 40, 0, 40, h);
    x.textAlign = "left"; x.fillStyle = "#FFB23F"; x.font = "800 54px 'Baloo 2',sans-serif"; x.fillText(hi ? "🦃 Gerald टीम मीटिंग" : "🦃 Gerald Team Meeting", 50, 90);
    x.fillStyle = "#C9BFEA"; x.font = "600 28px 'Baloo 2',sans-serif";
    x.fillText(new Date().toLocaleDateString(hi ? "hi-IN" : "en-IN", { timeZone: "Asia/Kolkata", weekday: "long", day: "numeric", month: "long" }), 52, 132);
    const up = (D.upToday || []).length, n = typeof nextSlot === "function" ? slotTxt(nextSlot()) : "";
    const cards = [[hi ? "आज के वीडियो" : "Videos today", `${up} / 3`, "#4BE39A"], [hi ? "सब्सक्राइबर" : "Subscribers", D.subs || "–", "#FF5D8F"], [hi ? "कुल व्यूज़" : "Total views", D.views || "–", "#3FD0C9"], [hi ? "इंस्टा रील्स" : "Insta Reels", String((D.ig || []).length), "#FFB23F"]];
    cards.forEach(([k, v, c], i) => {
      const cx = 50 + i * 238, cy = 175; x.fillStyle = "rgba(255,255,255,.1)"; x.fillRect(cx, cy, 218, 170);
      x.fillStyle = c; x.fillRect(cx, cy, 218, 8);
      x.fillStyle = "#fff"; x.font = "800 64px 'Baloo 2',sans-serif"; x.fillText(v, cx + 18, cy + 100);
      x.fillStyle = "#C9BFEA"; x.font = "600 26px 'Baloo 2',sans-serif"; x.fillText(k, cx + 18, cy + 145);
    });
    x.fillStyle = "#fff"; x.font = "700 32px 'Baloo 2',sans-serif";
    x.fillText((hi ? "⏰ अगला वीडियो: " : "⏰ Next video: ") + n, 50, 410);
    const L = D.last || {}; const title = String(L.title || "").replace(/\p{Extended_Pictographic}|️/gu, "").trim();
    if (title) { x.fillStyle = "#C9BFEA"; x.font = "600 28px 'Baloo 2',sans-serif"; x.fillText((hi ? "🎬 ताज़ा: " : "🎬 Latest: ") + title.slice(0, 48), 50, 460); }
    x.fillStyle = "#FF3B3B"; x.beginPath(); x.arc(w - 70, 70, 14, 0, 7); x.fill(); x.fillStyle = "#fff"; x.font = "700 26px 'Baloo 2',sans-serif"; x.textAlign = "right"; x.fillText("LIVE", w - 95, 80);
    screenTex.needsUpdate = true;
  }

  function makeLabels() {
    labelsEl.innerHTML = "";
    for (const id in people) {
      const p = people[id]; if (!p.a) continue;
      const d = document.createElement("div"); d.className = "lab"; d.style.setProperty("--c", p.a.c); d.textContent = p.a.icon + " " + NAME(p.a);
      labelsEl.appendChild(d); p.lab = d;
    }
    if (people.you) { const d = document.createElement("div"); d.className = "lab you"; d.textContent = LANG === "hi" ? "👑 आप" : "👑 You"; labelsEl.appendChild(d); people.you.lab = d; }
  }

  function init(stageEl) {
    if (!window.THREE) return false;
    try {
      T = THREE; stage = stageEl;
      canvas = document.createElement("canvas"); canvas.className = "gl"; stage.prepend(canvas);
      labelsEl = document.createElement("div"); labelsEl.className = "labs"; stage.appendChild(labelsEl);
      r = new T.WebGLRenderer({ canvas, antialias: true, alpha: false });
      r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFSoftShadowMap;
      r.outputEncoding = T.sRGBEncoding; r.toneMapping = T.ACESFilmicToneMapping; r.toneMappingExposure = 1.05;
      scene = new T.Scene(); scene.background = new T.Color(0x1A1433); scene.fog = new T.Fog(0x1A1433, 18, 34);
      cam = new T.PerspectiveCamera(42, 1, .1, 80);
      add(new T.HemisphereLight(0xEDE6FF, 0x4A3A2A, .55));
      const amb = new T.AmbientLight(0xffffff, .18); add(amb);
      spot = new T.SpotLight(0xFFF1D6, 0, 14, .42, .5, 1.2); spot.castShadow = true; spot.shadow.mapSize.set(1024, 1024); add(spot);
      spotTarget = new T.Object3D(); add(spotTarget); spot.target = spotTarget;
      room(); const holo = table();
      // seats: 4 on the left, 3 on the right (+ the owner's chair), Gerald at the head by the screen
      const L = [[-2.75, -3.1], [-2.75, -1.3], [-2.75, .5], [-2.75, 2.3]], R = [[2.75, -3.1], [2.75, -1.3], [2.75, .4]];
      AG.filter(a => !a.gerald).forEach((a, i) => { const [x, z] = i < 4 ? L[i] : R[i - 4]; person(a, i, x, z, x < 0 ? Math.PI / 2 : -Math.PI / 2); });
      gerald(AG.find(a => a.gerald), 0, -5.6);
      ownerChair();
      makeLabels(); drawScreen();
      if (document.fonts) document.fonts.ready.then(drawScreen);
      const resize = () => { const w = stage.clientWidth, h = stage.clientHeight; r.setSize(w, h, false); cam.aspect = w / h; cam.fov = w / h < .9 ? 60 : 42; cam.updateProjectionMatrix(); };
      addEventListener("resize", resize); resize();
      // drag to look around
      let drag = null, yaw = 0, tYaw = 0;
      canvas.addEventListener("pointerdown", e => { drag = { x: e.clientX, y: tYaw }; });
      addEventListener("pointermove", e => { if (drag) tYaw = Math.max(-1, Math.min(1, drag.y - (e.clientX - drag.x) * .004)); });
      addEventListener("pointerup", () => drag = null);
      const v = new T.Vector3(), clock = new T.Clock(), cp = new T.Vector3(camPos.x, camPos.y, camPos.z), lk = new T.Vector3(look.x, look.y, look.z), tmp = new T.Vector3();
      let spotI = 0;
      const frame = () => {
        const t = clock.getElapsedTime();
        const sp = (typeof speaking === "string") ? speaking : null;
        // camera: overview, or frame the speaker from across the table
        const wide = stage.clientWidth / stage.clientHeight < .9;
        if (sp && people[sp] && !reduced) {
          const p = people[sp]; p.head.getWorldPosition(tmp);
          const dist = p.gerald ? (wide ? 6 : 4.4) : (wide ? 4.2 : 3.1);
          v.copy(p.facing).multiplyScalar(dist).add(tmp); v.y = tmp.y + (p.gerald ? .6 : .55); if (!p.gerald) v.z += 1.3;
          v.x += Math.sin(t * .3) * .3;
          cp.lerp(v, .035); lk.lerp(tmp.clone().setY(tmp.y - .25), .06);
        } else {
          const a = tYaw + (reduced ? 0 : Math.sin(t * .1) * .25); yaw += (a - yaw) * .06;
          v.set(Math.sin(yaw) * (wide ? 13 : 10.5), wide ? 7.5 : 6.2, -1 + Math.cos(yaw) * (wide ? 13 : 10.5)); cp.lerp(v, .03); lk.lerp(tmp.set(0, 1.4, -1.6), .05);
        }
        cam.position.copy(cp); cam.lookAt(lk);
        // spotlight on the speaker
        spotI += ((sp ? (sp === "man" ? 1.1 : 1.6) : 0) - spotI) * .08; spot.intensity = spotI;
        if (sp && people[sp]) { people[sp].g.getWorldPosition(tmp); spot.position.set(tmp.x, 5.6, tmp.z + .6); spotTarget.position.set(tmp.x, 1, tmp.z); }
        if (!reduced) { holo.rotation.y = t * .9; holo.position.y = 1.5 + Math.sin(t * 2) * .06; }
        if (people.you && !reduced) people.you.crown.rotation.y = t * .8;
        for (const id in people) {
          const p = people[id]; if (!p.a) continue;
          const talk = sp === id, k = p.i * 1.7;
          const open = talk ? Math.max(0, .2 + .8 * Math.abs(Math.sin(t * 11 + k) * Math.sin(t * 4.3 + k))) : 0;
          const blink = ((t + k * .37) % 4.2) < .12 ? .1 : 1;
          p.eyes.forEach(e => e.scale.y = blink);
          p.ringM.opacity += ((talk ? .9 : 0) - p.ringM.opacity) * .1;
          if (reduced) continue;
          if (p.gerald) {
            p.beakLow.rotation.x = Math.PI / 2 + open * .6; p.beakLow.position.y = -.12 - open * .05;
            p.wings[0].rotation.z = talk ? -.3 - Math.abs(Math.sin(t * 3)) * .9 : -.1 + Math.sin(t * 1.3) * .05;
            p.wings[1].rotation.z = talk ? .25 + Math.sin(t * 2.2) * .2 : .1 - Math.sin(t * 1.3) * .05;
            p.fan.scale.setScalar(talk ? 1.05 + Math.sin(t * 6) * .03 : 1);
            p.head.rotation.y = Math.sin(t * (talk ? 1.6 : .5)) * (talk ? .35 : .2); p.head.rotation.z = Math.sin(t * .9) * .06;
            p.body.position.y = talk ? Math.abs(Math.sin(t * 4)) * .06 : Math.sin(t * 1.5) * .02;
          } else {
            p.mouth.scale.y = 1 + open * 4; p.mouth.scale.x = 1 - open * .25;
            p.head.rotation.y = talk ? Math.sin(t * 1.8 + k) * .25 : Math.sin(t * .4 + k) * .15 + (sp ? (people[sp] ? .0 : 0) : 0);
            p.head.rotation.x = talk ? Math.sin(t * 3 + k) * .06 : 0;
            p.body.position.y = talk ? .06 + Math.abs(Math.sin(t * 2.4 + k)) * .03 : Math.sin(t * 1.2 + k) * .01;
            p.arms[1].rotation.x = talk ? -.4 - Math.abs(Math.sin(t * 2.2 + k)) * .7 : Math.sin(t * .8 + k) * .03;
            p.arms[0].rotation.x = talk ? -Math.abs(Math.sin(t * 1.7 + k)) * .3 : 0;
            p.scrM.color.setHex(talk ? 0xffffff : hex(p.a.c));
          }
        }
        // name tags follow heads
        const W = stage.clientWidth, H = stage.clientHeight;
        for (const id in people) {
          const p = people[id]; if (!p.lab) continue;
          if (p.head) { p.head.getWorldPosition(v); v.y += p.gerald ? .75 : .55; } else { p.crown.getWorldPosition(v); v.y += .35; }
          v.project(cam);
          const vis = v.z < 1 && v.x > -1.1 && v.x < 1.1;
          p.lab.style.transform = `translate(${((v.x + 1) / 2 * W).toFixed(1)}px,${((1 - v.y) / 2 * H).toFixed(1)}px) translate(-50%,-100%)`;
          p.lab.style.opacity = vis ? 1 : 0; p.lab.classList.toggle("on", sp === id);
        }
        r.render(scene, cam); requestAnimationFrame(frame);
      };
      frame();
      return true;
    } catch (e) { console.error("3D room", e); if (canvas) canvas.remove(); if (labelsEl) labelsEl.remove(); return false; }
  }
  return { init, screen: () => drawScreen(), labels: () => people && labelsEl && makeLabels() };
})();
