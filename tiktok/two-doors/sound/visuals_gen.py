"""Split-screen hard loop: the same man picks the EASY door (top: an escalator that slowly carries everyone down
into the dark) and the HARD door (bottom: a steep stair he climbs alone to a rooftop sunrise). YEAR 1 -> 10.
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
      .tag {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 44px; letter-spacing: 4px; opacity: 0; }}
      .tag span {{ background: rgba(0,0,0,0.72); padding: 6px 20px; border-radius: 12px; }}
      #hud {{ position: absolute; left: 390px; top: 1652px; width: 300px; height: 96px; border-radius: 48px; background: #0b0d12; border: 4px solid #2a2f3a; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; line-height: 88px; letter-spacing: 4px; color: #ffffff; }}
      #hud b {{ color: #ffd23f; }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 110px">WHICH DOOR<br>WOULD YOU <span class="y">PICK?</span></div>
      <div id="t0" class="tag" style="top: 345px; color: #7fb8ff"><span>EASY CHOICES. HARD LIFE.</span></div>
      <div id="t1" class="tag" style="top: 1548px; color: #ffd23f"><span>HARD CHOICES. EASY LIFE.</span></div>
      <div id="hud">YEAR <b id="ynum">1</b></div>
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
      const sstep = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
      const V = (x, y, z) => new T.Vector3(x, y, z);

      const PW = 1080, PH = 640;
      const PANELS = [{ top: 320 }, { top: 980 }];
      const canvas = document.getElementById("v-gl");
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: true });
      renderer.setPixelRatio(1);
      renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace;
      renderer.toneMapping = T.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.1;
      renderer.setClearColor(0x000000, 1);
      renderer.autoClear = false;
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      const radial = (stops) => canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([k, c]) => gr.addColorStop(k, c)); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
      const glowTex = radial([[0, "rgba(255,250,230,1)"], [0.2, "rgba(255,214,120,0.8)"], [0.55, "rgba(255,160,60,0.22)"], [1, "rgba(255,120,40,0)"]]);
      const blueTex = radial([[0, "rgba(220,240,255,1)"], [0.3, "rgba(120,190,255,0.55)"], [1, "rgba(60,140,255,0)"]]);
      const std = (o) => new T.MeshStandardMaterial(o);
      const signTex = (txt, bg, fg) => canvasTex(512, 160, (g, w, h) => { g.fillStyle = bg; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, 30); g.fill(); g.font = "800 92px 'JetBrains Mono', monospace"; g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, w / 2, h / 2 + 4); });

      // ---------------- timing + paths ----------------
      const tIn = 1.0, tArr = 7.6, tStop = 8.0;   // through the door, reach the end of the path, standing still
      const X0 = 1.2, X1 = 15.6, HT = 10.24;      // path start/end, height gained or lost
      const RUN = 0.45, RISE = 0.32, NST = 32;     // the stair (NST * RUN = 14.4, NST * RISE = 10.24)
      const VEL = X1 / (tArr - tIn);
      const figX = (s) => {
        if (s < tIn) return -2.0 + 2.0 * s;
        if (s < tArr) return (s - tIn) * VEL;
        return X1 + 0.8 * eo(prog(s, tArr, tStop - tArr));
      };
      const stairY = (x) => { if (x < X0) return 0; const i = Math.floor((x - X0) / RUN); if (i >= NST) return HT; const f = (x - X0) / RUN - i; return i * RISE + RISE * sstep(0, 0.35, f); };
      const escY = (x) => -HT * sstep(X0, X1, x);
      const yearAt = (s) => 1 + 9 * prog(s, tIn, tArr - tIn);

      // ---------------- the figure (rounded, a coloured band) ----------------
      const makeFig = (scene, bodyCol, bandCol, emis) => {
        const body = std({ color: bodyCol, roughness: 0.5 });
        const band = std({ color: bandCol, roughness: 0.5, emissive: emis || 0x000000 });
        const cap = (r, l, m) => new T.Mesh(new T.CapsuleGeometry(r, l, 6, 14), m);
        const fig = new T.Group(); scene.add(fig);
        const pelvis = new T.Group(); pelvis.position.y = 0.92; fig.add(pelvis);
        const torso = new T.Group(); pelvis.add(torso);
        const chest = cap(0.17, 0.5, body); chest.position.y = 0.33; torso.add(chest);
        const belt = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 0.08, 18), band); belt.position.y = 0.42; torso.add(belt);
        const neck = new T.Group(); neck.position.y = 0.72; torso.add(neck);
        const head = new T.Mesh(new T.SphereGeometry(0.19, 24, 18), body); head.position.y = 0.2; neck.add(head);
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
      // walk / climb pose. ph: stride phase, amp: 0..1, climb: knee lift for stairs
      const pose = (F, ph, amp, climb, lean, neckZ) => {
        F.pelvis.position.y = lerp(0.92, 0.94 - 0.05 * Math.pow(Math.sin(ph), 2), amp) - 0.04 * climb * amp;
        F.torso.rotation.z = lean; F.neck.rotation.z = neckZ;
        F.torso.rotation.y = 0.1 * amp * Math.sin(ph);
        F.legs.forEach((L, i) => {
          const p = ph + i * Math.PI;
          L.a.rotation.z = amp * (0.4 * Math.sin(p) + climb * 0.45 * Math.max(0, Math.cos(p)));
          L.b.rotation.z = -amp * (0.08 + (0.85 + 0.5 * climb) * Math.pow(Math.max(0, Math.cos(p)), 2));
        });
        F.arms.forEach((A, i) => {
          const p = ph + i * Math.PI;
          A.a.rotation.z = -0.3 * amp * Math.sin(p); A.b.rotation.z = 0.15 + 0.3 * amp * Math.max(0, -Math.sin(p)); A.a.rotation.x = 0;
        });
      };
      // standing on the escalator with a phone in the near hand
      const phonePose = (F, slump) => {
        F.pelvis.position.y = 0.92 - 0.04 * slump; F.torso.rotation.y = 0;
        F.torso.rotation.z = -0.08 - 0.2 * slump; F.neck.rotation.z = -0.45 - 0.2 * slump;
        F.legs.forEach((L) => { L.a.rotation.z = 0.04; L.b.rotation.z = -0.06 - 0.1 * slump; });
        F.arms[0].a.rotation.set(-0.25, 0, 0.55); F.arms[0].b.rotation.z = 1.55;
        F.arms[1].a.rotation.set(0, 0, 0.05 - 0.05 * slump); F.arms[1].b.rotation.z = 0.15;
      };
      const addPhone = (F) => {
        const ph = new T.Mesh(new T.BoxGeometry(0.06, 0.16, 0.1), new T.MeshBasicMaterial({ color: 0x8cc8ff, toneMapped: false })); ph.position.set(0.03, -0.32, -0.02); F.arms[0].b.add(ph);
        const gl = new T.Sprite(new T.SpriteMaterial({ map: blueTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, opacity: 0.35, toneMapped: false })); gl.scale.setScalar(0.6); ph.add(gl);
        F.phone = ph; F.glow = gl;
      };

      // ---------------- the shared start: a platform and a free-standing door ----------------
      const buildStart = (scene, k) => {
        const floor = new T.Mesh(new T.BoxGeometry(9, 0.3, 3), std({ color: 0xd9d6cf, roughness: 0.8 })); floor.position.set(-3.3, -0.15, 0); scene.add(floor);
        const frameM = std({ color: k === 0 ? 0xf2f2f2 : 0x5a5f6a, roughness: 0.5 });
        const post = (z) => { const p = new T.Mesh(new T.BoxGeometry(0.16, 2.5, 0.16), frameM); p.position.set(0, 1.25, z); scene.add(p); };
        post(0.62); post(-0.62);
        const lin = new T.Mesh(new T.BoxGeometry(0.16, 0.16, 1.4), frameM); lin.position.set(0, 2.5, 0); scene.add(lin);
        const hinge = new T.Group(); hinge.position.set(0, 0, -0.55); scene.add(hinge);
        const leafM = k === 0 ? std({ color: 0xbfe0ff, roughness: 0.25, metalness: 0.1, emissive: 0x2a5a8a, emissiveIntensity: 0.6 }) : std({ color: 0x4a4038, roughness: 0.85 });
        const leaf = new T.Mesh(new T.BoxGeometry(0.08, 2.32, 1.08), leafM); leaf.position.set(0, 1.18, 0.54); hinge.add(leaf);
        const knob = new T.Mesh(new T.SphereGeometry(0.05, 10, 8), std({ color: 0xd8b25a, metalness: 0.8, roughness: 0.3 })); knob.position.set(-0.07, 1.1, 0.95); hinge.add(knob);
        const sign = new T.Sprite(new T.SpriteMaterial({ map: k === 0 ? signTex("EASY", "#2d6fd6", "#ffffff") : signTex("HARD", "#ffd23f", "#16120a"), transparent: true, toneMapped: false, fog: false }));
        sign.scale.set(1.3, 0.41, 1); sign.position.set(0, 3.05, 0); scene.add(sign);
        return { hinge, sign };
      };

      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(0x3a4150);
        scene.fog = new T.Fog(0x3a4150, 12, 60);
        const hemi = new T.HemisphereLight(0xdfe6ff, 0x2a2a30, 1.2); scene.add(hemi);
        const key = new T.DirectionalLight(0xffffff, 2.0); key.position.set(-3, 8, 9); scene.add(key); scene.add(key.target);
        const W = { scene, hemi, key, k, mts: [] };
        W.door = buildStart(scene, k);
        // misty mountains far behind (fog-free silhouettes)
        for (let l = 0; l < 3; l++) for (let i = 0; i < 9; i++) {
          const h = 9 + ((i * 37 + l * 11) % 7) * 1.6;
          const mm = new T.MeshBasicMaterial({ color: new T.Color().setHSL(0.6, 0.14, 0.13 + 0.05 * l), fog: false }); mm.userData.l = 0.13 + 0.05 * l; W.mts.push(mm);
          const c = new T.Mesh(new T.ConeGeometry(5 + (i % 3), h, 4), mm);
          c.position.set(-14 + i * 5.2 + l * 2.1, (k === 0 ? -4 : 0) + h / 2 - 6 + l * 1.5, -40 + l * 8); c.rotation.y = 0.6 * i; scene.add(c);
        }
        if (k === 1) {
          // the stair: one solid block per step, gold nosing, and the rooftop at the top
          const stepM = std({ color: 0xe9e6df, roughness: 0.6 });
          const edgeM = new T.MeshBasicMaterial({ color: 0xffd23f });
          const steps = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), stepM, NST), edges = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), edgeM, NST);
          const M = new T.Matrix4(), Q = new T.Quaternion();
          for (let i = 0; i < NST; i++) {
            const x0 = X0 + i * RUN, top = (i + 1) * RISE, bot = top - 1.2;
            steps.setMatrixAt(i, M.compose(V(x0 + RUN / 2, (top + bot) / 2, 0), Q, V(RUN + 0.002, top - bot, 1.6)));
            edges.setMatrixAt(i, M.compose(V(x0 + 0.02, top + 0.005, 0), Q, V(0.04, 0.02, 1.62)));
          }
          scene.add(steps); scene.add(edges);
          const link = new T.Mesh(new T.BoxGeometry(X0 + 0.2, 0.3, 1.6), stepM); link.position.set(X0 / 2 - 0.1, -0.15, 0); scene.add(link);
          const roof = new T.Mesh(new T.BoxGeometry(9, 0.6, 3), std({ color: 0xece8de, roughness: 0.6 })); roof.position.set(X1 + 4.5, HT - 0.3, 0); scene.add(roof);
          const rail = new T.Mesh(new T.BoxGeometry(9, 0.05, 0.05), new T.MeshBasicMaterial({ color: 0xffd23f })); rail.position.set(X1 + 4.5, HT + 0.9, -1.4); scene.add(rail);
          W.sun = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0 }));
          W.sun.position.set(X1 + 7, HT + 3.5, -18); W.sun.scale.setScalar(20); scene.add(W.sun);
          W.warm = new T.DirectionalLight(0xffb060, 0); W.warm.position.set(30, 20, 10); scene.add(W.warm);
          W.hero = makeFig(scene, 0xf4f4f2, 0xffc21a, 0x3a2600);
        } else {
          // the escalator: moving steps along a smooth descent, glass sides, black handrails, the dark floor below
          const NE = 48, SP = (X1 - X0) / NE;
          W.esc = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), std({ color: 0x9aa3ad, metalness: 0.6, roughness: 0.35 }), NE); scene.add(W.esc); W.NE = NE; W.SP = SP;
          const pts = (z, dy) => { const a = []; for (let i = 0; i <= 60; i++) { const x = X0 - 0.6 + (X1 - X0 + 1.2) * i / 60; a.push(V(x, escY(x) + dy, z)); } return new T.CatmullRomCurve3(a); };
          const railM = new T.MeshStandardMaterial({ color: 0x111317, roughness: 0.4 });
          [0.72, -0.72].forEach((z) => { scene.add(new T.Mesh(new T.TubeGeometry(pts(z, 1.0), 120, 0.045, 8), railM)); });
          const base = new T.Mesh(new T.TubeGeometry(pts(0, -0.35), 120, 0.3, 8), std({ color: 0x2c3038, roughness: 0.6 })); scene.add(base);
          const glassM = new T.MeshStandardMaterial({ color: 0x9fc8ff, transparent: true, opacity: 0.12, roughness: 0.1, side: T.DoubleSide, depthWrite: false });
          const gl = []; for (let i = 0; i < 60; i++) { const xa = X0 + (X1 - X0) * i / 60, xb = X0 + (X1 - X0) * (i + 1) / 60; gl.push(xa, escY(xa) - 0.05, xb, escY(xb) - 0.05); }
          const gg = new T.BufferGeometry(); const pos = [];
          for (let i = 0; i < gl.length; i += 4) { const [xa, ya, xb, yb] = gl.slice(i, i + 4); pos.push(xa, ya, -0.72, xb, yb, -0.72, xb, yb + 1.0, -0.72, xa, ya, -0.72, xb, yb + 1.0, -0.72, xa, ya + 1.0, -0.72); }
          gg.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); gg.computeVertexNormals(); scene.add(new T.Mesh(gg, glassM));
          const pit = new T.Mesh(new T.BoxGeometry(14, 0.3, 4), std({ color: 0x23262c, roughness: 0.9 })); pit.position.set(X1 + 6.2, -HT - 0.15, 0); scene.add(pit);
          W.hero = makeFig(scene, 0xf4f4f2, 0xffc21a, 0x3a2600); addPhone(W.hero);
          // the crowd: everyone takes the easy door, all on their phones
          W.crowd = [-6.4, -4.8, -3.3, 2.0, 3.4, 4.9, 6.3, 7.9, 9.4].map((o, i) => { const F = makeFig(scene, 0x2b2f38, 0x4a5466); addPhone(F); return { F, o, rank: i }; });
          W.blue = new T.PointLight(0x6fb0ff, 0, 9, 1.4); scene.add(W.blue);
        }
        W.camera = new T.PerspectiveCamera(36, PW / PH, 0.1, 400);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];
      const M4 = new T.Matrix4(), Q0 = new T.Quaternion();

      const doorOpen = (s) => eio(prog(s, 0.25, 0.55));
      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.hero;
        W.door.hinge.rotation.y = -1.75 * doorOpen(s);
        const x = figX(s);
        let y, fwd = 1;
        if (k === 1) {
          y = stairY(x);
          const climb = x > X0 && x < X1 ? 1 : 0;
          const stride = climb ? 2 * RUN : 1.3;
          const ph = (x / stride) * 2 * Math.PI;
          const amp = s < tArr ? 1 : 1 - eo(prog(s, tArr + 0.1, 0.3));
          const up = eo(prog(s, tStop - 0.1, 0.35));
          pose(F, ph, amp, climb, -0.12 - 0.12 * climb, 0.05 + 0.3 * up);
          F.arms.forEach((A, i) => { A.a.rotation.z = lerp(A.a.rotation.z, i ? 2.7 : 2.8, up); A.a.rotation.x = (i ? -1 : 1) * 0.35 * up; A.b.rotation.z = lerp(A.b.rotation.z, 0.15, up); });
          // dawn: light and colour follow the height gained
          const w = clamp(y / HT, 0, 1);
          W.scene.background.setRGB(0.227 + 0.3 * w, 0.255 + 0.17 * w, 0.314 - 0.05 * w); W.scene.fog.color.copy(W.scene.background);
          W.sun.material.opacity = 0.1 + 0.9 * w; W.warm.intensity = 3.5 * w; W.hemi.intensity = 1.2 + 0.4 * w;
        } else {
          y = x < X0 ? 0 : x < X1 ? escY(x) : -HT;
          const onEsc = sstep(0.6, 1.3, x);
          const offEsc = prog(s, tArr, tStop - tArr);
          const slump = clamp(-y / HT, 0, 1);
          // walk in, stand still on the moving stair, step off at the bottom
          const amp = Math.max(1 - onEsc, Math.sin(Math.PI * offEsc) * 0.8);
          pose(F, (x / 1.3) * 2 * Math.PI, amp, 0, -0.1, -0.05);
          if (onEsc > 0) { const keep = {}; phonePose(F, slump); if (amp > 0.02) { F.legs.forEach((L, i) => { const p = (x / 1.3) * 2 * Math.PI + i * Math.PI; L.a.rotation.z = lerp(L.a.rotation.z, 0.4 * Math.sin(p), amp); L.b.rotation.z = lerp(L.b.rotation.z, -(0.08 + 0.85 * Math.pow(Math.max(0, Math.cos(p)), 2)), amp); }); } }
          F.phone.visible = onEsc > 0.2; F.glow.material.opacity = 0.2 + 0.3 * slump;
          // the steps move with him
          for (let i = 0; i < W.NE; i++) { const xi = X0 + (((i * W.SP + (s - tIn) * VEL) % (X1 - X0)) + (X1 - X0)) % (X1 - X0); M4.compose(V(xi, escY(xi) - 0.06, 0), Q0, V(W.SP * 0.92, 0.1, 1.3)); W.esc.setMatrixAt(i, M4); }
          W.esc.instanceMatrix.needsUpdate = true;
          // the crowd rides ahead of and behind him, and piles up on the floor below
          W.crowd.forEach((C) => {
            const raw = x + C.o; let cx = raw, cy;
            const spot = X1 + 1.4 + 0.75 * (8 - C.rank) + (C.rank % 2) * 0.2;
            if (raw > X1) cx = X1 + Math.min(raw - X1, spot - X1);
            cy = cx < X0 ? 0 : cx < X1 ? escY(cx) : -HT;
            C.F.fig.position.set(cx, cy, (C.rank % 3 - 1) * 0.28); C.F.fig.rotation.y = 0;
            const ridden = cx >= X0 && cx <= X1;
            const walking = !ridden && !(raw > X1 && raw - X1 >= spot - X1);
            if (walking) { pose(C.F, (cx / 1.3) * 2 * Math.PI, 1, 0, -0.1, -0.3); C.F.phone.visible = true; }
            else { phonePose(C.F, cx >= X1 ? 1 : clamp(-cy / HT, 0, 1)); }
          });
          // the dark comes in as he sinks
          const w = clamp(-y / HT, 0, 1);
          W.scene.background.setRGB(0.227 * (1 - 0.85 * w), 0.255 * (1 - 0.82 * w), 0.314 * (1 - 0.7 * w)); W.scene.fog.color.copy(W.scene.background);
          W.scene.fog.near = 12 - 6 * w; W.scene.fog.far = 60 - 38 * w;
          W.hemi.intensity = 1.2 * (1 - 0.75 * w); W.key.intensity = 2.0 * (1 - 0.7 * w);
          W.blue.intensity = 2 + 10 * w; W.blue.position.set(x + 0.5, y + 1.6, 1.2);
          const dk = Math.max(w, 0.9 * eio(prog(s, tStop - 0.35, 1.0)));
          W.scene.background.setRGB(0.227 * (1 - 0.88 * dk), 0.255 * (1 - 0.85 * dk), 0.314 * (1 - 0.72 * dk)); W.scene.fog.color.copy(W.scene.background);
          W.mts.forEach((m) => m.color.setHSL(0.6, 0.14, m.userData.l * (1 - 0.8 * dk)));
          const gpb = eio(prog(s, tStop - 0.35, 1.0));
          [F, ...W.crowd.map((C) => C.F)].forEach((G) => { G.glow.scale.setScalar(0.6 + 2.2 * gpb); G.glow.material.opacity = 0.35 + 0.4 * gpb; });
        }
        F.fig.position.set(x, y, 0); F.fig.rotation.y = 0;
        // camera: 3/4 on the door, then side-on following him, then pull all the way back
        const cam = W.camera;
        const a = eio(prog(s, 0.75, 1.1));
        const look = V(lerp(-0.4, x + 1.0, a), lerp(1.3, y + 1.0, a), 0);
        const pos = V(lerp(-4.4, x + 0.7, a), lerp(2.0, y + 1.6, a), lerp(5.6, 8.6, a));
        const pb = eio(prog(s, tStop - 0.35, 1.15));
        const sg = k === 1 ? 1 : -1;
        const lookB = k === 1 ? V(8.8, 6.0, 0) : V(9.6, -5.6, 0), posB = k === 1 ? V(9.4, 7.4, 21.5) : V(10.2, -4.2, 21.5);
        look.lerp(lookB, pb); pos.lerp(posB, pb);
        cam.position.copy(pos); cam.lookAt(look); cam.updateMatrixWorld();
        W.key.position.set(look.x - 3, look.y + 8, 9); W.key.target.position.copy(look); W.key.target.updateMatrixWorld();
        W.door.sign.material.opacity = 1;
        const P = PANELS[k];
        renderer.setViewport(0, 1920 - P.top - PH, PW, PH); renderer.setScissor(0, 1920 - P.top - PH, PW, PH);
        renderer.render(W.scene, cam);
      };
      const ynum = document.getElementById("ynum");
      const renderAt = (t) => {
        const s = t;
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        renderWorld(0, s); renderWorld(1, s);
        renderer.setScissorTest(false);
        ynum.textContent = Math.floor(yearAt(s) + 1e-6);
      };

      // ---------------- overlays: the answer lands in the last second, then a hard cut back to the doors ----------------
      tl.fromTo("#t0", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tStop);
      tl.fromTo("#t1", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tStop + 0.12);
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
