"""Coffee vs invest, split-screen, 18.6 s, hard loop. WHO'S WINNING? The same man, two lives, five checkpoints: YEAR 1, 3, 5, 10, 20.
Top: FUN NOW - party, new car, friends, cash; then the car rusts, friends leave, debt, a tent, a ruin.
Bottom: HARD NOW - desk, books, a coin jar; then a foundation, a frame, a house, a big house at sunrise.
A LIFE bar per side and an AHEAD badge that switches sides at YEAR 5; the question in the caption follows the year.
Run from the sound folder: python3 visuals_gen.py  (writes ../compositions/visuals.html)"""
import os
from common import HEAD, JS_PRE, JS_POST

DUR = 18.6
HERE = os.path.dirname(os.path.abspath(__file__))
MONO = '"JetBrains Mono", monospace'

body = f'''
    <style>
      .cap {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 62px; letter-spacing: 5px; color: #ffffff; line-height: 1.25; text-shadow: 0 4px 0 #000; }}
      .cap .y {{ color: #ffd23f; }}
      .tag {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 46px; letter-spacing: 4px; opacity: 0; }}
      .tag span {{ background: rgba(0,0,0,0.75); padding: 6px 22px; border-radius: 12px; }}
      .row {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; letter-spacing: 3px; }}
      .row .pl {{ display: inline-block; background: rgba(8,10,14,0.82); border-radius: 18px; padding: 4px 22px; }}
      .ah {{ display: inline-block; vertical-align: 8px; margin-left: 14px; height: 46px; padding: 0 14px; border-radius: 10px; background: #ffd23f; color: #16120a; font-family: {MONO}; font-weight: 800; font-size: 28px; line-height: 46px; letter-spacing: 3px; opacity: 0; }}
      #hud {{ position: absolute; left: 375px; top: 922px; width: 330px; height: 86px; border-radius: 43px; z-index: 2; background: #0b0d12; border: 4px solid #2a2f3a; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; line-height: 78px; letter-spacing: 4px; color: #ffffff; }}
      #hud b {{ color: #ffd23f; }}
      .ms {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 80px; letter-spacing: 5px; opacity: 0; text-shadow: 0 5px 0 #000, 0 0 26px rgba(0,0,0,0.85); }}
      .row .lb {{ font-size: 30px; color: #c9ced8; letter-spacing: 4px; vertical-align: 8px; }}
      #fine {{ position: absolute; left: 0; top: 1092px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 26px; letter-spacing: 3px; color: #ffffff; opacity: 0; text-shadow: 0 2px 6px #000; }}
      #stamp {{ position: absolute; left: 0; top: 1150px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 96px; letter-spacing: 6px; color: #ffd23f; opacity: 0; text-shadow: 0 6px 0 #000, 0 0 30px rgba(0,0,0,0.85); }}
      #big {{ position: absolute; left: 0; top: 880px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; opacity: 0; }}
      #big .a {{ font-size: 110px; color: #7dff8a; letter-spacing: 4px; text-shadow: 0 6px 0 #000, 0 0 30px rgba(0,0,0,0.85); }}
      #big .b {{ font-size: 50px; color: #ffffff; letter-spacing: 5px; text-shadow: 0 4px 0 #000, 0 0 24px rgba(0,0,0,0.9); }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 200px">YOUR DAILY COFFEE<br>COSTS <span class="y">$530,000</span>.</div>
      <div class="row" style="top: 372px; color: #ffffff"><span class="pl"><span class="lb">SPENT</span> <span id="m0" style="color: #ff8f8f">$0</span></span></div>
      <div id="r1" class="row" style="top: 1022px; color: #ffd23f"><span class="pl"><span class="lb">WORTH</span> <span id="m1">$0</span></span></div>
      <div id="t0" class="tag" style="top: 790px; color: #ff8fb0"><span>HE DRANK IT.</span></div>
      <div id="t1" class="tag" style="top: 1370px; color: #ffd23f"><span>HE INVESTED IT.</span></div>
      <div id="s0" class="ms" style="top: 760px; color: #ff8f8f">5,000 CUPS</div>
      <div id="s1" class="ms" style="top: 1150px; color: #7dff8a">$100,000</div>
      <div id="big"><div class="a">$530,924</div><div class="b">FROM $5 A DAY. 40 YEARS.</div></div>
      <div id="hud">YEAR <b id="yn">1</b></div>
      <div id="fine">AT 8% AVG. YEARLY RETURN</div>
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

      const PW = 1080, PH = 600;
      const PANELS = [{ top: 355 }, { top: 975 }];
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


      // ---------------- the 40 years ----------------
      const Y0 = 0.3, YD = 0.4;                         // one year every 0.4 s
      const yrs = (s) => clamp((s - Y0) / YD, 0, 40);   // years elapsed
      const MON = 5 * 365 / 12, RM = 0.08 / 12;         // $152.08 a month at 8% a year
      const worth = (y) => MON * (Math.pow(1 + RM, 12 * y) - 1) / RM;
      const spent = (y) => 1825 * y;
      const tY = (y) => Y0 + y * YD;
      const tEnd = tY(40), tBig = tEnd + 0.12, tTags = tEnd + 0.7;
      const MS_TOP = [[13.7, "5,000 CUPS"], [27.4, "10,000 CUPS"]];
      const MS_BOT = [[21.11, "$100,000"], [31.12, "$250,000"]];
      const vis2 = (s, a, b) => { const inn = bko(prog(s, a, 0.45)); const out = b == null ? 1 : 1 - eo(prog(s, b, 0.3)); return Math.max(0, inn * out); };

      // a mound of n pieces: grid cells sorted by distance + height, so the pile grows as a cone
      const mound = (n, sx, sz, h, slope, seed) => {
        const r = mkRnd(seed), c = [];
        for (let y = 0; y < 26; y++) for (let i = -16; i <= 16; i++) for (let j = -16; j <= 16; j++) {
          const x = i * sx, z = j * sz; c.push({ x, y: y * h, z, k: Math.hypot(x, z * 1.15) + y * h * slope + r() * 0.04, ry: (r() - 0.5) * 0.5 });
        }
        c.sort((p, q) => p.k - q.k); return c.slice(0, n);
      };
      const M4 = new T.Matrix4(), Q = new T.Quaternion(), EU = new T.Euler(), SC = new T.Vector3(1, 1, 1), PV = new T.Vector3();
      const pile = (scene, geo, mat, cells, ox, oz) => { const m = new T.InstancedMesh(geo, mat, cells.length); m.instanceMatrix.setUsage(T.DynamicDrawUsage); m.frustumCulled = false; scene.add(m); return { m, cells, ox, oz, fall: 1.6 }; };
      // show pieces 1..n; piece i lands at day a(i) and falls in from above
      const drawPile = (P, df, aOf, cnt, shrink) => {
        let k = 0;
        for (let i = 0; i < P.cells.length; i++) {
          const a = aOf(i + 1); if (i >= cnt) break;
          const u = clamp((df - a) / 0.45, 0, 1); const c = P.cells[i];
          const fall = P.fall * Math.pow(1 - eo(u), 2);
          PV.set(P.ox + c.x, c.y + fall, P.oz + c.z); EU.set(0, c.ry, 0); Q.setFromEuler(EU); SC.setScalar(Math.max(0.001, shrink));
          M4.compose(PV, Q, SC); P.m.setMatrixAt(k++, M4);
        }
        P.m.count = k; P.m.instanceMatrix.needsUpdate = true;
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
      const bundleTex = canvasTex(256, 128, (g, w, h) => { g.fillStyle = "#5f9e5a"; g.fillRect(0, 0, w, h); g.strokeStyle = "#2f6a33"; g.lineWidth = 6; g.strokeRect(10, 10, w - 20, h - 20); g.fillStyle = "#e8e2c4"; g.fillRect(w / 2 - 22, 0, 44, h); g.fillStyle = "#2f6a33"; g.beginPath(); g.arc(w / 2 - 70, h / 2, 22, 0, 7); g.fill(); g.beginPath(); g.arc(w / 2 + 70, h / 2, 22, 0, 7); g.fill(); });
      const bundleMat = new T.MeshStandardMaterial({ map: bundleTex, roughness: 0.75 });
      const BUNDLE = new T.BoxGeometry(0.5, 0.16, 0.24); BUNDLE.translate(0, 0.08, 0);
      // a takeaway cup lying on its side: white cup with a brown sleeve and lid
      const cupTex = canvasTex(256, 128, (g, w, h) => { g.fillStyle = "#f4f1ea"; g.fillRect(0, 0, w, h); g.fillStyle = "#8a5a36"; g.fillRect(0, 44, w, 46); g.fillStyle = "#4a2e1c"; g.fillRect(0, 0, w, 16); });
      const cupMat = new T.MeshStandardMaterial({ map: cupTex, roughness: 0.6 });
      const CUP = new T.CylinderGeometry(0.13, 0.1, 0.34, 14); CUP.rotateZ(Math.PI / 2); CUP.translate(0, 0.12, 0);
      const CUPUP = new T.CylinderGeometry(0.075, 0.058, 0.2, 14);
      const steamTex = radial([[0, "rgba(255,255,255,0.55)"], [0.5, "rgba(255,255,255,0.18)"], [1, "rgba(255,255,255,0)"]]);
      const billTex = canvasTex(256, 112, (g, w, h) => { g.fillStyle = "#7dbb72"; g.fillRect(0, 0, w, h); g.strokeStyle = "#2f6a33"; g.lineWidth = 6; g.strokeRect(8, 8, w - 16, h - 16); g.fillStyle = "#2f6a33"; g.font = "800 64px 'JetBrains Mono', monospace"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("5", w / 2, h / 2 + 3); });
      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(k ? 0x8fb4dc : 0x6d5a4a);
        scene.fog = new T.Fog(scene.background.getHex(), 22, 70);
        const hemi = new T.HemisphereLight(0xdfe6ff, 0x3a3428, 1.0); scene.add(hemi);
        const key = new T.DirectionalLight(0xfff1dc, 2.3); key.position.set(-4, 9, 8); scene.add(key); scene.add(key.target);
        const W = { scene, hemi, key, k, el: [] };
        W.groundM = std({ color: k ? 0x6aa452 : 0x8a8f94, roughness: 0.95 });
        const ground = new T.Mesh(new T.CircleGeometry(40, 48), W.groundM); ground.rotation.x = -Math.PI / 2; scene.add(ground);
        for (let i = 0; i < 7; i++) { const h = new T.Mesh(new T.SphereGeometry(1, 20, 10), std({ color: k ? new T.Color().setHSL(0.3, 0.25, 0.3 + 0.03 * (i % 3)) : new T.Color().setHSL(0.08, 0.12, 0.32 + 0.03 * (i % 3)), roughness: 1 })); h.scale.set(8 + (i % 3) * 3, 3 + (i % 2) * 2, 4); h.position.set(-30 + i * 10, -0.6, -26 - (i % 2) * 6); scene.add(h); }
        W.F = makeFig(scene, 0xffc21a);
        W.hand = new T.Group(); W.F.arms[1].b.add(W.hand); W.hand.position.y = -0.32;
        if (k === 0) {
          // a coffee kiosk, a cup in his hand every day, and the empties piling up
          const kiosk = new T.Group();
          const kb = new T.Mesh(new T.BoxGeometry(1.6, 1.1, 0.8), std({ color: 0x3b2a20, roughness: 0.8 })); kb.position.y = 0.55; kiosk.add(kb);
          const aw = new T.Mesh(new T.BoxGeometry(1.8, 0.08, 1.0), std({ color: 0xd8382e })); aw.position.set(0, 2.1, 0.1); kiosk.add(aw);
          [-0.75, 0.75].forEach((x) => { const p = new T.Mesh(new T.BoxGeometry(0.06, 1.0, 0.06), std({ color: 0x2a2a2a })); p.position.set(x, 1.6, 0.4); kiosk.add(p); });
          const sign = new T.Mesh(new T.PlaneGeometry(1.4, 0.42), new T.MeshBasicMaterial({ map: labelTex("COFFEE $5", "#ffd23f", "#16120a"), toneMapped: false })); sign.position.set(0, 2.42, 0.5); kiosk.add(sign);
          kiosk.position.set(-2.4, 0, -1.4); kiosk.rotation.y = 0.35; scene.add(kiosk);
          W.pile = pile(scene, CUP, cupMat, mound(620, 0.36, 0.28, 0.2, 1.2, 21), 1.0, -0.6);
          W.pile.fall = 1.8;
          W.cup = new T.Mesh(CUPUP, cupMat); W.cup.position.y = -0.06; W.cup.scale.setScalar(1.6); W.hand.add(W.cup);
          W.steam = new T.Sprite(new T.SpriteMaterial({ map: steamTex, transparent: true, depthWrite: false })); W.steam.scale.setScalar(0.35); scene.add(W.steam);
        } else {
          // a $5 bill in his hand every day, and the money growing on its own
          W.pile = pile(scene, BUNDLE, bundleMat, mound(560, 0.51, 0.25, 0.16, 1.1, 17), 0.8, -0.6);
          W.pile.fall = 1.6;
          W.bill = new T.Mesh(new T.BoxGeometry(0.32, 0.012, 0.15), new T.MeshStandardMaterial({ map: billTex, roughness: 0.8 })); W.bill.position.y = -0.04; W.hand.add(W.bill);
          const sun = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0 }));
          sun.position.set(6, 7, -40); sun.scale.setScalar(40); scene.add(sun); W.sun = sun;
        }
        let m = 0; W.peak = W.pile.cells.map((c) => (m = Math.max(m, c.y)));
        W.camera = new T.PerspectiveCamera(38, PW / PH, 0.1, 300);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.F, cam = W.camera;
        const y = yrs(s), fin = eio(prog(s, tEnd, 1.2)), hk = eio(prog(s, 0.9, 0.9));
        P.reset(F);
        // the daily rhythm: one gesture every 0.8 s (2 years of film)
        const ph = ((s + 0.04) / 0.8) % 1, lift = Math.sin(Math.PI * clamp(ph / 0.55, 0, 1));
        let n, topH;
        if (k === 0) {
          n = Math.min(620, Math.ceil(y * 15.5));                   // one cup on screen = ~24 real cups
          drawPile(W.pile, y, (i) => i / 15.5, n, 1);
          topH = W.peak[Math.max(0, n - 1)] + 0.25;
          if (s < tEnd) {
            F.fig.position.set(-0.9, 0, 0.7); F.fig.rotation.set(0, -0.4, 0);
            // sip: the cup comes up to his mouth, then he tosses it onto the pile
            F.arms[1].a.rotation.set(0.15, 0, lerp(0.35, 2.2, lift)); F.arms[1].b.rotation.z = lerp(0.3, 2.3, lift);
            F.neck.rotation.z = 0.2 * lift; W.cup.visible = ph < 0.7;
            const tired = y / 40; F.torso.rotation.z = -0.25 * tired; F.neck.rotation.z -= 0.25 * tired;
          } else {
            // he ends up sitting on his mountain of empty cups
            const j = eio(prog(s, tEnd, 0.8));
            F.fig.position.set(lerp(-0.9, 1.0, j), (topH - 0.45) * j + 0.5 * Math.sin(j * Math.PI), lerp(0.7, -0.6, j)); F.fig.rotation.set(0, -0.4, 0);
            P.sit(F, j, 0.55); P.slump(F, eo(prog(s, tEnd + 0.6, 0.5))); W.cup.visible = true;
            F.arms[1].a.rotation.z = 0.6; F.arms[1].b.rotation.z = 1.2;
          }
          W.hand.updateMatrixWorld(true); W.cup.getWorldPosition(W.steam.position); W.steam.position.y += 0.2 + 0.05 * Math.sin(s * 9);
          W.steam.material.opacity = W.cup.visible ? 0.8 : 0;
          const look = V(lerp(lerp(-0.85, 0.1, hk), 0.8, fin), lerp(lerp(1.3, 0.9, hk), 2.3, fin), lerp(0.6, -0.2, hk));
          const dist = lerp(lerp(2.6, 5.6, hk), 7.4, eio(y / 40)) + 1.6 * fin;
          const ang = -0.15 + 0.1 * Math.sin(s * 0.35);
          cam.position.set(look.x + Math.sin(ang) * dist, look.y + 2.2 * dist / 8, look.z + Math.cos(ang) * dist);
        } else {
          n = Math.min(560, Math.max(1, Math.ceil(worth(y) / 1000)));  // one bundle = $1,000
          const yOf = (i) => { const v = i * 1000; return Math.log(1 + v * RM / MON) / Math.log(1 + RM) / 12; };
          drawPile(W.pile, y, yOf, n, 1);
          topH = W.peak[Math.max(0, n - 1)] + 0.16;
          if (s < tEnd) {
            F.fig.position.set(-1.0, 0, 0.6); F.fig.rotation.set(0, -0.5, 0);
            // he lays a $5 bill down every day
            F.arms[1].a.rotation.set(0.1, 0, lerp(0.6, 1.4, lift)); F.arms[1].b.rotation.z = lerp(0.2, 0.9, lift); F.torso.rotation.z = -0.12 * lift; F.neck.rotation.z = -0.2 * lift;
            W.bill.visible = ph < 0.6;
          } else {
            const j = eio(prog(s, tEnd, 0.9));
            F.fig.position.set(lerp(-1.0, 0.8, j), topH * j + 0.6 * Math.sin(j * Math.PI), lerp(0.6, -0.6, j)); F.fig.rotation.set(0, lerp(-0.5, -1.5, j), 0);
            P.cheer(F, 1); W.bill.visible = false;
          }
          W.sun.material.opacity = eo(prog(s, tY(31), 1.5)) * 0.8;
          const gold = prog(s, tY(31), 2.0); W.scene.background.setRGB(lerp(0.56, 0.98, gold * 0.6), lerp(0.7, 0.82, gold * 0.6), lerp(0.86, 0.6, gold * 0.6)); W.scene.fog.color.copy(W.scene.background);
          const look = V(lerp(lerp(-0.85, 0.0, hk), 0.6, eio(prog(y, 18, 22))), lerp(lerp(1.3, 0.8, hk), 1.5, eio(prog(y, 18, 22))) + 1.0 * fin, lerp(0.6, -0.4, hk));
          const dist = lerp(lerp(2.6, 4.6, hk), 7.4, eio(prog(y, 16, 24))) + 1.4 * fin;
          const ang = 0.12 + 0.1 * Math.sin(s * 0.35);
          cam.position.set(look.x + Math.sin(ang) * dist, look.y + 2.2 * dist / 8, look.z + Math.cos(ang) * dist);
          W.look = look;
        }
        const lk = k === 0 ? null : W.look;
        cam.lookAt(lk || V(lerp(lerp(-0.85, 0.1, hk), 0.8, fin), lerp(lerp(1.3, 0.9, hk), 2.3, fin), lerp(0.6, -0.2, hk))); cam.updateMatrixWorld();
        const PN = PANELS[k];
        renderer.setViewport(0, 1920 - PN.top - PH, PW, PH); renderer.setScissor(0, 1920 - PN.top - PH, PW, PH);
        renderer.render(W.scene, cam);
      };
      const usd = (v) => "$" + Math.round(v).toLocaleString("en-US");
      const yn = document.getElementById("yn"), m0 = document.getElementById("m0"), m1 = document.getElementById("m1");
      const renderAt = (t) => {
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        renderWorld(0, t); renderWorld(1, t);
        renderer.setScissorTest(false);
        const y = yrs(t); yn.textContent = Math.min(40, Math.floor(y) + 1);
        m0.textContent = usd(spent(y)); m1.textContent = usd(worth(y));
      };

      // ---------------- overlays ----------------
      MS_TOP.forEach(([y, txt], i) => { tl.set("#s0", { textContent: txt }, tY(y)); tl.fromTo("#s0", { opacity: 0, scale: 1.7 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power3.out", transformOrigin: "50% 50%", immediateRender: false }, tY(y)); tl.to("#s0", { opacity: 0, duration: 0.25 }, tY(y) + 0.9); });
      MS_BOT.forEach(([y, txt], i) => { tl.set("#s1", { textContent: txt }, tY(y)); tl.fromTo("#s1", { opacity: 0, scale: 1.7 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power3.out", transformOrigin: "50% 50%", immediateRender: false }, tY(y)); tl.to("#s1", { opacity: 0, duration: 0.25 }, tY(y) + 0.9); });
      tl.to(["#hud", "#r1"], { opacity: 0, duration: 0.2 }, tBig);
      tl.fromTo("#big", { opacity: 0, scale: 1.6 }, { opacity: 1, scale: 1, duration: 0.3, ease: "power3.out", transformOrigin: "50% 50%" }, tBig);
      tl.fromTo("#fine", { opacity: 0 }, { opacity: 1, duration: 0.3 }, tBig + 0.2);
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
