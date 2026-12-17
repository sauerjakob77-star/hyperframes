"""Split-screen loop: 1% better every day (top) vs 1% worse every day (bottom), DAY 1 -> 365.
Run from the sound folder: python3 visuals_gen.py  (writes ../compositions/visuals.html)"""
import os
from common import HEAD, JS_PRE, JS_POST

DUR = 11.6
HERE = os.path.dirname(os.path.abspath(__file__))
MONO = '"JetBrains Mono", monospace'

body = f'''
    <style>
      .cap {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; letter-spacing: 5px; color: #ffffff; line-height: 1.35; opacity: 0; }}
      .cap .y {{ color: #ffd23f; }}
      .plbl {{ position: absolute; left: 30px; font-family: {MONO}; font-weight: 800; font-size: 34px; letter-spacing: 4px; color: #ffffff; background: rgba(0,0,0,0.55); padding: 2px 12px; border-radius: 8px; }}
      .mult {{ position: absolute; left: 30px; font-family: {MONO}; font-weight: 800; font-size: 64px; letter-spacing: 1px; background: rgba(0,0,0,0.6); padding: 0 18px; border-radius: 12px; }}
      #clock {{ position: absolute; left: 430px; top: 862px; width: 220px; height: 156px; }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 120px">WHAT DOES <span class="y">1%</span> A DAY<br>REALLY CHANGE?</div>
      <div id="c1" class="cap" style="top: 120px">SMALL DAYS.<br><span class="y">BIG DIFFERENCE.</span></div>
      <div class="plbl" style="top: 312px; color: #ffd23f">1% BETTER EVERY DAY</div>
      <div class="plbl" style="top: 1032px; color: #ff6b5e">1% WORSE EVERY DAY</div>
      <div id="m0" class="mult" style="top: 772px; color: #ffd23f">×1.00</div>
      <div id="m1" class="mult" style="top: 1492px; color: #ff6b5e">×1.00</div>
      <svg id="clock" viewBox="0 0 220 156">
        <rect x="10" y="8" width="200" height="140" rx="70" fill="#0b0d12" stroke="#2a2f3a" stroke-width="4" />
        <text id="dlab" x="110" y="62" text-anchor="middle" font-family={MONO.replace('"', "'")} font-weight="700" font-size="24" letter-spacing="4" fill="#9aa3b5">DAY</text>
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
      const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
      const eo = (x) => 1 - Math.pow(1 - x, 3);
      const sstep = (a, b, x) => { const u = clamp((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u); };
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
      renderer.toneMappingExposure = 1.1;
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = T.PCFSoftShadowMap;
      renderer.setClearColor(0x000000, 1);
      renderer.autoClear = false;
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      const radial = (stops) => canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([k, c]) => gr.addColorStop(k, c)); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
      const glowTex = radial([[0, "rgba(255,250,230,1)"], [0.2, "rgba(255,214,120,0.8)"], [0.55, "rgba(255,160,60,0.22)"], [1, "rgba(255,120,40,0)"]]);
      const std = (o) => new T.MeshStandardMaterial(o);

      // ---------------- the day curve ----------------
      const DX = 0.075;           // ground covered per day
      const SD = 3;               // days per stair step
      const H0 = 0.42, H1 = 2.6;  // height scales: up = H0 * (1.01^d - 1), down = -H1 * (1 - 0.99^d)
      const yUp = (d) => H0 * (Math.pow(1.01, d) - 1);
      const yDn = (d) => -H1 * (1 - Math.pow(0.99, d));
      const tD = 0.0, tEnd = 9.2, REW = 10.6;
      const sceneTime = (t) => (t < REW ? t : REW * (1 - eio(prog(t, REW, END - REW))));
      const dayAt = (s) => 1 + 364 * Math.pow(prog(s, tD, tEnd - tD), 1.12);

      // ---------------- one world: 0 = better (up), 1 = worse (down) ----------------
      const buildWorld = (k) => {
        const scene = new T.Scene();
        const yF = k === 0 ? yUp : yDn;
        scene.background = new T.Color(k === 0 ? 0x10141f : 0x10141f);
        scene.fog = new T.Fog(0x10141f, 14, 60);
        const hemi = new T.HemisphereLight(0xc8d6ff, 0x1a1712, 0.9); scene.add(hemi);
        const key = new T.DirectionalLight(0xffffff, 2.4); key.position.set(4, 9, 8); key.castShadow = true;
        key.shadow.mapSize.set(2048, 2048); const sc = key.shadow.camera; sc.left = -14; sc.right = 14; sc.top = 14; sc.bottom = -14; sc.near = 0.5; sc.far = 60; key.shadow.bias = -0.0006;
        scene.add(key); scene.add(key.target);
        const rim = new T.DirectionalLight(k === 0 ? 0xffc870 : 0xff5040, 1.2); rim.position.set(-6, 4, -6); scene.add(rim);
        // the ground before day 1 and a faint grid behind
        const floorM = std({ color: 0x2a2f3a, roughness: 0.9 });
        const floor = new T.Mesh(new T.BoxGeometry(30, 0.4, 3.2), floorM); floor.position.set(-15.2, -0.2, 0); floor.receiveShadow = true; scene.add(floor);
        const grid = new T.GridHelper(200, 100, 0x2a3142, 0x1c2230); grid.rotation.x = Math.PI / 2; grid.position.set(10, 0, -6); scene.add(grid);
        // stairs: one step per SD days
        const NS = Math.ceil(365 / SD) + 1;
        const stepM = std({ color: k === 0 ? 0xe9e6df : 0x3a3f4a, roughness: 0.6 });
        const edgeM = new T.MeshBasicMaterial({ color: k === 0 ? 0xffd23f : 0xff4a3d });
        const steps = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), stepM, NS);
        const edges = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), edgeM, NS);
        const BASE = k === 0 ? -0.4 : -4.5;
        for (let i = 0; i < NS; i++) {
          const d0 = i * SD, d1 = d0 + SD; const x0 = d0 * DX, x1 = d1 * DX; const top = yF(d0);
          const h = top - BASE;
          steps.setMatrixAt(i, new T.Matrix4().compose(V((x0 + x1) / 2, BASE + h / 2, 0), new T.Quaternion(), V(x1 - x0 - 0.004, h, 2.6)));
          edges.setMatrixAt(i, new T.Matrix4().compose(V(x0 + 0.025, top + 0.01, 0), new T.Quaternion(), V(0.05, 0.03, 2.62)));
        }
        steps.castShadow = true; steps.receiveShadow = true; scene.add(steps); scene.add(edges);
        // the goal: a soft sun for the top, darkness for the bottom
        const W = { scene, key, rim, hemi, yF, steps, edges };
        if (k === 0) {
          const sun = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, opacity: 0 }));
          sun.position.set(365 * DX + 6, yUp(365) + 4, -20); sun.scale.setScalar(26); scene.add(sun); W.sun = sun;
        }
        // ---------------- the figure (my own design: rounded white, a coloured band) ----------------
        const body = std({ color: 0xf4f4f2, roughness: 0.45 });
        const band = std({ color: k === 0 ? 0xffc21a : 0xe2382c, roughness: 0.5, emissive: k === 0 ? 0x3a2600 : 0x2a0400 });
        const cap = (r, l, m) => { const o = new T.Mesh(new T.CapsuleGeometry(r, l, 6, 14), m); o.castShadow = true; return o; };
        const fig = new T.Group(); scene.add(fig);
        const pelvis = new T.Group(); pelvis.position.y = 0.92; fig.add(pelvis);
        const torso = new T.Group(); pelvis.add(torso);
        const chest = cap(0.17, 0.5, body); chest.position.y = 0.33; torso.add(chest);
        const belt = new T.Mesh(new T.CylinderGeometry(0.18, 0.18, 0.08, 18), band); belt.position.y = 0.42; torso.add(belt);
        const neck = new T.Group(); neck.position.y = 0.72; torso.add(neck);
        const head = new T.Mesh(new T.SphereGeometry(0.19, 24, 18), body); head.position.y = 0.2; head.castShadow = true; neck.add(head);
        const limb = (parent, x, y, z, r, l1, l2) => {
          const a = new T.Group(); a.position.set(x, y, z); parent.add(a);
          const u = cap(r, l1, body); u.position.y = -l1 / 2 - r * 0.2; a.add(u);
          const b = new T.Group(); b.position.y = -l1 - r * 0.3; a.add(b);
          const lo = cap(r * 0.92, l2, body); lo.position.y = -l2 / 2 - r * 0.2; b.add(lo);
          return { a, b };
        };
        const legs = [limb(pelvis, 0, 0, 0.11, 0.075, 0.36, 0.36), limb(pelvis, 0, 0, -0.11, 0.075, 0.36, 0.36)];
        const arms = [limb(torso, 0, 0.62, 0.24, 0.06, 0.26, 0.26), limb(torso, 0, 0.62, -0.24, 0.06, 0.26, 0.26)];
        W.fig = { fig, pelvis, torso, neck, legs, arms };
        W.camera = new T.PerspectiveCamera(36, PW / PH, 0.1, 400);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      // height of the figure on the stairs: stand on the tread, step up/down near its end
      const footY = (W, d) => {
        const i = Math.floor(d / SD), f = d / SD - i;
        const a = W.yF(i * SD), b = W.yF((i + 1) * SD);
        return a + (b - a) * sstep(0.55, 1.0, f);
      };
      const mEls = [document.getElementById("m0"), document.getElementById("m1")];
      const dnum = document.getElementById("dnum");
      const fmt = (v) => "×" + (v >= 10 ? v.toFixed(1) : v.toFixed(2));

      const renderWorld = (k, s, t) => {
        const W = WORLDS[k], F = W.fig;
        const d = dayAt(s);
        const walking = s < tEnd;
        const x = d * DX - 0.2;
        const y = footY(W, d);
        const fin = prog(s, tEnd, 0.8);
        F.fig.position.set(x, y, 0);
        // walk cycle (phase from the distance), slowing to a stop at the end
        const ph = d * DX * 5.2;
        const amp = walking ? 1 : 1 - eo(fin);
        const climb = k === 0 ? clamp((W.yF(d + 3) - W.yF(d)) / (3 * DX), 0, 3) : 0;
        F.legs.forEach((L, i) => {
          const p = ph + i * Math.PI;
          L.a.rotation.z = amp * (0.55 * Math.sin(p) + 0.25 * climb * Math.max(0, Math.sin(p)));
          L.b.rotation.z = -amp * (0.15 + 0.75 * Math.max(0, Math.sin(p + 1.4)) + 0.3 * climb * Math.max(0, Math.sin(p)));
        });
        F.pelvis.position.y = 0.92 + amp * 0.035 * Math.abs(Math.sin(ph));
        // posture: better stands taller, worse slumps more and more
        const down = k === 1 ? 1 - Math.pow(0.99, d) : 0;
        F.torso.rotation.z = k === 0 ? -0.08 - 0.12 * clamp(climb, 0, 1) * amp : -0.1 - 0.42 * down;
        F.neck.rotation.z = k === 0 ? 0.08 : -0.15 - 0.55 * down;
        F.arms.forEach((A, i) => {
          const p = ph + (i ? 0 : Math.PI);
          let sh = -amp * 0.5 * Math.sin(p) * (k === 1 ? 1 - 0.7 * down : 1);
          let el = 0.35 + 0.2 * Math.max(0, Math.sin(p));
          if (k === 0) { const up = eo(prog(s, tEnd + 0.3, 0.5)); sh = sh * (1 - up) + up * (i ? 2.7 : 2.8) * 1; el = el * (1 - up) + 0.15 * up; A.a.rotation.x = (i ? -1 : 1) * 0.35 * up; }
          else { sh = sh + 0.15 * down; A.a.rotation.x = 0; }
          A.a.rotation.z = sh; A.b.rotation.z = el;
        });
        if (k === 1) { const sit = eo(prog(s, tEnd + 0.4, 0.7)); F.pelvis.position.y -= 0.45 * sit; F.legs.forEach((L) => { L.a.rotation.z += 1.35 * sit; L.b.rotation.z -= 1.6 * sit; }); F.torso.rotation.z -= 0.25 * sit; }
        // light and colour follow the curve
        const v = k === 0 ? Math.pow(1.01, d) : Math.pow(0.99, d);
        if (k === 0) {
          const w = clamp(Math.log(v) / Math.log(37.8), 0, 1);
          W.scene.background.setRGB(0.063 + 0.32 * w, 0.078 + 0.18 * w, 0.122 + 0.04 * w);
          W.scene.fog.color.copy(W.scene.background);
          W.sun.material.opacity = 0.15 + 0.85 * w; W.rim.intensity = 1.2 + 2.5 * w;
          W.key.intensity = 2.4;
        } else {
          const w = 1 - v;
          W.scene.background.setRGB(0.063 * (1 - 0.7 * w), 0.078 * (1 - 0.7 * w), 0.122 * (1 - 0.7 * w));
          W.scene.fog.color.copy(W.scene.background); W.scene.fog.far = 60 - 48 * w; W.scene.fog.near = 14 - 10 * w;
          W.key.intensity = 2.4 * (1 - 0.78 * w); W.hemi.intensity = 0.9 * (1 - 0.8 * w);
        }
        // camera
        const cam = W.camera;
        let look, off;
        if (k === 0) {
          const yy = Math.max(0, y);
          look = V(x - 0.8 - 0.42 * yy, 1.1 + 0.62 * yy, 0);
          off = V(1.2 + 0.05 * yy, 0.6 + 0.12 * yy, 6.6 + 1.12 * yy);
        } else {
          look = V(x - 0.9, y + 0.85, 0);
          off = V(1.0, 0.9 + 0.6 * eo(fin), 6.4 - 0.8 * eo(fin));
        }
        cam.position.copy(look).add(off); cam.lookAt(look); cam.updateMatrixWorld();
        W.key.position.set(look.x + 4, look.y + 9, 8); W.key.target.position.copy(look); W.key.target.updateMatrixWorld();
        mEls[k].textContent = fmt(v);
        const P = PANELS[k];
        renderer.setViewport(0, 1920 - P.top - PH, PW, PH); renderer.setScissor(0, 1920 - P.top - PH, PW, PH);
        renderer.render(W.scene, cam);
        return d;
      };
      const renderAt = (t) => {
        const s = sceneTime(t);
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        const d = renderWorld(0, s, t); renderWorld(1, s, t);
        renderer.setScissorTest(false);
        dnum.textContent = Math.round(d);
      };

      // ---------------- overlays ----------------
      tl.set("#c0", { opacity: 1 }, 0);
      tl.to("#c0", { opacity: 0, duration: 0.18 }, tEnd + 0.1);
      tl.fromTo("#c1", { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }, tEnd + 0.35);
      tl.to("#c1", { opacity: 0, duration: 0.18 }, REW + 0.05);
      tl.set("#c0", { opacity: 0 }, REW + 0.1);
      tl.to("#c0", { opacity: 1, duration: 0.3 }, END - 0.45);
      tl.fromTo(["#m0", "#m1"], { scale: 1 }, { scale: 1.25, duration: 0.18, ease: "power2.out", transformOrigin: "0% 50%" }, tEnd);
      tl.to(["#m0", "#m1"], { scale: 1, duration: 0.3, ease: "back.out(2)" }, tEnd + 0.18);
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
