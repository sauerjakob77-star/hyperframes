"""One-scene loop: a reader rises on a growing stack of books (20 pages a day) while a scrolling crowd sinks.
Run from the sound folder: python3 visuals_gen.py  (writes ../compositions/visuals.html)"""
import os
from common import HEAD, JS_PRE, JS_POST

DUR = 12.4
HERE = os.path.dirname(os.path.abspath(__file__))
MONO = '"JetBrains Mono", monospace'

body = f'''
    <style>
      .cap {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 54px; letter-spacing: 5px; color: #ffffff; line-height: 1.35; opacity: 0; text-shadow: 0 3px 14px rgba(0,0,0,0.8); }}
      .cap .y {{ color: #ffd23f; }}
      .cap .b {{ color: #6fb6ff; }}
      #hud {{ position: absolute; left: 0; top: 300px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 44px; color: #ffffff; }}
      #hud span.p {{ background: rgba(8,10,14,0.72); padding: 6px 22px; border-radius: 14px; }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 130px">THEY <span class="b">SCROLLED.</span><br>HE READ <span class="y">20 PAGES</span> A DAY.</div>
      <div id="c1" class="cap" style="top: 130px">SAME 20 MINUTES.<br><span class="y">DIFFERENT LIFE.</span></div>
      <div id="hud"><span class="p">DAY <span id="dnum" style="display: inline-block; width: 84px; text-align: left">1</span> · <span id="bnum" style="color: #ffd23f; display: inline-block; width: 58px; text-align: right">0</span><span id="bword" style="color: #ffd23f; display: inline-block; width: 150px; text-align: left">&nbsp;BOOKS</span></span></div>
    </div>
'''

js = r'''
      tl.set(["#v-bg", "#v-ov"], { opacity: 1 }, 0);
      const T = THREE;
      const END = DUR;
      const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
      const prog = (t, a, d) => clamp((t - a) / d, 0, 1);
      const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
      const eo = (x) => 1 - Math.pow(1 - x, 3);
      const sstep = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
      const mkRnd = (s0) => { let seed = s0; return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let r = Math.imul(seed ^ (seed >>> 15), 1 | seed); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; }; };
      const rnd = mkRnd(19);
      const V = (x, y, z) => new T.Vector3(x, y, z);

      const canvas = document.getElementById("v-gl");
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: true });
      renderer.setPixelRatio(1); renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace; renderer.toneMapping = T.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
      renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap;
      const scene = new T.Scene();
      const camera = new T.PerspectiveCamera(40, 1080 / 1920, 0.1, 600);
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      const radial = (stops) => canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([k, c]) => gr.addColorStop(k, c)); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
      const glowTex = radial([[0, "rgba(255,250,230,1)"], [0.2, "rgba(255,214,120,0.85)"], [0.55, "rgba(255,170,60,0.25)"], [1, "rgba(255,140,40,0)"]]);
      const blueTex = radial([[0, "rgba(200,230,255,1)"], [0.25, "rgba(90,160,255,0.6)"], [1, "rgba(40,100,255,0)"]]);
      const std = (o) => new T.MeshStandardMaterial(o);
      const BG = new T.Color(0x161a22);
      scene.background = BG.clone();
      scene.fog = new T.Fog(0x161a22, 18, 90);

      // sky and mountains
      const skyTex = canvasTex(8, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#0b0e14"); gr.addColorStop(0.55, "#1e2430"); gr.addColorStop(0.75, "#3a4250"); gr.addColorStop(1, "#262b35"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
      scene.add(new T.Mesh(new T.SphereGeometry(400, 24, 16), new T.MeshBasicMaterial({ map: skyTex, side: T.BackSide, fog: false })));
      for (let layer = 0; layer < 3; layer++) {
        const m = new T.MeshBasicMaterial({ color: new T.Color().setHSL(0.6, 0.14, 0.085 + layer * 0.035), fog: false });
        for (let i = 0; i < 14; i++) { const h = 18 + rnd() * 26 + layer * 6, r = 14 + rnd() * 16; const c = new T.Mesh(new T.ConeGeometry(r, h, 5), m); c.position.set(-60 + i * 11 + rnd() * 6, -14 + h / 2 + layer * 3, -90 - layer * 40); c.rotation.y = rnd() * 3; scene.add(c); }
      }
      const sun = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false })); scene.add(sun);
      const hemi = new T.HemisphereLight(0xb9c8e8, 0x14110c, 0.75); scene.add(hemi);
      const key = new T.DirectionalLight(0xffffff, 2.0); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
      const sc = key.shadow.camera; sc.near = 0.5; key.shadow.bias = -0.0006; scene.add(key); scene.add(key.target);
      const warm = new T.DirectionalLight(0xffc060, 0.0); scene.add(warm);
      const phoneLight = new T.PointLight(0x4a9dff, 0, 7, 1.6); scene.add(phoneLight);

      // ---------------- timing ----------------
      const tEnd = 9.0, REW = 11.4;
      const sceneTime = (t) => (t < REW ? t : REW * (1 - eio(prog(t, REW, END - REW))));
      const dayAt = (s) => 1 + 364 * Math.pow(prog(s, 0, tEnd), 1.12);
      const NB = 24, BH = 0.36, SLIDE = 0.28;           // 24 books in a year, one every 15 days
      const bookTime = (k) => tEnd * Math.pow((15 * k - 1) / 364, 1 / 1.12);  // when book k arrives
      const TB = []; for (let k = 1; k <= NB; k++) TB.push(bookTime(k));
      // stack height: each new book slides in at the bottom and lifts everything above it
      const stackH = (s) => { let h = 0; for (let k = 0; k < NB; k++) h += BH * eo(prog(s, TB[k] - SLIDE, SLIDE)); return h; };

      // ground: the reader's side, and the crowd's column that sinks
      const stoneM = std({ color: 0x343943, roughness: 0.9 });
      const g1 = new T.Mesh(new T.BoxGeometry(9, 8, 5), stoneM); g1.position.set(3.9, -4, -0.9); g1.receiveShadow = true; scene.add(g1);
      const g2 = new T.Mesh(new T.BoxGeometry(12, 8, 5), stoneM); g2.position.set(-10.2, -4, -0.9); g2.receiveShadow = true; scene.add(g2);
      const pitM = std({ color: 0x262a32, roughness: 0.9 });
      const pit = new T.Mesh(new T.BoxGeometry(3.6, 8, 4.4), pitM); pit.receiveShadow = true; scene.add(pit);
      const PX = -2.35;
      const pitY = (s) => -3.4 * (1 - Math.pow(0.99, dayAt(s))) * sstep(2.6, 4.0, s) - 0.0;

      // ---------------- books ----------------
      const COV = [0x8c2f2a, 0x24426b, 0x2f5b45, 0xb08a2e, 0x5b3a6b, 0x1f6b6b, 0xc9b48a, 0x6b2f45];
      const books = [];
      for (let k = 0; k < NB; k++) {
        const g = new T.Group(); scene.add(g);
        const w = 1.55 + rnd() * 0.25, d = 1.1 + rnd() * 0.15;
        const cov = new T.Mesh(new T.BoxGeometry(w, BH * 0.96, d), std({ color: COV[k % COV.length], roughness: 0.6 })); cov.castShadow = cov.receiveShadow = true; g.add(cov);
        const pg = new T.Mesh(new T.BoxGeometry(w - 0.06, BH * 0.72, d + 0.012), std({ color: 0xf1ead8, roughness: 0.85 })); pg.position.x = 0.03; g.add(pg);
        const band = new T.Mesh(new T.BoxGeometry(0.05, BH * 0.98, d + 0.02), std({ color: 0xffd23f, roughness: 0.4, emissive: 0x2a1c00 })); band.position.x = -w / 2 + 0.22; g.add(band);
        books.push({ g, rot: (rnd() - 0.5) * 0.18, dx: (rnd() - 0.5) * 0.14 });
      }
      const SX = 1.6; // x of the stack
      // ---------------- figures ----------------
      const cap = (r, l, m) => { const o = new T.Mesh(new T.CapsuleGeometry(r, l, 6, 14), m); o.castShadow = true; return o; };
      const makeFig = (bodyM, bandM, s) => {
        const fig = new T.Group(); fig.scale.setScalar(s); scene.add(fig);
        const pelvis = new T.Group(); pelvis.position.y = 0.92; fig.add(pelvis);
        const torso = new T.Group(); pelvis.add(torso);
        const chest = cap(0.17, 0.5, bodyM); chest.position.y = 0.33; torso.add(chest);
        if (bandM) { const belt = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 0.08, 18), bandM); belt.position.y = 0.42; torso.add(belt); }
        const neck = new T.Group(); neck.position.y = 0.72; torso.add(neck);
        const head = new T.Mesh(new T.SphereGeometry(0.19, 24, 18), bodyM); head.position.y = 0.2; head.castShadow = true; neck.add(head);
        const limb = (parent, x, y, z, r, l1, l2) => { const a = new T.Group(); a.position.set(x, y, z); parent.add(a); const u = cap(r, l1, bodyM); u.position.y = -l1 / 2 - r * 0.2; a.add(u); const b = new T.Group(); b.position.y = -l1 - r * 0.3; a.add(b); const lo = cap(r * 0.92, l2, bodyM); lo.position.y = -l2 / 2 - r * 0.2; b.add(lo); return { a, b, hand: b }; };
        const legs = [limb(pelvis, 0, 0, 0.11, 0.075, 0.36, 0.36), limb(pelvis, 0, 0, -0.11, 0.075, 0.36, 0.36)];
        const arms = [limb(torso, 0, 0.62, 0.24, 0.06, 0.26, 0.26), limb(torso, 0, 0.62, -0.24, 0.06, 0.26, 0.26)];
        return { fig, pelvis, torso, neck, head, legs, arms };
      };
      const heroM = std({ color: 0xf6f5f0, roughness: 0.4 });
      const goldM = std({ color: 0xffc21a, roughness: 0.4, emissive: 0x5a3a00 });
      const hero = makeFig(heroM, goldM, 1.0);
      hero.fig.rotation.y = -0.5; // turned a little towards the camera
      // the open book in the reader's hands
      const openB = new T.Group(); hero.torso.add(openB); openB.position.set(0.36, 0.5, 0); openB.rotation.set(0, 0, 0.9);
      const pageM = std({ color: 0xf6f0de, roughness: 0.8, side: T.DoubleSide, emissive: 0x2a2010 });
      for (const sd of [-1, 1]) { const p = new T.Mesh(new T.PlaneGeometry(0.26, 0.34), pageM); p.position.set(0, 0, sd * 0.13); p.rotation.set(Math.PI / 2, 0, 0); p.rotation.x = Math.PI / 2 + sd * 0.25; openB.add(p); }
      const coverO = new T.Mesh(new T.BoxGeometry(0.02, 0.36, 0.54), std({ color: 0x8c2f2a })); coverO.position.x = -0.012; openB.add(coverO);
      const flip = new T.Mesh(new T.PlaneGeometry(0.26, 0.34), pageM); flip.geometry.translate(0, 0, 0); openB.add(flip);
      // the crowd with phones
      const crowdM = std({ color: 0x14161b, roughness: 0.5, metalness: 0.1 });
      const phoneM = new T.MeshBasicMaterial({ color: 0x8cc8ff });
      const NC = 9; const crowd = [];
      for (let i = 0; i < NC; i++) {
        const F = makeFig(crowdM, null, 0.92 + rnd() * 0.12);
        const ph = new T.Mesh(new T.BoxGeometry(0.03, 0.2, 0.11), phoneM); ph.position.set(0.0, -0.32, 0); F.arms[0].b.add(ph);
        const gl = new T.Sprite(new T.SpriteMaterial({ map: blueTex, transparent: true, opacity: 0.0, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false })); scene.add(gl);
        const col = i % 3, row = Math.floor(i / 3);
        crowd.push({ F, ph, gl, ox: PX + 1.1 - col * 0.72 - (row % 2) * 0.3, oz: -0.2 - row * 0.85, t0: 2.4 + col * 0.18 + row * 0.15 + rnd() * 0.2, phs: rnd() * 6, side: rnd() < 0.5 ? 0 : 1, laugh: 0.7 + rnd() * 0.5 });
      }
      // payoff
      const burst = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false })); scene.add(burst);
      const rayTex = canvasTex(64, 512, (g, w, h) => { const gr = g.createLinearGradient(0, h, 0, 0); gr.addColorStop(0, "rgba(255,220,140,0.9)"); gr.addColorStop(1, "rgba(255,200,100,0)"); g.fillStyle = gr; g.beginPath(); g.moveTo(w / 2 - 6, h); g.lineTo(w / 2 + 6, h); g.lineTo(w, 0); g.lineTo(0, 0); g.closePath(); g.fill(); });
      const rays = new T.Group(); scene.add(rays);
      for (let i = 0; i < 14; i++) { const r = new T.Mesh(new T.PlaneGeometry(1.4, 9), new T.MeshBasicMaterial({ map: rayTex, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, side: T.DoubleSide })); r.geometry.translate(0, 4.5, 0); r.rotation.z = (i / 14) * Math.PI * 2; rays.add(r); }
      const tagTex = (txt, col) => canvasTex(640, 160, (g, w, h) => { g.fillStyle = "rgba(8,10,14,0.85)"; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, 30); g.fill(); g.fillStyle = col; g.font = "800 84px JetBrains Mono, monospace"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, w / 2, h / 2 + 4); });
      const tag = (txt, col) => { const s = new T.Sprite(new T.SpriteMaterial({ map: tagTex(txt, col), transparent: true, opacity: 0, depthTest: false, toneMapped: false, fog: false })); s.renderOrder = 10; scene.add(s); return s; };
      const tagTop = tag("24 BOOKS", "#ffd23f"), tagLow = tag("0 BOOKS", "#6fb6ff");

      // ---------------- per frame ----------------
      const dnum = document.getElementById("dnum"), bnum = document.getElementById("bnum"), bword = document.getElementById("bword");
      const renderAt = (t) => {
        const s = sceneTime(t);
        const d = dayAt(s);
        const H = stackH(s);
        const w = clamp(H / (NB * BH), 0, 1);
        const fin = prog(s, tEnd, 0.8);
        // books: arrived ones stack from the bottom; the newest slides in from the right
        let below = 0;
        for (let k = NB - 1; k >= 0; k--) {
          const B = books[k]; const a = prog(s, TB[k] - SLIDE, SLIDE);
          if (a <= 0) { B.g.visible = false; continue; }
          B.g.visible = true;
        }
        // book k sits at height = sum of heights of books that arrived after it (they slid in beneath)
        for (let k = 0; k < NB; k++) {
          const B = books[k]; if (!B.g.visible) continue;
          const a = eo(prog(s, TB[k] - SLIDE, SLIDE));
          let y = 0; for (let j = k + 1; j < NB; j++) y += BH * eo(prog(s, TB[j] - SLIDE, SLIDE));
          B.g.position.set(SX + B.dx + (1 - a) * 3.2, y + BH / 2, 0.15);
          B.g.rotation.y = B.rot + (1 - a) * 0.4;
        }
        // the reader stands on top, reading calmly; a small bob when lifted
        const lift = (() => { let m = 0; for (let k = 0; k < NB; k++) { const u = prog(s, TB[k] - SLIDE * 0.2, 0.35); m = Math.max(m, Math.sin(Math.PI * u)); } return m; })();
        hero.fig.position.set(SX - 0.05, H, 0.15);
        hero.pelvis.position.y = 0.92 - 0.06 * lift;
        hero.legs.forEach((L) => { L.a.rotation.z = 0.12 * lift; L.b.rotation.z = -0.25 * lift; });
        hero.torso.rotation.z = -0.05; hero.neck.rotation.z = -0.35;
        hero.arms.forEach((A, i) => { A.a.rotation.set((i ? -1 : 1) * 0.25, 0, 0.75); A.b.rotation.z = 1.25; });
        openB.visible = s < tEnd + 0.15;
        const fp = (s * 1.6) % 1; flip.rotation.set(Math.PI / 2, 0, 0); flip.rotation.x = Math.PI / 2 - 0.25 + 0.5 * sstep(0.2, 0.7, fp); flip.position.z = 0.13 - 0.26 * sstep(0.2, 0.7, fp);
        const up = eo(prog(s, tEnd + 0.15, 0.45));
        if (up > 0) { hero.arms.forEach((A, i) => { A.a.rotation.set((i ? -1 : 1) * 0.4 * up, 0, 0.75 * (1 - up) + 2.75 * up); A.b.rotation.z = 1.25 * (1 - up); }); hero.neck.rotation.z = -0.35 * (1 - up) + 0.25 * up; hero.fig.rotation.y = -0.5 * (1 - up); }
        // crowd: laughing at the reader, then heads down into the phones while their floor sinks
        const py = pitY(s);
        pit.position.set(PX, py - 4, -0.9);
        crowd.forEach((c) => {
          const F = c.F; F.fig.position.set(c.ox, py, c.oz);
          const scroll = sstep(c.t0 - 0.3, c.t0 + 0.3, s);
          F.fig.rotation.y = -Math.PI / 2 * scroll * 0.75 + (s > tEnd ? 0.5 * fin : 0);
          const lg = (1 - scroll) * c.laugh;
          F.legs.forEach((L) => { L.a.rotation.z = 0; L.b.rotation.z = 0; });
          F.torso.rotation.z = lg * (0.1 * Math.sin(s * 16 + c.phs) + 0.08) - 0.22 * scroll;
          F.neck.rotation.z = 0.3 * lg - 0.6 * scroll + (s > tEnd ? 0.9 * fin : 0);
          const P = F.arms[c.side], Q = F.arms[1 - c.side];
          if (scroll < 1) { P.a.rotation.set(0, 0, (1.75 + 0.08 * Math.sin(s * 16 + c.phs)) * (1 - scroll)); P.b.rotation.z = 0.15; }
          F.arms[0].a.rotation.set(0, 0, F.arms[0].a.rotation.z * (1 - scroll) + 0.55 * scroll); F.arms[0].b.rotation.z = 0.15 * (1 - scroll) + 1.6 * scroll;
          Q.a.rotation.set(0, 0, 0.1); Q.b.rotation.z = 0.3;
          c.ph.visible = true;
          const pp = c.ph.getWorldPosition(V(0, 0, 0)); c.gl.position.copy(pp).add(V(0, 0.05, 0.05)); c.gl.material.opacity = 0.18 + 0.22 * scroll; c.gl.scale.setScalar(0.55);
        });
        const dk = clamp(-py / 3.4, 0, 1);
        crowdM.color.setRGB(0.075 - 0.04 * dk, 0.08 - 0.04 * dk, 0.095 - 0.045 * dk);
        phoneLight.position.set(PX, py + 1.6, 0.6); phoneLight.intensity = 1.2 + 2.2 * dk;
        // light follows the progress
        scene.background.copy(BG).lerp(new T.Color(0x3a2c1c), 0.55 * w);
        scene.fog.color.copy(scene.background);
        warm.intensity = 2.2 * w; hemi.intensity = 0.75 + 0.25 * w;
        sun.position.set(SX + 10, NB * BH + 12, -60); sun.scale.setScalar(70); sun.material.opacity = 0.1 + 0.9 * w;
        const hp = V(SX, H, 0.15);
        const b = prog(s, tEnd - 0.05, 0.25) * (1 - 0.6 * prog(s, tEnd + 0.4, 1.2));
        burst.position.copy(hp).add(V(0, 1.3, 0.3)); burst.material.opacity = 0.75 * b; burst.scale.setScalar(1.5 + 4 * eo(prog(s, tEnd - 0.05, 0.6)));
        rays.position.copy(hp).add(V(0, 1.3, -0.4)); rays.rotation.z = s * 0.25; rays.scale.setScalar(0.4 + 1.2 * eo(prog(s, tEnd, 0.8)));
        rays.children.forEach((r) => { r.material.opacity = 0.4 * b; });
        // camera: both sides at the start, then rising with the reader, finally a pull back over both
        const look0 = V(-0.2, 1.3 + 0.55 * H, -0.4);
        const lookF = V(SX - 0.9, H + 1.0, -0.2);
        const fw = eio(prog(s, 1.6, 2.4));
        let look = look0.clone().lerp(lookF, fw);
        let pos = look.clone().add(V(0.6, 1.2 + 0.4 * (1 - fw), 13.8 - 4.0 * fw + 0.2 * H * fw));
        const pb = eio(prog(s, tEnd + 0.35, 1.5));
        if (pb > 0) {
          const top = NB * BH + 2.2, low = pitY(tEnd) - 0.5;
          const hgt = Math.max(top - low + 4, 9 / (1080 / 1920)) * 1.08;
          const lookB = V(-0.2, (top + low) / 2 + 0.17 * hgt, -0.6);
          const posB = lookB.clone().add(V(0.6, 1.0, hgt / (2 * Math.tan((20 * Math.PI) / 180))));
          look = look.lerp(lookB, pb); pos = pos.lerp(posB, pb);
        }
        camera.position.copy(pos); camera.lookAt(look); camera.updateMatrixWorld();
        const camD = camera.position.distanceTo(look);
        key.position.copy(look).add(V(4, 9, 8)); key.target.position.copy(look); key.target.updateMatrixWorld();
        const kb = camD / 10; sc.left = -9 * kb; sc.right = 9 * kb; sc.top = 12 * kb; sc.bottom = -12 * kb; sc.far = 40 + 10 * kb; sc.updateProjectionMatrix();
        warm.position.copy(hp).add(V(6, 8, -6));
        const tg = eo(prog(s, tEnd + 0.9, 0.35));
        tagTop.position.copy(hp).add(V(0, 2.2 + 0.05 * camD, 0.5)); tagTop.scale.set(0.13 * camD, 0.0325 * camD, 1); tagTop.material.opacity = 0;
        tagLow.position.set(PX, py + 1.9 + 0.05 * camD, 1.0); tagLow.scale.set(0.13 * camD, 0.0325 * camD, 1); tagLow.material.opacity = tg;
        dnum.textContent = Math.round(d);
        const nb = Math.min(NB, Math.floor((20 * d) / 300)); bnum.textContent = nb; bword.innerHTML = nb === 1 ? "&nbsp;BOOK" : "&nbsp;BOOKS";
        renderer.render(scene, camera);
      };

      // ---------------- overlays ----------------
      tl.set("#c0", { opacity: 1 }, 0);
      tl.to("#c0", { opacity: 0, duration: 0.18 }, tEnd + 0.15);
      tl.fromTo("#c1", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }, tEnd + 0.4);
      tl.to("#c1", { opacity: 0, duration: 0.18 }, REW + 0.05);
      tl.set("#c0", { opacity: 0 }, REW + 0.1);
      tl.to("#c0", { opacity: 1, duration: 0.3 }, END - 0.45);
      tl.fromTo("#hud", { scale: 1 }, { scale: 1.18, duration: 0.15, transformOrigin: "50% 50%" }, tEnd);
      tl.to("#hud", { scale: 1, duration: 0.3, ease: "back.out(2)" }, tEnd + 0.15);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

pre = JS_PRE.replace("/*TIMING*/{}/*END*/", '/*TIMING*/{"duration":%s,"lines":[]}/*END*/' % DUR) + f"      const DUR = {DUR};\n"
root = ('  <div id="root" data-composition-id="visuals" data-width="1080" data-height="1920" data-layout-allow-overlap data-layout-allow-overflow>\n'
        + body + '\n  </div>\n\n')
init = '      ["v-bg", "v-ov"].forEach((b) => tl.set("#" + b, { opacity: 0 }, 0));\n'
open(os.path.join(HERE, "..", "compositions", "visuals.html"), "w").write(HEAD + root + pre + init + js + JS_POST)
print("ok")
