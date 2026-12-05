from common import write

PILL = "background: rgba(10, 12, 20, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("rigid", "NOTHING BENDS", "#ff6b5e"), ("fold", "FOLDS UP", "#ffb14a"), ("cage", "RIGID CAGE", "#5ee08a"),
]

def pill(i, text, kind="", size=54):
    cls = "center big red" if kind == "red" else "center big"
    st = {"red": "", "": "color: #5ee08a; ", "y": "color: #ffd23f; "}[kind]
    return f'    <div id="v-p{i}" class="{cls}" style="top: 1460px; font-size: {size}px; {st}opacity: 0"><span style="{PILL}">{text}</span></div>\n'

body = f'''
    <style>
      .lbl {{ position: absolute; left: 0; top: 0; width: 0; height: 0; }}
      .lbl-dot {{ position: absolute; left: -7px; top: -7px; width: 14px; height: 14px; border-radius: 50%; box-shadow: 0 0 0 4px rgba(0, 0, 0, 0.45); }}
      .lbl-line {{ position: absolute; left: 0; top: -1.5px; height: 3px; transform-origin: 0 50%; }}
      .lbl-txt {{ position: absolute; white-space: nowrap; font-family: "JetBrains Mono", monospace; font-weight: 700; font-size: 36px; letter-spacing: 2px;
                  background: rgba(10, 12, 20, 0.82); padding: 4px 16px; border-radius: 12px; }}
      #v-hook {{ position: absolute; left: 40px; top: 400px; width: 1000px; height: 400px; border-radius: 36px; background: rgba(14, 17, 26, 0.92);
                 border: 3px solid rgba(255, 255, 255, 0.16); box-shadow: 0 12px 40px rgba(0, 0, 0, 0.55); text-align: center;
                 font-family: Inter, sans-serif; font-weight: 900; line-height: 1.02; padding-top: 34px; }}
    </style>
    <div id="v-bg" class="beat" style="background: linear-gradient(180deg, #0b0f16 0%, #121924 45%, #1a2330 75%, #232d3b 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
        <div id="v-hud" class="center mono" style="top: 1580px; font-size: 50px; color: #ffffff; opacity: 0"><span style="{PILL}"><span id="v-kmh" style="display: inline-block; width: 80px; text-align: right">50</span> km/h<span id="v-gw" style="opacity: 0"> · FORCE <span id="v-g" style="display: inline-block; width: 100px; text-align: right; color: #ffd23f">0</span> g</span></span></div>
{pill(0, "✗ 50 → 0 km/h in 0.1 s", "red", 54)}{pill(1, "✗ about 100 g on your body", "red", 54)}{pill(2, "✓ about 15 g · survivable", "", 56)}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">CRUMPLE ZONE</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #c9cfdc; opacity: 0"><span style="{PILL}">patented 1952 · Béla Barényi</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
    <div id="v-hook"><div style="font-size: 96px; color: #ffffff; white-space: nowrap; line-height: 1.05">WHY ARE CARS<br>BUILT TO CRUMPLE</div><div style="font-size: 80px; color: #ffce3d; margin-top: 12px; white-space: nowrap">IN A CRASH?</div></div>
'''

js = r'''

      tl.set(["#v-bg", "#v-lbls"], { opacity: 1 }, 0);
      const T = THREE;
      const END = TIMING.duration + 1.5;
      const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
      const prog = (t, a, d) => clamp((t - a) / d, 0, 1);
      const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
      const eo = (x) => 1 - Math.pow(1 - x, 3);
      let seed = 23;
      const rnd = () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let r = Math.imul(seed ^ (seed >>> 15), 1 | seed); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; };

      const canvas = document.getElementById("v-gl");
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
      renderer.setPixelRatio(1);
      renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace;
      renderer.toneMapping = T.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.1;
      const scene = new T.Scene();
      const camera = new T.PerspectiveCamera(45, 1080 / 1920, 0.02, 400);
      const pmrem = new T.PMREMGenerator(renderer);
      const envScene = new T.Scene();
      envScene.add(new T.Mesh(new T.BoxGeometry(20, 20, 20), new T.MeshBasicMaterial({ color: 0x2a3550, side: T.BackSide })));
      const softbox = (w, h, x, y, z, rx, ry, k) => {
        const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(k, k, k), side: T.DoubleSide }));
        m.position.set(x, y, z); m.rotation.set(rx, ry, 0); envScene.add(m);
      };
      softbox(9, 4, 0, 9.5, 1, Math.PI / 2, 0, 7);
      softbox(4, 7, 9.5, 3, 2, 0, -Math.PI / 2, 5);
      softbox(4, 7, -9.5, 3, 4, 0, Math.PI / 2, 2.5);
      softbox(8, 3, 0, -9.5, 0, -Math.PI / 2, 0, 1.2);
      scene.environment = pmrem.fromScene(envScene, 0.04).texture;
      const sun = new T.DirectionalLight(0xfff4e6, 2.2); sun.position.set(3, 6, 8); scene.add(sun);
      const hemi = new T.HemisphereLight(0xbfd0ff, 0x1a1410, 0.6); scene.add(hemi);

      const std = (o) => new T.MeshStandardMaterial(o);
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      const V = (x, y, z) => new T.Vector3(x, y, z);
      const UP = V(0, 1, 0);
      const box = (w, h, d, mat, x, y, z, parent) => { const m = new T.Mesh(new T.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); (parent || scene).add(m); return m; };
      const radial = (stops) => canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([k, c]) => gr.addColorStop(k, c)); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
      const glowTex = radial([[0, "rgba(255,255,255,1)"], [0.25, "rgba(255,210,130,0.8)"], [0.6, "rgba(255,120,40,0.25)"], [1, "rgba(255,80,20,0)"]]);
      const smokeTex = radial([[0, "rgba(70,70,76,0.9)"], [0.5, "rgba(55,55,60,0.45)"], [1, "rgba(40,40,45,0)"]]);
      const mistTex = radial([[0, "rgba(220,240,255,0.7)"], [0.5, "rgba(190,220,255,0.25)"], [1, "rgba(180,210,255,0)"]]);
      const flameTex = canvasTex(128, 256, (g, w, h) => {
        g.save(); g.translate(w / 2, h * 0.68); g.scale(1, 1.9);
        const gr = g.createRadialGradient(0, 0, 0, 0, 0, w / 2); gr.addColorStop(0, "rgba(255,250,220,1)"); gr.addColorStop(0.3, "rgba(255,210,90,0.9)"); gr.addColorStop(0.65, "rgba(255,110,20,0.45)"); gr.addColorStop(1, "rgba(255,60,10,0)");
        g.fillStyle = gr; g.beginPath(); g.arc(0, 0, w / 2, 0, Math.PI * 2); g.fill(); g.restore();
      });
      const sprite = (map, add = true, parent) => { const s = new T.Sprite(new T.SpriteMaterial({ map, transparent: true, opacity: 0, depthWrite: false, blending: add ? T.AdditiveBlending : T.NormalBlending, toneMapped: !add })); (parent || scene).add(s); return s; };

      // ---------- a crash-test hall ----------
      camera.far = 300; camera.updateProjectionMatrix();
      scene.fog = new T.Fog(0x141a24, 22, 90);
      sun.intensity = 2.0; sun.position.set(4, 9, 7);
      hemi.intensity = 0.7;
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      const tA = W("l01", "crumple"), tStops = W("l02", "stops"), tSecond = W("l02", "second"), tHurts = W("l02", "hurts");
      const tTank = W("l03", "tank"), tNothing = W("l03", "Nothing"), tFaster = W("l03", "faster"), tHuge = W("l03", "huge");
      const tFold = W("l04", "fold"), tRigid = W("l04", "rigid"), tStop2 = W("l04", "stop"), tDrops = W("l04", "drops");
      // ---------- hall ----------
      const floorM = std({ color: 0x2a2e35, roughness: 0.55, metalness: 0.2 });
      const floor = new T.Mesh(new T.PlaneGeometry(220, 60), floorM); floor.rotation.x = -Math.PI / 2; floor.position.set(-80, 0, 0); scene.add(floor);
      const lineM = std({ color: 0xd8d8d0, roughness: 0.6 });
      const ticks = new T.InstancedMesh(new T.PlaneGeometry(0.08, 3.2), lineM, 60);
      for (let i = 0; i < 60; i++) ticks.setMatrixAt(i, new T.Matrix4().makeRotationX(-Math.PI / 2).setPosition(-1 - i * 2, 0.01, 0));
      scene.add(ticks);
      for (const z of [-1.7, 1.7]) { const e = new T.Mesh(new T.PlaneGeometry(220, 0.12), std({ color: 0xffc83a, roughness: 0.6 })); e.rotation.x = -Math.PI / 2; e.position.set(-80, 0.012, z); scene.add(e); }
      const backM = std({ color: 0x1c222c, roughness: 0.9 });
      const back = new T.Mesh(new T.PlaneGeometry(220, 16), backM); back.position.set(-80, 8, -9); scene.add(back);
      const lampM = new T.MeshBasicMaterial({ color: 0xdfe8ff });
      const lamps = new T.InstancedMesh(new T.BoxGeometry(2.2, 0.18, 0.1), lampM, 30);
      for (let i = 0; i < 30; i++) lamps.setMatrixAt(i, new T.Matrix4().setPosition(6 - i * 5, 5.2, -8.9));
      scene.add(lamps);
      const signM = std({ color: 0x2f3946, roughness: 0.8 });
      for (let i = 0; i < 12; i++) box(0.5, 2.6, 0.5, signM, 4 - i * 9, 1.3, -6, scene);
      // ---------- the barrier ----------
      const hazTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#f2c230"; g.fillRect(0, 0, w, h); g.fillStyle = "#141414"; for (let k = -4; k < 8; k++) { g.beginPath(); g.moveTo(k * 64, 0); g.lineTo(k * 64 + 32, 0); g.lineTo(k * 64 + 32 + h, h); g.lineTo(k * 64 + h, h); g.closePath(); g.fill(); } });
      hazTex.wrapS = hazTex.wrapT = T.RepeatWrapping; hazTex.repeat.set(2, 1);
      const conM = std({ color: 0x8d9094, roughness: 0.9 });
      const wall = box(1.4, 1.9, 4.0, [conM, conM, conM, conM, conM, conM], 0.7, 0.95, 0);
      const face = new T.Mesh(new T.PlaneGeometry(4.0, 0.5), std({ map: hazTex, roughness: 0.7 })); face.rotation.y = -Math.PI / 2; face.position.set(-0.01, 0.75, 0); scene.add(face);
      // ---------- cars ----------
      const FL = 1.2, NSL = 6;
      const makeCar = (kind) => {
        const g = new T.Group(); scene.add(g);
        const bodyM = kind === "n" ? std({ color: 0xc0392b, roughness: 0.35, metalness: 0.5 })
          : kind === "t" ? std({ color: 0x7a838e, roughness: 0.4, metalness: 0.6 })
          : std({ color: 0xbfe3ff, roughness: 0.2, metalness: 0.1, transparent: true, opacity: 0.22, depthWrite: false });
        const frontM = kind === "x" ? std({ color: 0xff8a2a, roughness: 0.4, metalness: 0.3, emissive: 0x3a1500 }) : bodyM;
        const glassM = std({ color: 0x9fc4e8, roughness: 0.05, metalness: 0.3, transparent: true, opacity: kind === "x" ? 0.12 : 0.28, depthWrite: false });
        box(3.0, 0.6, 1.8, bodyM, -0.6, 0.58, 0, g);
        box(2.0, 0.5, 1.6, glassM, -0.35, 1.13, 0, g);
        box(2.0, 0.06, 1.6, bodyM, -0.35, 1.41, 0, g);
        if (kind === "t") {
          const plM = std({ color: 0x5c646e, roughness: 0.45, metalness: 0.7 });
          for (const z of [-0.93, 0.93]) for (let i = 0; i < 5; i++) box(0.52, 0.5, 0.06, plM, -1.85 + i * 0.6, 0.6, z, g);
          box(0.1, 0.36, 1.9, std({ color: 0x1a1a1a, roughness: 0.6, metalness: 0.7 }), 2.08, 0.5, 0, g);
        }
        const front = new T.Group(); front.position.x = 0.9; g.add(front);
        const slices = [];
        for (let i = 0; i < NSL; i++) { const s = box(FL / NSL + 0.002, i === NSL - 1 ? 0.5 : 0.56, 1.8, frontM, (i + 0.5) * FL / NSL, 0.56, 0, front); slices.push(s); }
        const headM = new T.MeshBasicMaterial({ color: 0xfff6de });
        for (const sd of [-1, 1]) box(0.04, 0.12, 0.36, headM, FL + 0.01, 0.66, sd * 0.6, front);
        const wheelG = new T.CylinderGeometry(0.34, 0.34, 0.26, 18); wheelG.rotateX(Math.PI / 2);
        const wM = std({ color: 0x111111, roughness: 0.8 });
        const wheels = [];
        for (const [x, z] of [[-1.35, -0.85], [-1.35, 0.85], [1.3, -0.85], [1.3, 0.85]]) { const w = new T.Mesh(wheelG, wM); w.position.set(x, 0.34, z); g.add(w); wheels.push(w); }
        // the crash-test dummy (driver side, towards the camera)
        const hip = new T.Group(); hip.position.set(-0.55, 0.62, 0.38); g.add(hip);
        const dumM = std({ color: 0xf3c623, roughness: 0.55 });
        box(0.12, 0.62, 0.5, std({ color: 0x23262b, roughness: 0.8 }), -0.2, 0.38, 0, hip).position.z = 0;
        box(0.26, 0.5, 0.34, dumM, 0.02, 0.27, 0, hip);
        const head = new T.Mesh(new T.SphereGeometry(0.14, 20, 14), dumM); head.position.set(0.05, 0.66, 0); hip.add(head);
        const dot = new T.Mesh(new T.CircleGeometry(0.05, 16), new T.MeshBasicMaterial({ color: 0x111111 })); dot.position.set(0.05, 0.66, 0.141); hip.add(dot);
        box(0.42, 0.14, 0.3, dumM, 0.27, 0.0, 0, hip);
        const belt = box(0.03, 0.55, 0.36, std({ color: 0x222222 }), 0.155, 0.27, 0, hip); belt.rotation.z = -0.5;
        const wheelS = new T.Mesh(new T.TorusGeometry(0.17, 0.025, 8, 24), std({ color: 0x111111 })); wheelS.rotation.y = Math.PI / 2; wheelS.rotation.x = 0.4; wheelS.position.set(0.45, 1.0, 0.38); g.add(wheelS);
        // the rigid cage (x-ray car only)
        if (kind === "x") {
          const cM = std({ color: 0x3ddc84, emissive: 0x0f5a2c, roughness: 0.4, metalness: 0.4 });
          const x0 = -1.4, x1 = 0.75, y0 = 0.3, y1 = 1.42, z0 = -0.85, z1 = 0.85;
          const P = [V(x0, y0, z0), V(x1, y0, z0), V(x1, y1, z0), V(x0, y1, z0), V(x0, y0, z1), V(x1, y0, z1), V(x1, y1, z1), V(x0, y1, z1)];
          const E = [[0, 1], [1, 2], [2, 3], [3, 0], [4, 5], [5, 6], [6, 7], [7, 4], [0, 4], [1, 5], [2, 6], [3, 7], [1, 6], [0, 7]];
          for (const [a, b] of E) { const d = P[b].clone().sub(P[a]); const c = new T.Mesh(new T.CylinderGeometry(0.035, 0.035, d.length(), 8), cM); c.position.copy(P[a]).addScaledVector(d, 0.5); c.quaternion.setFromUnitVectors(UP, d.clone().normalize()); g.add(c); }
        }
        return { g, front, slices, wheels, hip, head };
      };
      const CARS = { n: makeCar("n"), t: makeCar("t"), x: makeCar("x") };
      // runs: kind, start, hit, crush (m), crush time (slow motion), peak g, lean
      const RUNS = [
        { k: "n", a: 0, hit: tA, c: 0.75, d: 0.7, g: 0, lean: 0.75 },
        { k: "n", a: L2, hit: tStops, c: 0.75, d: 0.7, g: 0, lean: 0.85 },
        { k: "t", a: L3, hit: tFaster, c: 0.02, d: 0.16, g: 98, lean: 1.25 },
        { k: "x", a: L4, hit: tFold, c: 0.8, d: 1.9, g: 15, lean: 0.38 },
        { k: "x", a: L5, hit: L5 - 6, c: 0.8, d: 1.9, g: 15, lean: 0.38 },
      ];
      const VEL = 14;
      const runAt = (t) => (t < L2 ? 0 : t < L3 ? 1 : t < L4 ? 2 : t < L5 ? 3 : 4);
      const state = (t) => {
        const R = RUNS[runAt(t)];
        const u = prog(t, R.hit, R.d);
        const crush = t < R.hit ? 0 : R.c * eo(u);
        let x = t < R.hit ? -2.1 - VEL * (R.hit - t) : -2.1 + crush;
        if (R.k === "t") x -= 0.45 * eo(prog(t, R.hit + 0.05, 0.7));
        const leanIn = t < R.hit ? 0 : eo(prog(t, R.hit + 0.02, Math.max(0.18, R.d * 0.8)));
        const leanBack = eio(prog(t, R.hit + R.d + 0.35, 0.7));
        const lean = R.lean * leanIn * (1 - 0.75 * leanBack);
        const kmh = t < R.hit ? 50 : 50 * (1 - eo(u));
        const gNow = t < R.hit ? 0 : u < 0.5 ? R.g * Math.sin(Math.PI * u) : R.g;
        return { R, u, crush, x, lean, kmh, gNow };
      };
      // debris and the impact flash
      const ND = 70;
      const debM = std({ color: 0xffffff, roughness: 0.4, metalness: 0.3 });
      const deb = new T.InstancedMesh(new T.BoxGeometry(0.07, 0.04, 0.07), debM, ND);
      const DEB = [];
      for (let i = 0; i < ND; i++) {
        DEB.push({ o: V(-0.05, 0.35 + rnd() * 0.7, (rnd() - 0.5) * 1.7), v: V(-0.6 - rnd() * 2.6, 0.8 + rnd() * 3.2, (rnd() - 0.5) * 5), r: rnd() * 6 });
        deb.setColorAt(i, new T.Color(i % 3 === 0 ? 0xbfe6ff : i % 3 === 1 ? 0x888c92 : 0xd04a3a));
      }
      scene.add(deb);
      const flash = sprite(glowTex, true); flash.position.set(-0.2, 0.7, 0.4);
      const bump = sprite(glowTex, true); bump.material.color.set(0xff3030);
      const M4 = new T.Matrix4(), Q = new T.Quaternion(), E3 = new T.Euler(), SC = V(1, 1, 1);

      // ---------- camera ----------
      const OFF = [
        [V(2.4, 2.1, 8.6), V(2.0, 1.9, 7.8), 1.3],
        [V(1.8, 1.7, 6.6), V(1.5, 1.5, 6.0), 1.0],
        [V(2.6, 2.0, 7.6), V(2.2, 1.8, 7.0), 1.2],
        [V(-0.4, 2.1, 7.6), V(-0.6, 1.8, 6.6), 1.0],
        [V(-0.2, 4.6, 10.5), V(-0.1, 4.8, 11.0), 0.9],
      ];
      const camAt = (t, st) => {
        const r = runAt(t), R = st.R; const [o0, o1, ly] = OFF[r];
        const end = r < 4 ? [L2, L3, L4, L5][r] : END;
        const a = eio(prog(t, R.a, end - R.a));
        const lx = r === 4 ? -1.6 : Math.min(st.x + (r === 1 ? 1.0 : r === 3 ? 1.3 : 0.6), r === 3 ? -0.7 : -1.3);
        const look = V(lx, ly, 0);
        return [look.clone().add(o0.clone().lerp(o1, a)), look];
      };

      // ---------- labels ----------
      const LB = {
        rigid: [() => CARS.t.g.localToWorld(V(-0.9, 1.45, 0.8)), -150, -240],
        fold: [() => CARS.x.front.localToWorld(V(0.35, 0.85, 0.9)), -40, 330],
        cage: [() => CARS.x.g.localToWorld(V(-0.4, 1.42, 0.85)), 60, -260],
      };
      const proj = (v) => { const p = v.clone().project(camera); return [(p.x + 1) * 540, (1 - p.y) * 960]; };
      const placeLabels = () => {
        for (const id in LB) {
          const [anchor, dx, dy] = LB[id];
          const el = document.getElementById("lb-" + id);
          const [x, y] = proj(anchor());
          el.style.transform = "translate(" + x.toFixed(1) + "px," + y.toFixed(1) + "px)";
          const ln = el.children[1], txt = el.children[2];
          ln.style.width = Math.hypot(dx, dy).toFixed(1) + "px";
          ln.style.transform = "rotate(" + Math.atan2(dy, dx) + "rad)";
          txt.style.left = dx + (dx < 0 ? 10 : -10) + "px"; txt.style.transform = dx < 0 ? "translateX(-100%)" : "none";
          txt.style.top = dy - 26 + "px";
        }
      };

      const kmhEl = document.getElementById("v-kmh"), gEl = document.getElementById("v-g"), gwEl = document.getElementById("v-gw");
      const renderAt = (t) => {
        const st = state(t), R = st.R;
        for (const k in CARS) CARS[k].g.visible = k === R.k;
        const C = CARS[R.k];
        C.g.position.set(st.x, 0, 0);
        const f = (FL - st.crush) / FL; C.front.scale.x = f;
        const cf = st.crush / 0.8;
        C.slices.forEach((s, i) => { s.position.y = 0.56 + (i % 2 ? 1 : -1) * 0.07 * cf * (i < NSL - 1 ? 1 : 0.4); s.rotation.z = (i % 2 ? 1 : -1) * 0.35 * cf; });
        C.wheels[2].position.x = C.wheels[3].position.x = 0.9 + 0.33 * f;
        C.wheels.forEach((w) => { w.rotation.z = t < R.hit ? -(VEL * t) / 0.34 : -(VEL * R.hit) / 0.34; });
        C.hip.rotation.z = -st.lean;
        // camera with impact shake
        const [co, cl] = camAt(t, st);
        const sh = t >= R.hit ? (R.k === "t" ? 0.14 : 0.05) * Math.exp(-(t - R.hit) * 6) : 0;
        camera.position.copy(co).add(V(sh * Math.sin(t * 91), sh * Math.sin(t * 77 + 1), 0)); camera.lookAt(cl); camera.updateMatrixWorld();
        // debris (slow motion after the hit)
        const tau = (t - R.hit) * (R.k === "x" ? 0.45 : 0.8);
        for (let i = 0; i < ND; i++) {
          const D = DEB[i]; const on = tau > 0 && tau < 2.4 && (R.k !== "t" || i % 3 !== 0);
          const p = D.o.clone().addScaledVector(D.v, tau); p.y += -4.9 * tau * tau; p.y = Math.max(0.025, p.y);
          E3.set(D.r + tau * 7, D.r * 2 + tau * 5, 0); Q.setFromEuler(E3);
          const s = on ? 1 : 0.0001; SC.set(s, s, s); M4.compose(p, Q, SC); deb.setMatrixAt(i, M4);
        }
        deb.instanceMatrix.needsUpdate = true;
        const fl = t >= R.hit ? Math.exp(-(t - R.hit) * 7) : 0;
        flash.material.opacity = 0.9 * fl; flash.scale.setScalar(1.5 + 2.5 * (1 - fl));
        if (R.k === "t") { const hp = C.head.getWorldPosition(V(0, 0, 0)); bump.position.copy(hp).add(V(0.12, 0, 0.1)); bump.material.opacity = 0.85 * prog(t, R.hit + 0.08, 0.06) * (1 - prog(t, R.hit + 0.35, 0.4)); bump.scale.setScalar(0.7); } else bump.material.opacity = 0;
        // HUD: speed, and the force on you (only for the tank and the x-ray car)
        kmhEl.textContent = Math.round(st.kmh);
        gwEl.style.opacity = R.g > 0 && t < L5 ? 1 : 0;
        gEl.textContent = Math.round(st.gNow); gEl.style.color = R.g > 50 ? "#ff5a4f" : "#5ee08a";
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      tl.set("#v-hook", { opacity: 1, scale: 1 }, 0);
      tl.fromTo("#v-hook", { scale: 1.12 }, { scale: 1, duration: 0.35, ease: "back.out(2)" }, 0);
      tl.to("#v-hook", { opacity: 0, duration: 0.2 }, L2 - 0.1);
      tl.set("#v-hud", { opacity: 1 }, 0);
      tl.to("#v-hud", { opacity: 0, duration: 0.2 }, L5 - 0.25);
      pill("#v-p0", tSecond + 0.1, L3 - 0.05);
      show("rigid", tNothing, L4 - 0.1);
      pill("#v-p1", tHuge - 0.05, L4 - 0.05);
      show("fold", tFold + 0.3, L5 - 0.2);
      show("cage", tRigid, L5 - 0.2);
      pill("#v-p2", tDrops, L5 - 0.25);
      pop("#v-title", W("l05", "crumple") - 0.15);
      fade("#v-pat", W("l05", "zone") + 0.3);
      pop("#v-daily", W("l05", "zone") + 0.65);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("crumple-zone", body, ["v-bg", "v-lbls"], js)
print("ok")
