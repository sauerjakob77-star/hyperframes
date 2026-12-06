"""Domino effect, split-screen, 15.2 s, hard loop. DON'T PUSH THE BIG ONE. PUSH THE SMALL ONE.
Top: the man pushes a 426 m domino with his hands, rams it, gives up. It never moves.
Bottom: he flicks a 5 mm domino. Each one is 1.5x the last (a domino can topple one about 1.5x
its size, Whitehead 1983). Domino 29 is 426 m, taller than the Eiffel Tower (330 m), and falls.
Run from the sound folder: python3 visuals_gen.py  (writes ../compositions/visuals.html)"""
import os
from common import HEAD, JS_PRE, JS_POST

DUR = 15.2
HERE = os.path.dirname(os.path.abspath(__file__))
MONO = '"JetBrains Mono", monospace'

body = f'''
    <style>
      .cap {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 58px; letter-spacing: 4px; color: #ffffff; line-height: 1.25; text-shadow: 0 4px 0 #000; }}
      .cap .y {{ color: #ffd23f; }}
      .tag {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 46px; letter-spacing: 4px; opacity: 0; }}
      .tag span {{ background: rgba(0,0,0,0.75); padding: 6px 22px; border-radius: 12px; }}
      .row {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; letter-spacing: 3px; }}
      .row .pl {{ display: inline-block; background: rgba(8,10,14,0.82); border-radius: 18px; padding: 4px 22px; }}
      .row .lb {{ font-size: 30px; color: #c9ced8; letter-spacing: 4px; vertical-align: 8px; }}
      #hud {{ position: absolute; left: 330px; top: 922px; width: 420px; height: 86px; border-radius: 43px; z-index: 2; background: #0b0d12; border: 4px solid #2a2f3a; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 48px; line-height: 78px; letter-spacing: 4px; color: #ffffff; }}
      #hud b {{ color: #ffd23f; }}
      .ms {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 76px; letter-spacing: 5px; opacity: 0; text-shadow: 0 5px 0 #000, 0 0 26px rgba(0,0,0,0.85); }}
      #fine {{ position: absolute; left: 0; top: 1190px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 28px; letter-spacing: 3px; color: #ffffff; opacity: 0; text-shadow: 0 2px 6px #000; }}
      #big {{ position: absolute; left: 0; top: 880px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; opacity: 0; }}
      #big .a {{ font-size: 120px; color: #7dff8a; letter-spacing: 4px; text-shadow: 0 6px 0 #000, 0 0 30px rgba(0,0,0,0.85); }}
      #big .b {{ font-size: 44px; color: #ffffff; letter-spacing: 4px; text-shadow: 0 4px 0 #000, 0 0 24px rgba(0,0,0,0.9); }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 200px">DON'T PUSH THE <span class="y">BIG</span> ONE.<br>PUSH THE <span class="y">SMALL</span> ONE.</div>
      <div class="row" style="top: 372px; color: #ffffff"><span class="pl"><span class="lb">MOVED</span> <span id="m0" style="color: #ff8f8f">0 CM</span></span></div>
      <div id="r1" class="row" style="top: 1022px; color: #ffd23f"><span class="pl"><span class="lb">HEIGHT</span> <span id="m1">5 MM</span></span></div>
      <div id="t0" class="tag" style="top: 790px; color: #ff8fb0"><span>HE PUSHED THE BIG ONE.</span></div>
      <div id="t1" class="tag" style="top: 1370px; color: #ffd23f"><span>HE STARTED SMALL.</span></div>
      <div id="s0" class="ms" style="top: 760px; color: #ff8f8f">NOTHING.</div>
      <div id="s1" class="ms" style="top: 1150px; color: #7dff8a">TALLER THAN HIM</div>
      <div id="big"><div class="a">426 M</div><div class="b">TALLER THAN THE EIFFEL TOWER.<br>FROM ONE 5 MM DOMINO.</div></div>
      <div id="hud">DOMINO <b id="dn">1</b>/29</div>
      <div id="fine">EACH DOMINO 1.5&times; THE LAST</div>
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
      const mkRnd = (s0) => { let seed = s0; return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let r = Math.imul(seed ^ (seed >>> 15), 1 | seed); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; }; };
      const V = (x, y, z) => new T.Vector3(x, y, z);

      const PW = 1080, PH = 600;
      const PANELS = [{ top: 355 }, { top: 975 }];
      const canvas = document.getElementById("v-gl");
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: true, logarithmicDepthBuffer: true });
      renderer.setPixelRatio(1);
      renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace;
      renderer.toneMapping = T.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.0;
      renderer.setClearColor(0x000000, 1);
      renderer.autoClear = false;
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; };
      const std = (o) => new T.MeshStandardMaterial(o);

      // ---------------- the chain ----------------
      // domino i: height 5 mm * 1.5^(i-1), width 0.5 h, thickness 0.17 h, gap 0.6 h -> it hits the next at asin(0.6)
      const NDOM = 29, H0 = 0.005, G = 1.5;
      const hOf = (c) => H0 * Math.pow(G, c - 1);
      const xOf = (c) => 0.0077 * (Math.pow(G, c - 1) - 1);        // back face of domino c (continuous)
      const A_HIT = Math.asin(0.6), A_REST = Math.acos(0.255);
      const TS = [0, 0.0]; const DS = [0];
      for (let i = 1; i <= NDOM; i++) { DS[i] = i < NDOM ? 0.2 + 0.013 * i : 1.7; TS[i + 1] = TS[i] + DS[i]; }
      const tLand = TS[NDOM] + DS[NDOM];
      const tBig = tLand + 0.12, tTags = tLand + 0.72;
      // angle of every domino at time s (computed from the last back to the first)
      const angles = (s) => {
        const a = [];
        for (let i = NDOM; i >= 1; i--) {
          const u = prog(s, TS[i], DS[i]);
          if (i === NDOM) { a[i] = (Math.PI / 2) * u * u; continue; }
          const a0 = i === 1 ? 0.12 : 0; const own = a0 + (A_HIT - a0) * Math.pow(u, 1.7);
          a[i] = u < 1 ? own : A_HIT + (A_REST - A_HIT) * clamp(a[i + 1] / A_REST, 0, 1);
        }
        return a;
      };
      const curIdx = (s) => { let i = 1; while (i < NDOM && s >= TS[i + 1]) i++; return i; };
      const camIdx = (s) => { if (s < TS[1]) return 1; const i = curIdx(s); return i + (i < NDOM ? prog(s, TS[i], DS[i]) : 0); };

      const pipTex = (top, bot, bg) => canvasTex(256, 512, (g, w, h) => {
        g.fillStyle = bg || "#121316"; g.fillRect(0, 0, w, h);
        g.strokeStyle = "#e9e6dc"; g.lineWidth = 10; g.beginPath(); g.moveTo(26, h / 2); g.lineTo(w - 26, h / 2); g.stroke();
        const P5 = { 1: [[0.5, 0.5]], 2: [[0.28, 0.25], [0.72, 0.75]], 3: [[0.28, 0.22], [0.5, 0.5], [0.72, 0.78]], 4: [[0.28, 0.25], [0.72, 0.25], [0.28, 0.75], [0.72, 0.75]], 5: [[0.28, 0.22], [0.72, 0.22], [0.5, 0.5], [0.28, 0.78], [0.72, 0.78]], 6: [[0.28, 0.2], [0.72, 0.2], [0.28, 0.5], [0.72, 0.5], [0.28, 0.8], [0.72, 0.8]] };
        g.fillStyle = "#f1eee6";
        [[top, 0], [bot, h / 2]].forEach(([n, oy]) => P5[n].forEach(([u, v]) => { g.beginPath(); g.arc(u * w, oy + 16 + v * (h / 2 - 32), 22, 0, 7); g.fill(); }));
      });
      const PIPS = [pipTex(3, 5), pipTex(6, 2), pipTex(4, 4), pipTex(1, 6)].map((t) => std({ map: t, roughness: 0.32, metalness: 0.1 }));
      const BLACK = std({ color: 0x121316, roughness: 0.32, metalness: 0.1 });
      const makeDomino = (parent, h, k) => {
        const t = 0.17 * h, w = 0.5 * h;
        const pv = new T.Group(); parent.add(pv);
        const m = new T.Mesh(new T.BoxGeometry(t, h, w), [PIPS[k % 4], PIPS[k % 4], BLACK, BLACK, BLACK, BLACK]); m.position.set(-t / 2, h / 2, 0); pv.add(m);
        return pv;
      };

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
        sit: (F, e, y) => { F.pelvis.position.y = lerp(F.pelvis.position.y, y, e); F.legs.forEach((L) => { L.a.rotation.z = lerp(L.a.rotation.z, 1.45, e); L.b.rotation.z = lerp(L.b.rotation.z, -1.35, e); }); },
        push: (F, s, e) => { const w = 0.03 * Math.sin(s * 19); F.pelvis.position.y = lerp(0.92, 0.84, e); F.torso.rotation.z = -0.42 * e + w; F.neck.rotation.z = 0.25 * e; F.arms.forEach((A, i) => { A.a.rotation.set((i ? -0.1 : 0.1) * e, 0, lerp(0.08, 1.95 + w, e)); A.b.rotation.z = lerp(0.15, 0.25, e); }); F.legs[0].a.rotation.z = lerp(0.02, 0.45, e); F.legs[0].b.rotation.z = lerp(-0.04, -0.6, e); F.legs[1].a.rotation.z = lerp(0.02, -0.55, e) + w; F.legs[1].b.rotation.z = -0.05; },
        run: (F, s, e) => { const c = Math.sin(s * 15); F.torso.rotation.z = -0.3 * e; F.legs.forEach((L, i) => { L.a.rotation.z = 0.75 * c * (i ? -1 : 1) * e; L.b.rotation.z = -0.5 * e * (1 + c * (i ? -1 : 1)) * 0.6; }); F.arms.forEach((A, i) => { A.a.rotation.z = lerp(0.08, -0.6 * c * (i ? -1 : 1), e); A.b.rotation.z = lerp(0.15, 1.4, e); }); F.pelvis.position.y = 0.92 - 0.05 * Math.abs(c) * e; },
        slump: (F, e) => { F.torso.rotation.z = lerp(F.torso.rotation.z, -0.55, e); F.neck.rotation.z = lerp(F.neck.rotation.z, -0.55, e); F.arms.forEach((A, i) => { A.a.rotation.set(lerp(A.a.rotation.x, (i ? -0.35 : 0.35), e), 0, lerp(A.a.rotation.z, 1.05, e)); A.b.rotation.z = lerp(A.b.rotation.z, 2.3, e); }); },
        awe: (F, e) => { F.torso.rotation.z = lerp(F.torso.rotation.z, 0.22, e); F.neck.rotation.z = lerp(F.neck.rotation.z, 0.55, e); F.arms.forEach((A, i) => { A.a.rotation.set((i ? -0.5 : 0.5) * e, 0, lerp(A.a.rotation.z, 0.9, e)); A.b.rotation.z = lerp(A.b.rotation.z, 0.9, e); }); },
        cheer: (F, e) => { F.neck.rotation.z = lerp(F.neck.rotation.z, 0.3, e); F.arms.forEach((A, i) => { A.a.rotation.set(lerp(A.a.rotation.x, (i ? -1 : 1) * 0.35, e), 0, lerp(A.a.rotation.z, i ? 2.7 : 2.8, e)); A.b.rotation.z = lerp(A.b.rotation.z, 0.15, e); }); },
      };

      // ---------------- scenery: things with a known size ----------------
      const makeHouse = (w, h, d, wall, roofC) => {
        const g = new T.Group();
        const wl = new T.Mesh(new T.BoxGeometry(w, h, d), std({ color: wall, roughness: 0.8 })); wl.position.y = h / 2; g.add(wl);
        const rf = new T.Mesh(new T.ConeGeometry(Math.max(w, d) * 0.78, h * 0.7, 4), std({ color: roofC, roughness: 0.7 })); rf.rotation.y = Math.PI / 4; rf.scale.set(w / Math.max(w, d), 1, d / Math.max(w, d)); rf.position.y = h + h * 0.35; g.add(rf);
        const wm = new T.MeshBasicMaterial({ color: 0xffd27a, toneMapped: false });
        [[-w * 0.3, h * 0.6], [w * 0.3, h * 0.6], [-w * 0.3, h * 0.25]].forEach(([x, y]) => { const wn = new T.Mesh(new T.PlaneGeometry(w * 0.16, h * 0.18), wm); wn.position.set(x, y, d / 2 + 0.02); g.add(wn); });
        const dr = new T.Mesh(new T.PlaneGeometry(w * 0.14, h * 0.38), std({ color: 0x6b4226 })); dr.position.set(w * 0.1, h * 0.19, d / 2 + 0.02); g.add(dr);
        return g;
      };
      const makeTree = (s) => { const g = new T.Group(); const tr = new T.Mesh(new T.CylinderGeometry(0.1, 0.14, 1.0, 10), std({ color: 0x7a5232 })); tr.position.y = 0.5; g.add(tr); const cr = new T.Mesh(new T.IcosahedronGeometry(0.75, 1), std({ color: 0x4f9a3d, roughness: 0.8, flatShading: true })); cr.position.y = 1.5; g.add(cr); g.scale.setScalar(s); return g; };
      const scenery = (scene, ox) => {
        const r = mkRnd(7);
        for (let i = 0; i < 26; i++) { const t = makeTree(2.4 + r() * 1.6); t.position.set(ox + 4 + i * 2.6 + r() * 2, 0, -7 - r() * 14); scene.add(t); }
        for (let i = 0; i < 9; i++) { const hs = makeHouse(7, 5.5, 6, [0xe9dcc4, 0xd8c7a8, 0xc9d3dc][i % 3], [0xa4473a, 0x5b4a3e][i % 2]); hs.position.set(ox + 10 + i * 9, 0, -16 - (i % 2) * 7); hs.rotation.y = (r() - 0.5) * 0.3; scene.add(hs); }
        const twr = std({ color: 0x7f8ea3, roughness: 0.6, metalness: 0.2 });
        for (let i = 0; i < 30; i++) { const hh = 40 + r() * 110, ww = 22 + r() * 26; const b = new T.Mesh(new T.BoxGeometry(ww, hh, ww), twr); b.position.set(ox + 260 + i * 34 + r() * 10, hh / 2, -620 - r() * 260); scene.add(b); }
        // a 330 m lattice-free tapered tower for scale
        const tw = new T.Mesh(new T.CylinderGeometry(2, 62, 330, 4, 1), std({ color: 0x4a4f5a, roughness: 0.7 })); tw.position.set(ox + 1050, 165, -520); tw.rotation.y = Math.PI / 4; scene.add(tw);
        for (let i = 0; i < 14; i++) { const m = new T.Mesh(new T.ConeGeometry(900 + r() * 700, 500 + r() * 600, 7), std({ color: new T.Color().setHSL(0.6, 0.12, 0.55 + r() * 0.08), roughness: 1, flatShading: true })); const a = -2.6 + i * 0.4; m.position.set(ox + 300 + Math.cos(a) * 5200, 150, Math.sin(a) * 5200); scene.add(m); }
      };

      // ---------------- worlds ----------------
      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(k ? 0x9cc3e6 : 0x8d99a8);
        scene.fog = new T.Fog(scene.background.getHex(), 10, 100);
        scene.add(new T.HemisphereLight(0xdfe6ff, 0x3a3428, 1.1));
        const key = new T.DirectionalLight(0xfff1dc, 2.2); key.position.set(-4, 9, 8); scene.add(key);
        const ground = new T.Mesh(new T.CircleGeometry(20000, 64), std({ color: k ? 0x6aa452 : 0x7d8a6a, roughness: 0.95 })); ground.rotation.x = -Math.PI / 2; scene.add(ground);
        const W = { scene, k };
        W.F = makeFig(scene, 0xffc21a);
        if (k === 1) {
          W.dom = []; for (let i = 1; i <= NDOM; i++) { const d = makeDomino(scene, hOf(i), i); d.position.x = xOf(i) + 0.17 * hOf(i); W.dom[i] = d; }
          // his finger flicks the first one
          W.finger = new T.Group(); scene.add(W.finger);
          const fm = new T.Mesh(new T.CapsuleGeometry(0.0045, 0.05, 6, 14), std({ color: 0xf4f4f2, roughness: 0.5 })); fm.rotation.z = Math.PI / 2; fm.position.x = -0.03; W.finger.add(fm);
          scenery(scene, 0);
        } else {
          // one 426 m domino, its face at x = 0
          W.slab = makeDomino(scene, hOf(NDOM), 0); W.slab.children[0].material = W.slab.children[0].material.map((m, j) => (j < 2 ? std({ map: pipTex(3, 5, "#30343c"), roughness: 0.35, metalness: 0.1 }) : std({ color: 0x30343c, roughness: 0.35, metalness: 0.1 }))); W.slab.position.x = 0.17 * hOf(NDOM); W.slab.rotation.y = 0;
          scenery(scene, -120);
        }
        W.camera = new T.PerspectiveCamera(38, PW / PH, 0.001, 100000);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      // the top man's routine: push (0-6.8), two run-ups (6.8-10), then he sits with his head in his hands
      const RAM = [6.8, 8.4], RAMD = 1.6;
      const topPose = (F, s) => {
        P.reset(F); F.fig.rotation.set(0, 0, 0);
        const r = RAM.findIndex((a) => s >= a && s < a + RAMD);
        if (s < RAM[0]) { F.fig.position.set(-0.86, 0, 0); P.push(F, s, 1); return; }
        if (r >= 0) {
          const u = s - RAM[r];
          if (u < 0.45) { const e = eio(u / 0.45); F.fig.position.set(lerp(-0.86, -3.2, e), 0, 0); P.run(F, -s, 0.6); return; }
          if (u < 0.8) { const e = (u - 0.45) / 0.35; F.fig.position.set(lerp(-3.2, -0.42, e * e), 0, 0); P.run(F, s, 1); F.arms[0].a.rotation.z = 0.2; return; }
          const e = eo(prog(u, 0.8, 0.35)); const up = eio(prog(u, 1.25, 0.35));
          F.fig.position.set(lerp(-0.42, -1.6, e), 0.35 * Math.sin(Math.PI * e) * (1 - up), 0); F.fig.rotation.z = 0.35 * (1 - e) * (1 - up);
          P.sit(F, (1 - up) * e, 0.26); F.arms.forEach((A) => { A.a.rotation.z = -0.6 * (1 - up); });
          return;
        }
        const e = eio(prog(s, RAM[1] + RAMD, 0.5));
        F.fig.position.set(lerp(-0.86, -1.3, e), 0, 0); P.sit(F, e, 0.26); P.slump(F, eo(prog(s, RAM[1] + RAMD + 0.3, 0.5)));
      };

      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.F, cam = W.camera;
        let look, dist, ang, elev;
        if (k === 0) {
          topPose(F, s);
          // close-up of the push, a reveal of how big the thing is, back in for the run-ups
          const out = eio(prog(s, 2.9, 1.6)) * (1 - eio(prog(s, 5.0, 1.4)));
          const lg = Math.log(4.2) + out * (Math.log(1500) - Math.log(4.2));
          dist = Math.exp(lg) + (s > RAM[0] - 0.3 ? 1.2 * eio(prog(s, RAM[0] - 0.3, 0.5)) : 0) + 1.0 * eio(prog(s, RAM[1] + RAMD, 1.2));
          look = V(lerp(-0.9, 120, out), lerp(1.05, 210, out), lerp(0, -40, out));
          if (s > RAM[0] - 0.3) look.x = lerp(-0.9, -1.6, eio(prog(s, RAM[0] - 0.3, 0.5)));
          ang = 0.12 + 0.6 * out; elev = 0.12 + 0.16 * out;
          // impact shake
          RAM.forEach((a) => { const u = s - (a + 0.8); if (u > 0 && u < 0.35) { const sh = 0.05 * (1 - u / 0.35); look.y += sh * Math.sin(u * 90); } });
        } else {
          const a = angles(s);
          for (let i = 1; i <= NDOM; i++) W.dom[i].rotation.z = -a[i];
          // finger: in from the left at frame 0, taps the first domino at 0.25 s, pulls back
          const fu = prog(s, 0, 0.25), back = eio(prog(s, 0.4, 0.6));
          W.finger.position.set(lerp(-0.011, -0.0008, fu * fu) - 0.05 * back, 0.0042 + 0.002 * back, 0.0005);
          W.finger.visible = false;
          // the man watches from beside domino 16, steps back as it towers over him, cheers at the end
          P.reset(F); F.fig.position.set(xOf(16) - 0.4, 0, 1.05); F.fig.rotation.set(0, -2.6, 0);
          P.awe(F, eio(prog(s, TS[15], 0.5)));
          if (s > TS[16]) { const e = eo(prog(s, TS[16], 0.4)); F.fig.position.x -= 0.5 * e; F.fig.position.z += 0.4 * e; }
          P.cheer(F, eio(prog(s, tLand, 0.5)));
          const c = camIdx(s), h = hOf(c);
          const fin = eio(prog(s, TS[NDOM], 2.2));
          look = V(xOf(c) + 0.35 * h, 0.42 * h, 0);
          dist = h * lerp(3.0, 4.6, fin);
          if (s < 0.5) { const p = eo(prog(s, 0, 0.5)); dist = h * lerp(2.2, 3.0, p); }
          look.y = lerp(look.y, 0.36 * h, fin);
          ang = 0.6 - 0.1 * fin; elev = 0.22 + 0.06 * fin;
          const land = s - tLand; if (land > 0 && land < 0.7) { const sh = 0.012 * dist * (1 - land / 0.7); look.y += sh * Math.sin(land * 70); look.x += sh * 0.6 * Math.cos(land * 55); }
        }
        cam.position.set(look.x - Math.sin(ang) * dist, look.y + elev * dist, Math.cos(ang) * dist);
        cam.near = dist * 0.01; cam.far = dist * 400 + 12000; cam.updateProjectionMatrix();
        cam.lookAt(look); cam.updateMatrixWorld();
        W.scene.fog.near = dist * 6; W.scene.fog.far = dist * 60 + 50;
        const PN = PANELS[k];
        renderer.setViewport(0, 1920 - PN.top - PH, PW, PH); renderer.setScissor(0, 1920 - PN.top - PH, PW, PH);
        renderer.render(W.scene, cam);
      };
      const fmtH = (h) => {
        if (h < 0.01) return (Math.round(h * 10000) / 10) + " MM";
        if (h < 1) return (h < 0.1 ? (Math.round(h * 1000) / 10) : Math.round(h * 100)) + " CM";
        return (h < 10 ? (Math.round(h * 10) / 10) : Math.round(h)) + " M";
      };
      const dn = document.getElementById("dn"), m1 = document.getElementById("m1");
      const renderAt = (t) => {
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        renderWorld(0, t); renderWorld(1, t);
        renderer.setScissorTest(false);
        const i = t < TS[1] ? 1 : curIdx(t); dn.textContent = i; m1.textContent = fmtH(hOf(i));
      };

      // ---------------- overlays ----------------
      const stamp = (sel, txt, at, hold) => { tl.set(sel, { textContent: txt }, at); tl.fromTo(sel, { opacity: 0, scale: 1.7 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power3.out", transformOrigin: "50% 50%", immediateRender: false }, at); tl.to(sel, { opacity: 0, duration: 0.25 }, at + hold); };
      stamp("#s0", "NOTHING.", RAM[0] + 0.8, 0.7);
      stamp("#s0", "STILL NOTHING.", RAM[1] + 0.8, 0.9);
      stamp("#s1", "TALLER THAN HIM", TS[16], 0.9);
      stamp("#s1", "HOUSE-SIZED", TS[20], 0.8);
      stamp("#s1", "12 STORIES", TS[23], 0.8);
      stamp("#s1", "A SKYSCRAPER", TS[26], 0.8);
      [RAM[0] + 0.8, RAM[1] + 0.8].forEach((a) => tl.fromTo("#m0", { scale: 1.5 }, { scale: 1, duration: 0.3, ease: "power2.out", immediateRender: false }, a));
      tl.to(["#hud", "#r1"], { opacity: 0, duration: 0.2 }, tBig);
      tl.fromTo("#big", { opacity: 0, scale: 1.6 }, { opacity: 1, scale: 1, duration: 0.3, ease: "power3.out", transformOrigin: "50% 50%" }, tBig);
      tl.fromTo("#fine", { opacity: 0 }, { opacity: 1, duration: 0.3 }, tBig + 0.25);
      tl.fromTo("#t0", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tTags);
      tl.fromTo("#t1", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tTags);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

pre = JS_PRE.replace("/*TIMING*/{}/*END*/", '/*TIMING*/{"duration":%s,"lines":[]}/*END*/' % DUR) + f"      const DURX = {DUR};\n"
root = ('  <div id="root" data-composition-id="visuals" data-width="1080" data-height="1920" data-layout-allow-overlap data-layout-allow-overflow>\n'
        + body + '\n  </div>\n\n')
init = '      ["v-bg", "v-ov"].forEach((b) => tl.set("#" + b, { opacity: 0 }, 0));\n'
open(os.path.join(HERE, "..", "compositions", "visuals.html"), "w").write(HEAD + root + pre + init + js + JS_POST)
print("ok")
