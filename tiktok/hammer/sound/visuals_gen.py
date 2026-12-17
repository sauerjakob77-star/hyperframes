"""Split-screen hard loop, 9.4 s. Same boulder, same man. Top: STRONG ONCE - he swings a sledgehammer with all
his strength in two bursts, sits down exhausted in between and at the end; the rock stays whole.
Bottom: SMALL EVERY DAY - one small tap a day; a crack creeps across the rock and on day 365 it splits open.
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
      .tag {{ position: absolute; left: 0; width: 1080px; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; letter-spacing: 5px; opacity: 0; }}
      .tag span {{ background: rgba(0,0,0,0.72); padding: 6px 22px; border-radius: 12px; }}
      #hud {{ position: absolute; left: 390px; top: 1652px; width: 300px; height: 96px; border-radius: 48px; background: #0b0d12; border: 4px solid #2a2f3a; text-align: center; font-family: {MONO}; font-weight: 800; font-size: 50px; line-height: 88px; letter-spacing: 4px; color: #ffffff; }}
      #hud b {{ color: #ffd23f; }}
    </style>
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat">
      <div id="c0" class="cap" style="top: 110px">STRONG ONCE OR<br><span class="y">SMALL</span> EVERY DAY?</div>
      <div id="t0" class="tag" style="top: 345px; color: #8fc4ff"><span>STRONG ONCE.</span></div>
      <div id="t1" class="tag" style="top: 1548px; color: #ffd23f"><span>SMALL EVERY DAY.</span></div>
      <div id="hud">DAY <b id="ynum">1</b></div>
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
      const ein = (x) => x * x * x;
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
      renderer.toneMappingExposure = 1.0;
      renderer.setClearColor(0x000000, 1);
      renderer.autoClear = false;
      renderer.localClippingEnabled = true;
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      const radial = (stops) => canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([k, c]) => gr.addColorStop(k, c)); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
      const glowTex = radial([[0, "rgba(255,250,230,1)"], [0.2, "rgba(255,214,120,0.8)"], [0.55, "rgba(255,160,60,0.22)"], [1, "rgba(255,120,40,0)"]]);
      const sparkTex = radial([[0, "rgba(255,255,230,1)"], [0.3, "rgba(255,200,90,0.9)"], [1, "rgba(255,120,20,0)"]]);
      const dustTex = radial([[0, "rgba(200,185,165,0.9)"], [0.5, "rgba(180,165,145,0.5)"], [1, "rgba(170,150,130,0)"]]);
      const std = (o) => new T.MeshStandardMaterial(o);

      // ---------------- timing ----------------
      const tBreak = 8.0;
      const dayAt = (s) => 1 + 364 * prog(s, 0, tBreak);
      const HITS = [0.3, 1.05, 1.85, 5.35, 6.1, 6.9];      // top: two bursts of big swings, slower each time
      const RESTS = [[2.35, 4.4], [7.4, 99]];               // between them he drops the hammer and sits down
      const TAPS = []; for (let t = tBreak; t > 0.2; t -= 0.5) TAPS.unshift(t);   // bottom: one small tap a day

      // ---------------- the rock ----------------
      const P = V(-0.82, 1.62, 0);                          // where both of them hit
      const Q = V(0.45, 0.0, 0);                            // where the crack ends
      const dCr = Q.clone().sub(P).normalize();
      const nSp = V(-dCr.y, dCr.x, 0);                      // split plane normal (points up-right)
      const cSp = nSp.dot(P);
      const rockGeo = (() => {
        const g = new T.IcosahedronGeometry(1, 4); const pa = g.attributes.position; const R = mkRnd(4);
        const bumps = Array.from({ length: 9 }, () => [V(R() - 0.5, R() - 0.5, R() - 0.5).normalize(), 0.05 + R() * 0.08]);
        for (let i = 0; i < pa.count; i++) {
          const v = V(pa.getX(i), pa.getY(i), pa.getZ(i)); const n = v.clone().normalize(); let k = 1;
          bumps.forEach(([b, a]) => { k += a * Math.pow(Math.max(0, n.dot(b)), 3); });
          k += 0.025 * Math.sin(9 * n.x + 4 * n.y) * Math.sin(7 * n.z + 3 * n.y);
          v.multiplyScalar(k); v.set(v.x * 1.3, v.y * 1.0, v.z * 1.05); v.y = Math.max(v.y, -0.9); pa.setXYZ(i, v.x, v.y + 0.9, v.z);
        }
        g.computeVertexNormals(); return g;
      })();
      const rockM = () => std({ color: 0x8c8378, roughness: 0.95, flatShading: true, side: T.DoubleSide });
      const probe = new T.Mesh(rockGeo, new T.MeshBasicMaterial({ side: T.DoubleSide })); probe.updateMatrixWorld();
      const ray = new T.Raycaster();
      const onFace = (x, y) => { ray.set(V(x, y, 6), V(0, 0, -1)); const h = ray.intersectObject(probe)[0]; return h ? h.point.clone().addScaledVector(h.face.normal, 0.012) : V(x, y, 0.9); };
      const onLeft = (y, z) => { ray.set(V(-6, y, z), V(1, 0, 0)); const h = ray.intersectObject(probe)[0]; return h ? h.point.clone() : V(-1.3, y, z); };
      // the hit point on the rock surface (seen from the left-front)
      const HP = (() => { ray.set(V(-6, P.y, 0.35), V(1, 0, 0)); const h = ray.intersectObject(probe)[0]; return h ? h.point.clone() : V(-1.2, P.y, 0.35); })();

      // crack path: from the hit point down to the bottom, jagged, plus small branches
      const crackPts = (() => {
        const R = mkRnd(8); const pts = []; const N = 26;
        for (let i = 0; i <= N; i++) { const u = i / N; const b = P.clone().lerp(Q, u); const j = i === 0 || i === N ? 0 : (R() - 0.5) * 0.09; pts.push(onFace(b.x + nSp.x * j, b.y + nSp.y * j)); }
        return pts;
      })();
      const branches = (() => {
        const R = mkRnd(12); const out = [];
        [5, 10, 15, 20].forEach((i, k) => { const a = crackPts[i]; const sgn = k % 2 ? 1 : -1; const pts = [a]; let p = a.clone(); for (let j = 0; j < 4; j++) { p = V(p.x + nSp.x * sgn * 0.08 + dCr.x * 0.05 + (R() - 0.5) * 0.04, p.y + nSp.y * sgn * 0.08 + dCr.y * 0.05, 0); pts.push(onFace(p.x, p.y)); } out.push({ at: i / 26, pts }); });
        return out;
      })();
      const crackM = new T.MeshBasicMaterial({ color: 0x1c1814 });
      const segMesh = (a, b, w) => { const d = b.clone().sub(a); const L = d.length(); const g = new T.BoxGeometry(w, L, 0.02); g.translate(0, L / 2, 0); const m = new T.Mesh(g, crackM); m.position.copy(a); m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize()); return { m, L }; };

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
        const hat = new T.Mesh(new T.SphereGeometry(0.2, 20, 10, 0, Math.PI * 2, 0, Math.PI / 2), band); hat.position.y = 0.24; neck.add(hat);
        const limb = (parent, x, y, z, r, l1, l2) => {
          const a = new T.Group(); a.position.set(x, y, z); parent.add(a);
          const u = cap(r, l1, body); u.position.y = -l1 / 2 - r * 0.2; a.add(u);
          const b = new T.Group(); b.position.y = -l1 - r * 0.3; a.add(b);
          const lo = cap(r * 0.92, l2, body); lo.position.y = -l2 / 2 - r * 0.2; b.add(lo);
          return { a, b };
        };
        const legs = [limb(pelvis, 0, 0, 0.11, 0.075, 0.36, 0.36), limb(pelvis, 0, 0, -0.11, 0.075, 0.36, 0.36)];
        const arms = [limb(torso, 0, 0.62, 0.2, 0.06, 0.26, 0.26), limb(torso, 0, 0.62, -0.2, 0.06, 0.26, 0.26)];
        return { fig, pelvis, torso, neck, legs, arms };
      };
      const makeHammer = (len, hs) => {
        const g = new T.Group();
        const handle = new T.Mesh(new T.CylinderGeometry(0.025, 0.03, len, 10), std({ color: 0x9a6b3c, roughness: 0.7 })); handle.position.y = -len / 2 + 0.05; g.add(handle);
        const head = new T.Mesh(new T.BoxGeometry(hs * 1.6, hs, hs), std({ color: 0x4a4f57, roughness: 0.35, metalness: 0.7 })); head.position.y = -len + 0.05; g.add(head);
        const tip = new T.Object3D(); tip.position.set(hs * 0.8, -len + 0.05, 0); g.add(tip);
        g.userData.tip = tip; return g;
      };

      // ---------------- worlds ----------------
      const buildWorld = (k) => {
        const scene = new T.Scene();
        scene.background = new T.Color(0x9cc2e2);
        scene.fog = new T.Fog(0x9cc2e2, 25, 120);
        const hemi = new T.HemisphereLight(0xeaf2ff, 0x7a6248, 0.85); scene.add(hemi);
        const key = new T.DirectionalLight(0xfff2dc, 2.4); key.position.set(-5, 9, 8); scene.add(key); scene.add(key.target);
        const W = { scene, hemi, key, k };
        const R1 = mkRnd(31 + k);
        const ground = new T.Mesh(new T.PlaneGeometry(200, 200), std({ color: 0xd9b98c, roughness: 1 })); ground.rotation.x = -Math.PI / 2; scene.add(ground);
        for (let i = 0; i < 9; i++) { const h = 4 + (i % 4) * 2.2; const m = new T.Mesh(new T.CylinderGeometry(5 + (i % 3) * 2, 6.5 + (i % 3) * 2, h, 7), std({ color: new T.Color().setHSL(0.06, 0.45, 0.5 + 0.04 * (i % 3)), roughness: 1, flatShading: true })); m.position.set(-45 + i * 11, h / 2, -40 - (i % 3) * 10); scene.add(m); }
        for (let i = 0; i < 14; i++) { const r = new T.Mesh(new T.DodecahedronGeometry(0.1 + R1() * 0.25), std({ color: 0x9a8f80, roughness: 1, flatShading: true })); r.position.set(-6 + R1() * 12, 0.05, -1.5 - R1() * 6); scene.add(r); }
        // the boulder, built as two halves along the crack plane (clipped), with dark caps on the cut
        const pl0 = new T.Plane(nSp.clone().negate(), cSp), pl1 = new T.Plane(nSp.clone(), -cSp);
        W.pl = [pl0, pl1]; W.plW = [pl0.clone(), pl1.clone()];
        W.halves = [0, 1].map((h) => {
          const g = new T.Group(); scene.add(g);
          const m = new T.Mesh(rockGeo, std({ color: 0x8c8378, roughness: 0.95, flatShading: true })); m.material.clippingPlanes = [W.plW[h]]; g.add(m);
          const inner = new T.Mesh(rockGeo, new T.MeshBasicMaterial({ color: 0x6f665c, side: T.BackSide })); inner.material.clippingPlanes = [W.plW[h]]; g.add(inner);
          return g;
        });
        W.caps = [0, 1].map((h) => {
          const c = new T.Mesh(new T.CircleGeometry(1, 40), std({ color: 0x5d564e, roughness: 1, side: T.DoubleSide }));
          const mid = P.clone().lerp(Q, 0.5); c.position.set(mid.x, mid.y, 0); c.lookAt(mid.clone().add(nSp)); c.scale.set(0.98, 0.9, 1);
          c.material.clippingPlanes = []; W.halves[h].add(c); return c;
        });
        // pieces of crack, revealed as it grows
        W.crack = []; let acc = 0;
        for (let i = 0; i < crackPts.length - 1; i++) { const s = segMesh(crackPts[i], crackPts[i + 1], 0.035 - 0.015 * i / crackPts.length); s.b = acc / 26; acc += 1; scene.add(s.m); W.crack.push(s); }
        W.branch = []; branches.forEach((br) => { for (let i = 0; i < br.pts.length - 1; i++) { const s = segMesh(br.pts[i], br.pts[i + 1], 0.018); s.at = br.at; s.i = i; scene.add(s.m); W.branch.push(s); } });
        W.chips = []; const R2 = mkRnd(50 + k);
        for (let i = 0; i < 8; i++) { const c = new T.Mesh(new T.CircleGeometry(0.03 + R2() * 0.04, 6), crackM); const p = onLeft(P.y + (R2() - 0.5) * 0.25, 0.35 + (R2() - 0.5) * 0.3); c.position.copy(p).add(V(-0.01, 0, 0)); c.lookAt(p.clone().add(V(-1, 0, 0.3))); scene.add(c); W.chips.push(c); }
        W.F = makeFig(scene);
        W.hammer = k === 0 ? makeHammer(0.95, 0.2) : makeHammer(0.42, 0.09);
        W.F.arms[0].b.add(W.hammer); W.hammer.position.y = -0.28;
        if (k === 0) { W.ground_h = makeHammer(0.95, 0.2); W.ground_h.rotation.set(0, 0.3, Math.PI / 2); W.ground_h.position.set(-2.1, 0.11, 0.7); scene.add(W.ground_h); }
        W.sparks = []; for (let i = 0; i < 18; i++) { const p = new T.Sprite(new T.SpriteMaterial({ map: sparkTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, opacity: 0 })); p.userData = { a: R1() * 6.28, v: 1 + R1() * 2.5, up: R1() }; scene.add(p); W.sparks.push(p); }
        W.dust = []; for (let i = 0; i < 16; i++) { const p = new T.Sprite(new T.SpriteMaterial({ map: dustTex, transparent: true, depthWrite: false, opacity: 0 })); p.userData = { a: R1() * 6.28, v: 0.4 + R1() * 1.2, h: R1() }; scene.add(p); W.dust.push(p); }
        if (k === 1) {
          W.sun = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0 }));
          W.sun.position.set(1, 6, -60); W.sun.scale.setScalar(70); scene.add(W.sun);
          const rm = new T.MeshBasicMaterial({ map: glowTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false, opacity: 0, side: T.DoubleSide });
          W.rays = []; for (let i = 0; i < 12; i++) { const r = new T.Mesh(new T.PlaneGeometry(1.4, 40), rm); W.rays.push(r); scene.add(r); }
          W.rayM = rm;
        }
        W.camera = new T.PerspectiveCamera(38, PW / PH, 0.1, 500);
        return W;
      };
      const WORLDS = [buildWorld(0), buildWorld(1)];

      // swing pose: w = 0 raised, 1 at the hit
      const swingPose = (F, w, big) => {
        const up = big ? 2.95 : 2.35, hit = big ? 1.95 : 1.78;
        const a = lerp(up, hit, w);
        F.torso.rotation.set(0, 0, big ? lerp(0.18, -0.32, w) : lerp(0.05, -0.12, w));
        F.neck.rotation.z = big ? lerp(-0.1, 0.2, w) : 0.1;
        F.arms.forEach((A, i) => { A.a.rotation.set(i ? 0.25 : -0.05, 0, a); A.b.rotation.z = lerp(0.35, 0.02, w); });
        F.pelvis.position.y = 0.92 - (big ? 0.08 * w : 0.02 * w);
        F.legs.forEach((L, i) => { L.a.rotation.set(0, 0, i ? -0.25 : 0.3); L.b.rotation.z = -0.12 - (big ? 0.2 * w : 0); });
      };
      // w(t) for a swing that lands at tHit: wind up (raise) then fast strike, short recoil
      const swingW = (s, tHit, up, dn, rec) => {
        if (s < tHit - up - dn) return 0.15;
        if (s < tHit - dn) return lerp(0.15, 0, eo(prog(s, tHit - up - dn, up)));
        if (s < tHit) return ein(prog(s, tHit - dn, dn));
        return 1 - 0.85 * eio(prog(s, tHit + 0.05, rec));
      };

      const renderWorld = (k, s) => {
        const W = WORLDS[k], F = W.F, cam = W.camera;
        let shake = 0, crackU = 0, lastHit = -9, hitAmp = 0;
        if (k === 0) {
          F.fig.position.set(-2.95, 0, 0.35); F.fig.rotation.set(0, 0, 0);
          let tH = HITS[0]; HITS.forEach((h) => { if (s > h - 0.55) tH = h; });
          const idx = HITS.indexOf(tH) % 3, tired = idx / 2;
          const w = swingW(s, tH, 0.35 + 0.2 * tired, 0.13 + 0.05 * tired, 0.45 + 0.3 * tired);
          swingPose(F, w, true);
          HITS.forEach((h, i) => { if (s >= h) { lastHit = h; hitAmp = 1 - 0.2 * (i % 3); } });
          // gives up: drops the hammer, sits down, head down
          let q = 0, sit0 = 0; RESTS.forEach(([a, b]) => { const v = eio(prog(s, a, 0.55)) * (1 - eio(prog(s, b, 0.5))); if (v > q) { q = v; sit0 = a; } });
          W.hammer.visible = !RESTS.some(([a, b]) => s > a + 0.05 && s < b + 0.25); W.ground_h.visible = !W.hammer.visible;
          if (q > 0) {
            F.pelvis.position.y = lerp(F.pelvis.position.y, 0.28, q); F.fig.position.x = -2.95 - 0.25 * q;
            F.torso.rotation.z = lerp(F.torso.rotation.z, -0.35, q); F.neck.rotation.z = lerp(F.neck.rotation.z, -0.55, q);
            F.legs.forEach((L, i) => { L.a.rotation.z = lerp(L.a.rotation.z, 1.45 + 0.1 * i, q); L.b.rotation.z = lerp(L.b.rotation.z, -1.1, q); });
            F.arms.forEach((A, i) => { A.a.rotation.set(lerp(A.a.rotation.x, i ? 0.2 : -0.2, q), 0, lerp(A.a.rotation.z, 0.9, q)); A.b.rotation.z = lerp(A.b.rotation.z, 0.5, q); });
            const br = 0.03 * Math.sin(s * 9) * (1 - prog(s, sit0 + 1.5, 1.5)); F.torso.rotation.z += br;
          }
          W.chips.forEach((c, i) => { c.visible = i < 2 * HITS.filter((h) => s >= h).length; });
          W.crack.forEach((c) => (c.m.visible = false)); W.branch.forEach((c) => (c.m.visible = false));
          W.halves.forEach((h) => { h.position.set(0, 0, 0); h.rotation.set(0, 0, 0); }); W.caps.forEach((c) => (c.visible = false));
          const dk = prog(s, 0, tBreak);
          W.scene.background.setRGB(0.61 - 0.1 * dk, 0.76 - 0.12 * dk, 0.89 - 0.1 * dk); W.scene.fog.color.copy(W.scene.background);
        } else {
          F.fig.position.set(-2.32, 0, 0.35); F.fig.rotation.set(0, 0, 0);
          let tT = TAPS[0]; TAPS.forEach((h) => { if (s > h - 0.3) tT = h; });
          const done = eo(prog(s, tBreak + 0.15, 0.4));
          const w = swingW(s, tT, 0.16, 0.1, 0.18) * (1 - done);
          swingPose(F, w, false);
          TAPS.forEach((h) => { if (s >= h) { lastHit = h; hitAmp = 0.35; } });
          const n = TAPS.filter((h) => s >= h).length;
          crackU = Math.pow(n / TAPS.length, 1.25);
          const brk = eio(prog(s, tBreak, 0.55));
          W.crack.forEach((c) => { const f = clamp((crackU - c.b) * 26, 0, 1); c.m.visible = f > 0.001 && brk < 0.05; c.m.scale.y = Math.max(0.001, f); });
          W.branch.forEach((c) => { const f = clamp((crackU - c.at - 0.04 - c.i * 0.03) * 12, 0, 1); c.m.visible = f > 0.001 && brk < 0.05; c.m.scale.y = Math.max(0.001, f); });
          W.chips.forEach((c, i) => { c.visible = i < Math.min(8, Math.floor(n / 2)); });
          // the split: the top-left piece slides off, the big piece rocks back
          const nW = nSp.clone();
          W.halves[1].position.set(nW.x * 0.55 * brk, nW.y * 0.25 * brk - 0.0, 0.05 * brk); W.halves[1].rotation.z = -0.22 * brk;
          W.halves[0].position.set(-nW.x * 0.2 * brk, 0, 0); W.halves[0].rotation.z = 0.05 * brk;
          W.caps.forEach((c) => (c.visible = brk > 0.001));
          W.hammer.visible = true;
          if (done > 0) { F.arms[1].a.rotation.set(-0.3 * done, 0, lerp(F.arms[1].a.rotation.z, 2.75, done)); F.arms[1].b.rotation.z = 0.15; F.neck.rotation.z = 0.35 * done; F.torso.rotation.z = 0.1 * done; F.arms[0].a.rotation.z = lerp(F.arms[0].a.rotation.z, 0.4, done); }
          const wv = eo(prog(s, tBreak, 0.6));
          W.scene.background.setRGB(0.61 + 0.34 * wv, 0.76 + 0.04 * wv, 0.89 - 0.32 * wv); W.scene.fog.color.copy(W.scene.background);
          W.sun.material.opacity = wv; W.key.color.setRGB(1, 0.95 - 0.1 * wv, 0.86 - 0.25 * wv);
          W.rays.forEach((r2, i) => { r2.position.set(0.1, 2.0, -3); r2.rotation.z = (i / 12) * Math.PI + s * 0.12; });
          W.rayM.opacity = 0.3 * prog(s, tBreak + 0.1, 0.4);
        }
        // clipping planes follow their halves
        W.halves.forEach((h, i) => { h.updateMatrixWorld(true); W.plW[i].copy(W.pl[i]).applyMatrix4(h.matrixWorld); });
        // sparks (big hits) / dust puffs at the hit point
        const since = s - lastHit;
        const isBreak = k === 1 && s >= tBreak;
        W.sparks.forEach((p) => { const d = p.userData, u = prog(since, 0, k === 0 ? 0.45 : 0.25); const on = lastHit > -1 && since < (k === 0 ? 0.45 : 0.25) ? 1 : 0; p.material.opacity = on * (1 - u) * (k === 0 ? 1 : 0.6); const v = d.v * (k === 0 ? 1 : 0.35); p.position.set(HP.x - 0.05 - Math.abs(Math.cos(d.a)) * v * u, HP.y + Math.sin(d.a) * v * u * 0.8 + d.up * 0.5 * u - 1.5 * u * u, HP.z + 0.1 + (d.up - 0.5) * 0.6 * u); p.scale.setScalar(k === 0 ? 0.11 : 0.06); });
        W.dust.forEach((p) => { const d = p.userData; let u, o, cx, cy, sc;
          if (isBreak) { u = prog(s, tBreak, 1.0); o = 0.85 * Math.sin(Math.PI * u); cx = lerp(P.x, Q.x, d.h) + Math.cos(d.a) * d.v * u; cy = lerp(P.y, Q.y, d.h) + Math.abs(Math.sin(d.a)) * d.v * u * 0.6; sc = 0.3 + 0.8 * u; }
          else { u = prog(since, 0, 0.6); o = lastHit > -1 && since < 0.6 ? 0.6 * hitAmp * (1 - u) : 0; cx = HP.x - 0.1 - Math.abs(Math.cos(d.a)) * d.v * 0.4 * u; cy = HP.y + Math.sin(d.a) * d.v * 0.3 * u; sc = 0.15 + 0.35 * u * hitAmp; }
          p.material.opacity = o; p.position.set(cx, cy, HP.z + 0.2); p.scale.setScalar(sc); });
        if (k === 0 && since >= 0 && since < 0.25) shake = 0.05 * hitAmp * (1 - since / 0.25) * Math.sin(s * 90);
        if (isBreak) shake = 0.06 * (1 - prog(s, tBreak, 0.35)) * Math.sin(s * 80);
        // camera: rock and man in frame, slow push in; at the end both pull back a little
        const ps = prog(s, 0, tBreak);
        let look = V(-0.85, 1.05 + shake, 0), pos = V(-0.7 + 0.25 * ps, 1.75 + shake, 5.4 - 0.5 * ps);
        const pb = eio(prog(s, tBreak - 0.05, 0.8)); look.lerp(V(-0.6, 1.3, 0), pb); pos.lerp(V(-0.4, 2.1, 6.4), pb);
        cam.position.copy(pos); cam.lookAt(look); cam.updateMatrixWorld();
        W.key.target.position.copy(look); W.key.position.set(look.x - 5, look.y + 9, 8); W.key.target.updateMatrixWorld();
        const PNL = PANELS[k];
        renderer.setViewport(0, 1920 - PNL.top - PH, PW, PH); renderer.setScissor(0, 1920 - PNL.top - PH, PW, PH);
        renderer.render(W.scene, cam);
      };
      const ynum = document.getElementById("ynum");
      const renderAt = (t) => {
        renderer.setClearColor(0x000000, 1); renderer.setScissorTest(false); renderer.clear(); renderer.setScissorTest(true);
        renderWorld(0, t); renderWorld(1, t);
        renderer.setScissorTest(false);
        ynum.textContent = Math.floor(dayAt(t) + 1e-6);
      };

      // ---------------- overlays: the answer lands in the last second, then a hard cut back ----------------
      tl.fromTo("#t0", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tBreak + 0.2);
      tl.fromTo("#t1", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)" }, tBreak + 0.2);
      tl.fromTo("#hud", { scale: 1 }, { scale: 1.15, duration: 0.15, transformOrigin: "50% 50%" }, tBreak);
      tl.to("#hud", { scale: 1, duration: 0.3, ease: "back.out(2)" }, tBreak + 0.15);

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
