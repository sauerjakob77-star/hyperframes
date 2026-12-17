"""Split-screen hard loop, 9.4 s. Both plant a bamboo seed and water it; the cutaway shows the roots.
Top: he gets impatient, pulls the plant out and restarts, again and again. Bottom: he keeps watering for four
years while only the roots grow; in year 5 the bamboo shoots up into the sky.
Run from the sound folder: python3 visuals_gen.py  (writes ../compositions/visuals.html)"""
import os
from common import HEAD, JS_PRE, JS_POST

DUR = 9.4
HERE = os.path.dirname(os.path.abspath(__file__))
MONO = '"JetBrains Mono", monospace'

body = f'''
    <style>
      .cap {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 56px; letter-spacing: 5px; color: #ffffff; line-height: 1.3; }}
      .cap .y {{ color: #ffd23f; }}
      .tag {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; letter-spacing: 5px; opacity: 0; }}
      .tag span {{ background: rgba(0,0,0,0.72); padding: 6px 22px; border-radius: 12px; }}
      #hud {{ position: absolute; left: 390px; top: 1652px; width: 300px; height: 96px; border-radius: 48px; background: #0b0d12; border: 4px solid #2a2f3a; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; line-height: 88px; letter-spacing: 4px; color: #ffffff; }}
      #hud b {{ color: #ffd23f; }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 110px">WOULD YOU WATER<br><span class="y">NOTHING</span> FOR 4 YEARS?</div>
      <div id="t0" class="tag" style="top: 345px; color: #8fc4ff"><span>HE KEPT RESTARTING.</span></div>
      <div id="t1" class="tag" style="top: 1548px; color: #ffd23f"><span>HE KEPT WATERING.</span></div>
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
      const dropTex = radial([[0, "rgba(220,240,255,1)"], [0.45, "rgba(120,190,255,0.85)"], [1, "rgba(80,160,255,0)"]]);
      const dirtTex = radial([[0, "rgba(120,80,45,1)"], [0.5, "rgba(100,66,38,0.8)"], [1, "rgba(90,60,35,0)"]]);
      const std = (o) => new T.MeshStandardMaterial(o);
      const R0 = mkRnd(5);
      const soilTex = canvasTex(1024, 512, (g, w, h) => {
        const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#6b4528"); gr.addColorStop(0.35, "#56361f"); gr.addColorStop(1, "#3a2414");
        g.fillStyle = gr; g.fillRect(0, 0, w, h);
        for (let i = 0; i < 5; i++) { g.fillStyle = `rgba(0,0,0,${0.06 + 0.04 * i})`; g.fillRect(0, h * (0.18 + 0.17 * i), w, 6 + 3 * i); }
        for (let i = 0; i < 160; i++) { g.fillStyle = `rgba(${150 + R0() * 60},${120 + R0() * 50},${90 + R0() * 40},${0.25 + R0() * 0.35})`; g.beginPath(); g.ellipse(R0() * w, R0() * h, 3 + R0() * 12, 2 + R0() * 8, R0() * 3, 0, 7); g.fill(); }
      });
      const leafTex = canvasTex(128, 512, (g, w, h) => { g.fillStyle = "#4f9a35"; g.beginPath(); g.moveTo(w / 2, 0); g.quadraticCurveTo(w, h * 0.45, w / 2, h); g.quadraticCurveTo(0, h * 0.45, w / 2, 0); g.fill(); g.strokeStyle = "#3b7d27"; g.lineWidth = 4; g.beginPath(); g.moveTo(w / 2, 10); g.lineTo(w / 2, h - 10); g.stroke(); });

      // ---------------- timing ----------------
      const tShoot = 8.0;                                   // year 5 begins: the bamboo shoots up
      const yearAt = (s) => 1 + 4 * prog(s, 0, tShoot);
      const RESTARTS = [1.75, 3.65, 5.55, 7.45];            // top: he pulls it out and starts over
      const SEASONS = [[0.42, 0.74, 0.29], [0.33, 0.62, 0.22], [0.78, 0.52, 0.2], [0.93, 0.95, 0.97]];
      const seasonCol = (s) => { const f = (yearAt(s) - 1) * 4; const i = Math.floor(f) % 4, u = f - Math.floor(f); const a = SEASONS[i], b = SEASONS[(i + 1) % 4]; const k = clamp((u - 0.7) / 0.3, 0, 1); return [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)]; };

      // ---------------- roots ----------------
      const rootM = std({ color: 0xf0dcb0, roughness: 0.6, emissive: 0x2a1c08 });
      const buildRoots = (seed, mains, step, nStep, branchP, r0) => {
        const R = mkRnd(seed); const segs = []; let maxP = 0;
        const grow = (p, dir, n, r, lvl, path) => {
          for (let i = 0; i < n; i++) {
            dir = dir.clone().add(V((R() - 0.5) * 0.5, (R() - 0.5) * 0.35, 0)).normalize();
            if (lvl === 0 && Math.abs(dir.x) > 0.6) dir.y *= 0.5; if (p.y < -1.5) dir.y = Math.abs(dir.y) * 0.3; if (p.y + dir.y * step > -0.08) dir.y = -Math.abs(dir.y) - 0.1; dir.normalize();
            const q = p.clone().addScaledVector(dir, step); q.z = clamp(-0.3 + R() * 0.35, -0.32, 0.05);
            segs.push({ p: p.clone(), q, r, b: path }); path += step; maxP = Math.max(maxP, path);
            if (lvl < 3 && R() < branchP) { const sgn = R() < 0.5 ? -1 : 1; const bd = V(dir.x * 0.4 + sgn * 0.6 * -dir.y, -Math.abs(dir.x) * 0.8 - 0.3, 0).normalize(); grow(q, bd, Math.floor(n * 0.5) + 2, r * 0.6, lvl + 1, path); }
            p = q; r *= 0.97;
          }
        };
        const start = V(0, -0.06, -0.1);
        mains.forEach(([dx, dy, n, rr]) => grow(start, V(dx, dy, 0).normalize(), n, r0 * rr, 0, 0));
        const g = new T.Group(); const items = [];
        segs.forEach((sg) => {
          const d = sg.q.clone().sub(sg.p); const len = d.length();
          const geo = new T.CylinderGeometry(sg.r * 0.85, sg.r, len, 6); geo.translate(0, len / 2, 0);
          const m = new T.Mesh(geo, rootM); m.position.copy(sg.p); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); g.add(m);
          items.push({ m, b: sg.b, len });
        });
        return { g, items, maxP };
      };
      const showRoots = (Rt, gr) => { const L = gr * Rt.maxP; Rt.items.forEach((it) => { const f = clamp((L - it.b) / it.len, 0, 1); it.m.visible = f > 0.001; it.m.scale.y = Math.max(0.001, f); }); };

      // ---------------- the figure ----------------
      const makeFig = (scene) => {
        const body = std({ color: 0xf4f4f2, roughness: 0.5 });
        const band = std({ color: 0xffc21a, roughness: 0.5, emissive: 0x3a2600 });
        const cap = (r, l, m) => new T.Mesh(new T.CapsuleGeometry(r, l, 6, 14), m);
        const fig = new T.Group(); scene.add(fig);
        const pelvis = new T.Group(); pelvis.position.y = 0.92; fig.add(pelvis);
        const torso = new T.Group(); pelvis.add(torso);
        const chest = cap(0.17, 0.5, body); chest.position.y = 0.33; torso.add(chest);
        const belt = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 0.08, 18), band); belt.position.y = 0.42; torso.add(belt);
        const neck = new T.Group(); neck.position.y = 0.72; torso.add(neck);
        const head = new T.Mesh(new T.SphereGeometry(0.19, 24, 18), body); head.position.y = 0.2; neck.add(head);
        const hat = new T.Mesh(new T.SphereGeometry(0.2, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), band); hat.position.y = 0.24; neck.add(hat);
        const limb = (parent, x, y, z, r, l1, l2) => {
          const a = new T.Group(); a.position.set(x, y, z); parent.add(a);
          const u = cap(r, l1, body); u.position.y = -l1 / 2 - r * 0.2; a.add(u);
          const b = new T.Group(); b.position.y = -l1 - r * 0.3; a.add(b);
          const lo = cap(r * 0.92, l2, body); lo.position.y = -l2 / 2 - r * 0.2; b.add(lo);
          return { a, b };
        };
        const legs = [limb(pelvis, 0, 0, 0.11, 0.075, 0.36, 0.36), limb(pelvis, 0, 0, -0.11, 0.075, 0.36, 0.36)];
        const arms = [limb(torso, 0, 0.62, 0.24, 0.06, 0.26, 0.26), limb(torso, 0, 0.62, -0.24, 0.06, 0.26, 0.26)];
        // watering can in the near hand
        const canM = std({ color: 0x3d8fd6, roughness: 0.45, metalness: 0.2 });
        const can = new T.Group(); can.position.y = -0.3; arms[0].b.add(can);
        const tank = new T.Mesh(new T.CylinderGeometry(0.13, 0.15, 0.26, 18), canM); tank.position.set(0.05, -0.12, 0); can.add(tank);
        const spout = new T.Mesh(new T.CylinderGeometry(0.025, 0.035, 0.36, 10), canM); spout.position.set(0.27, -0.04, 0); spout.rotation.z = -1.0; can.add(spout);
        const rose = new T.Mesh(new T.CylinderGeometry(0.06, 0.035, 0.05, 12), canM); rose.position.set(0.42, 0.06, 0); rose.rotation.z = -1.0; can.add(rose);
        const tip = new T.Object3D(); tip.position.set(0.45, 0.08, 0); can.add(tip);
        return { fig, pelvis, torso, neck, legs, arms, can, tip };
      };
      const stand = (F) => {
        F.pelvis.position.y = 0.92; F.torso.rotation.set(0, 0, 0); F.neck.rotation.set(0, 0, 0);
        F.legs.forEach((L, i) => { L.a.rotation.set(0, 0, i ? -0.06 : 0.06); L.b.rotation.z = -0.04; });
        F.arms[1].a.rotation.set(0, 0, 0.1); F.arms[1].b.rotation.z = 0.2;
      };
      const pour = (F, k, s) => {   // k: 0 = can hanging, 1 = can tilted, pouring
        const br = 0.02 * Math.sin(s * 3.1);
        F.arms[0].a.rotation.set(0, 0, lerp(0.15, 0.95, k) + br); F.arms[0].b.rotation.z = lerp(0.15, 0.35, k);
        F.can.rotation.z = -(F.arms[0].a.rotation.z + F.arms[0].b.rotation.z) - 0.55 * k;
      };

      // ---------------- worlds ----------------
      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(0x9cc4e6);
        scene.fog = new T.Fog(0x9cc4e6, 25, 110);
        const hemi = new T.HemisphereLight(0xeaf4ff, 0x6a5a40, 0.9); scene.add(hemi);
        const key = new T.DirectionalLight(0xfff4e0, 2.3); key.position.set(-5, 9, 9); scene.add(key); scene.add(key.target);
        const W = { scene, hemi, key, k };
        const R1 = mkRnd(11 + k);
        // ground: a grass slab with a cutaway of soil in front
        W.grassM = std({ color: 0x6bbd4a, roughness: 0.9 });
        const slab = new T.Mesh(new T.BoxGeometry(80, 0.12, 60), W.grassM); slab.position.set(0, -0.06, -29.6); scene.add(slab);
        const soil = new T.Mesh(new T.PlaneGeometry(80, 6), std({ map: soilTex, roughness: 1 })); soil.position.set(0, -3.0, -0.4); scene.add(soil);
        const lip = new T.Mesh(new T.BoxGeometry(80, 0.16, 0.06), std({ color: 0x4a2f1a, roughness: 1 })); lip.position.set(0, -0.08, -0.38); scene.add(lip);
        // hills and trees in the distance
        for (let i = 0; i < 9; i++) { const h = new T.Mesh(new T.SphereGeometry(1, 24, 12), std({ color: new T.Color().setHSL(0.27, 0.35, 0.36 + 0.04 * (i % 3)), roughness: 1 })); h.scale.set(9 + (i % 4) * 3, 3 + (i % 3) * 1.6, 5); h.position.set(-40 + i * 10, -0.5, -32 - (i % 3) * 8); scene.add(h); W["h" + i] = h; }
        W.hills = Array.from({ length: 9 }, (_, i) => W["h" + i]);
        const pineM = std({ color: 0x2f5a3a, roughness: 0.8 });
        for (let i = 0; i < 18; i++) { const x = -18 + R1() * 36, z = -8 - R1() * 16; const t = new T.Mesh(new T.ConeGeometry(0.7, 2.2 + R1(), 8), pineM); t.position.set(x, 1.1, z); scene.add(t); }
        W.F = makeFig(scene); W.F.fig.position.set(-0.7, 0, 0.15);
        const seed = new T.Mesh(new T.SphereGeometry(0.06, 12, 8), std({ color: 0x8a5a2a })); seed.scale.set(1.3, 1, 1);
        W.drops = []; const dm = new T.SpriteMaterial({ map: dropTex, transparent: true, depthWrite: false, opacity: 0.9 });
        for (let i = 0; i < 16; i++) { const d = new T.Sprite(dm.clone()); d.userData = { ph: i / 16, dx: (R1() - 0.5) * 0.1 }; d.scale.setScalar(0.09); scene.add(d); W.drops.push(d); }
        if (k === 0) {
          W.roots = buildRoots(7, [[0, -1, 6, 1], [0.7, -1, 5, 0.8], [-0.7, -1, 5, 0.8]], 0.12, 0, 0.35, 0.03);
          W.roots.g.add(seed); seed.position.set(0, -0.06, -0.1); scene.add(W.roots.g);
          W.sprout = new T.Group(); const st = new T.Mesh(new T.CylinderGeometry(0.012, 0.016, 0.22, 6), std({ color: 0x5aa83c })); st.position.y = 0.11; W.sprout.add(st);
          const lf = new T.Mesh(new T.PlaneGeometry(0.07, 0.16), new T.MeshStandardMaterial({ map: leafTex, transparent: true, side: T.DoubleSide, alphaTest: 0.3 })); lf.position.set(0.04, 0.2, 0); lf.rotation.z = -0.8; W.sprout.add(lf);
          W.sprout.position.set(0, 0, -0.1); W.roots.g.add(W.sprout);
        } else {
          W.roots = buildRoots(21, [[1, -0.25, 34, 1.4], [-1, -0.25, 30, 1.4], [0.15, -1, 12, 1], [-0.35, -1, 11, 0.9], [0.6, -0.8, 14, 1], [-0.7, -0.7, 14, 1]], 0.2, 0, 0.3, 0.045);
          scene.add(W.roots.g); seed.position.set(0, -0.06, -0.1); scene.add(seed);
          // the culms
          const culmM = std({ color: 0x6fae3c, roughness: 0.55 }), nodeM = std({ color: 0x4e8a2a, roughness: 0.6 });
          const leafM = new T.MeshStandardMaterial({ map: leafTex, transparent: true, side: T.DoubleSide, alphaTest: 0.3, roughness: 0.7 });
          W.culms = [];
          [[0, 12.5, 0, 0.16], [0.75, 10.5, 0.06, 0.13], [-0.8, 11.2, 0.1, 0.14], [1.6, 9.0, 0.16, 0.12], [-1.7, 9.6, 0.13, 0.12], [2.5, 7.8, 0.22, 0.1], [-2.6, 8.4, 0.19, 0.1]].forEach(([x, H, d, r], ci) => {
            const g = new T.Group(); g.position.set(x, 0, -0.15 - 0.25 * (ci % 2)); scene.add(g);
            const segs = []; const SL = 0.45, n = Math.ceil(H / SL);
            for (let i = 0; i < n; i++) {
              const sg = new T.Group(); sg.position.y = i * SL; g.add(sg);
              const c = new T.Mesh(new T.CylinderGeometry(r * (1 - 0.35 * i / n), r * (1 - 0.35 * (i - 1) / n), SL, 12), culmM); c.position.y = SL / 2; sg.add(c);
              const nd = new T.Mesh(new T.CylinderGeometry(r * 1.12 * (1 - 0.35 * i / n), r * 1.12 * (1 - 0.35 * i / n), 0.04, 12), nodeM); nd.position.y = SL; sg.add(nd);
              if (i > n * 0.5) for (let j = 0; j < 3; j++) { const lf = new T.Mesh(new T.PlaneGeometry(0.16, 0.6), leafM); const a = (i * 2.3 + j * 2.1); lf.position.set(Math.cos(a) * 0.25, SL, Math.sin(a) * 0.25); lf.rotation.set(0.3, a, 0.9 + 0.3 * j); lf.geometry.translate(0, 0.3, 0); sg.add(lf); }
              segs.push(sg);
            }
            W.culms.push({ g, segs, H, d, SL });
          });
          W.burst = []; for (let i = 0; i < 14; i++) { const p = new T.Sprite(new T.SpriteMaterial({ map: dirtTex, transparent: true, depthWrite: false, opacity: 0 })); p.userData = { a: (R1() - 0.5) * 2.4, v: 1.5 + R1() * 2.5 }; scene.add(p); W.burst.push(p); }
          W.sun = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0 }));
          W.sun.position.set(2, 8, -60); W.sun.scale.setScalar(70); scene.add(W.sun);
          const rm = new T.MeshBasicMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0, side: T.DoubleSide });
          W.rays = []; for (let i = 0; i < 12; i++) { const r = new T.Mesh(new T.PlaneGeometry(1.6, 50), rm); W.rays.push(r); scene.add(r); }
          W.rayM = rm;
        }
        W.camera = new T.PerspectiveCamera(38, PW / PH, 0.1, 500);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.F, cam = W.camera;
        stand(F);
        const sc = seasonCol(s); W.grassM.color.setRGB(sc[0], sc[1], sc[2]);
        let wk = 1;                                         // watering amount
        let look = V(0.0, 0.25, 0), pos = V(0.1, 0.75, 5.6);
        if (k === 0) {
          let c0 = 0; RESTARTS.forEach((r) => { if (s >= r) c0 = r; });
          const next = RESTARTS.find((r) => r > s);
          const gr = 0.95 * eo(prog(s, c0 + 0.1, 1.3));
          showRoots(W.roots, gr);
          W.sprout.scale.setScalar(Math.max(0.001, prog(s, c0 + 0.7, 0.6)));
          W.roots.g.position.set(0, 0, 0); W.roots.g.scale.setScalar(1); W.roots.g.rotation.set(0, 0, 0);
          if (next !== undefined && s > next - 0.7) {
            // crouch, grab it, rip it out, throw it away
            const u = prog(s, next - 0.7, 0.7);
            const c = Math.sin(Math.PI * clamp(u / 0.75, 0, 1));
            wk = 0;
            F.pelvis.position.y = 0.92 - 0.38 * c; F.torso.rotation.z = -0.85 * c;
            F.legs.forEach((L) => { L.a.rotation.z = 0.75 * c; L.b.rotation.z = -1.3 * c; });
            F.arms[1].a.rotation.z = 0.2 + 0.9 * c + 1.6 * eo(prog(u, 0.45, 0.35)); F.arms[1].b.rotation.z = 0.2;
            const lift = eo(prog(u, 0.4, 0.35));
            W.roots.g.position.set(-0.15 * lift, 1.2 * lift, 0.25 * lift); W.roots.g.rotation.z = 0.5 * lift;
            const toss = prog(u, 0.78, 0.22);
            W.roots.g.position.x -= 2.0 * toss; W.roots.g.position.y += 1.2 * Math.sin(Math.PI * toss); W.roots.g.rotation.z += 4 * toss;
            W.roots.g.scale.setScalar(Math.max(0.001, 1 - toss));
          }
          if (s > c0 && s < c0 + 0.25 && c0 > 0) wk = 0;
          // after year 5 began: he stops, head down
          const dn = eo(prog(s, tShoot + 0.1, 0.4));
          if (dn > 0) { wk *= 1 - dn; F.neck.rotation.z = -0.5 * dn; }
          wk = Math.min(wk, prog(s, c0 + 0.05, 0.25) + (c0 === 0 ? 1 : 0));
          pour(F, clamp(wk, 0, 1), s);
          W.scene.background.setRGB(0.6 - 0.08 * prog(s, 0, tShoot), 0.75 - 0.1 * prog(s, 0, tShoot), 0.86 - 0.08 * prog(s, 0, tShoot)); W.scene.fog.color.copy(W.scene.background);
          look = V(-0.05, 0.25, 0); pos = V(0.05, 0.8, 5.8);
          const pb = eio(prog(s, tShoot - 0.05, 0.85)); look.lerp(V(0.2, 2.6, 0), pb); pos.lerp(V(0.2, 2.2, 10.5), pb);
        } else {
          const gr = Math.pow(prog(s, 0.15, tShoot - 0.35), 1.35);
          showRoots(W.roots, gr);
          const up = eo(prog(s, tShoot + 0.15, 0.4));
          wk = 1 - up; pour(F, wk, s);
          if (up > 0) { F.neck.rotation.z = 0.7 * up; F.arms[1].a.rotation.set(-0.3 * up, 0, lerp(0.1, 2.75, up)); F.arms[1].b.rotation.z = 0.15; F.torso.rotation.z = 0.12 * up; }
          W.culms.forEach((C) => {
            const h = C.H * eo(prog(s, tShoot + C.d, 0.8)) + 0.25 * prog(s, tShoot - 0.2 + C.d, 0.2);
            C.segs.forEach((sg, i) => { const f = clamp((h - i * C.SL) / C.SL, 0, 1); sg.visible = f > 0.001; sg.scale.set(1, Math.max(0.001, f), 1); });
          });
          W.burst.forEach((p) => { const d = p.userData, u = prog(s, tShoot, 0.7); p.material.opacity = 0.9 * Math.sin(Math.PI * u); p.position.set(Math.sin(d.a) * d.v * u, 0.1 + Math.cos(d.a) * d.v * u * 0.8 - 2.5 * u * u, 0.3); p.scale.setScalar(0.2 + 0.4 * u); });
          const w = eo(prog(s, tShoot, 0.6));
          W.scene.background.setRGB(0.6 + 0.35 * w, 0.75 + 0.05 * w, 0.86 - 0.3 * w); W.scene.fog.color.copy(W.scene.background);
          W.sun.material.opacity = w; W.key.color.setRGB(1, 0.95 - 0.1 * w, 0.88 - 0.25 * w);
          W.rays.forEach((r2, i) => { r2.position.set(0.2, 6, -8); r2.rotation.z = (i / 12) * Math.PI + s * 0.12; });
          W.rayM.opacity = 0.3 * prog(s, tShoot + 0.2, 0.4);
          look = V(-0.05 + 0.4 * prog(s, 0, tShoot), 0.25 - 0.35 * prog(s, 0, tShoot), 0); pos = V(0.05 + 0.4 * prog(s, 0, tShoot), 0.8 - 0.1 * prog(s, 0, tShoot), 5.8 + 1.4 * prog(s, 0, tShoot));
          const pb = eio(prog(s, tShoot - 0.05, 0.85)); look.lerp(V(0.2, 2.6, 0), pb); pos.lerp(V(0.2, 2.2, 10.5), pb);
        }
        // water drops from the rose to the seed
        W.scene.updateMatrixWorld(true);
        const tipP = new T.Vector3(); F.tip.getWorldPosition(tipP);
        W.drops.forEach((d) => { const u = (s * 2.2 + d.userData.ph) % 1; const x = lerp(tipP.x, 0.05, u) + d.userData.dx, y = lerp(tipP.y, 0.0, u * u * 0.6 + u * 0.4); d.position.set(x, y, 0.02); d.material.opacity = 0.9 * clamp(wk * 1.5 - 0.3, 0, 1); });
        cam.position.copy(pos); cam.lookAt(look); cam.updateMatrixWorld();
        W.key.target.position.copy(look); W.key.position.set(look.x - 5, look.y + 9, 9); W.key.target.updateMatrixWorld();
        const P = PANELS[k];
        renderer.setViewport(0, 1920 - P.top - PH, PW, PH); renderer.setScissor(0, 1920 - P.top - PH, PW, PH);
        renderer.render(W.scene, cam);
      };
      const ynum = document.getElementById("ynum");
      const renderAt = (t) => {
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        renderWorld(0, t); renderWorld(1, t);
        renderer.setScissorTest(false);
        ynum.textContent = Math.floor(yearAt(t) + 1e-6);
      };

      // ---------------- overlays: the answer lands in the last second, then a hard cut back ----------------
      tl.fromTo("#t0", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tShoot + 0.2);
      tl.fromTo("#t1", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tShoot + 0.2);
      tl.fromTo("#hud", { scale: 1 }, { scale: 1.15, duration: 0.15, transformOrigin: "50% 50%" }, tShoot);
      tl.to("#hud", { scale: 1, duration: 0.3, ease: "back.out(2)" }, tShoot + 0.15);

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
