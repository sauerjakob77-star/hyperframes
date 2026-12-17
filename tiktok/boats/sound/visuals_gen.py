"""Split-screen hard loop, 9.4 s. Same man, same rowing boat, same lighthouse on the horizon.
Top: he rows hard after every neon sign that pops up (SALE, LIKES, NEW!, +1), each one pops when he gets there,
and after 100 days he is back where he started, the lighthouse dark. Bottom: he rows calmly in a straight line,
past the same signs, and reaches the lighthouse; it lights up at sunrise.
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
      <div id="c0" class="cap" style="top: 110px">WHERE DOES YOUR<br><span class="y">ENERGY</span> GO?</div>
      <div id="t0" class="tag" style="top: 345px; color: #8fc4ff"><span>HE CHASED EVERYTHING.</span></div>
      <div id="t1" class="tag" style="top: 1548px; color: #ffd23f"><span>HE CHASED ONE THING.</span></div>
      <div id="hud">DAY <b id="ynum">1</b></div>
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
      const foamTex = radial([[0, "rgba(255,255,255,0.95)"], [0.5, "rgba(235,245,255,0.5)"], [1, "rgba(220,240,255,0)"]]);
      const std = (o) => new T.MeshStandardMaterial(o);
      const signTex = (txt, col) => canvasTex(512, 200, (g, w, h) => {
        g.fillStyle = "rgba(14,10,30,0.92)"; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, 40); g.fill();
        g.strokeStyle = col; g.lineWidth = 12; g.shadowColor = col; g.shadowBlur = 30; g.beginPath(); g.roundRect(14, 14, w - 28, h - 28, 36); g.stroke();
        g.font = "800 96px 'JetBrains Mono', monospace"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "#ffffff"; g.shadowBlur = 24; g.fillText(txt, w / 2, h / 2 + 4);
      });

      // ---------------- timing + paths ----------------
      const tArr = 8.0;
      const dayAt = (s) => 1 + 99 * prog(s, 0, tArr);
      const LX = 27;                                         // the lighthouse island
      // top: he chases every shiny thing - a loop of waypoints, reached at these times
      const WP = [[0, 0], [3.0, 1.2], [1.0, -2.4], [5.0, -1.6], [3.2, 1.0], [1.0, 0.0]];
      const WT = [0, 1.6, 3.4, 5.2, 7.0, 8.0];
      const SIGNS0 = [[3.9, 1.7, "SALE", "#ff4fa3"], [0.5, -3.3, "LIKES", "#3ad7ff"], [6.0, -2.2, "NEW!", "#b46bff"], [4.0, 1.7, "+1", "#ff9b30"]];
      const SIGNS1 = [[4.5, -2.3, "SALE", "#ff4fa3"], [8.5, -1.5, "LIKES", "#3ad7ff"], [12.5, -2.6, "NEW!", "#b46bff"], [17, -1.6, "+1", "#ff9b30"]];
      const cr = (p0, p1, p2, p3, u) => { const u2 = u * u, u3 = u2 * u; return 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3); };
      const topPos = (s) => {
        s = clamp(s, 0, 8.0); let i = 1; while (i < WT.length - 1 && WT[i] < s) i++;
        const u = (s - WT[i - 1]) / (WT[i] - WT[i - 1]);
        const g = (k) => WP[clamp(k, 0, WP.length - 1)];
        return [cr(g(i - 2)[0], g(i - 1)[0], g(i)[0], g(i + 1)[0], u), cr(g(i - 2)[1], g(i - 1)[1], g(i)[1], g(i + 1)[1], u)];
      };
      const botPos = (s) => { const u = prog(s, 0, tArr); return [(LX - 3.2) * (0.55 * u + 0.45 * (1 - Math.pow(1 - u, 2))), 0]; };
      const posAt = (k, s) => (k === 0 ? topPos(s) : botPos(s));
      const headAt = (k, s) => { const a = posAt(k, s - 0.05), b = posAt(k, s + 0.05); const dx = b[0] - a[0], dz = b[1] - a[1]; return Math.hypot(dx, dz) < 1e-4 ? null : Math.atan2(-dz, dx); };
      const waveH = (x, z, s) => 0.07 * Math.sin(0.9 * x + 1.4 * s) + 0.05 * Math.sin(1.3 * z - 1.1 * s + 0.4 * x) + 0.03 * Math.sin(2.1 * x + 1.7 * z + 2.3 * s);

      // ---------------- the figure ----------------
      const makeFig = (parent) => {
        const body = std({ color: 0xf4f4f2, roughness: 0.5 });
        const band = std({ color: 0xffc21a, roughness: 0.5, emissive: 0x3a2600 });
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
      // rowing: ph advances one stroke per 2*PI; 0 = catch (leaning forward, arms out), PI = finish (leaning back, arms in)
      const rowPose = (F, ph, amp) => {
        const c = Math.cos(ph);
        F.pelvis.position.y = 0.0;
        F.torso.rotation.set(0, 0, amp * 0.35 * c - 0.05);
        F.neck.rotation.z = -amp * 0.25 * c + 0.1;
        F.arms.forEach((A, i) => { A.a.rotation.set(i ? 0.25 : -0.25, 0, 1.35 + amp * 0.25 * c); A.b.rotation.z = 0.25 + amp * 0.55 * (1 - c) * 0.5; });
        F.legs.forEach((L, i) => { L.a.rotation.set(i ? -0.08 : 0.08, 0, 1.25 + amp * 0.2 * (1 - c) * 0.5); L.b.rotation.z = -1.15 + amp * 0.35 * (1 - c) * 0.5; });
      };
      const makeBoat = (parent) => {
        const g = new T.Group(); parent.add(g);
        const wood = std({ color: 0xb2582e, roughness: 0.7 }), rim = std({ color: 0xf2e6cf, roughness: 0.6 });
        const hullG = new T.SphereGeometry(1, 28, 14, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2); // bowl
        const hull = new T.Mesh(hullG, std({ color: 0xb2582e, roughness: 0.7, side: T.DoubleSide })); hull.scale.set(1.25, 0.42, 0.55); hull.position.y = 0.32; g.add(hull);
        const rimM = new T.Mesh(new T.TorusGeometry(1, 0.035, 8, 40), rim); rimM.rotation.x = Math.PI / 2; rimM.scale.set(1.25, 0.55, 1); rimM.position.y = 0.32; g.add(rimM);
        const seat = new T.Mesh(new T.BoxGeometry(0.28, 0.05, 1.0), wood); seat.position.set(-0.25, 0.25, 0); g.add(seat);
        const F = makeFig(g); F.fig.position.set(-0.25, 0.3, 0);
        const oars = [1, -1].map((sd) => {
          const pv = new T.Group(); pv.position.set(0.05, 0.34, sd * 0.52); g.add(pv);
          const sh = new T.Mesh(new T.CylinderGeometry(0.025, 0.025, 2.0, 8), std({ color: 0xd9b27a, roughness: 0.6 })); sh.rotation.x = Math.PI / 2; sh.position.z = sd * 0.7; pv.add(sh);
          const bl = new T.Mesh(new T.BoxGeometry(0.16, 0.03, 0.42), std({ color: 0xd9b27a, roughness: 0.6 })); bl.position.z = sd * 1.6; pv.add(bl);
          const tip = new T.Object3D(); tip.position.z = sd * 1.7; pv.add(tip);
          return { pv, sd, tip };
        });
        return { g, F, oars };
      };
      const oarPose = (B, ph, amp) => {
        const sweep = amp * 0.55 * Math.sin(ph), dip = Math.max(0, Math.cos(ph));
        B.oars.forEach((o) => { o.pv.rotation.set(o.sd * (0.28 + amp * 0.16 * dip - amp * 0.12 * (1 - dip)), o.sd * sweep, 0); });
      };

      // ---------------- worlds ----------------
      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(0x34466b);
        scene.fog = new T.Fog(0x34466b, 20, 75);
        const hemi = new T.HemisphereLight(0xc8d6ff, 0x203048, 0.9); scene.add(hemi);
        const key = new T.DirectionalLight(0xffe2c0, 2.2); key.position.set(-4, 9, 8); scene.add(key); scene.add(key.target);
        const W = { scene, hemi, key, k };
        const R1 = mkRnd(41 + k);
        // the sea
        const sg = new T.PlaneGeometry(110, 60, 110, 50); sg.rotateX(-Math.PI / 2); sg.translate(20, 0, -10);
        W.sea = new T.Mesh(sg, std({ color: 0x1f5e8a, roughness: 0.3, metalness: 0.15, flatShading: true })); scene.add(W.sea);
        W.seaBase = Float32Array.from(sg.attributes.position.array);
        // distant islands
        for (let i = 0; i < 6; i++) { const m = new T.Mesh(new T.ConeGeometry(4 + (i % 3) * 2, 3 + (i % 2) * 2, 6), std({ color: 0x3d5b4c, roughness: 1, flatShading: true })); m.position.set(-25 + i * 14, 0.5, -45 - (i % 2) * 8); scene.add(m); }
        // the lighthouse on its rock
        const isl = new T.Mesh(new T.DodecahedronGeometry(3.2, 1), std({ color: 0x6b6458, roughness: 1, flatShading: true })); isl.scale.set(1.3, 0.45, 1); isl.position.set(LX + 1.5, 0, -1.5); scene.add(isl);
        const lh = new T.Group(); lh.position.set(LX + 1.5, 1.1, -1.5); scene.add(lh);
        const white = std({ color: 0xf4f1ea, roughness: 0.6 }), red = std({ color: 0xd8382e, roughness: 0.6 });
        for (let i = 0; i < 5; i++) { const r0 = 0.85 - i * 0.09, r1 = 0.85 - (i + 1) * 0.09; const c = new T.Mesh(new T.CylinderGeometry(r1, r0, 1.1, 20), i % 2 ? red : white); c.position.y = 0.55 + i * 1.1; lh.add(c); }
        const gal = new T.Mesh(new T.CylinderGeometry(0.62, 0.62, 0.08, 20), std({ color: 0x222831 })); gal.position.y = 5.55; lh.add(gal);
        W.lampM = new T.MeshStandardMaterial({ color: 0x333944, emissive: 0xffd36a, emissiveIntensity: 0, roughness: 0.3 });
        const lamp = new T.Mesh(new T.CylinderGeometry(0.4, 0.4, 0.6, 16), W.lampM); lamp.position.y = 5.9; lh.add(lamp);
        const roof = new T.Mesh(new T.ConeGeometry(0.55, 0.55, 16), red); roof.position.y = 6.47; lh.add(roof);
        W.lampGlow = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0 })); W.lampGlow.position.y = 5.9; W.lampGlow.scale.setScalar(5); lh.add(W.lampGlow);
        const beamG = new T.ConeGeometry(1.6, 16, 24, 1, true); beamG.translate(0, -8, 0); beamG.rotateZ(Math.PI / 2);
        W.beamM = new T.MeshBasicMaterial({ color: 0xffe9a8, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, toneMapped: false, fog: false });
        W.beam = new T.Mesh(beamG, W.beamM); W.beam.position.y = 5.9; lh.add(W.beam);
        W.lh = lh;
        // distractions: neon signs on buoys
        W.signs = (k === 0 ? SIGNS0 : SIGNS1).map(([x, z, txt, col], i) => {
          const g = new T.Group(); g.position.set(x, 0, z); scene.add(g);
          const buoy = new T.Mesh(new T.CylinderGeometry(0.22, 0.3, 0.5, 14), std({ color: 0xe8e8e8, roughness: 0.5 })); buoy.position.y = 0.15; g.add(buoy);
          const pole = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 1.0, 8), std({ color: 0x555b66 })); pole.position.y = 0.85; g.add(pole);
          const sp = new T.Sprite(new T.SpriteMaterial({ map: signTex(txt, col), transparent: true, toneMapped: false, fog: false })); sp.position.y = 1.55; sp.scale.set(1.5, 0.59, 1); g.add(sp);
          const gl = new T.Sprite(new T.SpriteMaterial({ map: glowTex, color: new T.Color(col), transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, opacity: 0.5 })); gl.position.y = 1.55; gl.scale.set(3, 1.6, 1); g.add(gl);
          return { g, sp, gl, x, z, ph: i * 1.7 };
        });
        W.B = makeBoat(scene);
        W.foam = []; for (let i = 0; i < 16; i++) { const p = new T.Sprite(new T.SpriteMaterial({ map: foamTex, transparent: true, depthWrite: false, opacity: 0 })); p.userData = { age: (i + 1) * 0.12, side: i % 2 ? 1 : -1 }; scene.add(p); W.foam.push(p); }
        W.splash = []; for (let i = 0; i < 2; i++) { const p = new T.Sprite(new T.SpriteMaterial({ map: foamTex, transparent: true, depthWrite: false, opacity: 0 })); scene.add(p); W.splash.push(p); }
        W.sun = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0 }));
        W.sun.position.set(LX + 10, 4, -60); W.sun.scale.setScalar(60); scene.add(W.sun);
        W.camera = new T.PerspectiveCamera(38, PW / PH, 0.1, 500);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      const renderWorld = (k, s) => {
        const W = WORLDS[k], B = W.B, F = B.F, cam = W.camera;
        // waves
        const pa = W.sea.geometry.attributes.position, base = W.seaBase;
        for (let i = 0; i < pa.count; i++) { const x = base[i * 3], z = base[i * 3 + 2]; pa.array[i * 3 + 1] = waveH(x, z, s); }
        pa.needsUpdate = true; W.sea.geometry.computeVertexNormals();
        // the boat on its path
        const [bx, bz] = posAt(k, s);
        let hd = headAt(k, Math.min(s, k === 0 ? 7.9 : tArr - 0.06)); if (hd === null) hd = 0;
        if (k === 0 && s > 7.9) hd = headAt(0, 7.9) || 0;
        const bob = waveH(bx, bz, s);
        B.g.position.set(bx, bob - 0.12, bz); B.g.rotation.set(0.05 * Math.sin(s * 1.9), hd, 0.04 * Math.sin(s * 1.3 + 1));
        let ph, amp;
        if (k === 0) {
          const stop = eo(prog(s, 7.85, 0.4));
          ph = s * 2 * Math.PI * 1.55; amp = 1 - stop;
          rowPose(F, ph, amp); oarPose(B, ph, amp);
          if (stop > 0) { F.torso.rotation.z = lerp(F.torso.rotation.z, -0.45, stop); F.neck.rotation.z = lerp(F.neck.rotation.z, -0.6, stop); F.arms.forEach((A) => { A.a.rotation.z = lerp(A.a.rotation.z, 0.6, stop); }); }
          // each sign pops when he gets there; then he turns to the next
          W.signs.forEach((sg, i) => { const tR = WT[i + 1]; const pop = prog(s, tR - 0.1, 0.25); const pulse = 1 + 0.06 * Math.sin(s * 6 + sg.ph); sg.g.visible = pop < 1; sg.sp.scale.set(1.5 * pulse * (1 + 0.6 * pop), 0.59 * pulse * (1 + 0.6 * pop), 1); sg.sp.material.opacity = 1 - pop; sg.gl.material.opacity = 0.5 * (1 - pop); sg.g.position.y = waveH(sg.x, sg.z, s) * 0.8; });
          const dk = prog(s, 0, tArr);
          W.scene.background.setRGB(0.204 - 0.08 * dk, 0.275 - 0.1 * dk, 0.42 - 0.12 * dk); W.scene.fog.color.copy(W.scene.background);
        } else {
          const arr = prog(s, tArr - 0.4, 0.4), up = eo(prog(s, tArr + 0.1, 0.45));
          ph = s * 2 * Math.PI * 0.85; amp = 1 - arr;
          rowPose(F, ph, amp); oarPose(B, ph, amp);
          if (up > 0) { F.pelvis.position.y = lerp(0, 0.62, up); F.torso.rotation.z = 0.08 * up; F.neck.rotation.z = 0.3 * up; F.legs.forEach((L) => { L.a.rotation.z = lerp(L.a.rotation.z, 0.02, up); L.b.rotation.z = lerp(L.b.rotation.z, -0.05, up); }); F.arms.forEach((A, i) => { A.a.rotation.set((i ? -1 : 1) * 0.35 * up, 0, lerp(A.a.rotation.z, i ? 2.7 : 2.8, up)); A.b.rotation.z = 0.15; }); }
          W.signs.forEach((sg) => { const pulse = 1 + 0.06 * Math.sin(s * 6 + sg.ph); sg.sp.scale.set(1.5 * pulse, 0.59 * pulse, 1); sg.g.position.y = waveH(sg.x, sg.z, s) * 0.8; });
          const on = eo(prog(s, tArr, 0.35));
          W.lampM.emissiveIntensity = 3 * on; W.lampGlow.material.opacity = on; W.beamM.opacity = 0.28 * on; W.beam.rotation.y = 0.6 + s * 1.4;
          const w = eo(prog(s, tArr, 0.7));
          W.scene.background.setRGB(0.204 + 0.7 * w, 0.275 + 0.45 * w, 0.42 + 0.05 * w); W.scene.fog.color.copy(W.scene.background);
          W.sun.material.opacity = w; W.key.color.setRGB(1, 0.88 - 0.05 * w, 0.75 - 0.2 * w);
        }
        // wake foam behind the boat, splashes at the blades
        W.foam.forEach((p) => { const d = p.userData; const ta = s - d.age; const [fx, fz] = posAt(k, Math.max(0, ta)); const moving = Math.hypot(fx - bx, fz - bz) > 0.15 ? 1 : 0; const fade = 1 - d.age / 2.0; p.material.opacity = 0.55 * fade * moving * (k === 1 ? 1 - prog(s, tArr - 0.3, 0.4) : 1 - prog(s, 7.85, 0.4)); p.position.set(fx, waveH(fx, fz, s) + 0.06, fz + d.side * (0.2 + d.age * 0.25)); p.scale.setScalar(0.35 + d.age * 0.35); });
        W.scene.updateMatrixWorld(true);
        W.splash.forEach((p, i) => { const tp = new T.Vector3(); B.oars[i].tip.getWorldPosition(tp); const c = Math.cos(ph); p.material.opacity = 0.75 * amp * clamp(c * 2 - 0.6, 0, 1); p.position.set(tp.x, waveH(tp.x, tp.z, s) + 0.08, tp.z); p.scale.setScalar(0.35 + 0.25 * c); });
        // camera: beside and behind the boat, the lighthouse ahead on the right; at the end both pull back
        const fx = bx, fz = bz;
        let look = V(fx + 5.0, 0.7, fz - 1.0), pos = V(fx - 5.2, 2.5, fz + 3.6);
        if (k === 0) { const pb = eio(prog(s, 7.9, 0.9)); look.lerp(V(9.0, 0.6, -1.5), pb); pos.lerp(V(-6.5, 4.8, 6.5), pb); }
        else { const pb = eio(prog(s, tArr - 0.1, 0.9)); look.lerp(V(LX - 1.2, 2.6, -1.5), pb); pos.lerp(V(LX - 7.5, 4.0, 10.5), pb); }
        cam.position.copy(pos); cam.lookAt(look); cam.updateMatrixWorld();
        W.key.target.position.copy(look); W.key.position.set(look.x - 4, look.y + 9, look.z + 8); W.key.target.updateMatrixWorld();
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
      tl.fromTo("#t0", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tArr + 0.2);
      tl.fromTo("#t1", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tArr + 0.2);
      tl.fromTo("#hud", { scale: 1 }, { scale: 1.15, duration: 0.15, transformOrigin: "50% 50%" }, tArr);
      tl.to("#hud", { scale: 1, duration: 0.3, ease: "back.out(2)" }, tArr + 0.15);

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
