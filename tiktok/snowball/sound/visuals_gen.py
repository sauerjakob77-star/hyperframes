"""Split-screen hard loop. Top: he waits at the top of a snowy hill next to a sign WAITING FOR THE RIGHT TIME,
checks his watch, and only starts on day 62: same hill, same rule, but his snowball ends knee-high. Bottom: he rolls a tiny snowball, pushes it, jumps on and runs
on top as it grows to the size of a house, and stops in the valley in the sunrise.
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
      <div id="c0" class="cap" style="top: 110px">WOULD YOU<br>START <span class="y">SMALL?</span></div>
      <div id="t0" class="tag" style="top: 345px; color: #8fc4ff"><span>HE WAITED.</span></div>
      <div id="t1" class="tag" style="top: 1548px; color: #ffd23f"><span>HE STARTED.</span></div>
      <div id="hud">DAY <b id="ynum">1</b></div>
    </div>
'''

js = r'''
      tl.set(["#v-bg", "#v-ov"], { opacity: 1 }, 0);
      const T = THREE;
      const END = DUR;
      const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
      const prog = (t, a, d) => clamp((t - a) / d, 0, 1);
      const lerp = (a, b, u) => a + (b - a) * u;
      const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
      const eo = (x) => 1 - Math.pow(1 - x, 3);
      const ein = (x) => x * x * x;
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
      const flakeTex = radial([[0, "rgba(255,255,255,1)"], [0.5, "rgba(255,255,255,0.6)"], [1, "rgba(255,255,255,0)"]]);
      const puffTex = radial([[0, "rgba(255,255,255,0.95)"], [0.55, "rgba(235,242,255,0.6)"], [1, "rgba(220,232,255,0)"]]);
      const std = (o) => new T.MeshStandardMaterial(o);
      const R0 = mkRnd(3);
      const ballTex = canvasTex(512, 256, (g, w, h) => {
        g.fillStyle = "#f4f7fb"; g.fillRect(0, 0, w, h);
        for (let i = 0; i < 260; i++) { g.fillStyle = `rgba(140,160,195,${0.1 + R0() * 0.22})`; g.beginPath(); g.ellipse(R0() * w, R0() * h, 6 + R0() * 26, 4 + R0() * 14, R0() * 3, 0, 7); g.fill(); }
        g.strokeStyle = "rgba(140,160,190,0.35)"; g.lineWidth = 5; 
      });
      const signTex = canvasTex(1024, 300, (g, w, h) => { g.fillStyle = "#2b3a52"; g.beginPath(); g.roundRect(10, 10, w - 20, h - 20, 34); g.fill(); g.font = "800 82px 'JetBrains Mono', monospace"; g.fillStyle = "#ffffff"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("WAITING FOR", w / 2, 100); g.fillText("THE RIGHT TIME", w / 2, 200); });

      // ---------------- terrain + timing ----------------
      const XV = 28, SL = 0.4, KS = 1.5;                         // valley at x = 28, slope 0.4
      const sp = (u) => KS * Math.log(1 + Math.exp(u / KS));
      const gY = (x) => -SL * (sp(x) - sp(x - XV));
      const gD = (x) => -SL * (1 / (1 + Math.exp(-x / KS)) - 1 / (1 + Math.exp(-(x - XV) / KS)));
      const rAt = (x) => 0.15 + 3.3 * Math.pow(clamp(x / 31, 0, 1), 0.8);
      const tJump = 4.0, tStop = 8.1, tStart = 5.0;
      const topX = (s) => 0.6 + 3.0 * eio(prog(s, tStart, tStop - tStart));
      const ballX = (s) => (s < tJump ? 0.6 + 5.4 * Math.pow(s / tJump, 1.25) : 6 + 25 * eio(prog(s, tJump, tStop - tJump)));
      const dayAt = (s) => 1 + 99 * prog(s, 0, tStop);
      // rolling angle: integral of arc length / radius
      const rollAng = (x) => { let a = 0; const n = 160, x0 = 0.6; const dx = (x - x0) / n; for (let i = 0; i < n; i++) { const xm = x0 + (i + 0.5) * dx; a += dx * Math.sqrt(1 + gD(xm) ** 2) / rAt(xm); } return a; };
      const ballC = (x) => { const r = rAt(x), d = gD(x), l = Math.sqrt(1 + d * d); return V(x - (d / l) * r, gY(x) + (1 / l) * r, 0); };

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
        return { fig, pelvis, torso, neck, legs, arms };
      };
      const run = (F, ph, amp, lean) => {
        F.pelvis.position.y = 0.92 - 0.05 * amp * Math.pow(Math.sin(ph), 2);
        F.torso.rotation.set(0, 0.1 * amp * Math.sin(ph), lean); F.neck.rotation.z = -lean * 0.6;
        F.legs.forEach((L, i) => { const p = ph + i * Math.PI; L.a.rotation.set(0, 0, amp * (0.55 * Math.sin(p) + 0.1)); L.b.rotation.z = -amp * (0.1 + 1.1 * Math.pow(Math.max(0, Math.cos(p)), 2)); });
        F.arms.forEach((A, i) => { const p = ph + i * Math.PI; A.a.rotation.set(0, 0, -0.5 * amp * Math.sin(p)); A.b.rotation.z = 0.3 + 0.6 * amp; });
      };

      // ---------------- worlds ----------------
      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(0x6f86a8);
        scene.fog = new T.Fog(0x6f86a8, 22, 95);
        const hemi = new T.HemisphereLight(0xdfe8ff, 0x4d5b70, 0.85); scene.add(hemi);
        const key = new T.DirectionalLight(0xfff6ea, 2.4); key.position.set(-6, 9, 7); scene.add(key); scene.add(key.target);
        const W = { scene, hemi, key, k };
        // mountains + snowy slope + pines
        for (let l = 0; l < 3; l++) for (let i = 0; i < 12; i++) {
          const h = 14 + ((i * 37 + l * 11) % 7) * 2.2;
          const c = new T.Mesh(new T.ConeGeometry(8 + (i % 3) * 2, h, 4), new T.MeshBasicMaterial({ color: new T.Color().setHSL(0.6, 0.2, 0.42 + 0.09 * l), fog: false }));
          c.position.set(-30 + i * 7 + l * 2.5, -12 + h / 2 - 2 + l * 2, -70 + l * 12); c.rotation.y = 0.6 * i; scene.add(c);
        }
        const pg = new T.PlaneGeometry(90, 40, 180, 20); pg.rotateX(-Math.PI / 2);
        const pa = pg.attributes.position;
        for (let i = 0; i < pa.count; i++) { const x = pa.getX(i) + 15, z = pa.getZ(i) - 8; pa.setXYZ(i, x, gY(x) + 0.08 * Math.sin(x * 1.3 + z * 0.7) + (z < -6 ? 0.06 * (z + 6) * 0 : 0), z); }
        pg.computeVertexNormals();
        scene.add(new T.Mesh(pg, std({ color: 0xe6edf6, roughness: 0.85 })));
        const R1 = mkRnd(9 + k);
        const pineM = std({ color: 0x2f5a46, roughness: 0.8 }), capM = std({ color: 0xf4f7fb, roughness: 0.8 });
        for (let i = 0; i < 40; i++) {
          const x = -8 + R1() * 50, z = -4 - R1() * 18, sc = 0.8 + R1() * 1.2;
          const g = new T.Group(); g.position.set(x, gY(x), z); g.scale.setScalar(sc);
          const c1 = new T.Mesh(new T.ConeGeometry(0.8, 2.2, 8), pineM); c1.position.y = 1.4; g.add(c1);
          const c2 = new T.Mesh(new T.ConeGeometry(0.42, 0.8, 8), capM); c2.position.y = 2.25; g.add(c2);
          scene.add(g);
        }
        // falling snow
        const NF = 220; W.flakes = [];
        const fm = new T.SpriteMaterial({ map: flakeTex, transparent: true, depthWrite: false, opacity: 0.9 });
        for (let i = 0; i < NF; i++) { const f = new T.Sprite(fm); f.userData = { x: R1() * 18 - 9, y: R1() * 12, z: R1() * 8 - 3, v: 0.6 + R1() * 0.6, w: R1() * 6 }; f.scale.setScalar(0.06 + R1() * 0.06); scene.add(f); W.flakes.push(f); }
        W.F = makeFig(scene);
        if (k === 0) {
          const post = new T.Mesh(new T.BoxGeometry(0.12, 2.4, 0.12), std({ color: 0x7a5a36 })); post.position.set(-1.1, gY(-1.1) + 1.2, -0.9); scene.add(post);
          W.sign = new T.Sprite(new T.SpriteMaterial({ map: signTex, transparent: true, toneMapped: false, fog: false, depthTest: false })); W.sign.renderOrder = 10; W.sign.scale.set(2.2, 0.64, 1); W.sign.position.set(-1.1, gY(-1.1) + 2.55, -0.85); scene.add(W.sign);
          W.ball = new T.Mesh(new T.SphereGeometry(1, 48, 32), std({ map: ballTex, roughness: 0.8 })); scene.add(W.ball);
        } else {
          const cab = new T.Group(); cab.position.set(39.5, gY(39.5), -1.5);
          const wall = new T.Mesh(new T.BoxGeometry(3.4, 2.4, 2.8), std({ color: 0x8a5a36, roughness: 0.8 })); wall.position.y = 1.2; cab.add(wall);
          const roofG = new T.ConeGeometry(2.7, 1.6, 4); const roof = new T.Mesh(roofG, std({ color: 0xf2f6fb, roughness: 0.8 })); roof.position.y = 3.2; roof.rotation.y = Math.PI / 4; roof.scale.set(1, 1, 0.85); cab.add(roof);
          const win = new T.Mesh(new T.PlaneGeometry(0.7, 0.6), new T.MeshBasicMaterial({ color: 0xffc870, toneMapped: false })); win.position.set(0.6, 1.3, 1.41); cab.add(win);
          scene.add(cab);
          W.ball = new T.Mesh(new T.SphereGeometry(1, 48, 32), std({ map: ballTex, roughness: 0.8 })); scene.add(W.ball);
          W.spray = []; for (let i = 0; i < 10; i++) { const p = new T.Sprite(new T.SpriteMaterial({ map: puffTex, transparent: true, depthWrite: false, opacity: 0 })); p.userData = { ph: R1(), dz: (R1() - 0.5) * 1.2 }; scene.add(p); W.spray.push(p); }
          W.sun = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0 }));
          W.sun.position.set(40, 2, -60); W.sun.scale.setScalar(60); scene.add(W.sun);
          W.warm = new T.DirectionalLight(0xffb060, 0); W.warm.position.set(30, 8, 10); scene.add(W.warm);
          const rays = []; const rm = new T.MeshBasicMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0, side: T.DoubleSide });
          for (let i = 0; i < 12; i++) { const r = new T.Mesh(new T.PlaneGeometry(1.4, 40), rm); r.rotation.z = (i / 12) * Math.PI; rays.push(r); scene.add(r); }
          W.rays = rays; W.rayM = rm;
        }
        W.camera = new T.PerspectiveCamera(38, PW / PH, 0.1, 500);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.F, cam = W.camera;
        let look, pos;
        if (k === 0) {
          // waiting by the sign, checking his watch; on day 62 he finally rolls a ball and pushes it
          const xs = topX(s), r = rAt(xs), C = ballC(xs);
          const pop = eo(prog(s, tStart - 0.2, 0.3));
          W.ball.position.copy(C); W.ball.scale.setScalar(r * Math.max(0.001, pop)); W.ball.rotation.set(0, 0, -rollAng(xs));
          W.ball.visible = pop > 0.001;
          const fx = xs - r - 0.42;
          F.fig.position.set(fx, gY(fx), 0);
          const vel = (topX(s + 0.02) - topX(s - 0.02)) / 0.04;
          if (s < tStart) {
            const turn = eo(prog(s, tStart - 0.5, 0.3));
            F.fig.rotation.set(0, 0.5 * (1 - turn), 0);
            const cyc = (s % 2.3) / 2.3; const watch = Math.sin(Math.PI * clamp((cyc - 0.15) / 0.4, 0, 1)) * (s < tStart - 0.6 ? 1 : 0);
            const cr = Math.sin(Math.PI * prog(s, tStart - 0.45, 0.6));
            F.pelvis.position.y = 0.92 - 0.25 * cr; F.torso.rotation.set(0, 0, 0.02 - 0.7 * cr); F.neck.rotation.z = -0.35 * watch + 0.3 * cr;
            F.arms[0].a.rotation.set(0.5 * watch, 0, 0.1 + 1.25 * watch + 0.9 * cr); F.arms[0].b.rotation.z = 0.15 + 1.55 * watch;
            F.arms[1].a.rotation.set(0, 0, 0.08 + 0.9 * cr); F.arms[1].b.rotation.z = 0.15;
            const stamp = Math.max(0, Math.sin(s * 9)) * (cyc > 0.65 && s < tStart - 0.6 ? 1 : 0);
            F.legs.forEach((L, i) => { L.a.rotation.set(0, 0, i ? 0.25 * stamp : 0.3 * cr); L.b.rotation.z = i ? -0.5 * stamp - 0.5 * cr : -0.03 - 0.6 * cr; });
          } else {
            F.fig.rotation.set(0, 0, 0);
            const stopU = prog(s, tStop - 0.3, 0.35);
            run(F, (fx / 1.1) * 2 * Math.PI, clamp(vel / 1.2, 0.3, 1) * (1 - stopU), -0.4 * (1 - stopU));
            const dn = eo(prog(s, tStop, 0.4));
            F.arms.forEach((A) => { A.a.rotation.z = lerp(1.45, 0.05, dn); A.b.rotation.z = 0.25 - 0.1 * dn; });
            F.neck.rotation.z = -0.45 * dn; F.torso.rotation.z = -0.4 * (1 - stopU) - 0.12 * dn;
          }
          const fol = eio(prog(s, tStart - 0.3, 0.9));
          look = V(-0.5, gY(-0.1) + 1.45, 0); pos = V(-0.1, gY(-0.1) + 2.0, 6.6);
          look.lerp(V(C.x + 0.4, C.y + 0.7, 0), fol); pos.lerp(V(C.x + 0.2, C.y + 1.5, 6.2), fol);
          const pb = eio(prog(s, tStop - 0.1, 0.9)); look.lerp(V(C.x - 0.4, C.y + 0.9, 0), pb); pos.lerp(V(C.x + 0.4, C.y + 3.2, 19), pb);
          const dk = prog(s, 0, tStop);
          W.scene.background.setRGB(0.435 - 0.12 * dk, 0.525 - 0.12 * dk, 0.66 - 0.08 * dk); W.scene.fog.color.copy(W.scene.background);
        } else {
          const x = ballX(s), r = rAt(x), C = ballC(x);
          W.ball.position.copy(C); W.ball.scale.setScalar(r); W.ball.rotation.set(0, 0, -rollAng(x));
          const vel = (ballX(s + 0.02) - ballX(s - 0.02)) / 0.04;
          if (s < tJump) {
            // push it down the hill
            const fx = x - r - 0.42; F.fig.position.set(fx, gY(fx), 0); F.fig.rotation.set(0, 0, 0);
            run(F, (fx / 1.1) * 2 * Math.PI, clamp(vel / 1.2, 0.3, 1), -0.4);
            F.arms.forEach((A) => { A.a.rotation.z = 1.45; A.b.rotation.z = 0.25; });
          } else {
            // jump on, then run on top of the rolling ball
            const j = eio(prog(s, tJump, 0.45));
            const startX = ballX(tJump) - rAt(ballX(tJump)) - 0.42;
            const P0 = V(startX, gY(startX), 0), P1 = V(C.x, C.y + r - 0.02, 0);
            const p = P0.clone().lerp(P1, j); p.y += 1.4 * Math.sin(Math.PI * j);
            F.fig.position.copy(p); F.fig.rotation.set(0, 0, 0);
            const stopU = prog(s, tStop - 0.35, 0.45);
            const up = eo(prog(s, tStop, 0.35));
            run(F, s * 15, (1 - stopU) * (j < 1 ? 0.5 : 1), -0.25 * (1 - stopU));
            if (up > 0) F.arms.forEach((A, i) => { A.a.rotation.z = lerp(A.a.rotation.z, i ? 2.7 : 2.8, up); A.a.rotation.x = (i ? -1 : 1) * 0.35 * up; A.b.rotation.z = 0.15; });
          }
          W.spray.forEach((p) => { const d = p.userData, ph = (s * 2.2 + d.ph) % 1; const on = clamp(vel / 3, 0, 1) * (1 - prog(s, tStop - 0.2, 0.3)); p.material.opacity = 0.7 * on * (1 - ph); p.position.set(C.x - r * 0.6 - ph * 1.5, gY(C.x - r * 0.6) + 0.2 + ph * r * 0.6, d.dz * r); p.scale.setScalar(0.4 + r * 0.5 * (0.5 + ph)); });
          // gold dawn as it reaches the valley, burst when it stops
          const w = clamp((x - 6) / 25, 0, 1);
          W.scene.background.setRGB(0.435 + 0.45 * w, 0.525 + 0.25 * w, 0.66 - 0.2 * w); W.scene.fog.color.copy(W.scene.background);
          W.sun.material.opacity = 0.2 + 0.8 * w; W.warm.intensity = 2.5 * w;
          const burst = prog(s, tStop, 0.3);
          W.rays.forEach((r2, i) => { r2.position.set(C.x, C.y + r, -6); r2.rotation.z = (i / 12) * Math.PI + s * 0.12; });
          W.rayM.opacity = 0.35 * burst;
          look = V(C.x + 0.9 + 0.3 * r, C.y + 0.62 * r + 0.45, 0); pos = V(C.x + 0.4 + 0.2 * r, C.y + 1.0 + 0.75 * r, 6.4 + 1.55 * r);
          const pb = eio(prog(s, tStop - 0.1, 0.9)); look.lerp(V(C.x + 1.6, C.y + 0.9, 0), pb); pos.lerp(V(C.x + 1.0, C.y + 3.2, 19), pb);
        }
        // snow falls around the camera target
        W.flakes.forEach((f) => { const d = f.userData; const yy = ((d.y - s * d.v) % 12 + 12) % 12; f.position.set(look.x + d.x + 0.3 * Math.sin(s + d.w), look.y - 5 + yy, d.z); });
        cam.position.copy(pos); cam.lookAt(look); cam.updateMatrixWorld();
        W.key.position.set(look.x - 4, look.y + 10, 9); W.key.target.position.copy(look); W.key.target.updateMatrixWorld();
        const P = PANELS[k];
        renderer.setViewport(0, 1920 - P.top - PH, PW, PH); renderer.setScissor(0, 1920 - P.top - PH, PW, PH);
        renderer.render(W.scene, cam);
      };
      const ynum = document.getElementById("ynum");
      const renderAt = (t) => {
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        renderWorld(0, t); renderWorld(1, t);
        renderer.setScissorTest(false);
        ynum.textContent = Math.floor(dayAt(t) + 1e-6);
      };

      // ---------------- overlays: the answer lands in the last second, then a hard cut back ----------------
      tl.fromTo("#t0", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tStop + 0.12);
      tl.fromTo("#t1", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tStop + 0.12);
      tl.fromTo("#hud", { scale: 1 }, { scale: 1.15, duration: 0.15, transformOrigin: "50% 50%" }, tStop);
      tl.to("#hud", { scale: 1, duration: 0.3, ease: "back.out(2)" }, tStop + 0.15);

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
