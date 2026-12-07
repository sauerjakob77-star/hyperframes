"""Split-screen hard loop: the same man climbs the same cliff. Top: the SHORTCUT, a rope he zooms up, which frays
where it rubs over the edge and snaps just below the top. Bottom: THE LONG WAY, hold by hold up the wall, and over.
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
      .tag {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 46px; letter-spacing: 4px; opacity: 0; }}
      .tag span {{ background: rgba(0,0,0,0.72); padding: 6px 20px; border-radius: 12px; }}
      #hud {{ position: absolute; left: 390px; top: 1652px; width: 300px; height: 96px; border-radius: 48px; background: #0b0d12; border: 4px solid #2a2f3a; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; line-height: 88px; letter-spacing: 4px; color: #ffffff; }}
      #hud b {{ color: #ffd23f; }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 110px">WOULD YOU TAKE<br>THE <span class="y">SHORTCUT?</span></div>
      <div id="t0" class="tag" style="top: 345px; color: #ff5a4e"><span>SHORTCUTS SNAP.</span></div>
      <div id="t1" class="tag" style="top: 1548px; color: #ffd23f"><span>STEPS DON'T.</span></div>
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
      renderer.toneMappingExposure = 1.1;
      renderer.setClearColor(0x000000, 1);
      renderer.autoClear = false;
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      const radial = (stops) => canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([k, c]) => gr.addColorStop(k, c)); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
      const glowTex = radial([[0, "rgba(255,250,230,1)"], [0.2, "rgba(255,214,120,0.8)"], [0.55, "rgba(255,160,60,0.22)"], [1, "rgba(255,120,40,0)"]]);
      const std = (o) => new T.MeshStandardMaterial(o);
      const signTex = (txt, bg, fg, fs) => canvasTex(640, 160, (g, w, h) => { g.fillStyle = bg; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, 30); g.fill(); g.font = `800 ${fs}px 'JetBrains Mono', monospace`; g.fillStyle = fg; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, w / 2, h / 2 + 4); });
      const R0 = mkRnd(11);
      const rockTex = canvasTex(512, 512, (g, w, h) => {
        g.fillStyle = "#8a8d93"; g.fillRect(0, 0, w, h);
        for (let i = 0; i < 900; i++) { const v = 110 + R0() * 60 | 0; g.fillStyle = `rgba(${v},${v + 2},${v + 6},0.35)`; g.fillRect(R0() * w, R0() * h, 6 + R0() * 40, 4 + R0() * 18); }
        g.strokeStyle = "rgba(40,42,48,0.35)"; g.lineWidth = 2;
        for (let i = 0; i < 12; i++) { let x = R0() * w, y = R0() * h; g.beginPath(); g.moveTo(x, y); for (let j = 0; j < 5; j++) { x += (R0() - 0.5) * 60; y += 15 + R0() * 40; g.lineTo(x, y); } g.stroke(); }
      });
      rockTex.wrapS = rockTex.wrapT = T.RepeatWrapping;

      // ---------------- timing + heights ----------------
      const H = 8.0;                 // cliff height
      const tS = 7.45;               // the rope snaps
      const tTop = 7.6, tOver = 8.15; // the wall climber reaches the edge, then stands on top
      const yF = H - 0.15;           // the rope frays where it rubs over the edge
      const ropeY = (s) => 5.5 * (1 - Math.pow(1 - prog(s, 0, tS), 1.9));          // fast, easy, always ahead
      // the long way winds: right, back left, up past an overhang, across its top, then up to the edge
      const ROUTE = [[0, 0], [0.8, 0.9], [1.4, 1.5], [0.1, 2.1], [-1.0, 2.7], [-1.5, 3.7], [-1.4, 4.6], [-0.4, 5.0], [0.9, 5.15], [1.5, 5.7], [1.1, 6.5], [0.3, 6.9], [0, H - 1.0]];
      const RL = [0]; for (let i = 1; i < ROUTE.length; i++) RL.push(RL[i - 1] + Math.hypot(ROUTE[i][0] - ROUTE[i - 1][0], ROUTE[i][1] - ROUTE[i - 1][1]));
      const RLEN = RL[RL.length - 1];
      const routeAt = (d) => { d = clamp(d, 0, RLEN); let i = 1; while (i < RL.length - 1 && RL[i] < d) i++; const u = (d - RL[i - 1]) / (RL[i] - RL[i - 1]); const a = ROUTE[i - 1], b = ROUTE[i]; const e = 0.5 - 0.5 * Math.cos(Math.PI * u); return [lerp(a[0], b[0], u), lerp(a[1], b[1], e * 0.35 + u * 0.65)]; };
      const wallD = (s) => RLEN * Math.pow(prog(s, 0, tTop), 1.12);                // steady, hold by hold
      const wallY = (s) => routeAt(wallD(s))[1];
      const fray = (s) => Math.pow(prog(s, 2.2, tS - 2.2), 1.6);
      const dayAt = (s) => 1 + 99 * prog(s, 0, tOver);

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
      // climbing: facing the wall, hands reach up in turn, knees lift in turn. legAmt < 1 = legs dangle (rope)
      const climbPose = (F, ph, legAmt) => {
        F.pelvis.position.y = 0.92; F.torso.rotation.set(0, 0, -0.08); F.neck.rotation.z = 0.25;
        F.arms.forEach((A, i) => {
          const p = ph + i * Math.PI;
          A.a.rotation.z = 2.75 + 0.32 * Math.sin(p); A.a.rotation.x = (i ? 1 : -1) * 0.22; A.b.rotation.z = 0.2 + 0.35 * Math.max(0, -Math.sin(p));
        });
        F.legs.forEach((L, i) => {
          const p = ph + i * Math.PI;
          L.a.rotation.z = 0.1 + legAmt * 0.75 * Math.max(0, Math.sin(p)); L.a.rotation.x = 0;
          L.b.rotation.z = -(0.15 + legAmt * 1.1 * Math.max(0, Math.sin(p)));
        });
      };
      const standPose = (F, up) => {
        F.pelvis.position.y = 0.92; F.torso.rotation.set(0, 0, 0.04 * up); F.neck.rotation.z = 0.25 * up;
        F.arms.forEach((A, i) => { A.a.rotation.z = lerp(0.1, i ? 2.7 : 2.8, up); A.a.rotation.x = (i ? -1 : 1) * 0.35 * up; A.b.rotation.z = 0.15; });
        F.legs.forEach((L) => { L.a.rotation.set(0, 0, 0.02); L.b.rotation.z = -0.05; });
      };

      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(0x3a4150);
        scene.fog = new T.Fog(0x3a4150, 16, 70);
        const hemi = new T.HemisphereLight(0xdfe6ff, 0x30302a, 1.25); scene.add(hemi);
        const key = new T.DirectionalLight(0xffffff, 2.1); key.position.set(4, 9, 9); scene.add(key); scene.add(key.target);
        const W = { scene, hemi, key, k };
        for (let l = 0; l < 3; l++) for (let i = 0; i < 9; i++) {
          const h = 10 + ((i * 37 + l * 11) % 7) * 1.8;
          const c = new T.Mesh(new T.ConeGeometry(6 + (i % 3), h, 4), new T.MeshBasicMaterial({ color: new T.Color().setHSL(0.6, 0.14, 0.15 + 0.05 * l), fog: false }));
          c.position.set(-22 + i * 5.6 + l * 2.3, h / 2 - 5 + l * 1.5, -46 + l * 8); c.rotation.y = 0.6 * i; scene.add(c);
        }
        // the cliff, its grassy top and the meadow in front
        const rm = std({ map: rockTex, roughness: 0.95 }); rockTex.repeat.set(3, 2.5);
        const cliff = new T.Mesh(new T.BoxGeometry(16, H + 2, 8), rm); cliff.position.set(0, H / 2 - 1, -4); scene.add(cliff);
        const top = new T.Mesh(new T.BoxGeometry(16.04, 0.22, 8.04), std({ color: 0x5f9a4a, roughness: 0.9 })); top.position.set(0, H + 0.1, -4); scene.add(top);
        const meadow = new T.Mesh(new T.BoxGeometry(30, 0.2, 14), std({ color: 0x6aa352, roughness: 0.9 })); meadow.position.set(0, -0.1, 7); scene.add(meadow);
        // a sign at the foot
        const sign = new T.Sprite(new T.SpriteMaterial({ map: k === 0 ? signTex("SHORTCUT", "#e2382c", "#ffffff", 92) : signTex("THE LONG WAY", "#ffd23f", "#16120a", 76), transparent: true, toneMapped: false, fog: false }));
        sign.scale.set(1.9, 0.475, 1); sign.position.set(-1.9, 1.6, 0.9); scene.add(sign);
        const post = new T.Mesh(new T.BoxGeometry(0.1, 1.4, 0.1), std({ color: 0x7a5a36 })); post.position.set(-1.9, 0.7, 0.88); scene.add(post);
        if (k === 0) {
          const ropeM = std({ color: 0xc89a5a, roughness: 0.8 });
          const seg = (r) => new T.Mesh(new T.CylinderGeometry(r, r, 1, 10), ropeM);
          W.lower = seg(0.065); W.mid = seg(0.065); W.upper = seg(0.065);
          W.lowGrp = new T.Group(); W.lowGrp.add(W.lower); scene.add(W.lowGrp); scene.add(W.mid); scene.add(W.upper);
          const stake = new T.Mesh(new T.CylinderGeometry(0.06, 0.06, 0.7, 10), std({ color: 0x777b82, metalness: 0.7, roughness: 0.4 })); stake.position.set(0, H + 0.3, -0.7); scene.add(stake);
          const over = seg(0.065); over.rotation.x = Math.PI / 2; over.scale.y = 0.7; over.position.set(0, H + 0.24, -0.33); scene.add(over);
          // the frayed strands, sticking out of the rope where it rubs on the edge
          const sm = new T.MeshBasicMaterial({ color: 0xfff0c8, toneMapped: false });
          W.strands = []; const R1 = mkRnd(5);
          for (let i = 0; i < 20; i++) { const st = new T.Mesh(new T.BoxGeometry(0.022, 0.3, 0.022), sm); st.userData = { a: R1() * 6.28, tilt: 0.7 + R1() * 0.9, dy: (R1() - 0.5) * 0.22, th: i / 20 }; scene.add(st); W.strands.push(st); }
        } else {
          const R1 = mkRnd(23), cols = [0xff6b5e, 0xffd23f, 0x5fb0ff, 0x7be07b];
          const nH = Math.round(RLEN / 0.24);
          for (let i = 0; i < nH; i++) { const [hx, hy] = routeAt((i + 0.5) * RLEN / nH); const m = new T.Mesh(new T.SphereGeometry(0.07 + R1() * 0.05, 10, 8), std({ color: cols[i % 4], roughness: 0.6 })); m.position.set(hx + (i % 2 ? 0.26 : -0.26) + (R1() - 0.5) * 0.06, hy + (i % 2 ? 1.95 : 0.15) + (R1() - 0.5) * 0.12, 0.04); m.scale.z = 0.6; scene.add(m); }
          // the overhang he has to climb around
          const lg = new T.Mesh(new T.BoxGeometry(2.0, 0.7, 1.1), std({ map: rockTex, roughness: 0.95, color: 0xb8b8bc })); lg.position.set(1.35, 4.3, 0.55); scene.add(lg);
          const lgTop = new T.Mesh(new T.BoxGeometry(2.02, 0.08, 1.12), std({ color: 0x5f9a4a, roughness: 0.9 })); lgTop.position.set(1.35, 4.68, 0.55); scene.add(lgTop);
          W.sun = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0 }));
          W.sun.position.set(4, H + 5, -30); W.sun.scale.setScalar(26); scene.add(W.sun);
        }
        W.F = makeFig(scene);
        W.camera = new T.PerspectiveCamera(36, PW / PH, 0.1, 400);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];
      const placeSeg = (m, y0, y1, z) => { m.position.set(0, (y0 + y1) / 2, z); m.scale.y = Math.max(0.001, y1 - y0); };

      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.F;
        let rootY, z = 0.5, fall = 0;
        F.fig.rotation.set(0, Math.PI / 2, 0);
        if (k === 0) {
          const fr = fray(s);
          const dt = Math.max(0, s - tS);
          const sway = 0.04 * Math.sin(s * 2.3) * (1 - prog(s, tS, 0.1));
          rootY = ropeY(Math.min(s, tS));
          if (dt > 0) { rootY = Math.max(0.2, rootY - 4.9 * dt * dt); fall = prog(dt, 0, 0.9); z = 0.5 + 0.8 * eo(fall); }
          F.fig.position.set(sway, rootY, z);
          if (dt <= 0) climbPose(F, (rootY / 0.55) * 2 * Math.PI, 0.45);
          else { climbPose(F, (ropeY(tS) / 0.55) * 2 * Math.PI, 0.45); F.fig.rotation.x = (Math.PI / 2) * eio(fall); F.arms.forEach((A, i) => { A.a.rotation.z = lerp(A.a.rotation.z, 2.0 + 0.5 * i, fall); }); }
          // rope: lower part (falls with him), the fraying bit, the part over the edge
          const rz = 0.2;
          const lowDrop = dt > 0 ? 4.9 * dt * dt : 0;
          placeSeg(W.lower, 0.05, yF - 0.12, rz); W.lowGrp.position.set(sway, -Math.min(lowDrop, yF - 0.3), 0);
          W.lowGrp.rotation.z = dt > 0 ? 0.6 * eo(prog(dt, 0.6, 0.5)) : 0;
          placeSeg(W.mid, yF - 0.12, yF + 0.12, rz); W.mid.visible = dt <= 0; W.mid.scale.x = W.mid.scale.z = 1 - 0.7 * fr;
          placeSeg(W.upper, yF + 0.12, H + 0.22, rz);
          W.strands.forEach((st) => {
            const d = st.userData; const on = dt > 0 ? 1 : clamp((fr - d.th * 0.8) * 4, 0, 1);
            st.visible = on > 0.01; st.scale.set(1, 0.3 + 0.9 * on, 1);
            st.position.set(Math.cos(d.a) * 0.1, yF + d.dy + (dt > 0 ? 0.06 : 0), rz + Math.sin(d.a) * 0.1);
            st.rotation.set(Math.sin(d.a) * d.tilt, 0, -Math.cos(d.a) * d.tilt);
          });
        } else {
          rootY = wallY(s);
          const over = prog(s, tTop, tOver - tTop);
          if (over > 0) { rootY = lerp(H - 1.0, H + 0.02, eo(over)); z = lerp(0.5, -0.45, eio(over)); }
          const rx = over > 0 ? 0 : routeAt(wallD(s))[0];
          F.fig.position.set(rx, rootY, z);
          if (over < 1) climbPose(F, (wallD(Math.min(s, tTop)) / 0.55) * 2 * Math.PI, 1);
          const up = eo(prog(s, tOver + 0.05, 0.4));
          if (over >= 1) { F.fig.rotation.y = lerp(Math.PI / 2, 0.15, eio(prog(s, tOver, 0.35))); standPose(F, up); }
          const w = clamp(rootY / H, 0, 1) * 0.6 + 0.4 * up;
          W.scene.background.setRGB(0.227 + 0.32 * w, 0.255 + 0.2 * w, 0.314 - 0.04 * w); W.scene.fog.color.copy(W.scene.background);
          W.sun.material.opacity = 0.15 + 0.85 * w;
        }
        // camera: follow the climber up the face, then pull back to see the whole cliff
        const cam = W.camera;
        const followY = k === 0 ? ropeY(Math.min(s, tS)) : Math.min(rootY, H);
        const fx = k === 1 ? 0.5 * routeAt(wallD(Math.min(s, tTop)))[0] : 0;
        const look = V(0.1 + fx, followY + 1.4, 0);
        const pos = V(2.6 + fx, followY + 2.2, 8.6);
        const pb = eio(prog(s, k === 0 ? tS + 0.35 : tOver - 0.1, 0.9));
        look.lerp(V(0, H * 0.5 + (k === 1 ? 1.4 : 0.3), -0.5), pb); pos.lerp(V(4.0, H * 0.5 + (k === 1 ? 2.6 : 1.6), k === 1 ? 17.5 : 16.5), pb);
        cam.position.copy(pos); cam.lookAt(look); cam.updateMatrixWorld();
        W.key.position.set(look.x + 4, look.y + 9, 9); W.key.target.position.copy(look); W.key.target.updateMatrixWorld();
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

      // ---------------- overlays: the answer lands in the last second, then a hard cut back to the start ----------------
      tl.fromTo("#t0", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tS + 0.75);
      tl.fromTo("#t1", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tOver + 0.2);
      tl.fromTo("#hud", { scale: 1 }, { scale: 1.15, duration: 0.15, transformOrigin: "50% 50%" }, tOver);
      tl.to("#hud", { scale: 1, duration: 0.3, ease: "back.out(2)" }, tOver + 0.15);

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
