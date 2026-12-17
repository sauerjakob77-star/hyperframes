"""Split-screen, 22 s, hard loop. HOW MANY EXCUSES? The same man climbs the same staircase to a door of light.
Five excuses pop up in his way: TOO TIRED, TOMORROW, NOT READY, NO TIME, WHAT IF I FAIL?
Top: he believes each one and steps back; the signs stay and wall him in, he ends sitting on step 1.
Bottom: he kicks each one off the stairs and keeps climbing; at 20.3 s he steps through the door.
Run from the sound folder: python3 visuals_gen.py  (writes ../compositions/visuals.html)"""
import os
from common import HEAD, JS_PRE, JS_POST
import json
import schedule as SC

DUR = 22.0
HERE = os.path.dirname(os.path.abspath(__file__))
MONO = '"JetBrains Mono", monospace'

body = f'''
    <style>
      .cap {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 60px; letter-spacing: 5px; color: #ffffff; line-height: 1.3; }}
      .cap .y {{ color: #ff5a4e; }}
      .tag {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 46px; letter-spacing: 4px; opacity: 0; }}
      .tag span {{ background: rgba(0,0,0,0.75); padding: 6px 22px; border-radius: 12px; }}
      .bar {{ position: absolute; left: 140px; width: 800px; height: 34px; }}
      .bar .lb {{ position: absolute; left: 0; top: 0; width: 130px; font-family: {MONO}; font-weight: 800; font-size: 28px; line-height: 34px; letter-spacing: 3px; color: #c9ced8; }}
      .bar .tr {{ position: absolute; left: 130px; top: 4px; width: 520px; height: 26px; border-radius: 13px; background: #1b1f28; overflow: hidden; }}
      .bar .fl {{ position: absolute; left: 0; top: 0; height: 26px; width: 0%; border-radius: 13px; }}
      .bar .nm {{ position: absolute; left: 668px; top: 0; font-family: {MONO}; font-weight: 800; font-size: 30px; line-height: 34px; letter-spacing: 2px; color: #ffffff; }}
      #hud {{ position: absolute; left: 300px; top: 1702px; width: 480px; height: 96px; border-radius: 48px; background: #0b0d12; border: 4px solid #2a2f3a; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 48px; line-height: 88px; letter-spacing: 4px; color: #ffffff; }}
      #hud b {{ color: #ff5a4e; }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 120px">HOW MANY<br><span class="y">EXCUSES</span>?</div>
      <div class="bar" style="top: 274px"><div class="lb">STEP</div><div class="tr"><div id="f0" class="fl" style="background: #8a93a6"></div></div><div id="n0" class="nm">0/12</div></div>
      <div class="bar" style="top: 1640px"><div class="lb">STEP</div><div class="tr"><div id="f1" class="fl" style="background: #ffd23f"></div></div><div id="n1" class="nm">0/12</div></div>
      <div id="t0" class="tag" style="top: 872px; color: #ff8a80"><span>HE CARRIED THEM.</span></div>
      <div id="t1" class="tag" style="top: 1548px; color: #ffd23f"><span>HE KICKED THEM.</span></div>
      <div id="hud">EXCUSES <b id="xn">0</b></div>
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
      const sio = (x) => x * x * (3 - 2 * x);
      const bko = (x) => { const c1 = 1.9, c3 = c1 + 1; return x <= 0 ? 0 : 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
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
      const std = (o) => new T.MeshStandardMaterial(o);
      const signTex = (txt) => canvasTex(768, 220, (g, w, h) => { g.fillStyle = "#d8382e"; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, 30); g.fill(); g.lineWidth = 10; g.strokeStyle = "#ffffff"; g.stroke(); g.font = "800 " + (txt.length > 11 ? 74 : 92) + "px 'JetBrains Mono', monospace"; g.fillStyle = "#ffffff"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, w / 2, h / 2 + 6); });

      // ---------------- timing ----------------
      const EX = /*EX*/, E = /*E*/;
      const NST = /*NST*/, SDUR = /*DUR*/, RUN = 0.42, RISE = 0.22;
      const MOVES = [/*TOP*/, /*BOT*/];
      const tArr = /*TARR*/, tSit = /*TSIT*/, tTags = tArr + 0.15;
      // where a foot stands on a level: ground, the middle of a step, or on the platform
      const PX = 0.3 + NST * RUN;
      const lvlX = (n) => (n <= 0 ? 0.08 : n <= NST ? 0.3 + (n - 0.5) * RUN : PX + 0.35);
      const lvlY = (n) => Math.min(Math.max(n, 0), NST) * RISE;
      // two-bone leg IK; positive a.z swings the leg forward, negative b.z bends the knee back
      const L1 = 0.3825, L2 = 0.444, LL = L1 + L2;
      const legIK = (L, dx, dy) => {
        const d = Math.min(Math.hypot(dx, dy), LL - 0.002);
        const phi = Math.atan2(dx, -dy);
        const al = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1));
        const be = Math.acos(clamp((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1));
        L.a.rotation.set(L.a.rotation.x, 0, phi + al); L.b.rotation.z = -(Math.PI - be);
      };
      // hip over two planted feet: between them, as high as the lower leg can still reach
      const hipFor = (p) => {
        const hx = (p[0].x + p[1].x) / 2 + 0.05;
        const lo = p[0].y <= p[1].y ? p[0] : p[1];
        const hy = Math.min(lo.y + Math.sqrt(Math.max(0.01, (0.97 * LL) ** 2 - (hx - lo.x) ** 2)), Math.max(p[0].y, p[1].y) + 0.8);
        return { x: hx, y: hy };
      };
      // when he last finished a stride (for easing into a rest)
      const lastStop = (k, s) => { let r = null; for (const m of MOVES[k]) { if (m[0] + m[4] <= s) r = m[0] + m[4]; } return r; };
      // gait state at time s: feet, hip, which leg is in the air and how far
      const gait = (k, s) => {
        const lv = [0, 0];
        for (const [t0, leg, f0, f1, md] of MOVES[k]) {
          if (s >= t0 + md) { lv[leg] = f1; continue; }
          if (s < t0) break;
          const u = (s - t0) / md, up = f1 > f0;
          const before = [0, 1].map((i) => ({ x: lvlX(lv[i]), y: lvlY(lv[i]) }));
          const lv2 = lv.slice(); lv2[leg] = f1;
          const after = [0, 1].map((i) => ({ x: lvlX(lv2[i]), y: lvlY(lv2[i]) }));
          // the swing foot lifts first and then reaches (going up), or reaches first and then drops (going down)
          const ux = sio(clamp(up ? (u - 0.15) / 0.75 : u / 0.75, 0, 1)), uy = sio(clamp(up ? u / 0.7 : (u - 0.2) / 0.75, 0, 1));
          const feet = before.map((p) => ({ ...p }));
          feet[leg] = { x: lerp(before[leg].x, after[leg].x, ux), y: lerp(before[leg].y, after[leg].y, uy) + 0.13 * Math.sin(Math.PI * clamp(u * 1.1, 0, 1)) };
          const h0 = hipFor(before), h1 = hipFor(after), uh = sio(clamp((u - 0.1) / 0.85, 0, 1));
          return { feet, hip: { x: lerp(h0.x, h1.x, uh), y: lerp(h0.y, h1.y, uh) }, leg, u, up, moving: true, top: Math.max(lv[0], lv[1]) };
        }
        const feet = [0, 1].map((i) => ({ x: lvlX(lv[i]), y: lvlY(lv[i]) }));
        return { feet, hip: hipFor(feet), leg: 0, u: 0, up: true, moving: false, top: Math.max(lv[0], lv[1]) };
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
        // climbing: one stride per step, the front knee lifts high
        walk: (F, ph, e) => { F.legs.forEach((L, i) => { const p = ph + i * Math.PI; const sw = Math.sin(p); L.a.rotation.z = e * (0.15 + 0.55 * Math.max(0, sw) - 0.3 * Math.max(0, -sw)); L.b.rotation.z = -e * (0.15 + 0.9 * Math.max(0, Math.sin(p + 0.6))); }); F.arms.forEach((A, i) => { A.a.rotation.z = 0.08 - e * 0.45 * Math.sin(ph + i * Math.PI); A.b.rotation.z = 0.15 + 0.3 * e; }); F.torso.rotation.z = -0.12 * e; F.pelvis.position.y = 0.92 - 0.04 * e * Math.abs(Math.sin(ph)); },
        scratch: (F, s, e) => { F.arms[0].a.rotation.set(-0.5 * e, 0, lerp(0.08, 2.5, e)); F.arms[0].b.rotation.z = lerp(0.15, 2.1 + 0.15 * Math.sin(s * 14), e); F.neck.rotation.z = -0.2 * e; F.torso.rotation.z = 0.08 * e; },
        kick: (F, e) => { const L = F.legs[0]; L.a.rotation.z = lerp(L.a.rotation.z, 1.55, e); L.b.rotation.z = lerp(L.b.rotation.z, -0.1, e); F.torso.rotation.z = lerp(F.torso.rotation.z, 0.25, e); F.legs[1].a.rotation.z = lerp(F.legs[1].a.rotation.z, -0.15, e); F.arms.forEach((A, i) => { A.a.rotation.z = lerp(A.a.rotation.z, i ? -0.9 : 0.9, e); A.a.rotation.x = (i ? -0.5 : 0.5) * e; }); },
        sit: (F, e) => { F.pelvis.position.y = lerp(0.92, 0.42, e); F.legs.forEach((L) => { L.a.rotation.z = lerp(L.a.rotation.z, 1.45, e); L.b.rotation.z = lerp(L.b.rotation.z, -1.45, e); }); F.torso.rotation.z = lerp(F.torso.rotation.z, 0.45, e); F.neck.rotation.z = lerp(F.neck.rotation.z, -0.7, e); F.arms.forEach((A) => { A.a.rotation.z = lerp(A.a.rotation.z, 1.0, e); A.b.rotation.z = lerp(A.b.rotation.z, 1.3, e); }); },
        cheer: (F, e) => { F.neck.rotation.z = lerp(F.neck.rotation.z, 0.3, e); F.torso.rotation.z = lerp(F.torso.rotation.z, 0.06, e); F.arms.forEach((A, i) => { A.a.rotation.set(lerp(A.a.rotation.x, (i ? -1 : 1) * 0.35, e), 0, lerp(A.a.rotation.z, 2.8, e)); A.b.rotation.z = lerp(A.b.rotation.z, 0.15, e); }); },
      };

      // ---------------- worlds ----------------
      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(0x7fa6d8);
        scene.fog = new T.Fog(0x7fa6d8, 18, 60);
        const hemi = new T.HemisphereLight(0xe6eeff, 0x40382c, 1.0); scene.add(hemi);
        const key = new T.DirectionalLight(0xfff1dc, 2.3); key.position.set(-3, 9, 9); scene.add(key); scene.add(key.target);
        const W = { scene, hemi, key, k };
        const ground = new T.Mesh(new T.CircleGeometry(60, 48), std({ color: 0x5f9a4a, roughness: 0.95 })); ground.rotation.x = -Math.PI / 2; scene.add(ground);
        for (let i = 0; i < 8; i++) { const h = new T.Mesh(new T.SphereGeometry(1, 20, 10), std({ color: new T.Color().setHSL(0.3, 0.25, 0.32 + 0.03 * (i % 3)), roughness: 1 })); h.scale.set(8 + (i % 3) * 3, 3 + (i % 2) * 2, 4); h.position.set(-20 + i * 10, -0.6, -24 - (i % 2) * 6); scene.add(h); }
        // the staircase: twelve stone steps up to a platform with a door of light
        const stoneA = std({ color: 0xc9c2b4, roughness: 0.85 }), stoneB = std({ color: 0xb7ae9e, roughness: 0.85 });
        for (let i = 0; i < NST; i++) { const h = (i + 1) * RISE; const st = new T.Mesh(new T.BoxGeometry(RUN, h, 1.7), i % 2 ? stoneA : stoneB); st.position.set(0.3 + (i + 0.5) * RUN + RUN * 0.5 - RUN * 0.5, h / 2, 0); scene.add(st); }
        const topY = NST * RISE, px = PX;
        const plat = new T.Mesh(new T.BoxGeometry(3.2, topY, 1.7), stoneA); plat.position.set(px + 1.6, topY / 2, 0); scene.add(plat);
        // the door faces the camera, at the back of the platform
        const dm = std({ color: 0x6b4a2a, roughness: 0.7 }), DX = px + 1.7, DZ = -0.55;
        [-0.62, 0.62].forEach((dx) => { const p = new T.Mesh(new T.BoxGeometry(0.16, 2.3, 0.16), dm); p.position.set(DX + dx, topY + 1.15, DZ); scene.add(p); });
        const lin = new T.Mesh(new T.BoxGeometry(1.45, 0.18, 0.2), dm); lin.position.set(DX, topY + 2.3, DZ); scene.add(lin);
        W.doorM = new T.MeshBasicMaterial({ color: 0x3a3226, toneMapped: false, side: T.DoubleSide });
        const door = new T.Mesh(new T.PlaneGeometry(1.1, 2.2), W.doorM); door.position.set(DX, topY + 1.1, DZ - 0.02); scene.add(door);
        W.doorGlow = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, opacity: 0.25 }));
        W.doorGlow.position.set(DX, topY + 1.2, DZ - 0.3); W.doorGlow.scale.setScalar(3); scene.add(W.doorGlow);
        W.F = makeFig(scene, 0xffc21a);
        // the five excuse signs, each a board on a post
        W.signs = EX.map((txt) => {
          const g = new T.Group();
          const board = new T.Mesh(new T.PlaneGeometry(2.3, 0.66), new T.MeshBasicMaterial({ map: signTex(txt), transparent: true, side: T.DoubleSide, toneMapped: false }));
          board.position.set(0, 1.25, 0.07); g.add(board);
          const post = new T.Mesh(new T.BoxGeometry(0.08, 1.0, 0.08), std({ color: 0x6b5236 })); post.geometry.translate(0, 0.5, -0.06); g.add(post);
          g.board = board; g.post = post; scene.add(g); g.visible = false; return g;
        });
        if (k === 0) {
          // every excuse he picks up becomes a crate on his back, label facing us
          const side = std({ color: 0xa8322a, roughness: 0.8 });
          W.boxes = EX.map((txt, i) => {
            const face = new T.MeshBasicMaterial({ map: signTex(txt), toneMapped: false });
            const b = new T.Mesh(new T.BoxGeometry(1.15, 0.34, 0.5), [side, side, side, side, face, side]);
            b.position.set(-0.4 + 0.05 * Math.sin(i * 2.7), 0.45 + i * 0.35, 0); b.rotation.z = 0.06 * Math.sin(i * 1.9);
            W.F.torso.add(b); b.visible = false; return b;
          });
        }
        W.camera = new T.PerspectiveCamera(38, PW / PH, 0.1, 300);
        return W;
      };
            const WORLDS = [buildWorld(0), buildWorld(1)];

      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.F, cam = W.camera;
        const G = gait(k, s), f = G.top, fx = G.hip.x, fy = G.hip.y - 0.8;
        P.reset(F);
        F.fig.position.set(G.hip.x, 0, 0.15); F.fig.rotation.set(0, 0, 0);
        F.pelvis.position.y = G.hip.y;
        const plant = () => G.feet.forEach((ft, i) => legIK(F.legs[i], ft.x - G.hip.x, ft.y - G.hip.y));
        plant();
        // arms swing against the legs while a stride is on; he leans into the stairs going up
        if (G.moving) {
          const w = Math.sin(Math.PI * G.u);
          F.arms[G.leg].a.rotation.z = 0.08 - 0.35 * w; F.arms[1 - G.leg].a.rotation.z = 0.08 + 0.45 * w;
          F.arms.forEach((A) => { A.b.rotation.z = 0.35; });
          F.torso.rotation.z = G.up ? -0.16 : 0.08; F.neck.rotation.z = G.up ? -0.15 : -0.3;
        } else { F.torso.rotation.z = -0.04; }
        if (k === 0) {
          const n = E.filter((t0) => s >= t0 + 0.75).length;
          W.boxes.forEach((b, i) => { const v = bko(prog(s, E[i] + 0.72, 0.3)); b.visible = v > 0.002; b.scale.setScalar(Math.max(0.002, v)); });
          // the weight bends him forward, more with every crate
          if (G.moving) { F.torso.rotation.z = -0.16 - 0.09 * n; F.neck.rotation.z = 0.25 * Math.min(n, 3) / 3; }
          else F.torso.rotation.z = -0.06 - 0.09 * n;
          if (s < tSit) {
            const pick = E.find((t0) => s >= t0 && s < t0 + 1.0);
            if (pick !== undefined) {
              // he stops, bends down for the excuse and swings it up onto his back
              const p = s - pick;
              const bend = Math.sin(Math.PI * clamp((p - 0.1) / 0.55, 0, 1)), lift = Math.sin(Math.PI * clamp((p - 0.45) / 0.5, 0, 1));
              F.torso.rotation.z += -0.55 * bend;
              F.arms.forEach((A, i) => { A.a.rotation.set((i ? -0.25 : 0.25) * (bend + lift), 0, 0.08 + 1.1 * bend + 2.4 * lift); A.b.rotation.z = 0.2 + 0.9 * lift; });
              F.pelvis.position.y -= 0.08 * bend; plant();
            } else if (!G.moving && n >= 2) {
              // out of breath: hands on his knees
              const e = eo(clamp(Math.min(s - (lastStop(k, s) ?? s), 0.4) / 0.4, 0, 1));
              F.torso.rotation.z = lerp(F.torso.rotation.z, -0.8 - 0.05 * Math.sin(s * 7), e);
              F.neck.rotation.z = 0.45 * e;
              F.arms.forEach((A) => { A.a.rotation.z = lerp(A.a.rotation.z, 0.95, e); A.b.rotation.z = lerp(A.b.rotation.z, 0.2, e); });
              F.pelvis.position.y -= 0.07 * e; plant();
            }
          } else {
            // he can't go on: he sinks down on the stairs under his crates
            const e = eo(prog(s, tSit, 0.8));
            F.pelvis.position.y = lerp(G.hip.y, Math.min(G.feet[0].y, G.feet[1].y) + 0.42, e);
            G.feet.forEach((ft, i) => legIK(F.legs[i], lerp(ft.x - G.hip.x, -0.25, e), ft.y - F.pelvis.position.y));
            F.torso.rotation.z = lerp(F.torso.rotation.z, -0.8, e); F.neck.rotation.z = lerp(F.neck.rotation.z, -0.2, e);
            F.arms.forEach((A) => { A.a.rotation.z = lerp(A.a.rotation.z, 1.25, e); A.b.rotation.z = lerp(A.b.rotation.z, 0.1, e); });
          }
        } else {
          if (s < tArr) {
            // the back foot kicks the excuse off the stairs
            E.forEach((t0) => { const e = Math.sin(Math.PI * prog(s, t0 + 0.08, 0.55)); if (e > 0.001 && !G.moving) {
              const kl = G.feet[0].y <= G.feet[1].y ? 0 : 1; const lo = G.feet[kl];
              legIK(F.legs[kl], lerp(lo.x - G.hip.x, 0.6, e), lerp(lo.y - G.hip.y, -0.45, e));
              F.torso.rotation.z = 0.2 * e; F.arms.forEach((A, i) => { A.a.rotation.z = (i === kl ? -0.6 : 0.8) * e + 0.08; A.a.rotation.x = (i ? -0.4 : 0.4) * e; });
            } });
          } else { F.fig.rotation.y = -Math.PI / 2 * eo(prog(s, tArr, 0.4)); P.cheer(F, eo(prog(s, tArr + 0.05, 0.4))); }
        }
        // excuse signs: pop up one step ahead; on top they stay, at the bottom they get kicked off the stairs
        W.signs.forEach((g, i) => {
          const t0 = E[i];
          if (s < t0) { g.visible = false; return; }
          g.visible = true;
          const ns = gait(k, t0).top + 3;
          const bx = lvlX(ns) + 0.1, by = lvlY(ns);
          const pop = bko(prog(s, t0, 0.3));
          g.scale.setScalar(Math.max(0.002, pop));
          g.position.set(bx, by, 0.15); g.rotation.set(0, 0, 0);
          if (k === 1) {
            const u = Math.max(0, s - (t0 + 0.32));
            g.position.set(bx + 2.6 * u, by + 3.2 * u - 6.5 * u * u, 0.15 - 2.2 * u);
            g.rotation.set(-4.5 * u, 2.5 * u, -7 * u);
            if (by + 3.2 * u - 6.5 * u * u < -2) g.visible = false;
            g.board.position.y = 1.25; g.post.scale.y = 1.0;
          } else {
            // he picks it up: the sign shrinks and flies onto his back, where it becomes a crate
            const ns2 = gait(k, t0).top + 3, sx = lvlX(ns2), sy = lvlY(ns2);
            const u = eio(prog(s, t0 + 0.4, 0.35));
            const nBefore = E.filter((x) => x < t0).length;
            g.position.set(lerp(sx, G.hip.x - 0.4, u), lerp(sy, G.hip.y + 0.2 + nBefore * 0.35, u), 0.15);
            g.scale.setScalar(Math.max(0.002, pop * (0.8 - 0.5 * u)));
            g.visible = s < t0 + 0.75;
            g.board.position.y = 1.25 - 0.9 * u; g.post.visible = u < 0.3;
          }
        });
        // light: the top world dims with every sign it keeps; the bottom door bursts open at the arrival
        const nKept = E.filter((t0) => s >= t0 + 0.75).length;
        if (k === 0) {
          const g = 1 - 0.09 * nKept - 0.2 * prog(s, tSit, 1.0);
          W.scene.background.setRGB(0.5 * g + 0.12, 0.65 * g + 0.1, 0.85 * g + 0.12); W.key.intensity = 2.3 * g + 0.4;
          W.doorGlow.material.opacity = 0.25 * g;
        } else {
          const a = eo(prog(s, tArr - 0.4, 0.8));
          W.scene.background.setRGB(lerp(0.5, 0.98, a), lerp(0.65, 0.82, a), lerp(0.85, 0.58, a));
          W.doorM.color.setRGB(lerp(0.23, 1.6, a), lerp(0.2, 1.4, a), lerp(0.15, 0.9, a));
          W.doorGlow.material.opacity = 0.25 + 0.75 * a; W.doorGlow.scale.setScalar(3 + 9 * a);
        }
        W.scene.fog.color.copy(W.scene.background);
        // camera follows him up the stairs, a little ahead of him so the signs and the door are in view
        const sway = 0.12 * Math.sin(s * 0.4 + k);
        const look = V(fx + (k === 0 ? 0.5 : 1.2), fy + 1.15 + (k === 0 ? 0.55 : 0), 0);
        const d = (k === 0 ? 6.4 : 8.2) - (k === 1 ? 1.2 * eio(prog(s, tArr - 0.2, 1.0)) : 0.6 * eio(prog(s, tSit, 1.4)));
        cam.position.set(look.x + Math.sin(-0.18 + sway) * d, look.y + 1.3, Math.cos(-0.18 + sway) * d);
        cam.lookAt(look); cam.updateMatrixWorld();
        W.key.target.position.copy(look); W.key.target.updateMatrixWorld();
        const PN = PANELS[k];
        renderer.setViewport(0, 1920 - PN.top - PH, PW, PH); renderer.setScissor(0, 1920 - PN.top - PH, PW, PH);
        renderer.render(W.scene, cam);
        return f;
      };
      const els = ["f0", "f1", "n0", "n1"].map((id) => document.getElementById(id));
      const xn = document.getElementById("xn");
      const renderAt = (t) => {
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        [0, 1].forEach((k) => { const f = renderWorld(k, t); const n = clamp(f, 0, NST); els[k].style.width = (100 * n / NST) + "%"; els[k + 2].textContent = n + "/" + NST; });
        renderer.setScissorTest(false);
        xn.textContent = E.filter((t0) => t >= t0).length;
      };

      // ---------------- overlays ----------------
      E.forEach((t0) => tl.fromTo("#hud", { scale: 1.2 }, { scale: 1, duration: 0.35, ease: "back.out(2)", transformOrigin: "50% 50%" }, t0));
      tl.fromTo("#t0", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tTags);
      tl.fromTo("#t1", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tTags);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

js = (js.replace('/*EX*/', json.dumps(SC.EX)).replace('/*E*/', json.dumps(SC.E)).replace('/*NST*/', str(SC.NST)).replace('/*DUR*/', str(SC.DUR))
      .replace('/*TOP*/', json.dumps(SC.TOP)).replace('/*BOT*/', json.dumps(SC.BOT)).replace('/*TARR*/', str(SC.T_ARR)).replace('/*TSIT*/', str(SC.T_SIT)))
pre = JS_PRE.replace("/*TIMING*/{}/*END*/", '/*TIMING*/{"duration":%s,"lines":[]}/*END*/' % DUR) + f"      const DUR = {DUR};\n"
root = ('  <div id="root" data-composition-id="visuals" data-width="1080" data-height="1920" data-layout-allow-overlap data-layout-allow-overflow>\n'
        + body + '\n  </div>\n\n')
init = '      ["v-bg", "v-ov"].forEach((b) => tl.set("#" + b, { opacity: 0 }, 0));\n'
open(os.path.join(HERE, "..", "compositions", "visuals.html"), "w").write(HEAD + root + pre + init + js + JS_POST)
print("ok")
