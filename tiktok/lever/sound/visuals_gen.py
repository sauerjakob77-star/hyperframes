"""The lever, split-screen, 13 s, hard loop. LIFT A CAR. WITHOUT LIFTING.
Top: the man tries to deadlift a 1,500 kg car three times. 0 cm.
Bottom: a 10.5 m plank over a rock, the car on a platform 0.5 m from the pivot. He (80 kg) walks up
the plank; past 9.375 m (80 x 9.375 = 1,500 x 0.5) it tips and the car goes up ~16 cm.
Run from the sound folder: python3 visuals_gen.py  (writes ../compositions/visuals.html)"""
import os
from common import HEAD, JS_PRE, JS_POST

DUR = 13.0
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
      #fine {{ position: absolute; left: 0; top: 1200px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 28px; letter-spacing: 3px; color: #ffffff; opacity: 0; text-shadow: 0 2px 6px #000; }}
      #big {{ position: absolute; left: 0; top: 880px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; opacity: 0; }}
      #big .a {{ font-size: 120px; color: #7dff8a; letter-spacing: 4px; text-shadow: 0 6px 0 #000, 0 0 30px rgba(0,0,0,0.85); }}
      #big .b {{ font-size: 44px; color: #ffffff; letter-spacing: 4px; text-shadow: 0 4px 0 #000, 0 0 24px rgba(0,0,0,0.9); }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 200px">LIFT A <span class="y">CAR</span>.<br>WITHOUT LIFTING.</div>
      <div class="row" style="top: 372px; color: #ffffff"><span class="pl"><span class="lb">LIFTED</span> <span id="m0" style="color: #ff8f8f">0 CM</span></span></div>
      <div id="r1" class="row" style="top: 1022px; color: #ffd23f"><span class="pl"><span id="l1" class="lb">LIFT POWER</span> <span id="m1">6%</span></span></div>
      <div id="t0" class="tag" style="top: 790px; color: #ff8fb0"><span>HE USED HIS ARMS.</span></div>
      <div id="t1" class="tag" style="top: 1370px; color: #ffd23f"><span>HE USED A LEVER.</span></div>
      <div id="s0" class="ms" style="top: 760px; color: #ff8f8f">0 CM.</div>
      <div id="s1" class="ms" style="top: 1150px; color: #7dff8a">HALFWAY.</div>
      <div id="big"><div class="a">1,500 KG</div><div class="b">LIFTED BY AN 80 KG MAN.<br>NO MUSCLES NEEDED.</div></div>
      <div id="hud">CAR <b>1,500</b> KG</div>
      <div id="fine">80 KG &times; 9.4 M = 1,500 KG &times; 0.5 M</div>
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
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: true });
      renderer.setPixelRatio(1);
      renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace;
      renderer.toneMapping = T.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.0;
      renderer.setClearColor(0x000000, 1);
      renderer.autoClear = false;
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; };
      const std = (o) => new T.MeshStandardMaterial(o);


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
      const makeTree = (s) => { const g = new T.Group(); const tr = new T.Mesh(new T.CylinderGeometry(0.1, 0.14, 1.0, 10), std({ color: 0x7a5232 })); tr.position.y = 0.5; g.add(tr); const cr = new T.Mesh(new T.IcosahedronGeometry(0.75, 1), std({ color: 0x4f9a3d, roughness: 0.8, flatShading: true })); cr.position.y = 1.5; g.add(cr); g.scale.setScalar(s); return g; };

      // ---------------- the lever: 80 kg x 9.375 m = 1,500 kg x 0.5 m ----------------
      const HF = 0.15, A = 0.5, PL = 10.0, PT = 0.06, MAN = 80, CAR = 1500;
      const S_TIP = (CAR * A) / MAN;                 // 9.375 m: where his side wins
      const TH0 = Math.asin(HF / A), TH1 = -Math.asin(HF / PL);
      const walkS = (t) => { const u = clamp(t / 9.3, 0, 1); return 0.6 + 9.0 * (0.2 * eio(u) + 0.8 * u); };
      let tTip = 0; while (walkS(tTip) < S_TIP) tTip += 0.005;
      const tBig = tTip + 0.75, tTags = tBig + 0.6;
      const thetaAt = (t) => { if (t < tTip) return TH0; const u = prog(t, tTip, 0.42); const fall = lerp(TH0, TH1, u * u); const b = t - tTip - 0.42; return b > 0 ? TH1 + 0.012 * Math.exp(-b * 7) * Math.sin(b * 30) : fall; };
      const tipY = (th) => HF + PT / 2 - A * Math.sin(th);
      const LIFT = tipY(TH1) - tipY(TH0);          // ~0.16 m

      const makeRock = (r) => { const m = new T.Mesh(new T.IcosahedronGeometry(r, 1), std({ color: 0x8a8c90, roughness: 0.95, flatShading: true })); m.scale.set(1.2, 0.75, 1.0); m.position.y = r * 0.75 * 0.6; return m; };

      // ---------------- worlds ----------------
      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(k ? 0x9cc3e6 : 0x8d99a8);
        scene.fog = new T.Fog(scene.background.getHex(), 30, 120);
        scene.add(new T.HemisphereLight(0xdfe6ff, 0x3a3428, 1.1));
        const key = new T.DirectionalLight(0xfff1dc, 2.2); key.position.set(-4, 9, 8); scene.add(key);
        const ground = new T.Mesh(new T.CircleGeometry(200, 64), std({ color: k ? 0x6aa452 : 0x7d8a6a, roughness: 0.95 })); ground.rotation.x = -Math.PI / 2; scene.add(ground);
        const r = mkRnd(9 + k);
        for (let i = 0; i < 18; i++) { const t = makeTree(1.6 + r() * 1.4); const a = -2.4 + i * 0.28 + r() * 0.1; t.position.set(5 + Math.cos(a) * (22 + r() * 18), 0, Math.sin(a) * (22 + r() * 18) - 6); scene.add(t); }
        const W = { scene, k };
        W.F = makeFig(scene, 0xffc21a);
        W.car = makeCar(k ? 0xd8382e : 0x3a78d8); W.car.scale.setScalar(1.6); scene.add(W.car);
        if (k === 1) {
          W.rock = makeRock(0.2); W.rock.scale.multiplyScalar(0.9); scene.add(W.rock);
          W.pivot = new T.Group(); W.pivot.position.set(0, HF + PT / 2, 0); scene.add(W.pivot);
          const plank = new T.Mesh(new T.BoxGeometry(A + PL, PT, 0.42), std({ color: 0xb88a52, roughness: 0.8 })); plank.position.x = (PL - A) / 2; W.pivot.add(plank);
          for (let m = 1; m <= 10; m++) { const tick = new T.Mesh(new T.BoxGeometry(0.03, 0.002, 0.42), new T.MeshBasicMaterial({ color: 0x5a3a1a })); tick.position.set(m, PT / 2 + 0.001, 0); W.pivot.add(tick); }
          W.plat = new T.Mesh(new T.BoxGeometry(1.0, 0.08, 4.4), std({ color: 0xa07a4a, roughness: 0.85 })); scene.add(W.plat);
          W.car.rotation.y = Math.PI / 2;
        }
        W.camera = new T.PerspectiveCamera(38, PW / PH, 0.05, 400);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      // top: three deadlift attempts on the bumper, then he falls on his backside
      const TRIES = [[0, 2.6], [2.8, 2.6], [5.6, 2.4]];
      const topPose = (F, s) => {
        P.reset(F); F.fig.rotation.set(0, 0, 0); F.fig.position.set(-2.45, 0, 0);
        const i = TRIES.findIndex(([a, d]) => s >= a && s < a + d);
        if (i >= 0) {
          const [a, d] = TRIES[i], u = (s - a) / d;
          const down = Math.min(1, u / 0.15), up = 0.35 * Math.sin(Math.PI * clamp((u - 0.2) / 0.65, 0, 1)), shake = 0.04 * Math.sin(s * 47) * (u > 0.2 && u < 0.85 ? 1 : 0);
          const sq = down * (1 - up);
          F.pelvis.position.y = lerp(0.92, 0.55, sq);
          F.torso.rotation.z = -0.75 * sq - 0.15 * up + shake;
          F.neck.rotation.z = 0.5 * sq;
          F.legs.forEach((Lg) => { Lg.a.rotation.z = lerp(0.02, 1.25, sq); Lg.b.rotation.z = lerp(-0.04, -1.9, sq); });
          F.arms.forEach((Ar, j) => { Ar.a.rotation.set((j ? -0.15 : 0.15), 0, lerp(0.08, 0.95, down) + shake); Ar.b.rotation.z = 0.1; });
          if (u > 0.85) { const e = eo(prog(u, 0.85, 0.15)); F.pelvis.position.y = lerp(F.pelvis.position.y, 0.92, e); F.torso.rotation.z = lerp(F.torso.rotation.z, 0, e); F.legs.forEach((Lg) => { Lg.a.rotation.z *= 1 - e; Lg.b.rotation.z *= 1 - e; }); F.arms.forEach((Ar) => { Ar.a.rotation.z = lerp(Ar.a.rotation.z, 0.1, e); }); }
          return;
        }
        const e = eio(prog(s, 8.0, 0.4));
        F.fig.position.x = lerp(-2.45, -2.9, e); F.fig.rotation.z = 0.3 * Math.sin(Math.PI * e);
        P.sit(F, e, 0.26); P.slump(F, eo(prog(s, 8.6, 0.6)));
      };
      const walkPose = (F, s, ph, e) => { const c = Math.sin(ph); F.legs.forEach((Lg, i) => { Lg.a.rotation.z = (0.18 + 0.45 * c * (i ? -1 : 1)) * e; Lg.b.rotation.z = -0.35 * e * (1 + c * (i ? -1 : 1)) * 0.6; }); F.arms.forEach((Ar, i) => { Ar.a.rotation.z = -0.35 * c * (i ? -1 : 1) * e + 0.1; Ar.b.rotation.z = 0.35; }); F.torso.rotation.z = -0.12 * e; F.pelvis.position.y = 0.92 - 0.04 * Math.abs(c) * e; };

      const V2 = new T.Vector3();
      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.F, cam = W.camera;
        let look, dist, ang, elev;
        if (k === 0) {
          W.car.position.set(0, 0, 0); topPose(F, s);
          const pin = eio(prog(s, 0, 9));
          look = V(-1.4, 0.75, 0); dist = lerp(5.6, 4.6, pin); ang = lerp(0.1, 0.32, pin); elev = 0.16;
        } else {
          const th = thetaAt(s); W.pivot.rotation.z = th;
          const tx = -A * Math.cos(th), ty = tipY(th);
          const bounce = s > tTip + 0.42 ? 0.03 * Math.exp(-(s - tTip - 0.42) * 6) * Math.sin((s - tTip - 0.42) * 26) : 0;
          W.plat.position.set(tx - 0.2, ty + 0.04, 0); W.car.position.set(tx - 0.2, ty + 0.08 + bounce, 0);
          // he walks up the plank; past 9.375 m it tips and he rides it down
          P.reset(F); F.fig.rotation.set(0, 0, 0);
          const sx = Math.min(walkS(s), walkS(tTip));
          V2.set(sx * Math.cos(th) - (PT / 2) * Math.sin(th), HF + PT / 2 + sx * Math.sin(th) + (PT / 2) * Math.cos(th), 0.0);
          F.fig.position.copy(V2);
          if (s < tTip) walkPose(F, s, sx * 3.4, 1); else { P.cheer(F, eio(prog(s, tTip + 0.4, 0.5))); F.pelvis.position.y = 0.92 - 0.25 * Math.sin(Math.PI * prog(s, tTip + 0.35, 0.3)); }
          const wide = eio(prog(s, 0.8, 3.2)), zc = eio(prog(s, tTip + 0.1, 0.5)) * (1 - eio(prog(s, tTags - 0.2, 0.8)));
          look = V(lerp(lerp(0.9, 4.3, wide), -0.6, zc), lerp(lerp(1.1, 1.3, wide), 0.7, zc), 0);
          dist = lerp(lerp(3.6, 14.5, wide), 6.5, zc); ang = lerp(lerp(-0.55, 0.42, wide), 0.75, zc); elev = lerp(lerp(0.1, 0.22, wide), 0.12, zc);
          const sl = s - (tTip + 0.42); if (sl > 0 && sl < 0.5) look.y += 0.08 * (1 - sl / 0.5) * Math.sin(sl * 80);
        }
        cam.position.set(look.x - Math.sin(ang) * dist, look.y + elev * dist, Math.cos(ang) * dist);
        cam.lookAt(look); cam.updateMatrixWorld();
        const PN = PANELS[k];
        renderer.setViewport(0, 1920 - PN.top - PH, PW, PH); renderer.setScissor(0, 1920 - PN.top - PH, PW, PH);
        renderer.render(W.scene, cam);
      };
      const l1 = document.getElementById("l1"), m1 = document.getElementById("m1");
      const renderAt = (t) => {
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        renderWorld(0, t); renderWorld(1, t);
        renderer.setScissorTest(false);
        if (t < tTip) { l1.textContent = "LIFT POWER"; m1.textContent = Math.min(99, Math.floor((100 * walkS(t)) / S_TIP)) + "%"; }
        else { l1.textContent = "LIFTED"; m1.textContent = Math.round(100 * Math.max(0, tipY(thetaAt(t)) - tipY(TH0))) + " CM"; }
      };

      // ---------------- overlays ----------------
      const stamp = (sel, txt, at, hold) => { tl.set(sel, { textContent: txt }, at); tl.fromTo(sel, { opacity: 0, scale: 1.7 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power3.out", transformOrigin: "50% 50%", immediateRender: false }, at); tl.to(sel, { opacity: 0, duration: 0.25 }, at + hold); };
      const tAtPct = (p) => { let t = 0; while (walkS(t) < (p / 100) * S_TIP) t += 0.01; return t; };
      stamp("#s0", "0 CM.", TRIES[0][0] + TRIES[0][1] * 0.8, 0.8);
      stamp("#s0", "STILL 0.", TRIES[1][0] + TRIES[1][1] * 0.8, 0.8);
      stamp("#s1", "HALFWAY.", tAtPct(50), 0.8);
      stamp("#s1", "ALMOST...", tAtPct(90), 0.7);
      stamp("#s1", "UP!", tTip + 0.4, 0.35);
      tl.fromTo("#m1", { scale: 1.6 }, { scale: 1, duration: 0.3, ease: "power2.out", immediateRender: false }, tTip + 0.4);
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
