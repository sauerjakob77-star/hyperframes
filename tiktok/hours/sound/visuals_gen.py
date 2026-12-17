"""Split-screen, 22 s, hard loop. WHERE DO YOUR HOURS GO? Same man, same 4 hours a day, one year.
Top: phone on the couch - he slumps, grows a belly, the pizza boxes pile up.
Bottom: the gym - curls, then squats with more and more plates; arms, shoulders and chest visibly grow.
DAY 1 -> 365, each side counts its hours to 1,460. At 19.5 s he turns and flexes; 1,460 HOURS = 61 DAYS.
Run from the sound folder: python3 visuals_gen.py  (writes ../compositions/visuals.html)"""
import os
from common import HEAD, JS_PRE, JS_POST

DUR = 22.0
HERE = os.path.dirname(os.path.abspath(__file__))
MONO = '"JetBrains Mono", monospace'

body = f'''
    <style>
      .cap {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 60px; letter-spacing: 5px; color: #ffffff; line-height: 1.3; }}
      .cap .y {{ color: #ffd23f; }}
      .tag {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 46px; letter-spacing: 4px; opacity: 0; }}
      .tag span {{ background: rgba(0,0,0,0.75); padding: 6px 22px; border-radius: 12px; }}
      .row {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 38px; letter-spacing: 4px; color: #c9ced8; }}
      .row b {{ display: inline-block; min-width: 210px; text-align: right; font-size: 48px; }}
      #hud {{ position: absolute; left: 330px; top: 1702px; width: 420px; height: 96px; border-radius: 48px; background: #0b0d12; border: 4px solid #2a2f3a; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; line-height: 88px; letter-spacing: 4px; color: #ffffff; }}
      #hud b {{ color: #ffd23f; display: inline-block; min-width: 110px; text-align: left; }}
      #big {{ position: absolute; left: 0; top: 880px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; opacity: 0; }}
      #big .a {{ font-size: 104px; color: #ffd23f; letter-spacing: 6px; text-shadow: 0 6px 0 #000, 0 0 30px rgba(0,0,0,0.85); }}
      #big .b {{ font-size: 54px; color: #ffffff; letter-spacing: 5px; text-shadow: 0 4px 0 #000, 0 0 24px rgba(0,0,0,0.9); }}
      #rw {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0; background: repeating-linear-gradient(0deg, rgba(255,255,255,0.07) 0 3px, rgba(0,0,0,0) 3px 9px); }}
      #rwl {{ position: absolute; left: 0; top: 905px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 70px; letter-spacing: 6px; color: #ffffff; text-shadow: 0 5px 0 #000, 0 0 26px rgba(0,0,0,0.9); }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 92px">SAME MAN. SAME 4 HOURS.<br>WHO WOULD <span class="y">YOU</span> BE?</div>
      <div class="row" style="top: 272px">PHONE <b id="h0" style="color: #8fb6ff">0</b> H</div>
      <div class="row" style="top: 1638px">GYM <b id="h1" style="color: #ffd23f">0</b> H</div>
      <div id="t0" class="tag" style="top: 345px; color: #8fb6ff"><span>HE SCROLLED IT AWAY.</span></div>
      <div id="t1" class="tag" style="top: 1548px; color: #ffd23f"><span>HE BUILT HIMSELF.</span></div>
      <div id="big"><div class="a">1,460 HOURS</div><div class="b">= 61 FULL DAYS</div></div>
      <div id="hud">DAY <b id="dn">1</b></div>
      <div id="rw"><div id="rwl"><svg width="92" height="56" viewBox="0 0 92 56" style="vertical-align: -6px; margin-right: 18px"><polygon points="46,0 46,56 0,28" fill="#ffffff"/><polygon points="92,0 92,56 46,28" fill="#ffffff"/></svg>DAY 1</div></div>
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
      const glowTex = radial([[0, "rgba(255,255,255,1)"], [0.25, "rgba(255,255,255,0.55)"], [1, "rgba(255,255,255,0)"]]);
      const std = (o) => new T.MeshStandardMaterial(o);
      const posterTex = (txt, bg, fg) => canvasTex(512, 720, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = fg; g.font = "800 92px 'JetBrains Mono', monospace"; g.textAlign = "center"; g.textBaseline = "middle"; txt.split(" ").forEach((t, i, a) => g.fillText(t, w / 2, h / 2 + (i - (a.length - 1) / 2) * 110)); });

      // ---------------- time ----------------
      const T0 = 0.2, T1 = 19.3, tFlex = 19.5, tTags = 20.1;
      const dayAt = (s) => Math.round(1 + 364 * clamp((s - T0) / (T1 - T0), 0, 1));
      const grow = (s) => eio(clamp((s - T0) / (T1 - T0), 0, 1));   // 0 -> 1 over the year
      const ST = [0, 4, 8, 12, 16];
      const stIdx = (s) => { let i = 0; ST.forEach((t, k) => { if (s >= t) i = k; }); return i; };

      // ---------------- the figure (with handles for muscles and belly) ----------------
      const makeFig = (parent, bandCol) => {
        const body = std({ color: 0xf4f4f2, roughness: 0.5 });
        const band = std({ color: bandCol, roughness: 0.5, emissive: 0x2a1c00 });
        const cap = (r, l, m) => new T.Mesh(new T.CapsuleGeometry(r, l, 6, 16), m);
        const fig = new T.Group(); parent.add(fig);
        const pelvis = new T.Group(); pelvis.position.y = 0.82; fig.add(pelvis);
        const torso = new T.Group(); pelvis.add(torso);
        const chest = cap(0.17, 0.5, body); chest.position.y = 0.33; torso.add(chest);
        const belt = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 0.08, 18), band); belt.position.y = 0.42; torso.add(belt);
        const belly = new T.Mesh(new T.SphereGeometry(0.2, 22, 16), body); belly.position.set(0.06, 0.2, 0); torso.add(belly);
        const neck = new T.Group(); neck.position.y = 0.72; torso.add(neck);
        const head = new T.Mesh(new T.SphereGeometry(0.19, 24, 18), body); head.position.y = 0.2; neck.add(head);
        const hat = new T.Mesh(new T.SphereGeometry(0.2, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), band); hat.position.y = 0.24; neck.add(hat);
        const limb = (par, x, y, z, r, l1, l2) => {
          const a = new T.Group(); a.position.set(x, y, z); par.add(a);
          const u = cap(r, l1, body); u.position.y = -l1 / 2 - r * 0.2; a.add(u);
          const b = new T.Group(); b.position.y = -l1 - r * 0.3; a.add(b);
          const lo = cap(r * 0.92, l2, body); lo.position.y = -l2 / 2 - r * 0.2; b.add(lo);
          const hand = new T.Group(); hand.position.y = -l2 - r * 0.6; b.add(hand);
          return { a, b, u, lo, hand };
        };
        const legs = [limb(pelvis, 0, 0, 0.11, 0.075, 0.36, 0.36), limb(pelvis, 0, 0, -0.11, 0.075, 0.36, 0.36)];
        const arms = [limb(torso, 0, 0.62, 0.24, 0.06, 0.26, 0.26), limb(torso, 0, 0.62, -0.24, 0.06, 0.26, 0.26)];
        return { fig, pelvis, torso, chest, belly, neck, legs, arms };
      };
      const L1 = 0.3825, L2 = 0.444, LL = L1 + L2;
      const legIK = (L, dx, dy) => {
        const d = Math.min(Math.hypot(dx, dy), LL - 0.002), phi = Math.atan2(dx, -dy);
        const al = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1));
        const be = Math.acos(clamp((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1));
        L.a.rotation.set(L.a.rotation.x, 0, phi + al); L.b.rotation.z = -(Math.PI - be);
      };
      const reset = (F) => { F.pelvis.position.y = 0.82; F.pelvis.rotation.set(0, 0, 0); F.torso.rotation.set(0, 0, 0); F.neck.rotation.set(0, 0, 0);
        F.legs.forEach((L, i) => { L.a.rotation.set(i ? -0.04 : 0.04, 0, 0.02); L.b.rotation.set(0, 0, -0.04); });
        F.arms.forEach((A, i) => { A.a.rotation.set(i ? 0.12 : -0.12, 0, 0.08); A.b.rotation.set(0, 0, 0.15); }); };
      // muscle m (0..1) thickens arms, shoulders, chest and thighs; fat f (0..1) grows the belly and softens the chest
      const shape = (F, m, f) => {
        F.chest.scale.set(1 + 0.45 * m + 0.25 * f, 1, 1 + 0.75 * m + 0.2 * f);
        F.arms.forEach((A, i) => { A.u.scale.set(1 + 0.95 * m, 1, 1 + 0.95 * m); A.lo.scale.set(1 + 0.55 * m, 1, 1 + 0.55 * m); A.a.position.z = (i ? -1 : 1) * (0.24 + 0.1 * m + 0.03 * f); });
        F.legs.forEach((L) => { L.u.scale.set(1 + 0.45 * m + 0.2 * f, 1, 1 + 0.45 * m + 0.2 * f); });
        const b = 0.35 + 1.05 * f; F.belly.scale.set(b, b * 0.95, b); F.belly.position.x = 0.04 + 0.1 * f;
      };

      // ---------------- props ----------------
      const metal = std({ color: 0x2b2e35, metalness: 0.7, roughness: 0.35 });
      const chrome = std({ color: 0xc9ccd2, metalness: 0.9, roughness: 0.2 });
      const makeDumbbell = (size) => { const g = new T.Group(); const bar = new T.Mesh(new T.CylinderGeometry(0.02, 0.02, 0.3, 10), chrome); bar.rotation.x = Math.PI / 2; g.add(bar);
        [-1, 1].forEach((sd) => { const p = new T.Mesh(new T.CylinderGeometry(size, size, 0.07, 18), metal); p.rotation.x = Math.PI / 2; p.position.z = sd * 0.13; g.add(p); }); return g; };
      const makeBarbell = () => { const g = new T.Group(); const bar = new T.Mesh(new T.CylinderGeometry(0.022, 0.022, 1.9, 12), chrome); bar.rotation.x = Math.PI / 2; g.add(bar);
        g.plates = []; for (let i = 0; i < 3; i++) [-1, 1].forEach((sd) => { const p = new T.Mesh(new T.CylinderGeometry(0.21 - i * 0.015, 0.21 - i * 0.015, 0.06, 24), std({ color: [0x2a2d34, 0xc0392b, 0x2f6fb5][i], roughness: 0.6 })); p.rotation.x = Math.PI / 2; p.position.z = sd * (0.62 + i * 0.07); g.add(p); g.plates.push({ p, i }); }); return g; };

      // ---------------- worlds ----------------
      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(k ? 0x5a6274 : 0x1b1d33);
        const W = { scene, k };
        W.hemi = new T.HemisphereLight(0xdfe6ff, 0x30281e, k ? 1.3 : 0.55); scene.add(W.hemi);
        W.key = new T.DirectionalLight(0xfff1dc, k ? 2.3 : 1.2); W.key.position.set(3, 7, 6); scene.add(W.key); scene.add(W.key.target);
        W.F = makeFig(scene, 0xffc21a);
        if (k === 0) {
          // living room at night: couch, lamp, window, the phone
          const floor = new T.Mesh(new T.PlaneGeometry(30, 30), std({ color: 0x5a4636, roughness: 0.9 })); floor.rotation.x = -Math.PI / 2; scene.add(floor);
          const wall = new T.Mesh(new T.PlaneGeometry(30, 10), std({ color: 0x3b3f63, roughness: 1 })); wall.position.set(-0.85, 5, 0); wall.rotation.y = Math.PI / 2; scene.add(wall);
          const win = new T.Mesh(new T.PlaneGeometry(1.6, 1.2), new T.MeshBasicMaterial({ color: 0x0d1530 })); win.position.set(-0.84, 1.75, -1.2); win.rotation.y = Math.PI / 2; scene.add(win);
          const fr = new T.Mesh(new T.PlaneGeometry(1.75, 1.35), std({ color: 0xd8d2c4 })); fr.position.set(-0.845, 1.75, -1.2); fr.rotation.y = Math.PI / 2; scene.add(fr);
          const moon = new T.Mesh(new T.CircleGeometry(0.12, 20), new T.MeshBasicMaterial({ color: 0xf3f0d8 })); moon.position.set(-0.83, 1.95, -0.85); moon.rotation.y = Math.PI / 2; scene.add(moon);
          const cm = std({ color: 0x5b4b8a, roughness: 0.9 }), cm2 = std({ color: 0x4a3c74, roughness: 0.9 });
          const seat = new T.Mesh(new T.BoxGeometry(0.85, 0.42, 2.2), cm); seat.position.set(-0.25, 0.21, 0); scene.add(seat);
          const back = new T.Mesh(new T.BoxGeometry(0.25, 0.65, 2.2), cm2); back.position.set(-0.6, 0.62, 0); scene.add(back);
          [-1, 1].forEach((sd) => { const arm = new T.Mesh(new T.BoxGeometry(0.85, 0.3, 0.22), cm2); arm.position.set(-0.25, 0.55, sd * 1.0); scene.add(arm); });
          const lamp = new T.Mesh(new T.CylinderGeometry(0.18, 0.25, 0.3, 16, 1, true), new T.MeshBasicMaterial({ color: 0xffd9a0, side: T.DoubleSide })); lamp.position.set(-0.6, 1.55, 1.45); scene.add(lamp);
          const pole = new T.Mesh(new T.CylinderGeometry(0.02, 0.02, 1.4, 8), metal); pole.position.set(-0.6, 0.7, 1.45); scene.add(pole);
          W.lampGlow = new T.Sprite(new T.SpriteMaterial({ map: glowTex, color: 0xffc58a, transparent: true, depthWrite: false, blending: T.AdditiveBlending, opacity: 0.35 })); W.lampGlow.position.set(-0.6, 1.55, 1.45); W.lampGlow.scale.setScalar(1.6); scene.add(W.lampGlow);
          // the phone and its blue glow on his face
          W.phone = new T.Group(); const ph = new T.Mesh(new T.BoxGeometry(0.03, 0.17, 0.09), std({ color: 0x111111 })); W.phone.add(ph);
          const scr = new T.Mesh(new T.PlaneGeometry(0.075, 0.15), new T.MeshBasicMaterial({ color: 0x9fd0ff, toneMapped: false })); scr.rotation.y = -Math.PI / 2; scr.position.x = -0.017; W.phone.add(scr);
          scene.add(W.phone);
          W.faceGlow = new T.Sprite(new T.SpriteMaterial({ map: glowTex, color: 0x6fb2ff, transparent: true, depthWrite: false, blending: T.AdditiveBlending, opacity: 0.55 })); W.faceGlow.scale.setScalar(0.9); scene.add(W.faceGlow);
          W.blue = new T.PointLight(0x6fb2ff, 1.2, 2.5); scene.add(W.blue);
          // the pile next to the couch grows with the days
          W.junk = [];
          for (let i = 0; i < 9; i++) { const b = new T.Mesh(new T.BoxGeometry(0.55, 0.06, 0.55), std({ color: 0xc8a26a, roughness: 0.9 })); b.position.set(0.55 + 0.02 * Math.sin(i * 3), 0.03 + i * 0.065, 1.35); b.rotation.y = 0.3 * Math.sin(i * 1.7); scene.add(b); W.junk.push(b); }
          for (let i = 0; i < 8; i++) { const c = new T.Mesh(new T.CylinderGeometry(0.045, 0.045, 0.14, 12), std({ color: [0xd8382e, 0x3a7bd5, 0xe0e0e0][i % 3], metalness: 0.5, roughness: 0.4 })); const a = i * 0.9; c.position.set(0.95 + 0.25 * Math.cos(a), 0.07, -1.0 + 0.25 * Math.sin(a)); if (i % 3 === 1) { c.rotation.z = Math.PI / 2; c.position.y = 0.045; } scene.add(c); W.junk.push(c); }
          W.junkOrder = W.junk.map((_, i) => (i < 9 ? i * 2 : (i - 9) * 2 + 1)).map((o, i) => [o, i]).sort((a, b) => a[0] - b[0]).map((x) => x[1]);
        } else {
          // the gym: rubber floor, mirror wall, a rack and posters
          const floor = new T.Mesh(new T.PlaneGeometry(30, 30), std({ color: 0x3a3d45, roughness: 0.95 })); floor.rotation.x = -Math.PI / 2; scene.add(floor);
          const wall = new T.Mesh(new T.PlaneGeometry(30, 10), std({ color: 0x8a94a6, roughness: 1 })); wall.position.set(-2.2, 5, 0); wall.rotation.y = Math.PI / 2; scene.add(wall);
          const wall2 = new T.Mesh(new T.PlaneGeometry(30, 10), std({ color: 0x7a8496, roughness: 1 })); wall2.position.set(0, 5, -2.4); scene.add(wall2);
          const mir = new T.Mesh(new T.PlaneGeometry(3.2, 1.9), std({ color: 0xb9c8d8, metalness: 0.6, roughness: 0.1 })); mir.position.set(-2.18, 1.45, 0); mir.rotation.y = Math.PI / 2; scene.add(mir);
          [[-2.2, "NO DAYS OFF", "#ffd23f", "#16120a"], [-2.2, "ONE MORE REP", "#d8382e", "#ffffff"]].forEach(([x, t, bg, fg], i) => { const p = new T.Mesh(new T.PlaneGeometry(0.85, 1.2), new T.MeshBasicMaterial({ map: posterTex(t, bg, fg) })); p.position.set(x + 0.01, 1.6, i ? -2.2 : 2.1); p.rotation.y = Math.PI / 2; scene.add(p); });
          const rack = new T.Group(); [-0.95, 0.95].forEach((z) => { const u = new T.Mesh(new T.BoxGeometry(0.08, 2.2, 0.08), metal); u.position.set(-1.2, 1.1, z); rack.add(u); }); const top = new T.Mesh(new T.BoxGeometry(0.08, 0.08, 1.98), metal); top.position.set(-1.2, 2.2, 0); rack.add(top); scene.add(rack);
          const mat = new T.Mesh(new T.BoxGeometry(1.8, 0.03, 1.5), std({ color: 0x3a3d45, roughness: 1 })); mat.position.set(0, 0.015, 0); scene.add(mat);
          W.db = [makeDumbbell(0.07), makeDumbbell(0.07)]; W.db.forEach((d, i) => W.F.arms[i].hand.add(d));
          W.bar = makeBarbell(); W.F.torso.add(W.bar); W.bar.position.set(-0.08, 0.66, 0);
          W.spot = new T.SpotLight(0xfff0d0, 0, 12, 0.45, 0.5); W.spot.position.set(1.2, 5, 2.5); scene.add(W.spot); scene.add(W.spot.target);
          W.spotGlow = new T.Sprite(new T.SpriteMaterial({ map: glowTex, color: 0xffe2a0, transparent: true, depthWrite: false, blending: T.AdditiveBlending, opacity: 0 })); W.spotGlow.position.set(0, 1.3, -0.6); W.spotGlow.scale.setScalar(4); scene.add(W.spotGlow);
        }
        W.camera = new T.PerspectiveCamera(36, PW / PH, 0.1, 100);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.F, cam = W.camera, g = grow(s), st = stIdx(s);
        reset(F);
        if (k === 0) {
          shape(F, 0, g);
          // on the couch, both hands on the phone, sinking deeper as the year goes on
          F.fig.position.set(-0.15, 0, 0); F.fig.rotation.set(0, 0, 0);
          F.pelvis.position.y = 0.5 - 0.06 * g;
          F.legs.forEach((L, i) => { L.a.rotation.set(i ? -0.08 : 0.08, 0, 1.45 - 0.15 * g); L.b.rotation.z = -1.35 + 0.15 * g; });
          F.torso.rotation.z = 0.28 + 0.22 * g;
          const look = s > tFlex - 0.4 && s < tFlex + 1.2 ? Math.sin(Math.PI * prog(s, tFlex - 0.4, 1.6)) : 0;   // he glances up once, then back down
          F.neck.rotation.z = -0.55 - 0.1 * g + 0.6 * look;
          const scroll = 0.06 * Math.max(0, Math.sin(s * 9));
          F.arms.forEach((A, i) => { A.a.rotation.set((i ? 0.32 : -0.32), 0, 0.55); A.b.rotation.set((i ? -0.5 : 0.5), 0, 1.75 + (i ? 0 : scroll)); });
          F.fig.updateMatrixWorld(true);
          const hp = new T.Vector3(); F.arms[0].hand.getWorldPosition(hp); const hp2 = new T.Vector3(); F.arms[1].hand.getWorldPosition(hp2);
          W.phone.position.copy(hp).add(hp2).multiplyScalar(0.5).add(V(0.02, 0.06, 0)); W.phone.rotation.set(0, 0, 0.55 + 0.2 * g);
          const head = new T.Vector3(); F.neck.children[0].getWorldPosition(head);
          W.faceGlow.position.copy(head).add(V(0.12, -0.05, 0)); W.blue.position.copy(W.phone.position).add(V(0.15, 0.1, 0));
          W.faceGlow.material.opacity = 0.45 + 0.15 * Math.sin(s * 3.1);
          // the pile: one more box or can every few weeks
          const nj = Math.floor(g * W.junk.length + 0.2);
          W.junkOrder.forEach((idx, r) => { const v = bko(clamp((g * W.junk.length + 0.2 - r) * 3, 0, 1)); W.junk[idx].visible = r < nj + 1 && v > 0.01; W.junk[idx].scale.setScalar(Math.max(0.01, v)); });
          // the room gets darker and bluer
          W.hemi.intensity = 0.55 - 0.2 * g; W.key.intensity = 1.2 - 0.55 * g; W.lampGlow.material.opacity = 0.35 - 0.25 * g;
        } else {
          shape(F, g, 0);
          F.fig.position.set(0, 0, 0); F.fig.rotation.set(0, 0, 0);
          const curl = st <= 1 && s < tFlex, squat = st >= 2 && s < tFlex;
          W.db.forEach((d) => { d.visible = curl; d.scale.setScalar(st === 0 ? 0.8 : 1.25); });
          W.bar.visible = squat;
          W.bar.plates.forEach(({ p, i }) => { p.visible = i <= st - 2; });
          const feet = [V(0.05, 0, 0), V(0.05, 0, 0)];
          if (curl) {
            // alternating curls; he stands taller as he gets stronger
            F.torso.rotation.z = -0.02;
            F.arms.forEach((A, i) => { const c = Math.max(0, Math.sin((s - 0.2) * Math.PI / 0.6 + i * Math.PI)); A.a.rotation.set((i ? 0.15 : -0.15), 0, 0.12 + 0.15 * c); A.b.rotation.z = 0.2 + 2.0 * c; });
            F.legs.forEach((L, i) => legIK(L, feet[i].x, feet[i].y - F.pelvis.position.y));
          } else if (squat) {
            const d = 0.5 - 0.5 * Math.cos((s - ST[2]) * Math.PI * 2 / 1.6);   // one squat every 1.6 s
            F.pelvis.position.y = 0.82 - 0.33 * d; F.fig.position.x = -0.1 * d;
            F.torso.rotation.z = -0.45 * d;
            F.legs.forEach((L, i) => legIK(L, feet[i].x + 0.1 * d, feet[i].y - F.pelvis.position.y));
            F.arms.forEach((A, i) => { A.a.rotation.set((i ? 1.0 : -1.0), 0, -0.5); A.b.rotation.set((i ? 0.4 : -0.4), 0, 2.2); });
            F.neck.rotation.z = 0.3 * d;
          } else {
            // the flex: he turns to us under the spotlight
            const e = eo(prog(s, tFlex, 0.45));
            F.fig.rotation.y = -Math.PI / 2 * e;
            F.arms.forEach((A, i) => { const sd = i ? 1 : -1; A.a.rotation.set(sd * 1.45 * e, 0, 0.1); A.b.rotation.set(sd * 1.75 * e, 0, 0.15 * (1 - e)); });
            F.neck.rotation.z = 0.15 * e; F.torso.rotation.z = 0.05 * e;
            F.legs.forEach((L, i) => { L.a.rotation.x = (i ? -0.12 : 0.12) * e; legIK(L, 0, -F.pelvis.position.y); });
            W.spot.intensity = 60 * e; W.spot.target.position.set(0, 1, 0); W.spotGlow.material.opacity = 0.55 * e;
            W.hemi.intensity = 1.3 - 0.7 * e; W.key.intensity = 2.3 - 1.2 * e;
          }
          if (s < tFlex) { W.spot.intensity = 0; W.spotGlow.material.opacity = 0; W.hemi.intensity = 1.3; W.key.intensity = 2.3; }
        }
        // camera: three-quarter front view, slow drift and a slight push-in over the year; at the flex the bottom pushes in
        const fl = k === 1 ? eio(prog(s, tFlex, 0.8)) : 0;
        const ang = (k === 0 ? 1.05 : 1.12 - 0.95 * fl) + 0.06 * Math.sin(s * 0.3 + k) * (1 - fl);
        const dist = (k === 0 ? 4.6 : 4.9) - 0.5 * g - 0.2 * fl;
        const look = k === 0 ? V(0.1, 0.85, 0.15) : V(0.0, 1.05 + 0.15 * fl, 0);
        cam.position.set(look.x + Math.sin(ang) * dist, look.y + 0.55, look.z + Math.cos(ang) * dist);
        cam.lookAt(look); cam.updateMatrixWorld();
        W.key.target.position.copy(look); W.key.target.updateMatrixWorld();
        const PN = PANELS[k];
        renderer.setViewport(0, 1920 - PN.top - PH, PW, PH); renderer.setScissor(0, 1920 - PN.top - PH, PW, PH);
        renderer.render(W.scene, cam);
      };
      const dn = document.getElementById("dn"), h0 = document.getElementById("h0"), h1 = document.getElementById("h1");
      // hook: flash-forward to day 365, rewind to day 1, then the year plays (end cuts back into frame 0)
      const RW0 = 1.0, RW1 = 1.6, FF = 21.2;
      const vt = (t) => t < RW0 ? tFlex + 0.02 + (FF - tFlex - 0.02) * t / RW0 : t < RW1 ? FF + (T0 - FF) * eio((t - RW0) / (RW1 - RW0)) : t < tFlex ? T0 + (t - RW1) * (tFlex - T0) / (tFlex - RW1) : t;
      const renderAt = (t0) => {
        const t = vt(t0);
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        renderWorld(0, t); renderWorld(1, t);
        renderer.setScissorTest(false);
        const d = dayAt(t); dn.textContent = d; const hh = (d * 4).toLocaleString("en-US"); h0.textContent = hh; h1.textContent = hh;
      };

      // ---------------- overlays ----------------
      tl.set("#rw", { opacity: 0 }, 0); tl.set("#rw", { opacity: 1 }, RW0); tl.set("#rw", { opacity: 0 }, RW1 + 0.12);
      tl.set("#v-gl", { filter: "none" }, 0); tl.set("#v-gl", { filter: "saturate(0.25) contrast(1.35) brightness(1.2)" }, RW0); tl.set("#v-gl", { filter: "none" }, RW1);
      tl.fromTo("#big", { opacity: 0, scale: 1.6 }, { opacity: 1, scale: 1, duration: 0.3, ease: "power3.out", transformOrigin: "50% 50%" }, tFlex + 0.05);
      tl.fromTo("#t0", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tTags);
      tl.fromTo("#t1", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tTags);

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
