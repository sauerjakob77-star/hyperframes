"""Split-screen visuals: the same runaway truck hits a steel wall (top) and a gravel lane (bottom).
Run from the sound folder: python3 visuals_gen.py  (writes ../compositions/visuals.html)"""
import os
from common import HEAD, JS_PRE, JS_POST

DUR = 10.2
HERE = os.path.dirname(os.path.abspath(__file__))

MONO = '"JetBrains Mono", monospace'
body = f'''
    <style>
      .cap {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 46px; letter-spacing: 5px; color: #ffffff; line-height: 1.35; opacity: 0; }}
      .cap .y {{ color: #ffd23f; }}
      .plbl {{ position: absolute; left: 30px; background: rgba(0,0,0,0.55); padding: 2px 12px; border-radius: 8px; font-family: {MONO}; font-weight: 800; font-size: 34px; letter-spacing: 5px; color: #ffffff; text-shadow: 0 2px 8px rgba(0,0,0,0.7); }}
      .psub {{ position: absolute; left: 30px; font-family: {MONO}; font-weight: 800; font-size: 32px; letter-spacing: 2px; opacity: 0; background: rgba(0,0,0,0.72); padding: 3px 14px; border-radius: 8px; }}
      .phud {{ position: absolute; left: 30px; font-family: {MONO}; font-weight: 800; font-size: 40px; color: #ffffff; background: rgba(0,0,0,0.62); padding: 4px 16px; border-radius: 10px; }}
      .pres {{ position: absolute; right: 150px; font-family: {MONO}; font-weight: 800; font-size: 40px; letter-spacing: 3px; padding: 6px 18px; border-radius: 10px; opacity: 0; background: rgba(0,0,0,0.7); }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 150px">BRAKES GONE. <span class="y">110 KM/H.</span><br>WALL OR GRAVEL?</div>
      <div id="c1" class="cap" style="top: 150px">SAME TRUCK. SAME SPEED.<br><span class="y">DIFFERENT ENDING.</span></div>
      <div id="c2" class="cap" style="top: 150px">THAT GRAVEL LANE IS A<br><span class="y">RUNAWAY TRUCK RAMP.</span></div>
      <div class="plbl" style="top: 352px">STEEL WALL</div>
      <div id="s0" class="psub" style="top: 405px; color: #ff6b5e">STOPS IN 1 METER</div>
      <div class="plbl" style="top: 997px">GRAVEL LANE</div>
      <div id="s1" class="psub" style="top: 1050px; color: #5ee08a">STOPS OVER 100+ METERS</div>
      <div class="phud" style="top: 872px"><span id="k0" style="display: inline-block; width: 78px; text-align: right">110</span> km/h</div>
      <div class="phud" style="top: 1517px"><span id="k1" style="display: inline-block; width: 78px; text-align: right">110</span> km/h</div>
      <div id="r0" class="pres" style="top: 868px; color: #ff5a4f">✗ DEADLY</div>
      <div id="r1" class="pres" style="top: 1513px; color: #5ee08a">✓ SURVIVABLE</div>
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
      const mkRnd = (s0) => { let seed = s0; return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let r = Math.imul(seed ^ (seed >>> 15), 1 | seed); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; }; };
      const V = (x, y, z) => new T.Vector3(x, y, z);

      // panels: top y 330..950, bottom 975..1595 (CSS px); WebGL y is from the bottom
      const PW = 1080, PH = 620;
      const PANELS = [{ top: 330 }, { top: 975 }];
      const canvas = document.getElementById("v-gl");
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: false, preserveDrawingBuffer: true });
      renderer.setPixelRatio(1);
      renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace;
      renderer.toneMapping = T.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.05;
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = T.PCFSoftShadowMap;
      renderer.setClearColor(0x000000, 1);
      renderer.autoClear = false;

      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      const radial = (stops) => canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([k, c]) => gr.addColorStop(k, c)); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
      const glowTex = radial([[0, "rgba(255,255,255,1)"], [0.25, "rgba(255,200,110,0.85)"], [0.6, "rgba(255,110,30,0.28)"], [1, "rgba(255,80,20,0)"]]);
      const smokeTex = radial([[0, "rgba(120,120,126,0.85)"], [0.5, "rgba(100,100,106,0.4)"], [1, "rgba(90,90,96,0)"]]);
      const dustTex = radial([[0, "rgba(205,185,150,0.9)"], [0.5, "rgba(190,170,135,0.45)"], [1, "rgba(180,160,125,0)"]]);
      const skyTex = canvasTex(8, 512, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#5f9ee0"); gr.addColorStop(0.45, "#a9cdee"); gr.addColorStop(0.62, "#e8eef0"); gr.addColorStop(1, "#e8eef0"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
      const rndT = mkRnd(7);
      const asphaltTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#3b3d41"; g.fillRect(0, 0, w, h); for (let i = 0; i < 9000; i++) { const v = 45 + rndT() * 40; g.fillStyle = `rgb(${v},${v},${v + 3})`; g.fillRect(rndT() * w, rndT() * h, 2, 2); } });
      asphaltTex.wrapS = asphaltTex.wrapT = T.RepeatWrapping; asphaltTex.repeat.set(30, 2);
      const gravelTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = "#a89a83"; g.fillRect(0, 0, w, h); for (let i = 0; i < 5000; i++) { const v = rndT(); const r = 2 + rndT() * 5; g.fillStyle = v < 0.33 ? "#8b8070" : v < 0.66 ? "#c9bca4" : "#9c9384"; g.beginPath(); g.arc(rndT() * w, rndT() * h, r, 0, Math.PI * 2); g.fill(); g.fillStyle = "rgba(60,50,40,0.25)"; } });
      gravelTex.wrapS = gravelTex.wrapT = T.RepeatWrapping; gravelTex.repeat.set(14, 1.2);
      const grassTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#6f7d45"; g.fillRect(0, 0, w, h); for (let i = 0; i < 4000; i++) { const v = rndT(); g.fillStyle = v < 0.5 ? "#62703c" : v < 0.8 ? "#7d8a50" : "#8a8558"; g.fillRect(rndT() * w, rndT() * h, 3, 3); } });
      grassTex.wrapS = grassTex.wrapT = T.RepeatWrapping; grassTex.repeat.set(60, 20);
      const hazTex = canvasTex(256, 64, (g, w, h) => { g.fillStyle = "#f2c230"; g.fillRect(0, 0, w, h); g.fillStyle = "#141414"; for (let k = -2; k < 10; k++) { g.beginPath(); g.moveTo(k * 32, 0); g.lineTo(k * 32 + 16, 0); g.lineTo(k * 32 + 16 + h, h); g.lineTo(k * 32 + h, h); g.closePath(); g.fill(); } });
      hazTex.wrapS = T.RepeatWrapping;
      const trailerTex = canvasTex(1024, 256, (g, w, h) => { g.fillStyle = "#f3f4f6"; g.fillRect(0, 0, w, h); g.fillStyle = "#d9dce1"; for (let x = 0; x < w; x += 24) g.fillRect(x, 0, 3, h); g.fillStyle = "#1e6fd9"; g.fillRect(0, h * 0.72, w, h * 0.1); g.fillStyle = "#f2b01e"; g.fillRect(0, h * 0.84, w, h * 0.04); });

      const std = (o) => new T.MeshStandardMaterial(o);
      const MAT = {
        cab: std({ color: 0xd8262b, roughness: 0.32, metalness: 0.45 }),
        cabDark: std({ color: 0x23262b, roughness: 0.6, metalness: 0.5 }),
        chrome: std({ color: 0xdfe3e8, roughness: 0.18, metalness: 0.95 }),
        glass: std({ color: 0x1d3550, roughness: 0.05, metalness: 0.6 }),
        tyre: std({ color: 0x18181a, roughness: 0.85 }),
        rim: std({ color: 0xb9bec6, roughness: 0.3, metalness: 0.9 }),
        trailer: std({ map: trailerTex, roughness: 0.5, metalness: 0.2 }),
        trailerEnd: std({ color: 0xe9ebee, roughness: 0.5, metalness: 0.2 }),
        chassis: std({ color: 0x2a2c30, roughness: 0.7, metalness: 0.6 }),
        head: new T.MeshBasicMaterial({ color: 0xfff6de }),
        brake: std({ color: 0x2b1a12, emissive: 0xff5a10, emissiveIntensity: 0, roughness: 0.6 }),
      };

      // ---------------- one world (kind 0 = steel wall, 1 = gravel lane) ----------------
      const buildWorld = (kind) => {
        const rnd = mkRnd(31 + kind);
        const scene = new T.Scene();
        scene.fog = new T.Fog(0xdde8ef, 60, 260);
        const sky = new T.Mesh(new T.SphereGeometry(300, 24, 16), new T.MeshBasicMaterial({ map: skyTex, side: T.BackSide, fog: false }));
        scene.add(sky);
        const hemi = new T.HemisphereLight(0xcfe4ff, 0x5a5040, 1.15); scene.add(hemi);
        const sun = new T.DirectionalLight(0xfff1dc, 2.6); sun.position.set(10, 22, 14); sun.castShadow = true;
        sun.shadow.mapSize.set(2048, 2048); const sc = sun.shadow.camera; sc.left = -26; sc.right = 26; sc.top = 18; sc.bottom = -18; sc.near = 1; sc.far = 90; sun.shadow.bias = -0.0005;
        scene.add(sun); scene.add(sun.target);
        // ground, road
        const ground = new T.Mesh(new T.PlaneGeometry(600, 200), std({ map: grassTex, roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.position.set(0, -0.02, -40); ground.receiveShadow = true; scene.add(ground);
        const road = new T.Mesh(new T.PlaneGeometry(260, 8), std({ map: asphaltTex, roughness: 0.9 })); road.rotation.x = -Math.PI / 2; road.position.set(-130, 0.0, 0); road.receiveShadow = true; scene.add(road);
        const lineM = std({ color: 0xf4f1e6, roughness: 0.7 });
        for (let i = 0; i < 40; i++) { const d = new T.Mesh(new T.PlaneGeometry(3, 0.16), lineM); d.rotation.x = -Math.PI / 2; d.position.set(-4 - i * 7, 0.01, -1.9); d.receiveShadow = true; scene.add(d); }
        for (const z of [-3.8, 3.8]) { const e = new T.Mesh(new T.PlaneGeometry(260, 0.14), lineM); e.rotation.x = -Math.PI / 2; e.position.set(-130, 0.012, z); scene.add(e); }
        // guard rail on the far side
        const railM = std({ color: 0xc9ced4, roughness: 0.35, metalness: 0.85 });
        const rail = new T.Mesh(new T.BoxGeometry(260, 0.32, 0.08), railM); rail.position.set(-130, 0.75, -4.6); rail.castShadow = true; scene.add(rail);
        const postG = new T.BoxGeometry(0.12, 0.8, 0.12);
        const posts = new T.InstancedMesh(postG, railM, 70);
        for (let i = 0; i < 70; i++) posts.setMatrixAt(i, new T.Matrix4().setPosition(-2 - i * 3.6, 0.4, -4.6));
        posts.castShadow = true; scene.add(posts);
        // mountains and pines
        const mtM = std({ color: 0x7f8c94, roughness: 1, flatShading: true });
        const snowM = std({ color: 0xf6f8fb, roughness: 0.9, flatShading: true });
        for (let i = 0; i < 9; i++) {
          const h = 45 + rnd() * 45, r = 40 + rnd() * 30;
          const m = new T.Mesh(new T.ConeGeometry(r, h, 7), mtM); m.position.set(-150 + i * 40 + rnd() * 15, h / 2 - 2, -120 - rnd() * 50); m.rotation.y = rnd() * 3; scene.add(m);
          const s = new T.Mesh(new T.ConeGeometry(r * 0.28, h * 0.28, 7), snowM); s.position.set(m.position.x, h - 2 - h * 0.14 + 0.3, m.position.z); s.rotation.y = m.rotation.y; scene.add(s);
        }
        const pineM = std({ color: 0x2f5a37, roughness: 0.95, flatShading: true });
        const trunkM = std({ color: 0x4a3626, roughness: 1 });
        const NP = 120; const pines = new T.InstancedMesh(new T.ConeGeometry(1.3, 4.6, 7), pineM, NP); const trunks = new T.InstancedMesh(new T.CylinderGeometry(0.2, 0.25, 1.2, 6), trunkM, NP);
        for (let i = 0; i < NP; i++) {
          const x = -150 + rnd() * 230, z = -8 - rnd() * 45, s = 0.8 + rnd() * 0.9;
          pines.setMatrixAt(i, new T.Matrix4().compose(V(x, 1.1 * s + 2.3 * s, z), new T.Quaternion(), V(s, s, s)));
          trunks.setMatrixAt(i, new T.Matrix4().compose(V(x, 0.6 * s, z), new T.Quaternion(), V(s, s, s)));
        }
        pines.castShadow = true; scene.add(pines); scene.add(trunks);
        // the end of the road
        const W = { scene, sun };
        if (kind === 0) {
          const conM = std({ color: 0x9a9da2, roughness: 0.9 });
          const steelM = std({ color: 0x4d5560, roughness: 0.35, metalness: 0.85 });
          const wall = new T.Mesh(new T.BoxGeometry(1.4, 4.2, 6.4), conM); wall.position.set(0.7, 2.1, 0); wall.castShadow = wall.receiveShadow = true; scene.add(wall);
          for (let i = 0; i < 4; i++) { const b = new T.Mesh(new T.BoxGeometry(0.35, 4.4, 0.35), steelM); b.position.set(-0.15, 2.2, -2.9 + i * 1.93); b.castShadow = true; scene.add(b); }
          for (const y of [1.1, 2.3, 3.5]) { const b = new T.Mesh(new T.BoxGeometry(0.3, 0.42, 6.6), steelM); b.position.set(-0.32, y, 0); b.castShadow = true; scene.add(b); }
          const band = new T.Mesh(new T.PlaneGeometry(6.4, 0.6), std({ map: hazTex, roughness: 0.7 })); hazTex.repeat.set(4, 1); band.rotation.y = -Math.PI / 2; band.position.set(-0.48, 0.5, 0); scene.add(band);
          W.wall = wall;
        } else {
          // the road bends away to the left (far side); the gravel lane goes straight on
          const road2 = new T.Mesh(new T.PlaneGeometry(120, 8), std({ map: asphaltTex, roughness: 0.9 })); road2.rotation.x = -Math.PI / 2; road2.rotation.z = 0.22; road2.position.set(55, 0.003, -18); road2.receiveShadow = true; scene.add(road2);
          const bed = new T.Mesh(new T.BoxGeometry(80, 0.2, 5.2), std({ map: gravelTex, roughness: 1 })); bed.position.set(40, 0.02, 0); bed.receiveShadow = true; scene.add(bed);
          const curbM = std({ map: hazTex, roughness: 0.7 });
          for (const z of [-2.85, 2.85]) { const c = new T.Mesh(new T.BoxGeometry(80, 0.4, 0.4), [curbM, curbM, curbM, curbM, curbM, curbM]); c.position.set(40, 0.2, z); c.castShadow = c.receiveShadow = true; scene.add(c); }
          // loose pebbles on top so the wheels visibly sink in
          const NPb = 2600; const pb = new T.InstancedMesh(new T.IcosahedronGeometry(1, 0), std({ color: 0xffffff, roughness: 0.95, flatShading: true }), NPb);
          for (let i = 0; i < NPb; i++) {
            const s = 0.06 + rnd() * 0.12; const q = new T.Quaternion().setFromEuler(new T.Euler(rnd() * 6, rnd() * 6, 0));
            pb.setMatrixAt(i, new T.Matrix4().compose(V(rnd() * 70, 0.12 + rnd() * 0.08, (rnd() - 0.5) * 5.0), q, V(s, s * 0.7, s)));
            const v = rnd(); pb.setColorAt(i, new T.Color(v < 0.3 ? 0x8f8676 : v < 0.6 ? 0xcdbfa5 : v < 0.85 ? 0xa59a87 : 0x76706a));
          }
          pb.receiveShadow = true; scene.add(pb);
          const barM = std({ color: 0xf0a020, roughness: 0.5 });
          for (let i = 0; i < 3; i++) { const b = new T.Mesh(new T.CylinderGeometry(0.55, 0.55, 1.2, 16), barM); b.position.set(64, 0.7, -1.4 + i * 1.4); b.castShadow = true; scene.add(b); }
        }
        // ---------------- the truck (front of the cab at local x = 0, driving +x) ----------------
        const g = new T.Group(); scene.add(g);
        const box = (w, h, d, m, x, y, z, p) => { const o = new T.Mesh(new T.BoxGeometry(w, h, d), m); o.position.set(x, y, z); o.castShadow = true; o.receiveShadow = true; (p || g).add(o); return o; };
        const cab = new T.Group(); cab.position.x = -2.7; g.add(cab); // pivot at the back of the cab; scale.x crushes the front
        box(2.7, 2.3, 2.5, MAT.cab, 1.35, 2.35, 0, cab);
        box(2.4, 0.5, 2.4, MAT.cab, 1.2, 3.75, 0, cab);
        box(0.06, 1.0, 2.2, MAT.glass, 2.71, 2.95, 0, cab);
        for (const z of [-1.26, 1.26]) box(1.0, 0.8, 0.04, MAT.glass, 2.0, 2.95, z, cab);
        box(0.08, 0.9, 1.8, MAT.chrome, 2.72, 1.75, 0, cab);
        box(0.3, 0.42, 2.6, MAT.cabDark, 2.75, 1.05, 0, cab);
        for (const z of [-0.95, 0.95]) box(0.06, 0.2, 0.42, MAT.head, 2.92, 1.35, z, cab);
        for (const z of [-1.3, 1.3]) box(0.1, 0.5, 0.12, MAT.chrome, 2.4, 3.1, z * 1.03, cab);
        box(1.0, 1.2, 0.08, MAT.cabDark, 0.4, 1.4, 1.27, cab); // tank
        box(13.2, 0.35, 1.2, MAT.chassis, -6.0, 0.95, 0);
        const trailer = new T.Group(); trailer.position.set(-3.1, 1.3, 0); g.add(trailer); // kingpin pivot
        const tm = [MAT.trailerEnd, MAT.trailerEnd, MAT.trailerEnd, MAT.trailerEnd, MAT.trailer, MAT.trailer];
        const tb = new T.Mesh(new T.BoxGeometry(10.2, 3.1, 2.55), tm); tb.position.set(-5.1, 1.75, 0); tb.castShadow = tb.receiveShadow = true; trailer.add(tb);
        box(10.0, 0.25, 2.3, MAT.chassis, -5.1, 0.1, 0, trailer);
        const wheelG = new T.CylinderGeometry(0.55, 0.55, 0.42, 22); wheelG.rotateX(Math.PI / 2);
        const rimG = new T.CylinderGeometry(0.32, 0.32, 0.44, 16); rimG.rotateX(Math.PI / 2);
        const discG = new T.CircleGeometry(0.24, 18);
        const wheels = [], brakes = [];
        const addWheel = (x, z, parent, py, isBrake) => {
          const w = new T.Group(); w.position.set(x, py, z); parent.add(w);
          const t = new T.Mesh(wheelG, MAT.tyre); t.castShadow = true; w.add(t);
          const r = new T.Mesh(rimG, MAT.rim); w.add(r);
          for (let k = 0; k < 5; k++) { const n = new T.Mesh(new T.BoxGeometry(0.05, 0.05, 0.46), MAT.chassis); n.position.set(Math.cos(k * 1.256) * 0.18, Math.sin(k * 1.256) * 0.18, 0); w.add(n); }
          wheels.push(w);
          if (isBrake) { const d = new T.Mesh(discG, MAT.brake); d.position.set(x, py, z + Math.sign(z) * 0.235); if (z < 0) d.rotation.y = Math.PI; parent.add(d); brakes.push(d); }
        };
        for (const z of [-1.05, 1.05]) { addWheel(-0.9, z, g, 0.55, true); addWheel(-3.6, z, g, 0.55, true); addWheel(-4.75, z, g, 0.55, true); }
        for (const z of [-1.05, 1.05]) { addWheel(-6.9, z, trailer, -0.75, true); addWheel(-8.05, z, trailer, -0.75, true); addWheel(-9.2, z, trailer, -0.75, true); }
        W.truck = { g, cab, trailer, wheels, brakes };
        // brake glow + smoke (both scenes), gravel spray / dust (scene 1), debris / flash (scene 0)
        const sprite = (map, add) => { const s = new T.Sprite(new T.SpriteMaterial({ map, transparent: true, opacity: 0, depthWrite: false, blending: add ? T.AdditiveBlending : T.NormalBlending, toneMapped: !add })); scene.add(s); return s; };
        W.glows = brakes.filter((b, i) => b.position.z > 0).map(() => sprite(glowTex, true));
        W.smoke = []; for (let i = 0; i < 26; i++) W.smoke.push({ s: sprite(smokeTex, false), b: i / 26, w: i % 6, r: rnd() });
        if (kind === 1) {
          W.dust = []; for (let i = 0; i < 30; i++) W.dust.push({ s: sprite(dustTex, false), b: i / 30, w: i % 4, r: rnd() });
          const NS = 900; const spray = new T.InstancedMesh(new T.IcosahedronGeometry(1, 0), std({ color: 0xffffff, roughness: 0.9, flatShading: true }), NS);
          W.SPR = [];
          for (let i = 0; i < NS; i++) { W.SPR.push({ b: rnd(), w: i % 6, vx: -0.5 - rnd() * 2.5, vy: 2.2 + rnd() * 4.2, vz: (rnd() * 0.8 + 0.4) * (i % 2 ? 1 : -1) * 2.2, s: 0.07 + rnd() * 0.12, r: rnd() * 6 }); const v = rnd(); spray.setColorAt(i, new T.Color(v < 0.4 ? 0x9a8f7c : v < 0.8 ? 0xcabda2 : 0x7a746c)); }
          spray.castShadow = true; scene.add(spray); W.spray = spray;
        } else {
          const ND = 110; const deb = new T.InstancedMesh(new T.BoxGeometry(1, 0.6, 1), std({ color: 0xffffff, roughness: 0.4, metalness: 0.3 }), ND);
          W.DEB = [];
          for (let i = 0; i < ND; i++) { W.DEB.push({ o: V(-0.6, 0.8 + rnd() * 3.2, (rnd() - 0.5) * 2.4), v: V(-1 - rnd() * 6, 1 + rnd() * 6, (rnd() - 0.5) * 12), s: 0.06 + rnd() * 0.16, r: rnd() * 6 }); deb.setColorAt(i, new T.Color(i % 3 === 0 ? 0xbfe6ff : i % 3 === 1 ? 0x9a9da2 : 0xd8262b)); }
          deb.castShadow = true; scene.add(deb); W.deb = deb;
          W.flash = sprite(glowTex, true); W.flash.position.set(-0.6, 2.2, 0.6);
          W.cloud = []; for (let i = 0; i < 18; i++) W.cloud.push({ s: sprite(smokeTex, false), r: rnd(), r2: rnd(), r3: rnd() });
        }
        const camera = new T.PerspectiveCamera(38, PW / PH, 0.1, 700);
        W.camera = camera;
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      // ---------------- motion ----------------
      const VEL = 14;            // scene units per second before the hit (shown as 110 km/h)
      const tH = 1.5;            // the moment both trucks reach the end of the road
      const TS = 4.8;            // gravel: time to a standstill
      const DEC = VEL / TS;
      const REW = 9.2;          // rewind to frame 0 for a seamless loop
      const sceneTime = (t) => (t < REW ? t : REW * (1 - eio(prog(t, REW, END - REW))));
      const front = (k, s) => {
        if (s < tH) return { x: -VEL * (tH - s), v: VEL };
        const u = s - tH;
        if (k === 0) { const c = 1.25 * eo(prog(u, 0, 0.14)) - 0.35 * eio(prog(u, 0.14, 0.6)); return { x: c * 0.6, v: u < 0.14 ? VEL * (1 - u / 0.14) : 0, crush: 1.25 * eo(prog(u, 0, 0.14)) }; }
        const uu = Math.min(u, TS);
        return { x: VEL * uu - 0.5 * DEC * uu * uu, v: Math.max(0, VEL - DEC * u) };
      };
      const M4 = new T.Matrix4(), Q = new T.Quaternion(), E3 = new T.Euler(), SC = V(1, 1, 1);
      const WHL = [[-0.9, 1.05], [-3.6, 1.05], [-4.75, 1.05], [-6.9 - 3.1, 1.05], [-8.05 - 3.1, 1.05], [-9.2 - 3.1, 1.05]];
      const kEls = [document.getElementById("k0"), document.getElementById("k1")];

      const renderWorld = (k, s, t) => {
        const W = WORLDS[k], TR = W.truck, st = front(k, s);
        const g = TR.g;
        g.position.set(st.x, 0, 0); g.rotation.set(0, 0, 0);
        TR.cab.scale.x = 1; TR.cab.rotation.set(0, 0, 0); TR.cab.position.y = 0; TR.trailer.rotation.set(0, 0, 0);
        let sink = 0, shake = 0;
        if (k === 0 && s >= tH) {
          const u = s - tH;
          TR.cab.scale.x = 1 - 0.42 * eo(prog(u, 0, 0.14));
          TR.cab.rotation.z = 0.07 * eo(prog(u, 0, 0.2)) - 0.03 * eio(prog(u, 0.3, 0.8));
          TR.cab.position.y = 0.25 * Math.sin(Math.PI * prog(u, 0, 0.5));
          TR.trailer.rotation.y = 0.32 * eo(prog(u, 0.02, 0.9));
          TR.trailer.rotation.z = -0.09 * Math.sin(Math.PI * prog(u, 0.02, 0.9));
          g.rotation.y = -0.05 * eo(prog(u, 0.05, 0.6));
          shake = 0.35 * Math.exp(-u * 5);
        }
        if (k === 1 && s >= tH) {
          const u = s - tH;
          sink = 0.36 * eo(prog(u, 0, 1.4));
          g.position.y = -sink + 0.04 * Math.sin(u * 23) * Math.max(0, st.v / VEL);
          g.rotation.z = -0.025 * eo(prog(u, 0, 0.5)) * (0.4 + 0.6 * st.v / VEL);
          shake = 0.05 * (st.v / VEL);
        }
        // wheels spin with the distance travelled
        const dist = k === 0 ? (s < tH ? VEL * s : VEL * tH) : (s < tH ? VEL * s : VEL * tH + st.x);
        TR.wheels.forEach((w) => { w.rotation.z = -dist / 0.55; });
        // brakes glow: hot on the way down, cooling slowly after the stop
        const hot = s < tH ? 0.85 + 0.15 * Math.sin(s * 31) : k === 0 ? Math.max(0.25, 0.9 - (s - tH) * 0.08) : Math.max(0.2, 0.95 - (s - tH) * 0.09);
        MAT.brake.emissiveIntensity = 2.4 * hot;
        const pos = V(0, 0, 0);
        let gi = 0;
        TR.brakes.forEach((b) => { if (b.position.z <= 0) return; b.getWorldPosition(pos); const sp = W.glows[gi++]; sp.position.copy(pos).add(V(0, 0, 0.25)); sp.material.opacity = 0.75 * hot; sp.scale.setScalar(1.1 + 0.25 * Math.sin(s * 17 + gi)); });
        // brake smoke trailing behind the wheels
        const SL = 1.6;
        W.smoke.forEach((p, i) => {
          const age = ((s + p.b * SL) % SL); const born = s - age;
          const wx = WHL[p.w][0]; const fb = front(k, Math.max(0, born));
          const on = born >= -SL && (k === 1 || born < tH + 0.6);
          const x0 = fb.x + wx + (p.w >= 3 && k === 0 && born > tH ? 0 : 0);
          p.s.position.set(x0 - 0.6 * age, 0.6 + age * 1.6 + p.r * 0.3, 1.3 + age * (0.6 + p.r));
          p.s.material.opacity = on ? 0.5 * (1 - age / SL) * hot : 0; p.s.scale.setScalar(0.8 + age * 2.4);
        });
        if (k === 0) {
          const u = s - tH;
          // debris and the flash
          for (let i = 0; i < W.DEB.length; i++) {
            const D = W.DEB[i]; const tau = u * 0.85; const on = tau > 0 && tau < 3;
            const p = D.o.clone().addScaledVector(D.v, tau); p.y += -4.9 * tau * tau; p.y = Math.max(D.s * 0.3, p.y);
            E3.set(D.r + tau * 8, D.r * 2 + tau * 6, 0); Q.setFromEuler(E3);
            const sc = on ? D.s : 0.0001; SC.set(sc, sc, sc); M4.compose(p, Q, SC); W.deb.setMatrixAt(i, M4);
          }
          W.deb.instanceMatrix.needsUpdate = true;
          const fl = u >= 0 ? Math.exp(-u * 6) : 0; W.flash.material.opacity = 0.95 * fl; W.flash.scale.setScalar(3 + 6 * (1 - fl));
          W.cloud.forEach((c, i) => { const a = u - c.r * 0.25; const on = a > 0; c.s.position.set(-1.2 - c.r2 * 3 - a * 0.8, 0.8 + a * (0.8 + c.r3), (c.r - 0.5) * 6 + 1); c.s.material.opacity = on ? 0.6 * Math.exp(-a * 0.45) : 0; c.s.scale.setScalar(2 + a * 2.2 + c.r * 1.5); });
        } else {
          // gravel spray from the wheels, its amount follows the speed
          const SP = 0.75, span = TS + 0.2;
          for (let i = 0; i < W.SPR.length; i++) {
            const P = W.SPR[i]; const born = tH + P.b * span; const age = s - born;
            const vb = front(1, born).v / VEL;
            const on = s >= tH && age > 0 && age < SP && (i / W.SPR.length) < vb * 1.05;
            const fb = front(1, born);
            const p = V(fb.x + WHL[P.w][0] + 0.4 + P.vx * age, 0.15 + P.vy * age - 4.9 * age * age, (P.w % 2 ? 1 : 1) * 1.05 * Math.sign(P.vz) + P.vz * age);
            p.y = Math.max(0.12, p.y);
            E3.set(P.r + age * 9, P.r + age * 5, 0); Q.setFromEuler(E3);
            const sc = on ? P.s : 0.0001; SC.set(sc, sc, sc); M4.compose(p, Q, SC); W.spray.setMatrixAt(i, M4);
          }
          W.spray.instanceMatrix.needsUpdate = true;
          const DL = 2.2;
          W.dust.forEach((d) => {
            const age = ((s + d.b * DL) % DL); const born = s - age; const fb = front(1, Math.max(0, born));
            const on = born >= tH && fb.v > 0.5;
            d.s.position.set(fb.x + WHL[d.w][0] - age * 1.5, 0.5 + age * 0.9, (d.w % 2 ? 1.6 : -0.4) + age * 0.8 * d.r);
            d.s.material.opacity = on ? 0.55 * (1 - age / DL) * (fb.v / VEL) : 0; d.s.scale.setScalar(1 + age * 2.6);
          });
        }
        // camera: a 3/4 chase from the front right, the same in both panels until the hit
        const cam = W.camera;
        const lookX = Math.min(st.x, k === 0 ? 0.6 : 999) - 4.2;
        const push = k === 0 ? eo(prog(s, tH, 3.5)) : eo(prog(s, tH + TS - 0.5, 3.0));
        const o0 = V(9.0, 3.6, 16.0).lerp(V(3.2, 3.4, 16.5), eio(prog(s, 0, tH)));
        const off = o0.lerp(k === 0 ? V(2.6, 3.0, 13.5) : V(6.0, 3.2, 12.5), push);
        const look = V(lookX, 1.7 - sink * 0.5, 0);
        cam.position.copy(look).add(off).add(V(shake * Math.sin(t * 93), shake * Math.sin(t * 71 + 1), 0));
        cam.lookAt(look); cam.updateMatrixWorld();
        W.sun.position.set(look.x + 10, 22, 14); W.sun.target.position.copy(look); W.sun.target.updateMatrixWorld();
        // HUD
        kEls[k].textContent = Math.round(110 * st.v / VEL);
        const P = PANELS[k];
        renderer.setViewport(0, 1920 - P.top - PH, PW, PH); renderer.setScissor(0, 1920 - P.top - PH, PW, PH);
        renderer.render(W.scene, cam);
      };
      const renderAt = (t) => {
        const s = sceneTime(t);
        renderer.setScissorTest(false); renderer.clear();
        renderer.setScissorTest(true);
        renderWorld(0, s, t); renderWorld(1, s, t);
        renderer.setScissorTest(false);
      };

      // ---------------- overlays ----------------
      const capIn = (id, a) => tl.fromTo(id, { opacity: 0, y: 12 }, { opacity: 1, y: 0, duration: 0.25, ease: "power2.out" }, a);
      const capOut = (id, a) => tl.to(id, { opacity: 0, duration: 0.18 }, a);
      tl.set("#c0", { opacity: 1 }, 0);
      capOut("#c0", 6.3); capIn("#c1", 6.4); capOut("#c1", 7.6); capIn("#c2", 7.7); capOut("#c2", REW + 0.05);
      tl.set("#c0", { opacity: 0, y: 0 }, REW + 0.1); tl.to("#c0", { opacity: 1, duration: 0.3 }, END - 0.45);
      const resIn = (id, a) => tl.fromTo(id, { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2.4)" }, a);
      tl.fromTo("#s0", { opacity: 0 }, { opacity: 1, duration: 0.2 }, tH + 0.15); resIn("#r0", tH + 0.45);
      tl.fromTo("#s1", { opacity: 0 }, { opacity: 1, duration: 0.2 }, tH + TS + 0.05); resIn("#r1", tH + TS + 0.3);
      tl.to(["#s0", "#s1", "#r0", "#r1"], { opacity: 0, duration: 0.25 }, REW + 0.1);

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
