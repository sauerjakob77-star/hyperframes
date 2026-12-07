"""Split-screen, 22 s, hard loop. WHO'S WINNING? The same man, two lives, five checkpoints: YEAR 1, 3, 5, 10, 20.
Top: FUN NOW - party, new car, friends, cash; then the car rusts, friends leave, debt, a tent, a ruin.
Bottom: HARD NOW - desk, books, a coin jar; then a foundation, a frame, a house, a big house at sunrise.
A LIFE bar per side and an AHEAD badge that switches sides at YEAR 5; the question in the caption follows the year.
Run from the sound folder: python3 visuals_gen.py  (writes ../compositions/visuals.html)"""
import os
from common import HEAD, JS_PRE, JS_POST

DUR = 22.0
HERE = os.path.dirname(os.path.abspath(__file__))
MONO = '"JetBrains Mono", monospace'

body = f'''
    <style>
      .cap {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 56px; letter-spacing: 5px; color: #ffffff; line-height: 1.3; }}
      .cap .y {{ color: #ffd23f; }}
      .tag {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 46px; letter-spacing: 4px; opacity: 0; }}
      .tag span {{ background: rgba(0,0,0,0.75); padding: 6px 22px; border-radius: 12px; }}
      .bar {{ position: absolute; left: 140px; width: 800px; height: 34px; }}
      .bar .lb {{ position: absolute; left: 0; top: 0; width: 130px; font-family: {MONO}; font-weight: 800; font-size: 28px; line-height: 34px; letter-spacing: 3px; color: #c9ced8; }}
      .bar .tr {{ position: absolute; left: 130px; top: 4px; width: 520px; height: 26px; border-radius: 13px; background: #1b1f28; overflow: hidden; }}
      .bar .fl {{ position: absolute; left: 0; top: 0; height: 26px; width: 50%; border-radius: 13px; }}
      .bar .ah {{ position: absolute; left: 668px; top: -2px; height: 38px; padding: 0 14px; border-radius: 10px; background: #ffd23f; color: #16120a; font-family: {MONO}; font-weight: 800; font-size: 26px; line-height: 38px; letter-spacing: 3px; opacity: 0; }}
      #hud {{ position: absolute; left: 375px; top: 1702px; width: 330px; height: 96px; border-radius: 48px; background: #0b0d12; border: 4px solid #2a2f3a; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; line-height: 88px; letter-spacing: 4px; color: #ffffff; }}
      #hud b {{ color: #ffd23f; }}
      #stamp {{ position: absolute; left: 0; top: 880px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 120px; letter-spacing: 8px; color: #ffd23f; opacity: 0; text-shadow: 0 6px 0 #000, 0 0 30px rgba(0,0,0,0.8); }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 96px">WHO'S WINNING<br>AT <span class="y" id="cy">YEAR 1</span>?</div>
      <div class="bar" style="top: 274px"><div class="lb">LIFE</div><div class="tr"><div id="f0" class="fl" style="background: #ff5d8f"></div></div><div id="a0" class="ah">AHEAD</div></div>
      <div class="bar" style="top: 1640px"><div class="lb">LIFE</div><div class="tr"><div id="f1" class="fl" style="background: #ffd23f"></div></div><div id="a1" class="ah">AHEAD</div></div>
      <div id="t0" class="tag" style="top: 345px; color: #ff8fb0"><span>FUN NOW. BROKE LATER.</span></div>
      <div id="t1" class="tag" style="top: 1548px; color: #ffd23f"><span>HARD NOW. FREE LATER.</span></div>
      <div id="stamp">YEAR 1</div>
      <div id="hud">YEAR <b id="ynum">1</b></div>
    </div>
'''

js = r'''
      tl.set(["#v-bg", "#v-ov"], { opacity: 1 }, 0);
      const T = THREE;
      const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
      const prog = (t, a, d) => clamp((t - a) / d, 0, 1);
      const lerp = (a, b, u) => a + (b - a) * u;
      const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
      const eo = (x) => 1 - Math.pow(1 - x, 3);
      const bko = (x) => { const c1 = 1.9, c3 = c1 + 1; return x <= 0 ? 0 : 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
      const mkRnd = (s0) => { let seed = s0; return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let r = Math.imul(seed ^ (seed >>> 15), 1 | seed); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; }; };
      const V = (x, y, z) => new T.Vector3(x, y, z);

      const PW = 1080, PH = 640;
      const PANELS = [{ top: 320 }, { top: 980 }];
      const canvas = document.getElementById("v-gl");
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: true });
      renderer.setPixelRatio(1);
      renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace;
      renderer.toneMapping = T.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.0;
      renderer.setClearColor(0x000000, 1);
      renderer.autoClear = false;
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      const radial = (stops) => canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([k, c]) => gr.addColorStop(k, c)); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
      const glowTex = radial([[0, "rgba(255,250,230,1)"], [0.2, "rgba(255,214,120,0.8)"], [0.55, "rgba(255,160,60,0.22)"], [1, "rgba(255,120,40,0)"]]);
      const spotTex = radial([[0, "rgba(255,255,255,0.9)"], [0.4, "rgba(255,255,255,0.35)"], [1, "rgba(255,255,255,0)"]]);
      const std = (o) => new T.MeshStandardMaterial(o);
      const labelTex = (txt, bg, fg) => canvasTex(512, 160, (g, w, h) => { g.fillStyle = bg; g.beginPath(); g.roundRect(6, 6, w - 12, h - 12, 26); g.fill(); g.font = "800 84px 'JetBrains Mono', monospace"; g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, w / 2, h / 2 + 4); });

      // ---------------- the five checkpoints ----------------
      const ST = [0, 4.3, 8.6, 12.9, 17.2];
      const YEARS = [1, 3, 5, 10, 20];
      const tTags = 20.0;
      const stIdx = (s) => { let i = 0; ST.forEach((t, k) => { if (s >= t) i = k; }); return i; };
      // an element that lives in stages a..b: pops in with an overshoot, shrinks away at the next change
      const vis = (s, a, b) => { const inn = a === 0 ? 1 : bko(prog(s, ST[a] + 0.05, 0.45)); const out = b >= 4 ? 1 : 1 - eo(prog(s, ST[b + 1] - 0.02, 0.3)); return Math.max(0, inn * out); };

      // ---------------- the figure ----------------
      const makeFig = (parent, bandCol) => {
        const body = std({ color: 0xf4f4f2, roughness: 0.5 });
        const band = std({ color: bandCol, roughness: 0.5, emissive: 0x2a1c00 });
        const cap = (r, l, m) => new T.Mesh(new T.CapsuleGeometry(r, l, 6, 14), m);
        const fig = new T.Group(); parent.add(fig);
        const pelvis = new T.Group(); pelvis.position.y = 0.92; fig.add(pelvis);
        const torso = new T.Group(); pelvis.add(torso);
        const chest = cap(0.17, 0.5, body); chest.position.y = 0.33; torso.add(chest);
        const belt = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 0.08, 18), band); belt.position.y = 0.42; torso.add(belt);
        const neck = new T.Group(); neck.position.y = 0.72; torso.add(neck);
        const head = new T.Mesh(new T.SphereGeometry(0.19, 24, 18), body); head.position.y = 0.2; neck.add(head);
        const hat = new T.Mesh(new T.SphereGeometry(0.2, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), band); hat.position.y = 0.24; neck.add(hat);
        const limb = (par, x, y, z, r, l1, l2) => {
          const a = new T.Group(); a.position.set(x, y, z); par.add(a);
          const u = cap(r, l1, body); u.position.y = -l1 / 2 - r * 0.2; a.add(u);
          const b = new T.Group(); b.position.y = -l1 - r * 0.3; a.add(b);
          const lo = cap(r * 0.92, l2, body); lo.position.y = -l2 / 2 - r * 0.2; b.add(lo);
          return { a, b };
        };
        const legs = [limb(pelvis, 0, 0, 0.11, 0.075, 0.36, 0.36), limb(pelvis, 0, 0, -0.11, 0.075, 0.36, 0.36)];
        const arms = [limb(torso, 0, 0.62, 0.24, 0.06, 0.26, 0.26), limb(torso, 0, 0.62, -0.24, 0.06, 0.26, 0.26)];
        return { fig, pelvis, torso, neck, legs, arms };
      };
      const P = {
        reset: (F) => { F.pelvis.position.y = 0.92; F.pelvis.rotation.set(0, 0, 0); F.torso.rotation.set(0, 0, 0); F.neck.rotation.set(0, 0, 0); F.legs.forEach((L, i) => { L.a.rotation.set(i ? -0.04 : 0.04, 0, 0.02); L.b.rotation.z = -0.04; }); F.arms.forEach((A, i) => { A.a.rotation.set(i ? 0.12 : -0.12, 0, 0.08); A.b.rotation.z = 0.15; }); },
        dance: (F, s, e) => { const b = Math.abs(Math.sin(s * 6.5)); F.pelvis.position.y = 0.92 - 0.07 * b * e; F.torso.rotation.y = 0.3 * Math.sin(s * 3.25) * e; F.neck.rotation.z = 0.25 * e; F.arms.forEach((A, i) => { A.a.rotation.set((i ? 0.4 : -0.4) * e, 0, lerp(0.1, 2.5 + 0.35 * Math.sin(s * 6.5 + i * Math.PI), e)); A.b.rotation.z = lerp(0.15, 0.4, e); }); F.legs.forEach((L, i) => { L.a.rotation.z = 0.15 * b * (i ? 1 : -1) * e; L.b.rotation.z = -0.2 * b * e; }); },
        sit: (F, e, y) => { F.pelvis.position.y = lerp(0.92, y, e); F.legs.forEach((L) => { L.a.rotation.z = lerp(L.a.rotation.z, 1.45, e); L.b.rotation.z = lerp(L.b.rotation.z, -1.35, e); }); },
        type: (F, s, e) => { F.torso.rotation.z = -0.12 * e; F.neck.rotation.z = -0.25 * e; F.arms.forEach((A, i) => { A.a.rotation.set((i ? 0.2 : -0.2) * e, 0, lerp(0.08, 1.05 + 0.05 * Math.sin(s * 22 + i * 2), e)); A.b.rotation.z = lerp(0.15, 0.55, e); }); },
        scratch: (F, s, e) => { F.arms[0].a.rotation.set(-0.5 * e, 0, lerp(0.08, 2.5, e)); F.arms[0].b.rotation.z = lerp(0.15, 2.1 + 0.15 * Math.sin(s * 14), e); F.neck.rotation.z = -0.2 * e; F.torso.rotation.z = -0.06 * e; },
        slump: (F, e) => { F.torso.rotation.z = lerp(F.torso.rotation.z, -0.5, e); F.neck.rotation.z = lerp(F.neck.rotation.z, -0.6, e); F.arms.forEach((A) => { A.a.rotation.z = lerp(A.a.rotation.z, 0.85, e); A.b.rotation.z = lerp(A.b.rotation.z, 0.6, e); }); },
        hammer: (F, s, e) => { const c = 0.5 + 0.5 * Math.sin(s * 11); F.arms[0].a.rotation.set(-0.1 * e, 0, lerp(0.08, 1.4 + 1.0 * c, e)); F.arms[0].b.rotation.z = lerp(0.15, 0.3, e); F.torso.rotation.z = -0.1 * e; F.arms[1].a.rotation.set(0.15 * e, 0, lerp(0.08, 1.2, e)); },
        wave: (F, s, e) => { F.arms[1].a.rotation.set(0.3 * e, 0, lerp(0.08, 2.6, e)); F.arms[1].b.rotation.z = lerp(0.15, 0.4 + 0.35 * Math.sin(s * 9), e); F.neck.rotation.z = 0.1 * e; },
        cheer: (F, e) => { F.neck.rotation.z = lerp(F.neck.rotation.z, 0.3, e); F.torso.rotation.z = lerp(F.torso.rotation.z, 0.06, e); F.arms.forEach((A, i) => { A.a.rotation.set(lerp(A.a.rotation.x, (i ? -1 : 1) * 0.35, e), 0, lerp(A.a.rotation.z, i ? 2.7 : 2.8, e)); A.b.rotation.z = lerp(A.b.rotation.z, 0.15, e); }); },
      };

      // ---------------- props ----------------
      const makeCar = (col) => {
        const g = new T.Group();
        const paint = std({ color: col, roughness: 0.25, metalness: 0.55 });
        const b = new T.Mesh(new T.BoxGeometry(2.4, 0.45, 1.05), paint); b.position.y = 0.45; g.add(b);
        const c = new T.Mesh(new T.BoxGeometry(1.25, 0.42, 0.95), paint); c.position.set(-0.15, 0.88, 0); g.add(c);
        const gl = new T.Mesh(new T.BoxGeometry(1.27, 0.3, 0.97), std({ color: 0x9fd3ff, roughness: 0.1, metalness: 0.3 })); gl.position.set(-0.15, 0.9, 0); gl.scale.set(0.98, 0.8, 1.01); g.add(gl);
        const wm = std({ color: 0x15171c, roughness: 0.8 });
        g.wheels = [];
        [[-0.8, 0.53], [0.8, 0.53], [-0.8, -0.53], [0.8, -0.53]].forEach(([x, z]) => { const w = new T.Mesh(new T.CylinderGeometry(0.26, 0.26, 0.2, 18), wm); w.rotation.x = Math.PI / 2; w.position.set(x, 0.26, z); g.add(w); g.wheels.push(w); });
        g.paint = paint; return g;
      };
      const makeHouse = (w, h, d, wall, roofC) => {
        const g = new T.Group();
        const wl = new T.Mesh(new T.BoxGeometry(w, h, d), std({ color: wall, roughness: 0.8 })); wl.position.y = h / 2; g.add(wl);
        const rf = new T.Mesh(new T.ConeGeometry(Math.max(w, d) * 0.78, h * 0.7, 4), std({ color: roofC, roughness: 0.7 })); rf.rotation.y = Math.PI / 4; rf.scale.set(w / Math.max(w, d), 1, d / Math.max(w, d)); rf.position.y = h + h * 0.35; g.add(rf);
        const dr = new T.Mesh(new T.BoxGeometry(0.42, 0.8, 0.04), std({ color: 0x6b4226 })); dr.position.set(0, 0.4, d / 2 + 0.02); g.add(dr);
        const wm = new T.MeshBasicMaterial({ color: 0xffd27a, toneMapped: false });
        [[-w * 0.3, h * 0.6], [w * 0.3, h * 0.6]].forEach(([x, y]) => { const wn = new T.Mesh(new T.PlaneGeometry(0.42, 0.36), wm); wn.position.set(x, y, d / 2 + 0.02); g.add(wn); });
        return g;
      };
      const makeTree = () => { const g = new T.Group(); const tr = new T.Mesh(new T.CylinderGeometry(0.1, 0.14, 1.0, 10), std({ color: 0x7a5232 })); tr.position.y = 0.5; g.add(tr); const cr = new T.Mesh(new T.IcosahedronGeometry(0.75, 1), std({ color: 0x4f9a3d, roughness: 0.8, flatShading: true })); cr.position.y = 1.5; g.add(cr); return g; };

      // ---------------- worlds ----------------
      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(0x2a2350);
        scene.fog = new T.Fog(0x2a2350, 22, 70);
        const hemi = new T.HemisphereLight(0xdfe6ff, 0x3a3428, 0.95); scene.add(hemi);
        const key = new T.DirectionalLight(0xfff1dc, 2.2); key.position.set(-4, 9, 8); scene.add(key); scene.add(key.target);
        const W = { scene, hemi, key, k, el: [] };
        const add = (obj, a, b, base) => { scene.add(obj); W.el.push({ obj, a, b, s0: obj.scale.clone().multiplyScalar(base || 1) }); return obj; };
        W.groundM = std({ color: 0x5f9a4a, roughness: 0.95 });
        const ground = new T.Mesh(new T.CircleGeometry(40, 48), W.groundM); ground.rotation.x = -Math.PI / 2; scene.add(ground);
        for (let i = 0; i < 7; i++) { const h = new T.Mesh(new T.SphereGeometry(1, 20, 10), std({ color: new T.Color().setHSL(0.3, 0.25, 0.3 + 0.03 * (i % 3)), roughness: 1 })); h.scale.set(8 + (i % 3) * 3, 3 + (i % 2) * 2, 4); h.position.set(-30 + i * 10, -0.6, -26 - (i % 2) * 6); scene.add(h); }
        W.F = makeFig(scene, 0xffc21a);
        if (k === 0) {
          // FUN NOW: every checkpoint he buys or does something new, the last thing is gone
          const price = (txt, x, y, z, st) => { const sp = new T.Sprite(new T.SpriteMaterial({ map: labelTex(txt, "#d8382e", "#ffffff"), transparent: true, toneMapped: false })); sp.scale.set(1.7, 0.53, 1); sp.position.set(x, y, z); add(sp, st, st); return sp; };
          // YEAR 1: a new sports car and a party
          const car = makeCar(0xe0303a); car.position.set(2.2, 0, 0.6); car.rotation.y = -0.35; add(car, 0, 0);
          price("-$40K", 2.2, 2.0, 0.6, 0);
          W.friends = [0xff4fa3, 0x3ad7ff].map((c, i) => { const g = new T.Group(); const F = makeFig(g, c); g.position.set(-2.4 + i * 0.9, 0, -1.0 - 0.3 * i); g.rotation.y = -0.6 - 0.3 * i; add(g, 0, 0); return { g, F, ph: i * 1.3 }; });
          const disco = new T.Mesh(new T.IcosahedronGeometry(0.32, 1), std({ color: 0xdddddd, metalness: 0.6, roughness: 0.2, flatShading: true, emissive: 0x8877aa, emissiveIntensity: 0.6 })); disco.position.set(-1.2, 3.0, -0.6); add(disco, 0, 0); W.disco = disco;
          W.lights = [0xff4fa3, 0x3ad7ff, 0xb46bff, 0xffd23f, 0x7be07b, 0xff9b30].map((c, i) => { const sp = new T.Sprite(new T.SpriteMaterial({ map: spotTex, color: new T.Color(c), transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false })); sp.scale.setScalar(1.6); add(sp, 0, 0); return { sp, i }; });
          // YEAR 3: a beach holiday
          const sand = new T.Mesh(new T.CircleGeometry(2.6, 36), std({ color: 0xe8d39a, roughness: 1 })); sand.rotation.x = -Math.PI / 2; sand.position.set(0.6, 0.015, 0); add(sand, 1, 1);
          const palm = new T.Group(); const pt = new T.Mesh(new T.CylinderGeometry(0.08, 0.13, 2.4, 8), std({ color: 0x8a6238 })); pt.position.y = 1.2; pt.rotation.z = -0.12; palm.add(pt);
          for (let i = 0; i < 6; i++) { const lf = new T.Mesh(new T.ConeGeometry(0.22, 1.3, 4), std({ color: 0x3f9a3d, flatShading: true })); lf.position.set(0.15, 2.4, 0); lf.rotation.set(0, (i / 6) * Math.PI * 2, 1.25); lf.translateY(0.55); palm.add(lf); }
          palm.position.set(2.6, 0, -0.9); add(palm, 1, 1);
          const umb = new T.Group(); const us = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 1.9, 6), std({ color: 0xffffff })); us.position.y = 0.95; umb.add(us); const ut = new T.Mesh(new T.ConeGeometry(1.0, 0.45, 12), std({ color: 0xff5d8f, flatShading: true })); ut.position.y = 1.95; umb.add(ut); umb.position.set(-0.3, 0, -0.2); add(umb, 1, 1);
          const lounger = new T.Mesh(new T.BoxGeometry(1.5, 0.12, 0.55), std({ color: 0x3ad7ff })); lounger.position.set(-0.55, 0.35, 0.45); add(lounger, 1, 1);
          const bag = new T.Mesh(new T.BoxGeometry(0.5, 0.65, 0.25), std({ color: 0xffa62b })); bag.position.set(1.0, 0.33, 0.8); add(bag, 1, 1);
          price("-$8K", 0.6, 2.6, 0.2, 1);
          // YEAR 5: a giant TV and a console, on credit
          const couch = new T.Group(); const cs = new T.Mesh(new T.BoxGeometry(1.6, 0.42, 0.7), std({ color: 0x5b4b8a })); cs.position.y = 0.21; couch.add(cs); const cb = new T.Mesh(new T.BoxGeometry(1.6, 0.55, 0.2), std({ color: 0x4a3c74 })); cb.position.set(0, 0.6, -0.3); couch.add(cb); couch.position.set(-0.75, 0, 0.3); couch.rotation.y = 0.5; add(couch, 2, 2);
          const tv = new T.Group(); const scr = new T.Mesh(new T.BoxGeometry(2.4, 1.4, 0.08), std({ color: 0x111111 })); scr.position.y = 1.3; tv.add(scr); const glow = new T.Mesh(new T.PlaneGeometry(2.25, 1.25), new T.MeshBasicMaterial({ color: 0x5fb6ff, toneMapped: false })); glow.position.set(0, 1.3, 0.05); tv.add(glow); W.tvGlow = glow; const stand = new T.Mesh(new T.BoxGeometry(1.4, 0.5, 0.45), std({ color: 0x2a2a30 })); stand.position.y = 0.25; tv.add(stand); tv.position.set(2.0, 0, -0.7); tv.rotation.y = -0.6; add(tv, 2, 2);
          price("-$5K", 2.0, 2.45, -0.7, 2);
          const debt = new T.Sprite(new T.SpriteMaterial({ map: labelTex("DEBT", "#d8382e", "#ffffff"), transparent: true, toneMapped: false })); debt.scale.set(1.5, 0.47, 1); debt.position.set(-2.6, 2.2, -1.4); add(debt, 2, 4); W.debt = debt;
          const post = new T.Mesh(new T.BoxGeometry(0.08, 1.9, 0.08), std({ color: 0x6b5236 })); post.position.set(-2.6, 0.95, -1.45); add(post, 2, 4);
          // YEAR 10: a motorbike
          const bike = new T.Group(); const bm = std({ color: 0x1d1d22, roughness: 0.6 }); const red = std({ color: 0xff7a1a, metalness: 0.5, roughness: 0.3 });
          [-0.62, 0.62].forEach((x) => { const w = new T.Mesh(new T.TorusGeometry(0.3, 0.09, 10, 24), bm); w.position.set(x, 0.39, 0); bike.add(w); });
          const tank = new T.Mesh(new T.BoxGeometry(0.75, 0.3, 0.32), red); tank.position.set(0.05, 0.78, 0); bike.add(tank);
          const seat = new T.Mesh(new T.BoxGeometry(0.5, 0.1, 0.3), bm); seat.position.set(-0.4, 0.86, 0); bike.add(seat);
          const fork = new T.Mesh(new T.CylinderGeometry(0.035, 0.035, 0.75, 6), std({ color: 0xbbbbbb, metalness: 0.8 })); fork.position.set(0.55, 0.75, 0); fork.rotation.z = -0.35; bike.add(fork);
          const bar = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 0.6, 6), bm); bar.rotation.x = Math.PI / 2; bar.position.set(0.68, 1.1, 0); bike.add(bar);
          const eng = new T.Mesh(new T.BoxGeometry(0.45, 0.3, 0.28), std({ color: 0x777777, metalness: 0.7 })); eng.position.set(0, 0.5, 0); bike.add(eng);
          bike.position.set(1.7, 0, 0.3); bike.rotation.y = -0.3; add(bike, 3, 3, 1.3);
          price("-$15K", 1.7, 2.1, 0.3, 3);
          // YEAR 20: nothing left but a crate and the debt
          const rust = makeCar(0x7a4a2e); rust.paint.metalness = 0.05; rust.paint.roughness = 0.95; rust.position.set(2.2, 0, -0.4); rust.rotation.set(0, -0.35, 0.08); rust.wheels[1].visible = false; add(rust, 4, 4);
          const box = new T.Mesh(new T.BoxGeometry(0.55, 0.4, 0.45), std({ color: 0x8a6a44, roughness: 0.9 })); box.position.set(-0.75, 0.2, 0.2); add(box, 4, 4);
        } else {
          // HARD NOW: the same job every year - he builds his house, piece by piece, without a break
          const HX = 2.1, HZ = -0.8;
          W.slab = new T.Mesh(new T.BoxGeometry(2.8, 0.18, 2.2), std({ color: 0xa5a29a, roughness: 0.9 })); W.slab.position.set(HX, 0.09, HZ); scene.add(W.slab);
          W.frame = new T.Group(); const bmat = std({ color: 0xd9b27a, roughness: 0.7 });
          [[-1.25, -1.0], [1.25, -1.0], [-1.25, 1.0], [1.25, 1.0], [0, -1.0], [0, 1.0]].forEach(([x, z]) => { const p = new T.Mesh(new T.BoxGeometry(0.1, 1.8, 0.1), bmat); p.position.set(x, 0.9, z); W.frame.add(p); });
          W.frame.position.set(HX, 0.18, HZ); scene.add(W.frame);
          W.wallM = std({ color: 0xb8735a, roughness: 0.85 });
          W.walls = new T.Mesh(new T.BoxGeometry(2.6, 1.8, 2.0), W.wallM); W.walls.geometry.translate(0, 0.9, 0); W.walls.position.set(HX, 0.18, HZ); scene.add(W.walls);
          W.roof = new T.Mesh(new T.ConeGeometry(2.1, 1.3, 4), std({ color: 0xc0392b, roughness: 0.7 })); W.roof.geometry.translate(0, 0.65, 0); W.roof.rotation.y = Math.PI / 4; W.roof.position.set(HX, 1.98, HZ); W.roofS = [1.0, 1, 0.78]; scene.add(W.roof);
          W.door = new T.Group(); const dr = new T.Mesh(new T.BoxGeometry(0.45, 0.85, 0.04), std({ color: 0x6b4226 })); dr.position.set(0, 0.6, 1.02); W.door.add(dr);
          const wnm = new T.MeshBasicMaterial({ color: 0xffd27a, toneMapped: false });
          [-0.8, 0.8].forEach((x) => { const wn = new T.Mesh(new T.PlaneGeometry(0.45, 0.4), wnm); wn.position.set(x, 1.2, 1.02); W.door.add(wn); });
          W.door.position.set(HX, 0.18, HZ); scene.add(W.door);
          // the pile of bricks he works from
          W.bricks = new T.Group(); const brm = std({ color: 0xb8735a, roughness: 0.9 });
          for (let i = 0; i < 18; i++) { const b = new T.Mesh(new T.BoxGeometry(0.34, 0.14, 0.17), brm); b.position.set((i % 3) * 0.36 - 0.36, 0.07 + Math.floor(i / 6) * 0.15, (Math.floor(i / 3) % 2) * 0.19); W.bricks.add(b); }
          W.bricks.position.set(-1.6, 0, 0.6); scene.add(W.bricks);
          W.hmr = new T.Group(); const hh = new T.Mesh(new T.CylinderGeometry(0.02, 0.02, 0.4, 8), std({ color: 0x9a6b3c })); hh.position.y = -0.18; W.hmr.add(hh); const hd = new T.Mesh(new T.BoxGeometry(0.14, 0.07, 0.07), std({ color: 0x4a4f57, metalness: 0.7 })); hd.position.y = -0.38; W.hmr.add(hd); W.F.arms[0].b.add(W.hmr); W.hmr.position.y = -0.28;
          // YEAR 20: the payoff around the finished house
          const tree = makeTree(); tree.position.set(-2.6, 0, -1.6); add(tree, 4, 4);
          const tree2 = makeTree(); tree2.position.set(4.4, 0, -2.0); add(tree2, 4, 4, 1.3);
          const car = makeCar(0x2f6fb5); car.position.set(-2.3, 0, 0.9); car.rotation.y = 0.5; add(car, 4, 4, 0.85);
          W.family = [0x3ad7ff, 0xff7aa8].map((c, i) => { const g = new T.Group(); const F = makeFig(g, c); g.position.set(0.55 + i * 0.6, 0, 0.6 + i * 0.2); g.rotation.y = -1.2; add(g, 4, 4, i ? 0.62 : 0.95); return { g, F }; });
          W.sun = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0 }));
          W.sun.position.set(6, 6, -40); W.sun.scale.setScalar(45); scene.add(W.sun);
        }
        W.camera = new T.PerspectiveCamera(38, PW / PH, 0.1, 300);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      // sky and ground per stage: top goes from party night to grey dusk, bottom from grey dawn to golden
      const SKY = [[[0.17, 0.14, 0.33], [0.42, 0.66, 0.92], [0.24, 0.24, 0.36], [0.26, 0.27, 0.3], [0.16, 0.17, 0.2]],
                   [[0.45, 0.52, 0.62], [0.5, 0.6, 0.72], [0.55, 0.68, 0.82], [0.62, 0.76, 0.9], [0.98, 0.8, 0.55]]];
      const GRD = [[[0.37, 0.6, 0.29], [0.42, 0.56, 0.28], [0.5, 0.5, 0.3], [0.52, 0.45, 0.32], [0.45, 0.38, 0.3]],
                   [[0.45, 0.55, 0.32], [0.4, 0.6, 0.3], [0.37, 0.62, 0.29], [0.35, 0.65, 0.28], [0.37, 0.68, 0.3]]];
      const stageMix = (arr, s) => { const i = stIdx(s); const u = i > 0 ? eo(prog(s, ST[i], 0.6)) : 1; const a = arr[Math.max(0, i - 1)], b = arr[i]; return [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)]; };

      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.F, cam = W.camera;
        const st = stIdx(s), into = prog(s, ST[st], 0.5);
        W.el.forEach((e) => { const v = vis(s, e.a, e.b); e.obj.visible = v > 0.002; e.obj.scale.copy(e.s0).multiplyScalar(Math.max(0.002, v)); });
        P.reset(F);
        F.fig.position.set(-0.9, 0, 0.4); F.fig.rotation.set(0, -0.7, 0);
        if (k === 0) {
          if (st === 0) {
            W.friends.forEach((f) => { P.reset(f.F); P.dance(f.F, s + f.ph, 1); });
            W.lights.forEach(({ sp, i }) => { const a = s * (0.8 + 0.15 * i) + i * 1.05; sp.position.set(-1.2 + Math.cos(a) * 2.2, 0.06 + 1.4 * (i % 2), -0.4 + Math.sin(a) * 1.4); });
            W.disco.rotation.y = s * 1.5;
            P.dance(F, s, 1);
          } else if (st === 1) { F.fig.position.set(-0.75, 0, 0.45); F.fig.rotation.set(0, -0.3, 0); P.sit(F, 1, 0.55); F.torso.rotation.z = 0.35; F.arms.forEach((A, i) => { A.a.rotation.set((i ? -0.5 : 0.5), 0, 2.7); A.b.rotation.z = 2.3; }); }
          else if (st === 2) { F.fig.position.set(-0.75, 0, 0.3); F.fig.rotation.set(0, -0.2, 0); P.sit(F, 1, 0.55); F.torso.rotation.z = 0.1; F.arms.forEach((A, i) => { A.a.rotation.set((i ? 0.25 : -0.25), 0, 0.9); A.b.rotation.z = 1.0 + 0.12 * Math.sin(s * 18 + i); }); W.tvGlow.material.color.setHSL((s * 0.6) % 1, 0.7, 0.6); }
          else if (st === 3) { F.fig.position.set(0.2, 0, 0.9); F.fig.rotation.set(0, -0.6, 0); P.cheer(F, eo(into)); }
          else { F.fig.position.set(-0.75, 0, 0.55); P.sit(F, 1, 0.48); P.slump(F, eo(into)); }
        } else {
          // one job, all 17 seconds: slab, frame, walls, roof, door and windows, paint
          const ease = (a, d) => eio(prog(s, a, d));
          const slab = Math.max(0.002, ease(0.0, 1.6)); W.slab.scale.set(1, slab, 1); W.slab.position.y = 0.09 * slab;
          const fr = ease(1.2, 3.2); W.frame.visible = fr > 0.002; W.frame.scale.set(1, Math.max(0.002, fr), 1);
          const wl = ease(4.0, 7.6); W.walls.visible = wl > 0.002; W.walls.scale.set(1, Math.max(0.002, wl), 1);
          const rf = bko(prog(s, 11.6, 0.9)) * ease(11.2, 2.6); W.roof.visible = rf > 0.002; W.roof.scale.setScalar(Math.max(0.002, rf));
          const dw = bko(prog(s, 14.0, 0.6)); W.door.visible = dw > 0.002; W.door.scale.setScalar(Math.max(0.002, dw));
          const paint = ease(14.6, 2.2); W.wallM.color.setRGB(lerp(0.72, 0.95, paint), lerp(0.45, 0.91, paint), lerp(0.35, 0.83, paint));
          const left = 1 - prog(s, 0.5, 15.5); W.bricks.children.forEach((b, i) => { b.visible = i < Math.ceil(18 * left); });
          W.hmr.visible = s < ST[4];
          if (s < ST[4]) {
            // he moves along the wall as the house grows
            const wx = [0.3, 0.35, 0.4, 0.45][st];
            F.fig.position.set(wx, 0, 0.75); F.fig.rotation.set(0, -0.9, 0); P.hammer(F, s, 1);
          } else { F.fig.position.set(-0.2, 0, 0.7); F.fig.rotation.set(0, -0.7, 0); P.cheer(F, eo(prog(s, ST[4] + 0.6, 0.5))); W.family.forEach((f, i) => { P.reset(f.F); P.wave(f.F, s + i, 1); }); }
          W.sun.material.opacity = eo(prog(s, ST[4], 1.2));
        }
        const sk = stageMix(SKY[k], s), gr = stageMix(GRD[k], s);
        W.scene.background.setRGB(sk[0], sk[1], sk[2]); W.scene.fog.color.copy(W.scene.background); W.groundM.color.setRGB(gr[0], gr[1], gr[2]);
        // camera: a slow drift, and a quick punch-in at every new year; at YEAR 20 both pull back a little
        const punch = 1 + 0.28 * (1 - eo(prog(s, ST[st], 0.7))) * (st > 0 ? 1 : 0);
        const ang = 0.22 * Math.sin(s * 0.35) + (k === 0 ? -0.08 : 0.08);
        const fin = eio(prog(s, ST[4] + 0.3, 1.6));
        const d = (8.6 + 2.4 * fin) * punch;
        const look = V(0.6 + 0.4 * fin, 1.05 + 0.25 * fin, -0.3);
        const pos = V(look.x + Math.sin(ang) * d, 2.6 + 0.9 * fin, look.z + Math.cos(ang) * d);
        cam.position.copy(pos); cam.lookAt(look); cam.updateMatrixWorld();
        W.key.target.position.copy(look); W.key.target.updateMatrixWorld();
        const PN = PANELS[k];
        renderer.setViewport(0, 1920 - PN.top - PH, PW, PH); renderer.setScissor(0, 1920 - PN.top - PH, PW, PH);
        renderer.render(W.scene, cam);
      };
      const ynum = document.getElementById("ynum"), cy = document.getElementById("cy"), stamp = document.getElementById("stamp");
      const renderAt = (t) => {
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        renderWorld(0, t); renderWorld(1, t);
        renderer.setScissorTest(false);
        const y = YEARS[stIdx(t)];
        ynum.textContent = y; cy.textContent = "YEAR " + y; stamp.textContent = "YEAR " + y;
      };

      // ---------------- overlays ----------------
      const TOP = [85, 66, 46, 24, 7], BOT = [14, 34, 54, 80, 100];
      tl.set("#f0", { width: TOP[0] + "%" }, 0); tl.set("#f1", { width: BOT[0] + "%" }, 0);
      tl.set("#a0", { opacity: 1 }, 0);
      ST.forEach((t0, i) => {
        if (i > 0) {
          tl.to("#f0", { width: TOP[i] + "%", duration: 0.7, ease: "power3.out" }, t0 + 0.15);
          tl.to("#f1", { width: BOT[i] + "%", duration: 0.7, ease: "power3.out" }, t0 + 0.15);
          tl.fromTo("#c0 .y", { scale: 1.5 }, { scale: 1, duration: 0.35, ease: "back.out(2)", transformOrigin: "50% 50%" }, t0);
          tl.fromTo("#hud", { scale: 1.18 }, { scale: 1, duration: 0.35, ease: "back.out(2)", transformOrigin: "50% 50%" }, t0);
        }
        tl.fromTo("#stamp", { opacity: 0, scale: 1.8 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power3.out", transformOrigin: "50% 50%" }, t0 + (i === 0 ? 0.0 : 0.02));
        tl.to("#stamp", { opacity: 0, duration: 0.25 }, t0 + 0.75);
      });
      // the lead switches at YEAR 5
      tl.to("#a0", { opacity: 0, duration: 0.15 }, ST[2] + 0.5);
      tl.fromTo("#a1", { opacity: 0, scale: 1.6 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)", transformOrigin: "50% 50%" }, ST[2] + 0.55);
      tl.fromTo("#t0", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tTags);
      tl.fromTo("#t1", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tTags);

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
