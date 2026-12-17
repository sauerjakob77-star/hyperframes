"""Chain reaction, split-screen, 13.6 s, hard loop. ONE BALL. 4,900 MOUSETRAPS.
Top: the man throws ping-pong balls at empty mousetraps, one trap per throw.
Bottom: 70 x 70 mousetraps with 2 ping-pong balls each; he throws one ball and the chain reaction
(simulated, seeded) springs ~95% of them in 10 s.
Run from the sound folder: python3 visuals_gen.py  (writes ../compositions/visuals.html)"""
import os
from common import HEAD, JS_PRE, JS_POST

DUR = 13.6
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
      <div id="c0" class="cap" style="top: 200px">ONE BALL.<br><span class="y">4,900</span> MOUSETRAPS.</div>
      <div class="row" style="top: 372px; color: #ffffff"><span class="pl"><span class="lb">SPRUNG</span> <span id="m0" style="color: #ff8f8f">0</span></span></div>
      <div id="r1" class="row" style="top: 1022px; color: #ffd23f"><span class="pl"><span class="lb">SPRUNG</span> <span id="m1">0</span></span></div>
      <div id="t0" class="tag" style="top: 790px; color: #ff8fb0"><span>HE DID IT ALONE.</span></div>
      <div id="t1" class="tag" style="top: 1370px; color: #ffd23f"><span>HE STARTED A CHAIN.</span></div>
      <div id="s0" class="ms" style="top: 760px; color: #ff8f8f">STILL 5.</div>
      <div id="s1" class="ms" style="top: 1150px; color: #7dff8a">100!</div>
      <div id="big"><div class="a">4,600</div><div class="b">TRAPS IN 10 SECONDS.<br>FROM ONE BALL.</div></div>
      <div id="hud"><b id="tn">0.0</b> SEC</div>
      <div id="fine">2 PING-PONG BALLS ON EVERY TRAP</div>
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


      // ---------------- the field: 70 x 70 mousetraps, 2 ping-pong balls on each ----------------
      const NG = 70, SP = 0.14, HALF = (NG - 1) / 2, NT = NG * NG, GR = 9.81, BR = 0.02, BY = 0.034;
      const trapPos = (i) => [(i % NG - HALF) * SP, (Math.floor(i / NG) - HALF) * SP];
      const C0 = Math.floor(NG / 2) * NG + Math.floor(NG / 2);
      const T_FIRST = 0.35;
      // a ball's path: up to 3 hops from (x0, z0) at t0, then it lies still
      const hops = (b) => { const out = []; let px = b.x, pz = b.z, tt = b.t, vy = b.vy, vh = b.vh, y0 = b.y0; for (let k = 0; k < 3; k++) { const T2 = (vy + Math.sqrt(vy * vy + 2 * GR * Math.max(0, y0 - BR))) / GR; out.push({ t: tt, x: px, z: pz, y0, vy, vx: Math.cos(b.a) * vh, vz: Math.sin(b.a) * vh, T: T2 }); px += Math.cos(b.a) * vh * T2; pz += Math.sin(b.a) * vh * T2; tt += T2; vy *= 0.45; vh *= 0.7; y0 = BR; } out.end = { t: tt, x: px, z: pz }; return out; };
      // the chain reaction, simulated once (seeded) with a min-heap of trap hits
      const trig = new Float64Array(NT).fill(Infinity);
      const balls = new Array(2 * NT).fill(null);
      const heap = [];
      const hpush = (e) => { heap.push(e); let i = heap.length - 1; while (i > 0) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
      const hpop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let i = 0; for (;;) { const l = 2 * i + 1, r = l + 1; let m = i; if (l < heap.length && heap[l][0] < heap[m][0]) m = l; if (r < heap.length && heap[r][0] < heap[m][0]) m = r; if (m === i) break; [heap[m], heap[i]] = [heap[i], heap[m]]; i = m; } } return top; };
      const rnd = mkRnd(11);
      hpush([T_FIRST, C0]);
      while (heap.length) {
        const [t, i] = hpop(); if (trig[i] <= t) continue; trig[i] = t;
        const [x0, z0] = trapPos(i);
        for (let k = 0; k < 2; k++) {
          const b = { t, x: x0 + (k ? 0.022 : -0.022), z: z0, y0: BY, a: rnd() * 6.283, vh: 0.3 + 1.3 * rnd(), vy: 2.5 + 2.0 * rnd() };
          b.h = hops(b); balls[2 * i + k] = b;
          for (const hp of b.h) {
            const lx = hp.x + hp.vx * hp.T, lz = hp.z + hp.vz * hp.T, lt = hp.t + hp.T;
            const ci = Math.round(lx / SP + HALF), cj = Math.round(lz / SP + HALF);
            if (ci < 0 || cj < 0 || ci >= NG || cj >= NG) break;
            const [tx, tz] = trapPos(cj * NG + ci);
            if (Math.hypot(lx - tx, lz - tz) < 0.07 && trig[cj * NG + ci] > lt) hpush([lt + 0.01, cj * NG + ci]);
          }
        }
      }
      const TT = Array.from(trig).filter((v) => isFinite(v)).sort((p, q) => p - q);
      const sprungAt = (s) => { let lo = 0, hi = TT.length; while (lo < hi) { const m = (lo + hi) >> 1; if (TT[m] <= s) lo = m + 1; else hi = m; } return lo; };
      const tAtCount = (n) => TT[Math.min(TT.length - 1, n - 1)];
      const tBig = T_FIRST + 10.0, tTags = tBig + 0.6;
      // the first ball: thrown in from the left, lands on the centre trap at T_FIRST
      const FB = { x0: -0.3, y0: 0.22, z0: 0.1, vx: 0.3 / T_FIRST, vz: -0.1 / T_FIRST }; FB.vy = (BY - FB.y0 + 0.5 * GR * T_FIRST * T_FIRST) / T_FIRST;
      FB.bounce = hops({ t: T_FIRST, x: 0, z: 0, y0: BY, a: 0.3, vh: 0.5, vy: 1.4 });

      // ---------------- meshes ----------------
      const woodTex = canvasTex(256, 128, (g, w, h) => { g.fillStyle = "#d9b27a"; g.fillRect(0, 0, w, h); const r = mkRnd(3); for (let i = 0; i < 40; i++) { g.strokeStyle = "rgba(140,96,48," + (0.15 + r() * 0.25) + ")"; g.lineWidth = 1 + r() * 2; g.beginPath(); const y = r() * h; g.moveTo(0, y); g.bezierCurveTo(w / 3, y + (r() - 0.5) * 14, (2 * w) / 3, y + (r() - 0.5) * 14, w, y + (r() - 0.5) * 8); g.stroke(); } });
      const BASE = new T.BoxGeometry(0.1, 0.012, 0.05); BASE.translate(0, 0.006, 0);
      const baseMat = std({ map: woodTex, roughness: 0.7 });
      const ARM = new T.BoxGeometry(0.044, 0.004, 0.044); ARM.translate(0.022, 0.002, 0);   // the snap bar, hinged at the trap centre
      const armMat = std({ color: 0xc9ccd2, roughness: 0.3, metalness: 0.8 });
      const BALL = new T.SphereGeometry(BR, 14, 10);
      const ballMat = std({ color: 0xffffff, roughness: 0.45, emissive: 0x222222 });
      const M4 = new T.Matrix4(), Q = new T.Quaternion(), EU = new T.Euler(), ONE = new T.Vector3(1, 1, 1), PV = new T.Vector3();
      const inst = (scene, geo, mat, n) => { const m = new T.InstancedMesh(geo, mat, n); m.instanceMatrix.setUsage(T.DynamicDrawUsage); m.frustumCulled = false; scene.add(m); return m; };
      const placeBases = (m) => { for (let i = 0; i < NT; i++) { const [x, z] = trapPos(i); PV.set(x, 0, z); M4.compose(PV, Q.identity(), ONE); m.setMatrixAt(i, M4); } m.instanceMatrix.needsUpdate = true; };
      // arm angle: set = lying back (pi), snapped = lying forward (0); the snap takes 40 ms
      const drawArms = (m, tr, s) => { for (let i = 0; i < NT; i++) { const [x, z] = trapPos(i); const u = prog(s, tr[i], 0.04); EU.set(0, 0, Math.PI * (1 - u)); Q.setFromEuler(EU); PV.set(x, 0.012, z); M4.compose(PV, Q, ONE); m.setMatrixAt(i, M4); } m.instanceMatrix.needsUpdate = true; };
      const ballAt = (b, s, out) => {
        if (s < b.t) { out.set(b.x, b.y0, b.z); return; }
        for (const hp of b.h) { const u = s - hp.t; if (u <= hp.T) { out.set(hp.x + hp.vx * u, Math.max(BR, hp.y0 + hp.vy * u - 0.5 * GR * u * u), hp.z + hp.vz * u); return; } }
        out.set(b.h.end.x, BR, b.h.end.z);
      };

      // ---------------- worlds ----------------
      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(k ? 0x2b3340 : 0x30343b);
        scene.fog = new T.Fog(scene.background.getHex(), 10, 100);
        scene.add(new T.HemisphereLight(0xeef2ff, 0x4a3c2c, 1.15));
        const key = new T.DirectionalLight(0xfff1dc, 2.2); key.position.set(-4, 9, 6); scene.add(key);
        const fill = new T.DirectionalLight(0xbfd4ff, 0.6); fill.position.set(5, 4, -6); scene.add(fill);
        const floorTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#8a7a66"; g.fillRect(0, 0, w, h); for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#857561" : "#8f7f6b"; g.fillRect(0, i * 64, w, 64); g.fillStyle = "rgba(0,0,0,0.25)"; g.fillRect(0, i * 64, w, 2); } });
        floorTex.wrapS = floorTex.wrapT = T.RepeatWrapping; floorTex.repeat.set(30, 30);
        const ground = new T.Mesh(new T.PlaneGeometry(60, 60), std({ map: floorTex, roughness: 0.85 })); ground.rotation.x = -Math.PI / 2; scene.add(ground);
        const W = { scene, k };
        W.F = makeFig(scene, 0xffc21a);
        W.base = inst(scene, BASE, baseMat, NT); placeBases(W.base);
        W.arm = inst(scene, ARM, armMat, NT);
        if (k === 1) { W.ball = inst(scene, BALL, ballMat, 2 * NT); W.first = new T.Mesh(BALL, std({ color: 0xffb020, roughness: 0.4, emissive: 0x4a2a00 })); scene.add(W.first); }
        else { W.ball = inst(scene, BALL, ballMat, 40); }
        W.camera = new T.PerspectiveCamera(38, PW / PH, 0.01, 400);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      // top: the same field, no balls on the traps; he throws one ball at a time, one trap per throw
      const TOPN = 14, TOP0 = 0.2, TOPD = 0.86;
      const topTrig = new Float64Array(NT).fill(Infinity), topBalls = [];
      { const r = mkRnd(5); for (let n = 0; n < TOPN; n++) {
          const ci = 1 + Math.floor(r() * 5), cj = Math.floor(NG / 2) - 4 + Math.floor(r() * 8), i = cj * NG + ci; const [tx, tz] = trapPos(i);
          const tThrow = TOP0 + n * TOPD, T1 = 0.5, tLand = tThrow + T1;
          const hx = -HALF * SP - 0.5, hy = 1.55, hz = (Math.floor(NG / 2) - HALF) * SP - 0.15;
          topBalls.push({ tThrow, T1, hx, hy, hz, tx, tz, vy: (BY - hy + 0.5 * GR * T1 * T1) / T1, bounce: hops({ t: tLand, x: tx, z: tz, y0: BY, a: r() * 6.283, vh: 0.4, vy: 1.2 }) });
          if (topTrig[i] > tLand) topTrig[i] = tLand;
      } }
      const topCount = (s) => topBalls.filter((b) => b.tThrow + b.T1 <= s).length;

      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.F, cam = W.camera;
        let look, dist, ang, elev;
        P.reset(F);
        if (k === 1) {
          drawArms(W.arm, trig, s);
          for (let i = 0; i < 2 * NT; i++) { const b = balls[i]; if (b) ballAt(b, s, PV); else { const [x, z] = trapPos(i >> 1); PV.set(x + (i & 1 ? 0.022 : -0.022), BY, z); } M4.compose(PV, Q.identity(), ONE); W.ball.setMatrixAt(i, M4); }
          if (s < T_FIRST) PV.set(FB.x0 + FB.vx * s, FB.y0 + FB.vy * s - 0.5 * GR * s * s, FB.z0 + FB.vz * s); else ballAt({ t: T_FIRST, x: 0, z: 0, y0: BY, h: FB.bounce }, s, PV);
          W.first.position.copy(PV); W.ball.instanceMatrix.needsUpdate = true;
          // he threw the first ball from the edge, then watches it go
          F.fig.position.set(-HALF * SP - 0.7, 0, 0.3); F.fig.rotation.set(0, 0, 0);
          const fl = 1 - eo(prog(s, 0, 0.6)); F.arms[1].a.rotation.set(0.2, 0, lerp(0.3, 1.9, fl)); F.arms[1].b.rotation.z = 0.3;
          P.awe(F, eio(prog(s, 4.5, 1.0)));
          if (s > tBig - 0.3) P.cheer(F, eio(prog(s, tBig - 0.3, 0.5)));
          // camera: close on the centre trap, pulling out as the reaction spreads
          const KF = [[0, 0.75], [1.0, 1.05], [2.4, 1.6], [4.0, 2.2], [5.8, 4.4], [7.6, 7.5], [9.6, 11.5], [12, 13.5], [20, 14]];
          let j = 0; while (j < KF.length - 2 && s > KF[j + 1][0]) j++;
          const u = eio(prog(s, KF[j][0], KF[j + 1][0] - KF[j][0]));
          dist = Math.exp(lerp(Math.log(KF[j][1]), Math.log(KF[j + 1][1]), u));
          look = V(-0.05 * dist * (1 - prog(s, 0, 2)), 0.02 + 0.02 * dist + 0.1 * (1 - prog(s, 0.4, 2)), 0);
          ang = 0.5 + 0.06 * s; elev = lerp(0.3, 0.62, eio(prog(s, 0.5, 5)));
        } else {
          drawArms(W.arm, topTrig, s);
          let nb = 0;
          topBalls.forEach((b) => { if (s < b.tThrow) return; const u = s - b.tThrow; if (u < b.T1) PV.set(lerp(b.hx, b.tx, u / b.T1), b.hy + b.vy * u - 0.5 * GR * u * u, lerp(b.hz, b.tz, u / b.T1)); else ballAt({ t: b.tThrow + b.T1, x: b.tx, z: b.tz, y0: BY, h: b.bounce }, s, PV); M4.compose(PV, Q.identity(), ONE); W.ball.setMatrixAt(nb++, M4); });
          W.ball.count = nb; W.ball.instanceMatrix.needsUpdate = true;
          // one throw every 0.86 s, getting slower and more tired
          F.fig.position.set(-HALF * SP - 0.55, 0, (Math.floor(NG / 2) - HALF) * SP - 0.3); F.fig.rotation.set(0, 0, 0);
          const ph = clamp((s - TOP0 + 0.25) / TOPD, 0, 99) % 1, n = Math.floor((s - TOP0 + 0.25) / TOPD);
          if (s < tBig - 0.4 && n < TOPN) {
            const wind = Math.sin(Math.PI * clamp(ph / 0.3, 0, 1)), rel = eo(prog(ph, 0.3, 0.15));
            F.arms[1].a.rotation.set(0.25, 0, lerp(-0.9 * wind, 2.0, rel) * (1 - prog(ph, 0.6, 0.4)) + 0.1); F.arms[1].b.rotation.z = 0.4;
            F.torso.rotation.z = -0.15 * rel * (1 - prog(ph, 0.6, 0.4)) - 0.2 * (s / tBig);
          } else {
            const e = eio(prog(s, tBig - 0.4, 0.6)); P.sit(F, e, 0.26); P.slump(F, eo(prog(s, tBig, 0.5)));
          }
          const out = eio(prog(s, 4.0, 6.0));
          dist = lerp(4.4, 11.0, out); look = V(lerp(-3.9, -1.0, out), lerp(0.85, 0.2, out), lerp(0.4, 0.0, out));
          ang = lerp(0.3, 0.7, out); elev = lerp(0.2, 0.6, out);
        }
        cam.position.set(look.x - Math.sin(ang) * dist, look.y + elev * dist, Math.cos(ang) * dist);
        cam.near = Math.max(0.005, dist * 0.02); cam.far = dist * 60 + 60; cam.updateProjectionMatrix();
        cam.lookAt(look); cam.updateMatrixWorld();
        W.scene.fog.near = dist * 2.5 + 4; W.scene.fog.far = dist * 6 + 30;
        const PN = PANELS[k];
        renderer.setViewport(0, 1920 - PN.top - PH, PW, PH); renderer.setScissor(0, 1920 - PN.top - PH, PW, PH);
        renderer.render(W.scene, cam);
      };
      const num = (v) => Math.round(v).toLocaleString("en-US");
      const tn = document.getElementById("tn"), m0 = document.getElementById("m0"), m1 = document.getElementById("m1");
      const renderAt = (t) => {
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        renderWorld(0, t); renderWorld(1, t);
        renderer.setScissorTest(false);
        tn.textContent = Math.min(10, t).toFixed(1); m0.textContent = num(topCount(t)); m1.textContent = num(sprungAt(t));
      };

      // ---------------- overlays ----------------
      const stamp = (sel, txt, at, hold) => { tl.set(sel, { textContent: txt }, at); tl.fromTo(sel, { opacity: 0, scale: 1.7 }, { opacity: 1, scale: 1, duration: 0.22, ease: "power3.out", transformOrigin: "50% 50%", immediateRender: false }, at); tl.to(sel, { opacity: 0, duration: 0.25 }, at + hold); };
      stamp("#s1", "100!", tAtCount(100), 0.7);
      stamp("#s1", "1,000!", tAtCount(1000), 0.8);
      stamp("#s1", "3,000!", tAtCount(3000), 0.8);
      stamp("#s0", "STILL " + topCount(5.2) + ".", 5.2, 0.9);
      stamp("#s0", "ONLY " + topCount(8.6) + ".", 8.6, 0.9);
      document.querySelector("#big .a").textContent = num(sprungAt(tBig));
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
