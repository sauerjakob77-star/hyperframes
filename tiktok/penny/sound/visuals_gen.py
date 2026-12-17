"""Split-screen, 18.6 s, hard loop. WHO'S WINNING? The same man, two lives, five checkpoints: YEAR 1, 3, 5, 10, 20.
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
      #hud {{ position: absolute; left: 390px; top: 922px; width: 300px; height: 86px; border-radius: 43px; z-index: 2; background: #0b0d12; border: 4px solid #2a2f3a; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; line-height: 78px; letter-spacing: 4px; color: #ffffff; }}
      #hud b {{ color: #ffd23f; }}
      #stamp {{ position: absolute; left: 0; top: 1150px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 96px; letter-spacing: 6px; color: #ffd23f; opacity: 0; text-shadow: 0 6px 0 #000, 0 0 30px rgba(0,0,0,0.85); }}
      #big {{ position: absolute; left: 0; top: 880px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; opacity: 0; }}
      #big .a {{ font-size: 110px; color: #7dff8a; letter-spacing: 4px; text-shadow: 0 6px 0 #000, 0 0 30px rgba(0,0,0,0.85); }}
      #big .b {{ font-size: 50px; color: #ffffff; letter-spacing: 5px; text-shadow: 0 4px 0 #000, 0 0 24px rgba(0,0,0,0.9); }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 200px">TAKE THE <span class="y">PENNY</span>.<br>NOT THE MILLION.</div>
      <div class="row" style="top: 372px; color: #ffffff"><span class="pl">$<span id="m0">1,000,000.00</span><span id="a0" class="ah">AHEAD</span></span></div>
      <div id="r1" class="row" style="top: 1022px; color: #ffd23f"><span class="pl">$<span id="m1">0.01</span><span id="a1" class="ah" style="display: none">AHEAD</span></span></div>
      <div id="t0" class="tag" style="top: 455px; color: #ff8fb0"><span>HE TOOK THE MILLION.</span></div>
      <div id="t1" class="tag" style="top: 1370px; color: #ffd23f"><span>HE TOOK THE PENNY.</span></div>
      <div id="stamp">OVERTAKEN!</div>
      <div id="big"><div class="a">$5,368,709</div><div class="b">FROM ONE PENNY. IN 30 DAYS.</div></div>
      <div id="hud">DAY <b id="dn">1</b></div>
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


      // ---------------- the 30 days ----------------
      const D0 = 0.3, DD = 0.55;                       // day d starts at D0 + (d - 1) * DD
      const tDay = (d) => D0 + (d - 1) * DD;
      const dayF = (s) => clamp(1 + (s - D0) / DD, 1, 30.999);
      const dayI = (s) => Math.floor(dayF(s));
      const BUY = [[3, 250000, "-$250K"], [8, 150000, "-$150K"], [13, 80000, "-$80K"], [17, 100000, "-$100K"], [22, 300000, "-$300K"]];
      const tOver = tDay(25), tEnd = tDay(30), tBig = tEnd + 0.12, tTags = tEnd + 0.7;
      const cashTop = (s) => { let m = 1000000; BUY.forEach(([d, c]) => { m -= c * eo(prog(s, tDay(d) + 0.15, 0.4)); }); return m; };
      const cashTopI = (s) => { let m = 1000000; BUY.forEach(([d, c]) => { if (s >= tDay(d) + 0.15) m -= c; }); return m; };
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
      const pile = (scene, geo, mat, cells, ox, oz) => { const m = new T.InstancedMesh(geo, mat, cells.length); m.instanceMatrix.setUsage(T.DynamicDrawUsage); scene.add(m); return { m, cells, ox, oz, fall: 1.6 }; };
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
      const billTex = canvasTex(256, 112, (g, w, h) => { g.fillStyle = "#7dbb72"; g.fillRect(0, 0, w, h); g.strokeStyle = "#2f6a33"; g.lineWidth = 6; g.strokeRect(8, 8, w - 16, h - 16); g.fillStyle = "#2f6a33"; g.beginPath(); g.ellipse(w / 2, h / 2, 30, 36, 0, 0, 7); g.fill(); g.font = "800 40px 'JetBrains Mono', monospace"; g.fillText("1", 26, 48); g.fillText("1", w - 48, h - 20); });
      const bundleMat = new T.MeshStandardMaterial({ map: bundleTex, roughness: 0.75 });
      const billMat = new T.MeshStandardMaterial({ map: billTex, roughness: 0.8, side: T.DoubleSide });
      const coinMat = std({ color: 0xe8a04e, metalness: 0.7, roughness: 0.28, emissive: 0x4a2a08 });
      const BUNDLE = new T.BoxGeometry(0.5, 0.16, 0.24); BUNDLE.translate(0, 0.08, 0);
      const BILL = new T.BoxGeometry(0.34, 0.05, 0.15); BILL.translate(0, 0.025, 0);
      const COIN = new T.CylinderGeometry(0.085, 0.085, 0.022, 20); COIN.translate(0, 0.011, 0);
      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(k ? 0x8fb4dc : 0x2a2350);
        scene.fog = new T.Fog(scene.background.getHex(), 22, 70);
        const hemi = new T.HemisphereLight(0xdfe6ff, 0x3a3428, 1.0); scene.add(hemi);
        const key = new T.DirectionalLight(0xfff1dc, 2.3); key.position.set(-4, 9, 8); scene.add(key); scene.add(key.target);
        const W = { scene, hemi, key, k, el: [] };
        const add = (obj, a, b, base) => { scene.add(obj); W.el.push({ obj, a, b, s0: obj.scale.clone().multiplyScalar(base || 1) }); return obj; };
        W.groundM = std({ color: k ? 0x6aa452 : 0x4b6e3e, roughness: 0.95 });
        const ground = new T.Mesh(new T.CircleGeometry(40, 48), W.groundM); ground.rotation.x = -Math.PI / 2; scene.add(ground);
        for (let i = 0; i < 7; i++) { const h = new T.Mesh(new T.SphereGeometry(1, 20, 10), std({ color: new T.Color().setHSL(0.3, 0.25, 0.3 + 0.03 * (i % 3)), roughness: 1 })); h.scale.set(8 + (i % 3) * 3, 3 + (i % 2) * 2, 4); h.position.set(-30 + i * 10, -0.6, -26 - (i % 2) * 6); scene.add(h); }
        W.F = makeFig(scene, 0xffc21a);
        const price = (txt, x, y, z, a, b) => { const sp = new T.Sprite(new T.SpriteMaterial({ map: labelTex(txt, "#d8382e", "#ffffff"), transparent: true, toneMapped: false })); sp.scale.set(1.7, 0.53, 1); sp.position.set(x, y, z); add(sp, a, b); return sp; };
        if (k === 0) {
          // the million: a case full of $10K bundles, spent in five big buys
          W.pile = pile(scene, BUNDLE, bundleMat, mound(100, 0.51, 0.25, 0.16, 1.5, 7), -2.3, -0.3);
          W.case = new T.Group(); const cm = std({ color: 0x2b2b30, roughness: 0.4, metalness: 0.4 });
          const cb = new T.Mesh(new T.BoxGeometry(0.9, 0.14, 0.6), cm); cb.position.y = 0.07; W.case.add(cb);
          W.lid = new T.Group(); W.lid.position.set(0, 0.14, -0.3); const lt = new T.Mesh(new T.BoxGeometry(0.9, 0.1, 0.6), cm); lt.position.set(0, 0.05, 0.3); W.lid.add(lt); W.case.add(W.lid);
          W.case.position.set(-1.1, 0, 1.3); W.case.rotation.y = 0.3; scene.add(W.case);
          W.burst = pile(scene, BUNDLE, bundleMat, mound(6, 0.35, 0.17, 0.11, 1.5, 3), 0, 0); W.burst.m.position.set(-1.2, 0.14, 1.25);
          const tb = (d) => tDay(d);
          const car = makeCar(0xe0303a); car.position.set(2.6, 0, -1.3); car.rotation.y = -0.35; add(car, tb(3), null);
          price("-$250K", 2.6, 2.0, -1.3, tb(3), tb(3) + 1.8);
          W.friends = [0xff4fa3, 0x3ad7ff].map((c, i) => { const g = new T.Group(); const F = makeFig(g, c); g.position.set(0.9 + i * 0.85, 0, 0.2 - 0.3 * i); g.rotation.y = -2.0; add(g, tb(8), tb(12)); return { g, F, ph: i * 1.3 }; });
          W.lights = [0xff4fa3, 0x3ad7ff, 0xb46bff, 0xffd23f, 0x7be07b, 0xff9b30].map((c, i) => { const sp = new T.Sprite(new T.SpriteMaterial({ map: spotTex, color: new T.Color(c), transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false })); sp.scale.setScalar(1.6); add(sp, tb(8), tb(12)); return { sp, i }; });
          price("-$150K", 1.3, 2.4, 0.0, tb(8), tb(8) + 1.8);
          const bike = new T.Group(); const bm = std({ color: 0x1d1d22, roughness: 0.6 }); const red = std({ color: 0xff7a1a, metalness: 0.5, roughness: 0.3 });
          [-0.62, 0.62].forEach((x) => { const w = new T.Mesh(new T.TorusGeometry(0.3, 0.09, 10, 24), bm); w.position.set(x, 0.39, 0); bike.add(w); });
          const tank = new T.Mesh(new T.BoxGeometry(0.75, 0.3, 0.32), red); tank.position.set(0.05, 0.78, 0); bike.add(tank);
          const seat = new T.Mesh(new T.BoxGeometry(0.5, 0.1, 0.3), bm); seat.position.set(-0.4, 0.86, 0); bike.add(seat);
          const fork = new T.Mesh(new T.CylinderGeometry(0.035, 0.035, 0.75, 6), std({ color: 0xbbbbbb, metalness: 0.8 })); fork.position.set(0.55, 0.75, 0); fork.rotation.z = -0.35; bike.add(fork);
          const eng = new T.Mesh(new T.BoxGeometry(0.45, 0.3, 0.28), std({ color: 0x777777, metalness: 0.7 })); eng.position.set(0, 0.5, 0); bike.add(eng);
          bike.position.set(1.3, 0, 1.2); bike.rotation.y = -0.3; add(bike, tb(13), null, 1.2);
          price("-$80K", 1.3, 2.0, 1.2, tb(13), tb(13) + 1.8);
          const couch = new T.Group(); const cs = new T.Mesh(new T.BoxGeometry(1.6, 0.42, 0.7), std({ color: 0x5b4b8a })); cs.position.y = 0.21; couch.add(cs); const cbk = new T.Mesh(new T.BoxGeometry(1.6, 0.55, 0.2), std({ color: 0x4a3c74 })); cbk.position.set(0, 0.6, -0.3); couch.add(cbk); couch.position.set(-0.4, 0, 0.1); couch.rotation.y = 0.35; add(couch, tb(17), null);
          const tv = new T.Group(); const scr = new T.Mesh(new T.BoxGeometry(2.0, 1.2, 0.08), std({ color: 0x111111 })); scr.position.y = 1.3; tv.add(scr); const glow = new T.Mesh(new T.PlaneGeometry(1.88, 1.08), new T.MeshBasicMaterial({ color: 0x5fb6ff, toneMapped: false })); glow.position.set(0, 1.3, 0.05); tv.add(glow); W.tvGlow = glow; const stand = new T.Mesh(new T.BoxGeometry(1.2, 0.5, 0.45), std({ color: 0x2a2a30 })); stand.position.y = 0.25; tv.add(stand); tv.position.set(0.4, 0, -2.0); tv.rotation.y = -0.25; add(tv, tb(17), null);
          price("-$100K", 0.4, 2.6, -2.0, tb(17), tb(17) + 1.8);
          // DAY 22: crypto, gone
          const cr = canvasTex(512, 300, (g, w, h) => { g.fillStyle = "#101318"; g.beginPath(); g.roundRect(4, 4, w - 8, h - 8, 24); g.fill(); g.font = "800 64px 'JetBrains Mono', monospace"; g.fillStyle = "#ffffff"; g.textAlign = "center"; g.fillText("CRYPTO", w / 2, 78); g.strokeStyle = "#ff3b3b"; g.lineWidth = 12; g.lineJoin = "round"; g.beginPath(); g.moveTo(40, 130); g.lineTo(140, 115); g.lineTo(200, 150); g.lineTo(260, 120); g.lineTo(330, 210); g.lineTo(380, 190); g.lineTo(460, 270); g.stroke(); });
          W.crypto = new T.Sprite(new T.SpriteMaterial({ map: cr, transparent: true, toneMapped: false })); W.crypto.scale.set(1.9, 1.1, 1); W.crypto.position.set(2.5, 2.25, -0.6); add(W.crypto, tb(22), null);
          price("-$300K", 2.5, 1.45, -0.6, tb(22) + 0.2, null);
        } else {
          // the cent: coins, then bills, then $10K bundles - each pile doubles every day
          W.coins = pile(scene, COIN, coinMat, mound(256, 0.18, 0.18, 0.023, 1.6, 11), 0.6, -0.2);
          W.bills = pile(scene, BILL, billMat, mound(512, 0.35, 0.16, 0.05, 1.6, 13), 0.6, -0.2);
          W.bundles = pile(scene, BUNDLE, bundleMat, mound(560, 0.51, 0.25, 0.16, 1.1, 17), 0.6, -0.5); W.coins.fall = 0.5; W.bills.fall = 0.9; W.bundles.fall = 2.4;
          W.coin = new T.Mesh(new T.CylinderGeometry(0.15, 0.15, 0.03, 28), coinMat); scene.add(W.coin);
          const sun = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0 }));
          sun.position.set(6, 7, -40); sun.scale.setScalar(40); scene.add(sun); W.sun = sun;
        }
        W.camera = new T.PerspectiveCamera(38, PW / PH, 0.1, 300);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.F, cam = W.camera;
        const df = dayF(s);
        W.el.forEach((e) => { const v = vis2(s, e.a, e.b); e.obj.visible = v > 0.002; e.obj.scale.copy(e.s0).multiplyScalar(Math.max(0.002, v)); });
        P.reset(F);
        let look, dist, ang, hgt;
        if (k === 0) {
          // the case pops open at frame 0 and he throws his arms up
          const op = eo(prog(s, 0, 0.5)); W.lid.rotation.x = -1.9 * op;
          W.burst.m.visible = s < 1.25; for (let i = 0; i < 6; i++) { const u = clamp(s * 1.6 - i * 0.07, 0, 1); const an = -2.2 + i * 0.45; PV.set(Math.cos(an) * 1.2 * u, 0.1 + 1.5 * Math.sin(u * Math.PI) * (1 - 0.3 * u), Math.sin(an) * 0.9 * u - 0.6 * u); EU.set(u * 3 + i, u * 4, u * 2); Q.setFromEuler(EU); SC.setScalar(1); M4.compose(PV, Q, SC); W.burst.m.setMatrixAt(i, M4); } W.burst.m.count = 6; W.burst.m.instanceMatrix.needsUpdate = true;
          const cnt = Math.round(cashTop(s) / 10000);
          drawPile(W.pile, 99, () => 0, cnt, 1);
          F.fig.position.set(-0.4, 0, 0.8); F.fig.rotation.set(0, -0.5, 0);
          const ph = (d) => prog(s, tDay(d), 0.2) * (1 - prog(s, tDay(d) + 1.2, 0.3));
          if (s < tDay(3)) P.cheer(F, eo(prog(s, 0, 0.35)) * (1 - prog(s, 1.0, 0.3)));
          else if (s < tDay(8)) { F.fig.position.set(1.3, 0, -0.4); F.fig.rotation.set(0, -1.2, 0); P.cheer(F, ph(3)); if (s > tDay(3) + 1.3) P.wave(F, s, 1); }
          else if (s < tDay(13)) { F.fig.position.set(0.2, 0, 0.5); W.friends.forEach((f) => { P.reset(f.F); P.dance(f.F, s + f.ph, 1); }); W.lights.forEach(({ sp, i }) => { const a = s * (0.8 + 0.15 * i) + i * 1.05; sp.position.set(0.9 + Math.cos(a) * 2.0, 0.06 + 1.4 * (i % 2), 0.0 + Math.sin(a) * 1.2); }); P.dance(F, s, 1); }
          else if (s < tDay(17)) { F.fig.position.set(0.5, 0, 1.0); F.fig.rotation.set(0, -0.3, 0); P.cheer(F, ph(13)); }
          else if (s < tDay(22)) { F.fig.position.set(-0.4, 0, 0.15); F.fig.rotation.set(0, 0.35 - 0.6, 0); P.sit(F, 1, 0.55); F.arms.forEach((A, i) => { A.a.rotation.set((i ? 0.25 : -0.25), 0, 0.9); A.b.rotation.z = 1.0 + 0.12 * Math.sin(s * 18 + i); }); W.tvGlow.material.color.setHSL((s * 0.6) % 1, 0.7, 0.6); }
          else { F.fig.position.set(-0.4, 0, 0.15); F.fig.rotation.set(0, 0.35 - 0.6, 0); P.sit(F, 1, 0.55); const e = eo(prog(s, tDay(22) + 0.2, 0.4)); P.scratch(F, s, e * (1 - prog(s, tOver, 0.4))); if (s >= tOver) P.slump(F, eo(prog(s, tOver, 0.6))); W.tvGlow.material.color.setRGB(0.25, 0.3, 0.4); }
          // a quick punch-in at every buy
          let pu = 0; BUY.forEach(([d]) => { pu = Math.max(pu, 1 - eo(prog(s, tDay(d), 0.7))); }); pu *= s > 1 ? 1 : 0;
          const hk = eio(prog(s, 0.9, 0.7)); look = V(lerp(-1.0, 0.1, hk), lerp(0.75, 0.95, hk), lerp(0.8, -0.2, hk)); dist = lerp(3.4, 6.6, hk) * (1 + 0.2 * pu); ang = -0.12 + 0.12 * Math.sin(s * 0.35); hgt = 2.4;
          const night = prog(s, tDay(22), 1.2); W.scene.background.setRGB(lerp(0.17, 0.12, night), lerp(0.14, 0.12, night), lerp(0.33, 0.18, night)); W.scene.fog.color.copy(W.scene.background);
        } else {
          // the coin flips up out of his hand at frame 0
          const cu = prog(s, 0, 0.55);
          W.coin.visible = s < tDay(2) + 0.1;
          W.coin.position.set(-0.55 + 0.25 * cu, 1.25 + 0.55 * Math.sin(cu * Math.PI) - 0.25 * cu, 0.55);
          W.coin.rotation.set(s < 0.55 ? s * 26 : Math.PI / 2 - 0.3, 0, 0.3);
          const cN = df < 10 ? Math.min(256, Math.floor(Math.pow(2, df - 1))) : 0;
          const bN = df >= 10 && df < 20 ? Math.min(512, Math.floor(Math.pow(2, df - 9))) : 0;
          const uN = df >= 20 ? Math.min(560, Math.max(1, Math.ceil(1.048576 * Math.pow(2, df - 21)))) : 0;
          const sq = (d) => 1 - eo(prog(df, d - 0.35, 0.35));
          W.coins.m.visible = df < 10; drawPile(W.coins, df, (i) => Math.log2(i) + 1, df < 9.65 ? cN : 256, df < 9.65 ? 1 : sq(10));
          W.bills.m.visible = df >= 10 && df < 20; drawPile(W.bills, df, (i) => Math.log2(i) + 9, df < 19.65 ? bN : 512, df < 19.65 ? 1 : sq(20));
          W.bundles.m.visible = df >= 20; drawPile(W.bundles, df, (i) => Math.log2(i / 1.048576) + 21, uN, 1);
          // pile top height for the end
          if (!W.peak) { let m = 0; W.peak = W.bundles.cells.map((c) => (m = Math.max(m, c.y))); }
          const topH = df >= 20 ? W.peak[Math.max(0, uN - 1)] + 0.16 : 0;
          F.fig.position.set(-1.0, 0, 0.6); F.fig.rotation.set(0, -0.6, 0);
          if (s < tDay(2)) { F.arms[1].a.rotation.set(0.2, 0, 1.2 + 0.5 * Math.sin(cu * Math.PI)); F.arms[1].b.rotation.z = 0.5; F.neck.rotation.z = 0.35 * Math.sin(cu * Math.PI); }
          else if (s < tDay(15)) { P.scratch(F, s, eo(prog(s, tDay(3), 0.4)) * (1 - prog(s, tDay(9), 0.4))); if (s > tDay(9)) { F.neck.rotation.z = -0.35; F.arms.forEach((A, i) => { A.a.rotation.set((i ? 0.5 : -0.5), 0, 0.25); A.b.rotation.z = 2.0; }); } }
          else if (s < tOver) { F.fig.position.set(-1.1, 0, 0.3); F.neck.rotation.z = 0.1; }
          else if (s < tDay(29)) { F.fig.position.set(-2.6, 0, 1.2); P.cheer(F, eo(prog(s, tOver, 0.35))); F.pelvis.position.y = 0.92 + 0.12 * Math.abs(Math.sin((s - tOver) * 7)); }
          else {
            // he ends up on top of his money mountain
            const j = eio(prog(s, tDay(29), 0.9));
            F.fig.position.set(lerp(-2.6, 0.6, j), topH * j + 0.6 * Math.sin(j * Math.PI), lerp(1.2, -0.5, j)); F.fig.rotation.set(0, lerp(-0.6, -1.5, j), 0);
            P.cheer(F, 1);
          }
          const big = eio(prog(df, 21, 9.5)), fin = eio(prog(s, tEnd, 1.4));
          const hk = eio(prog(s, 0.9, 0.8)); look = V(lerp(lerp(-0.6, -0.25, hk), 0.4, big), lerp(lerp(1.35, 0.6, hk), 1.6, big) + 0.75 * fin, lerp(0.5, -0.1, hk)); dist = lerp(lerp(2.6, 4.0, hk), 7.4, big) + 0.5 * fin; ang = 0.1 + 0.12 * Math.sin(s * 0.35) - 0.08 * fin; hgt = lerp(2.0, 3.0, big);
          W.sun.material.opacity = eo(prog(s, tOver, 1.0)) * 0.8;
          const gold = prog(s, tOver, 1.5); W.scene.background.setRGB(lerp(0.56, 0.98, gold * 0.6), lerp(0.7, 0.82, gold * 0.6), lerp(0.86, 0.6, gold * 0.6)); W.scene.fog.color.copy(W.scene.background);
        }
        cam.position.set(look.x + Math.sin(ang) * dist, look.y + hgt * (dist / 8), look.z + Math.cos(ang) * dist);
        cam.lookAt(look); cam.updateMatrixWorld();
        W.key.target.position.copy(look); W.key.target.updateMatrixWorld();
        const PN = PANELS[k];
        renderer.setViewport(0, 1920 - PN.top - PH, PW, PH); renderer.setScissor(0, 1920 - PN.top - PH, PW, PH);
        renderer.render(W.scene, cam);
      };
      const fmt = (v) => v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
      const dn = document.getElementById("dn"), m0 = document.getElementById("m0"), m1 = document.getElementById("m1");
      const renderAt = (t) => {
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        renderWorld(0, t); renderWorld(1, t);
        renderer.setScissorTest(false);
        const d = dayI(t); dn.textContent = d;
        m0.textContent = fmt(Math.round(cashTop(t) / 1000) * 1000);
        m1.textContent = fmt(Math.pow(2, d - 1) / 100);
      };

      // ---------------- overlays ----------------
      tl.set("#a0", { opacity: 1, display: "inline-block" }, 0); tl.set("#a1", { display: "none" }, 0);
      for (let d = 2; d <= 30; d++) tl.fromTo("#m1", { scale: d > 20 ? 1.25 : 1.12 }, { scale: 1, duration: 0.3, ease: "power3.out", transformOrigin: "50% 50%" }, tDay(d));
      BUY.forEach(([d]) => tl.fromTo("#m0", { color: "#ff5d5d", scale: 1.15 }, { color: "#ffffff", scale: 1, duration: 0.6, ease: "power2.out", transformOrigin: "50% 50%", immediateRender: false }, tDay(d) + 0.15));
      tl.set("#a0", { display: "none" }, tOver); tl.set("#a1", { display: "inline-block" }, tOver);
      tl.fromTo("#a1", { opacity: 0, scale: 1.7 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.5)", transformOrigin: "50% 50%" }, tOver + 0.05);
      tl.fromTo("#stamp", { opacity: 0, scale: 1.8 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power3.out", transformOrigin: "50% 50%" }, tOver);
      tl.to("#stamp", { opacity: 0, duration: 0.25 }, tOver + 1.0);
      tl.to(["#hud", "#r1"], { opacity: 0, duration: 0.2 }, tBig);
      tl.fromTo("#big", { opacity: 0, scale: 1.6 }, { opacity: 1, scale: 1, duration: 0.3, ease: "power3.out", transformOrigin: "50% 50%" }, tBig);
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
