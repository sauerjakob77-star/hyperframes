"""Split-screen loop: two miners dig toward the same diamonds. Top quits on day 95, 1 m short; bottom keeps
digging and breaks through on day 100. Run from the sound folder: python3 visuals_gen.py"""
import os
from common import HEAD, JS_PRE, JS_POST

DUR = 11.4
HERE = os.path.dirname(os.path.abspath(__file__))
MONO = '"JetBrains Mono", monospace'

body = f'''
    <style>
      .cap {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; letter-spacing: 5px; color: #ffffff; line-height: 1.35; opacity: 0; }}
      .cap .y {{ color: #ffd23f; }}
      .cap .r {{ color: #ff5a4e; }}
      .tag {{ position: absolute; left: 30px; font-family: {MONO}; font-weight: 800; font-size: 36px; letter-spacing: 4px; background: rgba(0,0,0,0.65); padding: 4px 16px; border-radius: 10px; opacity: 0; }}
      #clock {{ position: absolute; left: 430px; top: 862px; width: 220px; height: 156px; }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 120px">WOULD YOU HAVE<br>KEPT <span class="y">DIGGING?</span></div>
      <div id="c1" class="cap" style="top: 120px">HE QUIT <span class="r">1 METER</span><br>BEFORE THE DIAMONDS.</div>
      <div id="tq" class="tag" style="top: 316px; color: #ff5a4e">QUIT ON DAY 95</div>
      <div id="tk" class="tag" style="top: 1036px; color: #ffd23f">DAY 100 · KEPT DIGGING</div>
      <svg id="clock" viewBox="0 0 220 156">
        <rect x="10" y="8" width="200" height="140" rx="70" fill="#0b0d12" stroke="#2a2f3a" stroke-width="4" />
        <text x="110" y="62" text-anchor="middle" font-family={MONO.replace('"', "'")} font-weight="700" font-size="24" letter-spacing="4" fill="#9aa3b5">DAY</text>
        <text id="dnum" x="110" y="116" text-anchor="middle" font-family={MONO.replace('"', "'")} font-weight="800" font-size="52" fill="#ffffff">1</text>
      </svg>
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
      const mkRnd = (s0) => { let seed = s0; return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let r = Math.imul(seed ^ (seed >>> 15), 1 | seed); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; }; };
      const V = (x, y, z) => new T.Vector3(x, y, z);

      const PW = 1080, PH = 580;
      const PANELS = [{ top: 300 }, { top: 1020 }];
      const canvas = document.getElementById("v-gl");
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: true });
      renderer.setPixelRatio(1);
      renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace;
      renderer.toneMapping = T.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.15;
      renderer.localClippingEnabled = true;
      renderer.setClearColor(0x000000, 1);
      renderer.autoClear = false;
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      const radial = (stops) => canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([k, c]) => gr.addColorStop(k, c)); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
      const glowTex = radial([[0, "rgba(255,250,230,1)"], [0.2, "rgba(255,214,120,0.8)"], [0.55, "rgba(255,160,60,0.22)"], [1, "rgba(255,120,40,0)"]]);
      const iceTex = radial([[0, "rgba(240,255,255,1)"], [0.25, "rgba(140,230,255,0.7)"], [1, "rgba(80,200,255,0)"]]);
      const dustTex = radial([[0, "rgba(190,150,110,0.9)"], [0.6, "rgba(150,110,80,0.3)"], [1, "rgba(120,90,60,0)"]]);
      // earth strata, 4 m per tile, mapped in world units
      const R0 = mkRnd(7);
      const earthImg = (g, w, h) => {
        const bands = ["#6b4a33", "#5a3d2a", "#7a5639", "#4f3626", "#684731", "#5d412d"];
        let y = 0, i = 0; while (y < h) { const bh = 30 + R0() * 70; g.fillStyle = bands[i++ % bands.length]; g.fillRect(0, y, w, bh + 1); y += bh; }
        for (let k = 0; k < 260; k++) { g.fillStyle = `rgba(${R0() < 0.5 ? "40,28,20" : "150,120,95"},${0.25 + R0() * 0.4})`; g.beginPath(); g.ellipse(R0() * w, R0() * h, 3 + R0() * 9, 2 + R0() * 6, R0() * 3, 0, 7); g.fill(); }
      };
      const earthMat = (x0, y0, sx, sy, dark) => {
        const t = canvasTex(512, 512, earthImg); t.wrapS = t.wrapT = T.RepeatWrapping;
        t.repeat.set(sx / 4, sy / 4); t.offset.set(x0 / 4, y0 / 4);
        return new T.MeshStandardMaterial({ map: t, roughness: 0.95, color: dark ? 0x8a8a8a : 0xffffff });
      };
      const std = (o) => new T.MeshStandardMaterial(o);

      // ---------------- the dig ----------------
      const TH = 2.4, ZF = 1.3;               // tunnel height, front cut face
      const MPD = 0.2;                         // metres dug per day: 100 days -> 20 m
      const XD = 20;                           // where the diamonds begin
      const tEnd = 8.0, REW = 10.3;
      const QD = 95;                           // the day the top miner gives up
      const dayAt = (s) => 1 + 99 * (1 - Math.pow(1 - prog(s, 0, tEnd), 1.6));
      const tQ = tEnd * (1 - Math.pow((100 - QD) / 99, 1 / 1.6));
      const sceneTime = (t) => (t < REW ? t : REW * (1 - eio(prog(t, REW, END - REW))));
      const SWING = 2.4, STRIDE = 1.0;                        // pickaxe strikes per second

      const R1 = mkRnd(42);
      const GEMS = []; for (let i = 0; i < 16; i++) GEMS.push({ x: XD + 0.35 + R1() * 3.3, y: 0.25 + R1() * 1.95, s: 0.14 + R1() * 0.22, r: R1() * 6, ph: R1() * 6 });
      const DEB = []; for (let i = 0; i < 40; i++) DEB.push({ vx: -1.5 - R1() * 4.5, vy: 1 + R1() * 4.5, vz: (R1() - 0.3) * 2.5, y0: 0.2 + R1() * 2.0, s: 0.06 + R1() * 0.12, r: R1() * 9 });

      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(0x07080b);
        const hemi = new T.HemisphereLight(0xd8c8b0, 0x2a1a10, 1.25); scene.add(hemi);
        const key = new T.DirectionalLight(0xfff2dc, 1.6); key.position.set(3, 6, 10); scene.add(key); scene.add(key.target);
        const lamp = new T.PointLight(0xffb060, 14, 10, 1.4); scene.add(lamp);
        // slabs: ceiling + floor (static), the rock ahead clipped at the tunnel face
        const ceil = new T.Mesh(new T.BoxGeometry(110, 4.6, 2 * ZF), earthMat(-50, TH, 110, 4.6)); ceil.position.set(5, TH + 2.3, 0); scene.add(ceil);
        const grass = new T.Mesh(new T.BoxGeometry(110, 0.25, 2 * ZF + 0.02), std({ color: 0x3f7a35, roughness: 0.9 })); grass.position.set(5, TH + 4.6, 0); scene.add(grass);
        const floor = new T.Mesh(new T.BoxGeometry(110, 5, 2 * ZF), earthMat(-50, -5, 110, 5)); floor.position.set(5, -2.5, 0); scene.add(floor);
        const clip = new T.Plane(V(1, 0, 0), 0);
        const aheadM = earthMat(0, 0, 60, TH); aheadM.clippingPlanes = [clip];
        const ahead = new T.Mesh(new T.BoxGeometry(60, TH, 2 * ZF), aheadM); ahead.position.set(30, TH / 2, 0); scene.add(ahead);
        const back = new T.Mesh(new T.PlaneGeometry(120, TH), earthMat(-60, 0, 120, TH, true)); back.position.set(0, TH / 2, -ZF + 0.01); scene.add(back);
        const faceM = earthMat(0, 0, 2 * ZF, TH); faceM.color.set(0xb89a80);
        const face = new T.Mesh(new T.PlaneGeometry(2 * ZF, TH), faceM); face.rotation.y = -Math.PI / 2; face.position.y = TH / 2; scene.add(face);
        // timber frames + lanterns along the dug part
        const wood = std({ color: 0x8a6238, roughness: 0.8 });
        const frames = [];
        for (let x = -24; x < XD; x += 2.6) {
          const g = new T.Group(); g.position.x = x;
          const p = new T.Mesh(new T.BoxGeometry(0.16, TH, 0.16), wood); p.position.set(0, TH / 2, -ZF + 0.12); g.add(p);
          const b = new T.Mesh(new T.BoxGeometry(0.16, 0.16, 2 * ZF), wood); b.position.set(0, TH - 0.08, 0); g.add(b);
          if (Math.round(x / 2.6) % 2 === 0) { const l = new T.Mesh(new T.SphereGeometry(0.08, 12, 10), new T.MeshBasicMaterial({ color: 0xffc070 })); l.position.set(0.14, TH - 0.5, -ZF + 0.2); g.add(l); const h = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, opacity: 0.55 })); h.scale.setScalar(0.9); h.position.copy(l.position); g.add(h); }
          scene.add(g); frames.push(g);
        }
        // the diamonds, seen in the cut face
        const gemM = std({ color: 0x9feeff, emissive: 0x2a8fb0, emissiveIntensity: 0.9, roughness: 0.12, metalness: 0.2, flatShading: true });
        const gems = GEMS.map((G) => {
          const m = new T.Mesh(new T.OctahedronGeometry(1, 0), gemM); m.position.set(G.x, G.y, ZF + 0.06); m.scale.set(G.s, G.s * 1.3, G.s); m.rotation.set(0.4, G.r, 0.3); scene.add(m);
          const sp = new T.Sprite(new T.SpriteMaterial({ map: iceTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, opacity: 0.4, toneMapped: false })); sp.position.set(G.x, G.y, ZF + 0.15); sp.scale.setScalar(G.s * 4); scene.add(sp);
          return { m, sp, G };
        });
        const gemLight = new T.PointLight(0x8fe6ff, 6, 6, 1.5); gemLight.position.set(XD + 1.8, 1.2, ZF + 1.2); scene.add(gemLight);
        const W = { scene, hemi, key, lamp, clip, face, frames, gems, gemLight };
        // dust puff at the face
        W.dust = new T.Sprite(new T.SpriteMaterial({ map: dustTex, transparent: true, depthWrite: false, opacity: 0 })); scene.add(W.dust);
        if (k === 0) {
          // the 1 metre bracket
          const red = new T.MeshBasicMaterial({ color: 0xff4a3d, toneMapped: false, transparent: true, opacity: 0 });
          const br = new T.Group();
          const bar = new T.Mesh(new T.BoxGeometry(1, 0.05, 0.02), red); bar.position.x = 0.5; br.add(bar);
          [0, 1].forEach((e) => { const tk = new T.Mesh(new T.BoxGeometry(0.05, 0.4, 0.02), red); tk.position.x = e; br.add(tk); });
          br.position.set(QD * MPD, 1.25, ZF + 0.3); scene.add(br); W.br = br; W.brM = red;
          const lab = canvasTex(512, 128, (g, w, h) => { g.fillStyle = "rgba(0,0,0,0.75)"; g.beginPath(); g.roundRect(6, 10, w - 12, h - 20, 26); g.fill(); g.font = "800 64px 'JetBrains Mono', monospace"; g.fillStyle = "#ff5a4e"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("1 METER", w / 2, h / 2 + 3); });
          W.lab = new T.Sprite(new T.SpriteMaterial({ map: lab, transparent: true, depthTest: false, toneMapped: false, opacity: 0 })); W.lab.scale.set(1.5, 0.375, 1); W.lab.position.set(QD * MPD + 0.5, 1.75, ZF + 0.35); scene.add(W.lab);
          // the dropped pickaxe
        } else {
          W.cave = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, opacity: 0, toneMapped: false })); W.cave.position.set(XD + 2, 1.2, 0); scene.add(W.cave);
          W.deb = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), std({ color: 0x6b4a33, roughness: 0.9 }), DEB.length); W.deb.visible = false; scene.add(W.deb);
        }
        // ---------------- the figure (rounded white, coloured band) ----------------
        const body = std({ color: 0xf4f4f2, roughness: 0.45 });
        const band = std({ color: k === 0 ? 0xe2382c : 0xffc21a, roughness: 0.5, emissive: k === 0 ? 0x2a0400 : 0x3a2600 });
        const cap = (r, l, m) => new T.Mesh(new T.CapsuleGeometry(r, l, 6, 14), m);
        const fig = new T.Group(); scene.add(fig);
        const pelvis = new T.Group(); pelvis.position.y = 0.92; fig.add(pelvis);
        const torso = new T.Group(); pelvis.add(torso);
        const chest = cap(0.17, 0.5, body); chest.position.y = 0.33; torso.add(chest);
        const belt = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 0.08, 18), band); belt.position.y = 0.42; torso.add(belt);
        const neck = new T.Group(); neck.position.y = 0.72; torso.add(neck);
        const head = new T.Mesh(new T.SphereGeometry(0.19, 24, 18), body); head.position.y = 0.2; neck.add(head);
        const helmet = new T.Mesh(new T.SphereGeometry(0.205, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), band); helmet.position.y = 0.23; neck.add(helmet);
        const hl = new T.Mesh(new T.SphereGeometry(0.05, 10, 8), new T.MeshBasicMaterial({ color: 0xfff0c0 })); hl.position.set(0.19, 0.33, 0); neck.add(hl);
        const limb = (parent, x, y, z, r, l1, l2) => {
          const a = new T.Group(); a.position.set(x, y, z); parent.add(a);
          const u = cap(r, l1, body); u.position.y = -l1 / 2 - r * 0.2; a.add(u);
          const b = new T.Group(); b.position.y = -l1 - r * 0.3; a.add(b);
          const lo = cap(r * 0.92, l2, body); lo.position.y = -l2 / 2 - r * 0.2; b.add(lo);
          return { a, b };
        };
        const legs = [limb(pelvis, 0, 0, 0.11, 0.075, 0.36, 0.36), limb(pelvis, 0, 0, -0.11, 0.075, 0.36, 0.36)];
        const arms = [limb(torso, 0, 0.62, 0.24, 0.06, 0.26, 0.26), limb(torso, 0, 0.62, -0.24, 0.06, 0.26, 0.26)];
        // pickaxe in the near hand: handle continues the forearm, head across its end
        const pick = new T.Group();
        const hand = std({ color: 0x9a6a3a, roughness: 0.7 }), steel = std({ color: 0x9aa3ad, metalness: 0.7, roughness: 0.35 });
        const hd = new T.Mesh(new T.CylinderGeometry(0.045, 0.045, 0.95, 10), hand); hd.position.y = -0.55; pick.add(hd);
        const ph = new T.Mesh(new T.BoxGeometry(0.8, 0.11, 0.1), steel); ph.position.set(0.12, -1.0, 0); ph.rotation.z = 0.12; pick.add(ph);
        arms[0].b.add(pick);
        const pick2 = pick.clone(); pick2.visible = false; scene.add(pick2);
        W.fig = { fig, pelvis, torso, neck, legs, arms, pick, pick2 };
        W.camera = new T.PerspectiveCamera(36, PW / PH, 0.1, 400);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];
      const dnum = document.getElementById("dnum");
      const M4 = new T.Matrix4(), Q = new T.Quaternion();

      // arm angle through one swing: raise, hold, strike
      const swingZ = (f) => (f < 0.6 ? lerp(0.75, 2.85, eio(f / 0.6)) : f < 0.8 ? 2.85 : lerp(2.85, 0.75, Math.pow((f - 0.8) / 0.2, 2)));

      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.fig;
        const dAll = dayAt(s);
        const d = k === 0 ? Math.min(dAll, QD) : dAll;
        const quit = k === 0 ? prog(s, tQ, 0.35) : 0;
        const X = d * MPD;                                     // tunnel face
        const broke = k === 1 ? eo(prog(s, tEnd, 0.18)) : 0;
        const faceX = X + broke * 4.2;
        W.clip.constant = -faceX; W.face.position.x = faceX;
        W.face.visible = broke < 0.999;
        W.frames.forEach((g) => { g.visible = g.position.x < X - 1.2; });
        // the miner
        const sw = s * SWING, f = sw - Math.floor(sw);
        const digging = k === 0 ? s < tQ : s < tEnd;
        let x = X - 1.12, rotY = 0;
        let armZ = swingZ(f);
        let lean = -0.12 - 0.22 * (armZ < 1.4 ? (1.4 - armZ) / 0.65 : 0);
        let neckZ = -0.1, walkPh = 0, walkAmp = 0;
        if (k === 0 && s >= tQ) {
          armZ = lerp(swingZ(tQ * SWING - Math.floor(tQ * SWING)), 0.12, eo(quit));
          lean = lerp(lean, -0.16, eo(quit)); neckZ = -0.1 - 0.3 * eo(quit);
          const turn = eio(prog(s, tQ + 0.55, 0.55)); rotY = Math.PI * turn;
          // slow, heavy steps: speed ramps up, the stride phase follows the distance (no foot sliding)
          const w = Math.max(0, s - (tQ + 0.8)), R = 0.6, VW = 0.55;
          const dist = VW * (w < R ? (w * w) / (2 * R) : w - R / 2);
          x -= dist;
          walkPh = (dist / STRIDE) * 2 * Math.PI + Math.PI * turn;
          walkAmp = Math.max(clamp(dist / 0.2, 0, 1) * 0.85, 0.5 * Math.sin(Math.PI * turn));
          neckZ -= 0.04 * walkAmp * Math.cos(2 * walkPh);
        }
        if (k === 1 && s >= tEnd) {
          const up = eo(prog(s, tEnd + 0.15, 0.45));
          armZ = lerp(armZ, 2.75, up); lean = lerp(lean, 0.05, up); neckZ = lerp(neckZ, 0.25, up);
          const dist = 0.9 * eio(prog(s, tEnd + 0.3, 1.3));
          x += dist; walkPh = (dist / STRIDE) * 2 * Math.PI; walkAmp = clamp(Math.min(dist, 0.9 - dist) / 0.12, 0, 1);
        }
        F.fig.position.set(x, 0, 0); F.fig.rotation.y = rotY;
        F.torso.rotation.z = lean; F.neck.rotation.z = neckZ;
        // walk cycle: thigh swing, knee lifts the foot through the swing, body highest over the standing leg
        F.pelvis.position.y = lerp(0.88, 0.9 - 0.045 * Math.pow(Math.sin(walkPh), 2), walkAmp);
        F.pelvis.position.z = 0.025 * walkAmp * Math.sin(walkPh);
        F.torso.rotation.y = 0.1 * walkAmp * Math.sin(walkPh);
        F.legs.forEach((L, i) => {
          const p = walkPh + i * Math.PI;
          const base = i ? -0.32 : 0.3;
          L.a.rotation.z = lerp(base, 0.36 * Math.sin(p) + 0.04, walkAmp);
          L.b.rotation.z = lerp(-0.35, -(0.08 + 0.85 * Math.pow(Math.max(0, Math.cos(p)), 2)), walkAmp);
        });
        const armSw = k === 0 ? walkAmp : 0;
        F.arms.forEach((A, i) => {
          const p = walkPh + i * Math.PI;
          A.a.rotation.z = armZ - 0.24 * armSw * Math.sin(p); A.b.rotation.z = 0.12 + 0.18 * armSw * Math.max(0, -Math.sin(p));
          A.a.rotation.x = (i ? 1 : -1) * (0.38 * clamp((armZ - 0.12) / 0.6, 0, 1) - 0.06 * armSw);
        });
        // pickaxe: in hand, or dropped beside him
        const drop = k === 0 ? prog(s, tQ + 0.3, 0.28) : 0;
        F.pick.visible = drop <= 0; F.pick2.visible = drop > 0;
        if (drop > 0) { const u = drop * drop; F.pick2.position.set(X - 0.35, lerp(1.15, 0.08 + 0.95, u) - 0.95 * u, 0.35); F.pick2.rotation.set(Math.PI / 2 * u, 0, lerp(0.6, Math.PI / 2, u)); }
        // dust at each strike while digging
        W.dust.material.opacity = digging ? 0.55 * Math.exp(-f * 7) : 0;
        W.dust.position.set(X - 0.2, 0.45 + 0.4 * f, 0.4); W.dust.scale.setScalar(0.6 + 1.2 * f);
        // diamonds twinkle; bottom cave lights up
        W.gems.forEach(({ sp, G, m }) => { sp.material.opacity = 0.3 + 0.25 * Math.sin(s * 5 + G.ph) + 0.6 * broke; m.rotation.y = G.r + s * 0.4; });
        W.lamp.position.set(x + 0.6, 2.0, 1.2);
        if (k === 1) {
          W.gemLight.intensity = 6 + 40 * broke; W.cave.material.opacity = 0.9 * broke; W.cave.scale.setScalar(4 + 3 * broke);
          W.scene.background.setRGB(0.027 + 0.2 * broke, 0.031 + 0.15 * broke, 0.043 + 0.05 * broke);
          W.hemi.intensity = 1.25 + 0.6 * broke;
          const dt = s - tEnd; W.deb.visible = dt > 0 && dt < 2.5;
          if (W.deb.visible) DEB.forEach((D, i) => {
            const y = Math.max(D.s / 2, D.y0 + D.vy * dt - 4.9 * dt * dt);
            const xx = XD + 0.1 + D.vx * Math.min(dt, 0.9) * (1 - 0.3 * dt);
            M4.compose(V(xx, y, D.vz * Math.min(dt, 0.6)), Q.setFromAxisAngle(V(0.3, 1, 0.2).normalize(), D.r + dt * 6), V(D.s, D.s, D.s)); W.deb.setMatrixAt(i, M4);
          });
          W.deb.instanceMatrix.needsUpdate = true;
        } else {
          const r = eo(prog(s, tEnd, 0.4)); W.brM.opacity = r; W.lab.material.opacity = r;
          W.gemLight.intensity = 6 + 4 * r;
        }
        // camera: follows the face; top holds still once he quits, then reveals the gap
        const cam = W.camera;
        let cx = (k === 0 ? Math.min(d, QD) : Math.min(d, 100)) * MPD - 1.12 + 1.6;
        let cy = 1.2, dist = 7.6;
        if (k === 0) { const r = eio(prog(s, tEnd - 0.2, 0.8)); cx = lerp(cx, QD * MPD + 0.5, r); dist = lerp(dist, 8.6, r); }
        else { const r = eio(prog(s, tEnd + 0.1, 1.0)); cx = lerp(cx, XD + 0.6, r); dist = lerp(dist, 10.0, r); cy = lerp(cy, 1.4, r); }
        cam.position.set(cx + 0.4, cy + 0.6, dist); cam.lookAt(V(cx, cy, 0)); cam.updateMatrixWorld();
        W.key.position.set(cx + 3, 6, 10); W.key.target.position.set(cx, 1, 0); W.key.target.updateMatrixWorld();
        const P = PANELS[k];
        renderer.setViewport(0, 1920 - P.top - PH, PW, PH); renderer.setScissor(0, 1920 - P.top - PH, PW, PH);
        renderer.render(W.scene, cam);
        return dAll;
      };
      const renderAt = (t) => {
        const s = sceneTime(t);
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        renderWorld(0, s); const d = renderWorld(1, s);
        renderer.setScissorTest(false);
        dnum.textContent = Math.min(100, Math.round(d));
      };

      // ---------------- overlays ----------------
      tl.set("#c0", { opacity: 1 }, 0);
      tl.fromTo("#tq", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.25, ease: "power2.out" }, tQ + 0.2);
      tl.to("#tq", { opacity: 0, duration: 0.15 }, REW + 0.05);
      tl.to("#c0", { opacity: 0, duration: 0.18 }, tEnd + 0.1);
      tl.fromTo("#tk", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.25, ease: "power2.out" }, tEnd + 0.15);
      tl.to("#tk", { opacity: 0, duration: 0.15 }, REW + 0.05);
      tl.fromTo("#c1", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }, tEnd + 0.35);
      tl.to("#c1", { opacity: 0, duration: 0.18 }, REW + 0.05);
      tl.set("#c0", { opacity: 0 }, REW + 0.1);
      tl.to("#c0", { opacity: 1, duration: 0.3 }, END - 0.45);
      tl.fromTo("#clock", { scale: 1 }, { scale: 1.15, duration: 0.15, transformOrigin: "50% 50%" }, tEnd);
      tl.to("#clock", { scale: 1, duration: 0.3, ease: "back.out(2)" }, tEnd + 0.15);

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
