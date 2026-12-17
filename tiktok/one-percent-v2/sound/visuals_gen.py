"""One-scene loop: a lone climber takes the 1%-a-day stairs up while a laughing crowd slides down the easy ramp.
Run from the sound folder: python3 visuals_gen.py  (writes ../compositions/visuals.html)"""
import os
from common import HEAD, JS_PRE, JS_POST

DUR = 12.4
HERE = os.path.dirname(os.path.abspath(__file__))
MONO = '"JetBrains Mono", monospace'

body = f'''
    <style>
      .cap {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 54px; letter-spacing: 5px; color: #ffffff; line-height: 1.35; opacity: 0; text-shadow: 0 3px 14px rgba(0,0,0,0.8); }}
      .cap .y {{ color: #ffd23f; }}
      #hud {{ position: absolute; left: 0; top: 300px; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 44px; color: #ffffff; }}
      #hud span.p {{ background: rgba(8,10,14,0.72); padding: 6px 22px; border-radius: 14px; }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 130px">THEY SAID <span class="y">1% A DAY</span><br>IS NOTHING.</div>
      <div id="c1" class="cap" style="top: 130px">SMALL DAYS.<br><span class="y">BIG DIFFERENCE.</span></div>
      <div id="hud"><span class="p">DAY <span id="dnum" style="display: inline-block; width: 84px; text-align: left">1</span> · <span id="mul" style="color: #ffd23f; display: inline-block; width: 160px; text-align: left">×1.00</span></span></div>
    </div>
'''

js = r'''
      tl.set(["#v-bg", "#v-ov"], { opacity: 1 }, 0);
      const T = THREE;
      const END = DUR;
      const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
      const prog = (t, a, d) => clamp((t - a) / d, 0, 1);
      const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
      const eo = (x) => 1 - Math.pow(1 - x, 3);
      const sstep = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
      const mkRnd = (s0) => { let seed = s0; return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let r = Math.imul(seed ^ (seed >>> 15), 1 | seed); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; }; };
      const rnd = mkRnd(11);
      const V = (x, y, z) => new T.Vector3(x, y, z);

      const canvas = document.getElementById("v-gl");
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: true });
      renderer.setPixelRatio(1); renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace; renderer.toneMapping = T.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.15;
      renderer.shadowMap.enabled = true; renderer.shadowMap.type = T.PCFSoftShadowMap;
      const scene = new T.Scene();
      const camera = new T.PerspectiveCamera(40, 1080 / 1920, 0.1, 600);
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      const radial = (stops) => canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([k, c]) => gr.addColorStop(k, c)); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
      const glowTex = radial([[0, "rgba(255,250,230,1)"], [0.2, "rgba(255,214,120,0.85)"], [0.55, "rgba(255,170,60,0.25)"], [1, "rgba(255,140,40,0)"]]);
      const std = (o) => new T.MeshStandardMaterial(o);
      const BG = new T.Color(0x161a22);
      scene.background = BG.clone();
      scene.fog = new T.Fog(0x161a22, 18, 90);

      // sky: misty gradient, layered mountain silhouettes
      const skyTex = canvasTex(8, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#0b0e14"); gr.addColorStop(0.55, "#1e2430"); gr.addColorStop(0.75, "#3a4250"); gr.addColorStop(1, "#262b35"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
      const sky = new T.Mesh(new T.SphereGeometry(400, 24, 16), new T.MeshBasicMaterial({ map: skyTex, side: T.BackSide, fog: false })); scene.add(sky);
      for (let layer = 0; layer < 3; layer++) {
        const m = new T.MeshBasicMaterial({ color: new T.Color().setHSL(0.6, 0.14, 0.085 + layer * 0.035), fog: false });
        for (let i = 0; i < 14; i++) {
          const h = 18 + rnd() * 26 + layer * 6, r = 14 + rnd() * 16;
          const c = new T.Mesh(new T.ConeGeometry(r, h, 5), m); c.position.set(-60 + i * 11 + rnd() * 6, -14 + h / 2 + layer * 3, -90 - layer * 40); c.rotation.y = rnd() * 3; scene.add(c);
        }
      }
      const sun = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false }));
      scene.add(sun);

      const hemi = new T.HemisphereLight(0xb9c8e8, 0x14110c, 0.75); scene.add(hemi);
      const key = new T.DirectionalLight(0xffffff, 2.0); key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
      const sc = key.shadow.camera; sc.left = -12; sc.right = 12; sc.top = 12; sc.bottom = -12; sc.near = 0.5; sc.far = 60; key.shadow.bias = -0.0006;
      scene.add(key); scene.add(key.target);
      const warm = new T.DirectionalLight(0xffc060, 0.0); scene.add(warm);

      // ---------------- the curves ----------------
      const DX = 0.036, SD = 5, H0 = 0.42;          // climber: up = H0 * (1.01^d - 1)
      const DXC = 0.03, H1 = 3.2;                  // crowd: down = -H1 * (1 - 0.99^d)
      const X0 = 0.45, XC0 = -2.6;
      const yUp = (d) => H0 * (Math.pow(1.01, d) - 1);
      const yDn = (d) => -H1 * (1 - Math.pow(0.99, d));
      const tEnd = 9.0, REW = 11.4;
      const sceneTime = (t) => (t < REW ? t : REW * (1 - eio(prog(t, REW, END - REW))));
      const dayAt = (s) => 1 + 364 * Math.pow(prog(s, 0, tEnd), 1.12);

      // platform where everyone starts
      const stoneM = std({ color: 0x3a3f49, roughness: 0.9 });
      const plat = new T.Mesh(new T.BoxGeometry(4.2, 8, 4.6), stoneM); plat.position.set(-0.6, -4, -0.9); plat.receiveShadow = true; plat.castShadow = true; scene.add(plat);
      // the climber's stairs (effort): one step per SD days, z 0..1.6
      const NS = Math.ceil(365 / SD) + 1;
      const stepM = std({ color: 0xe6e2d8, roughness: 0.55 });
      const edgeM = new T.MeshBasicMaterial({ color: 0xffd23f });
      const steps = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), stepM, NS), edges = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), edgeM, NS);
      const BASE = -8;
      for (let i = 0; i < NS; i++) {
        const d0 = i * SD, x0 = X0 + d0 * DX, x1 = x0 + SD * DX, top = yUp(d0), h = top - BASE;
        steps.setMatrixAt(i, new T.Matrix4().compose(V((x0 + x1) / 2, BASE + h / 2, 0.8), new T.Quaternion(), V(x1 - x0 - 0.003, h, 1.6)));
        edges.setMatrixAt(i, new T.Matrix4().compose(V(x0 + 0.015, top + 0.008, 0.8), new T.Quaternion(), V(0.03, 0.02, 1.62)));
      }
      steps.castShadow = steps.receiveShadow = true; scene.add(steps); scene.add(edges);
      // the crowd's ramp (easy): a smooth slope down, z -3.4 .. -0.6
      const shape = new T.Shape(); shape.moveTo(XC0 + 0.4, 0);
      for (let d = 0; d <= 380; d += 4) shape.lineTo(XC0 - d * DXC, yDn(d));
      shape.lineTo(XC0 - 380 * DXC - 6, yDn(380)); shape.lineTo(XC0 - 380 * DXC - 6, BASE - 4); shape.lineTo(XC0 + 0.4, BASE - 4); shape.closePath();
      const rampG = new T.ExtrudeGeometry(shape, { depth: 2.8, bevelEnabled: false }); rampG.translate(0, 0, -3.4);
      const rampM = std({ color: 0x2b2f37, roughness: 0.35, metalness: 0.2 });
      const ramp = new T.Mesh(rampG, rampM); ramp.receiveShadow = true; scene.add(ramp);

      // milestone signs on the front of the stairs
      const MS = [30, 100, 200, 300, 365];
      const signs = MS.map((d) => {
        const v = Math.pow(1.01, d);
        const mk = (col, bg) => canvasTex(512, 128, (g, w, h) => { g.fillStyle = bg; g.fillRect(0, 0, w, h); g.fillStyle = col; g.font = "800 54px JetBrains Mono, monospace"; g.textBaseline = "middle"; g.fillText("DAY " + d, 24, h / 2); g.textAlign = "right"; g.fillText("×" + (v >= 10 ? v.toFixed(1) : v.toFixed(2)), w - 24, h / 2); });
        const off = mk("#8a909c", "rgba(14,16,22,0.92)"), on = mk("#14110a", "rgba(255,210,63,1)");
        const m = new T.Mesh(new T.PlaneGeometry(1.9, 0.475), new T.MeshBasicMaterial({ map: off, transparent: true, toneMapped: false }));
        m.position.set(X0 + d * DX - 0.9, yUp(d) - 1.15, 1.625); scene.add(m);
        return { d, m, off, on };
      });

      // ---------------- figures ----------------
      const cap = (r, l, m) => { const o = new T.Mesh(new T.CapsuleGeometry(r, l, 6, 14), m); o.castShadow = true; return o; };
      const makeFig = (bodyM, bandM, s) => {
        const fig = new T.Group(); fig.scale.setScalar(s); scene.add(fig);
        const pelvis = new T.Group(); pelvis.position.y = 0.92; fig.add(pelvis);
        const torso = new T.Group(); pelvis.add(torso);
        const chest = cap(0.17, 0.5, bodyM); chest.position.y = 0.33; torso.add(chest);
        if (bandM) { const belt = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 0.08, 18), bandM); belt.position.y = 0.42; torso.add(belt); }
        const neck = new T.Group(); neck.position.y = 0.72; torso.add(neck);
        const head = new T.Mesh(new T.SphereGeometry(0.19, 24, 18), bodyM); head.position.y = 0.2; head.castShadow = true; neck.add(head);
        const limb = (parent, x, y, z, r, l1, l2) => { const a = new T.Group(); a.position.set(x, y, z); parent.add(a); const u = cap(r, l1, bodyM); u.position.y = -l1 / 2 - r * 0.2; a.add(u); const b = new T.Group(); b.position.y = -l1 - r * 0.3; a.add(b); const lo = cap(r * 0.92, l2, bodyM); lo.position.y = -l2 / 2 - r * 0.2; b.add(lo); return { a, b }; };
        const legs = [limb(pelvis, 0, 0, 0.11, 0.075, 0.36, 0.36), limb(pelvis, 0, 0, -0.11, 0.075, 0.36, 0.36)];
        const arms = [limb(torso, 0, 0.62, 0.24, 0.06, 0.26, 0.26), limb(torso, 0, 0.62, -0.24, 0.06, 0.26, 0.26)];
        return { fig, pelvis, torso, neck, legs, arms };
      };
      const walk = (F, ph, amp, climb) => {
        F.legs.forEach((L, i) => { const p = ph + i * Math.PI; L.a.rotation.set(0, 0, amp * (0.55 * Math.sin(p) + 0.3 * climb * Math.max(0, Math.sin(p)))); L.b.rotation.set(0, 0, -amp * (0.15 + 0.75 * Math.max(0, Math.sin(p + 1.4)) + 0.35 * climb * Math.max(0, Math.sin(p)))); });
        F.arms.forEach((A, i) => { const p = ph + (i ? 0 : Math.PI); A.a.rotation.set(0, 0, -amp * 0.5 * Math.sin(p)); A.b.rotation.set(0, 0, 0.35 + 0.2 * Math.max(0, Math.sin(p))); });
        F.pelvis.position.y = 0.92 + amp * 0.035 * Math.abs(Math.sin(ph));
      };
      const heroM = std({ color: 0xf6f5f0, roughness: 0.4 });
      const goldM = std({ color: 0xffc21a, roughness: 0.4, emissive: 0x5a3a00 });
      const hero = makeFig(heroM, goldM, 1.0);
      const crowdM = std({ color: 0x14161b, roughness: 0.5, metalness: 0.1 });
      const NC = 9; const crowd = [];
      for (let i = 0; i < NC; i++) {
        const F = makeFig(crowdM, null, 0.92 + rnd() * 0.14);
        const col = i % 3, row = Math.floor(i / 3);
        crowd.push({ F, ox: -0.45 - col * 0.62 - (row % 2) * 0.3 - rnd() * 0.08, oz: -1.0 - row * 0.8 - rnd() * 0.1, t0: 3.2 + col * 0.35 + row * 0.3 + rnd() * 0.3, ph: rnd() * 6, side: rnd() < 0.5 ? 0 : 1, laugh: 0.7 + rnd() * 0.5 });
      }
      // things thrown at the climber, all falling short
      const NT = 9; const TH = [];
      const thrM = std({ color: 0x23262d, roughness: 0.8 });
      for (let i = 0; i < NT; i++) { const m = new T.Mesh(new T.BoxGeometry(0.16, 0.1, 0.12), thrM); m.castShadow = true; scene.add(m); TH.push({ m, t0: 0.35 + i * 0.42 + rnd() * 0.15, c: (i * 2) % NC, fall: 0.55 + rnd() * 0.25, r: rnd() * 6 }); }
      // the payoff: a burst at the top and labels for both ends
      const burst = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false })); scene.add(burst);
      const rayTex = canvasTex(64, 512, (g, w, h) => { const gr = g.createLinearGradient(0, h, 0, 0); gr.addColorStop(0, "rgba(255,220,140,0.9)"); gr.addColorStop(1, "rgba(255,200,100,0)"); g.fillStyle = gr; g.beginPath(); g.moveTo(w / 2 - 6, h); g.lineTo(w / 2 + 6, h); g.lineTo(w, 0); g.lineTo(0, 0); g.closePath(); g.fill(); });
      const rays = new T.Group(); scene.add(rays);
      for (let i = 0; i < 14; i++) { const r = new T.Mesh(new T.PlaneGeometry(1.4, 9), new T.MeshBasicMaterial({ map: rayTex, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, side: T.DoubleSide })); r.geometry.translate(0, 4.5, 0); r.rotation.z = (i / 14) * Math.PI * 2; rays.add(r); }
      const tagTex = (txt, col) => canvasTex(512, 160, (g, w, h) => { g.fillStyle = "rgba(8,10,14,0.85)"; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, 30); g.fill(); g.fillStyle = col; g.font = "800 96px JetBrains Mono, monospace"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(txt, w / 2, h / 2 + 4); });
      const tag = (txt, col) => { const s = new T.Sprite(new T.SpriteMaterial({ map: tagTex(txt, col), transparent: true, opacity: 0, depthTest: false, toneMapped: false, fog: false })); s.renderOrder = 10; scene.add(s); return s; };
      const tagTop = tag("×37.8", "#ffd23f"), tagLow = tag("×0.03", "#ff6b5e");

      // ---------------- per frame ----------------
      const footY = (d) => { const i = Math.floor(d / SD), f = d / SD - i; const a = yUp(i * SD), b = yUp((i + 1) * SD); return a + (b - a) * sstep(0.55, 1.0, f); };
      const heroPos = (s) => { const d = dayAt(s); return V(X0 + d * DX - 0.05, footY(d), 0.8); };
      const crowdU = (s, c) => Math.max(0, Math.min(s, tEnd) - c.t0) * 0.75;
      const surf = (x) => (x >= XC0 ? 0 : yDn((XC0 - x) / DXC));
      const crowdPos = (s, c) => { const x = c.ox - crowdU(s, c); return V(x, surf(x), c.oz); };
      const dnum = document.getElementById("dnum"), mul = document.getElementById("mul");
      const renderAt = (t) => {
        const s = sceneTime(t);
        const d = dayAt(s), v = Math.pow(1.01, d);
        const fin = prog(s, tEnd, 0.8);
        const w = clamp(Math.log(v) / Math.log(37.8), 0, 1);
        // hero
        const hp = heroPos(s);
        hero.fig.position.copy(hp);
        const climb = clamp((yUp(d + 4) - yUp(d)) / (4 * DX), 0, 3);
        const amp = s < tEnd ? 1 : 1 - eo(fin);
        walk(hero, d * DX * 9.5, amp, climb);
        hero.torso.rotation.z = -0.06 - 0.14 * clamp(climb, 0, 1) * amp;
        hero.neck.rotation.z = 0.05;
        const up = eo(prog(s, tEnd + 0.15, 0.45));
        if (up > 0) hero.arms.forEach((A, i) => { A.a.rotation.z = A.a.rotation.z * (1 - up) + 2.75 * up; A.a.rotation.x = (i ? -1 : 1) * 0.4 * up; A.b.rotation.z *= 1 - up; });
        // crowd: laugh and point first, then slide down the easy way, finally stop and look up
        crowd.forEach((c, i) => {
          const F = c.F, p = crowdPos(s, c), u = crowdU(s, c);
          F.fig.position.copy(p);
          // face the climber while laughing, turn away to walk down, at the end turn back and look up
          const away = sstep(c.t0 - 0.35, c.t0, s) * (1 - sstep(tEnd + 0.2, tEnd + 0.9, s));
          F.fig.rotation.y = Math.PI * away + (s > tEnd ? 0.35 * fin : 0);
          const moving = u > 0 && s < tEnd;
          walk(F, u * 7.5 + c.ph, moving ? 0.85 : 0, 0);
          const lg = (1 - prog(s, c.t0 + 1.2, 1.5)) * c.laugh;
          F.torso.rotation.z = lg * (0.1 * Math.sin(s * 16 + c.ph) + 0.08);
          F.neck.rotation.z = 0.3 * lg + (s > tEnd ? 0.55 * fin : 0);
          if (s < c.t0) { const A = F.arms[c.side]; A.a.rotation.set(0, 0, 1.75 + 0.08 * Math.sin(s * 16 + c.ph)); A.b.rotation.z = 0.15; const B = F.arms[1 - c.side]; B.a.rotation.set(0, 0, 0.2); B.b.rotation.z = -1.4; }
        });
        const dkC = clamp(-crowdPos(s, crowd[4]).y / 3, 0, 1);
        crowdM.color.setRGB(0.075 - 0.04 * dkC, 0.08 - 0.04 * dkC, 0.095 - 0.045 * dkC);
        // thrown things
        TH.forEach((o) => {
          const c = crowd[o.c]; const u = (s - o.t0) / 0.85;
          if (u < 0) { o.m.visible = false; return; }
          o.m.visible = true;
          const p0 = crowdPos(o.t0, c).add(V(0.1, 1.5, 0)); const tgt = heroPos(o.t0);
          const p1 = V(p0.x + (tgt.x - p0.x) * o.fall, 0, 0.6 + (p0.z - 0.6) * 0.2); p1.y = p1.x > X0 ? footY((p1.x - X0) / DX) + 0.05 : 0.05;
          const k = Math.min(1, u);
          const p = p0.clone().lerp(p1, k); p.y += 1.6 * Math.sin(Math.PI * k);
          o.m.position.copy(p); o.m.rotation.set(o.r + k * 9, o.r * 2 + k * 6, 0);
        });
        // signs light up when the climber passes them
        signs.forEach((g) => { g.m.material.map = d >= g.d - 0.5 ? g.on : g.off; });
        // light and colour follow the climb
        scene.background.copy(BG).lerp(new T.Color(0x3a2c1c), 0.55 * w);
        scene.fog.color.copy(scene.background);
        warm.intensity = 2.2 * w; hemi.intensity = 0.75 + 0.25 * w;
        sun.position.set(X0 + 365 * DX + 8, yUp(365) + 10, -60); sun.scale.setScalar(70); sun.material.opacity = 0.1 + 0.9 * w;
        // payoff
        const b = prog(s, tEnd - 0.05, 0.25) * (1 - 0.6 * prog(s, tEnd + 0.4, 1.2));
        burst.position.copy(hp).add(V(0, 1.3, 0.3)); burst.material.opacity = 0.75 * b; burst.scale.setScalar(1.5 + 4 * eo(prog(s, tEnd - 0.05, 0.6)));
        rays.position.copy(hp).add(V(0, 1.3, -0.4)); rays.rotation.z = s * 0.25; rays.scale.setScalar(0.4 + 1.2 * eo(prog(s, tEnd, 0.8)));
        rays.children.forEach((r) => { r.material.opacity = 0.4 * b; });
        // camera: close on the start, then rides up with the climber, finally pulls back to show both ends
        const lookF = V(hp.x - 0.6, hp.y + 0.6, 0.0);
        const look0 = V(-1.15, 1.2, -1.0);
        const fw = eio(prog(s, 0.9, 2.2));
        let look = look0.clone().lerp(lookF, fw);
        let pos = look.clone().add(V(0.8, 1.0 + 0.6 * (1 - fw) + 0.15 * Math.max(0, hp.y), 9.2 + 3.6 * (1 - fw) + 0.25 * Math.max(0, hp.y)));
        const pb = eio(prog(s, tEnd + 0.35, 1.5));
        if (pb > 0) {
          const top = heroPos(tEnd), low = crowdPos(tEnd, crowd[4]);
          const lookB = V((top.x + low.x) / 2, (top.y + 2 + low.y - 1) / 2, -0.5);
          const hgt = Math.max(top.y + 5 - low.y, (top.x - low.x + 7) / (1080 / 1920)) * 1.12;
          const posB = lookB.clone().add(V(0, 1.5, hgt / (2 * Math.tan((20 * Math.PI) / 180))));
          look = look.lerp(lookB, pb); pos = pos.lerp(posB, pb);
        }
        camera.position.copy(pos); camera.lookAt(look); camera.updateMatrixWorld();
        const tg = eo(prog(s, tEnd + 0.9, 0.35));
        tagTop.position.copy(hp).add(V(0, 0.09 * camera.position.distanceTo(hp), 0.5)); const camD = camera.position.distanceTo(hp); tagTop.scale.set(0.11 * camD, 0.034 * camD, 1); tagTop.material.opacity = tg;
        const lowC = crowdPos(s, crowd[4]); tagLow.position.set(lowC.x, lowC.y + 0.09 * camera.position.distanceTo(lowC), lowC.z + 1); tagLow.scale.set(0.11 * camD, 0.034 * camD, 1); tagLow.material.opacity = tg;
        key.position.copy(look).add(V(4, 9, 8)); key.target.position.copy(look); key.target.updateMatrixWorld();
        const kb = pb > 0 ? 1 + 2.5 * pb : 1; sc.left = -12 * kb; sc.right = 12 * kb; sc.top = 12 * kb; sc.bottom = -12 * kb; sc.far = 60 * kb; sc.updateProjectionMatrix();
        warm.position.copy(hp).add(V(6, 8, -6));
        dnum.textContent = Math.round(d);
        mul.textContent = "×" + (v >= 10 ? v.toFixed(1) : v.toFixed(2));
        renderer.render(scene, camera);
      };

      // ---------------- overlays ----------------
      tl.set("#c0", { opacity: 1 }, 0);
      tl.to("#c0", { opacity: 0, duration: 0.18 }, tEnd + 0.15);
      tl.fromTo("#c1", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }, tEnd + 0.4);
      tl.to("#c1", { opacity: 0, duration: 0.18 }, REW + 0.05);
      tl.set("#c0", { opacity: 0 }, REW + 0.1);
      tl.to("#c0", { opacity: 1, duration: 0.3 }, END - 0.45);
      tl.fromTo("#hud", { scale: 1 }, { scale: 1.18, duration: 0.15, transformOrigin: "50% 50%" }, tEnd);
      tl.to("#hud", { scale: 1, duration: 0.3, ease: "back.out(2)" }, tEnd + 0.15);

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
