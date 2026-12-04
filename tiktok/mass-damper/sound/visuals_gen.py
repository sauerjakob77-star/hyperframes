from common import write

PILL = "background: rgba(10, 12, 20, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("stiff", "TOTALLY STIFF", "#dfe6f0"), ("flex", "FLEXIBLE", "#ffffff"), ("ball", "660 t STEEL BALL", "#ffd23f"), ("damper", "DAMPER", "#ff8a3d"),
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
      #v-hook {{ position: absolute; left: 40px; top: 450px; width: 1000px; height: 300px; border-radius: 36px; background: rgba(14, 17, 26, 0.92);
                 border: 3px solid rgba(255, 255, 255, 0.16); box-shadow: 0 12px 40px rgba(0, 0, 0, 0.55); text-align: center;
                 font-family: Inter, sans-serif; font-weight: 900; line-height: 1.02; padding-top: 34px; }}
    </style>
    <div id="v-bg" class="beat" style="background: linear-gradient(180deg, #1b2330 0%, #2c3646 45%, #4a5566 80%, #5d6878 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
    <div id="v-flash" style="position: absolute; inset: 0; background: #e6ecff; opacity: 0"></div>
    <div id="v-hud" class="center mono" style="top: 1580px; font-size: 50px; color: #ffffff; opacity: 0"><span style="{PILL}">SWAY <span style="display: inline-block; width: 320px; height: 30px; background: rgba(255, 255, 255, 0.16); border-radius: 8px; vertical-align: middle; overflow: hidden"><span id="v-spd" style="display: block; height: 100%; width: 0; background: #ffd23f"></span></span></span></div>
{pill(0, "✗ it cracks", "red", 60)}{pill(1, "✗ it sways more and more", "red", 54)}{pill(2, "✓ sway down up to 40%", "", 56)}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE TUNED<br /><span class="yellow">MASS DAMPER</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #c9cfdc; opacity: 0"><span style="{PILL}">Taipei 101: a 660 t ball</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
    <div id="v-hook"><div style="font-size: 132px; color: #ffffff; white-space: nowrap">508 M TALL</div><div style="font-size: 88px; color: #ffce3d; margin-top: 10px; white-space: nowrap">WHY NO SNAP?</div></div>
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

      // ---------- stormy city ----------
      camera.far = 900; camera.updateProjectionMatrix();
      renderer.localClippingEnabled = true;
      scene.fog = new T.FogExp2(0x3a4352, 0.012);
      sun.position.set(-6, 14, 10); sun.intensity = 1.6; sun.color.set(0xdfe6f5);
      hemi.color.set(0xaab6cc); hemi.groundColor.set(0x1a1c22); hemi.intensity = 1.0;
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      const tStiff = W("l02", "stiff"), tCracks = W("l02", "cracks");
      const tFlex = W("l03", "flexible"), tFurther = W("l03", "further", 1);
      const tHang = W("l04", "hang"), tBall = W("l04", "ball"), tSways = W("l04", "sways"), tLags = W("l04", "lags"), tDampers = W("l04", "dampers"), tEnergy = W("l04", "energy"), tThe = W("l04", "sway", 1) - 0.25, tDrops = W("l04", "drops"), t40 = W("l04", "40");
      const H = 20, NS = 48, OM = (2 * Math.PI) / 1.7;
      const wAt = (s) => 3.0 - 0.8 * s;
      const f = (s) => (s * s * (3 - s)) / 2, fp = (s) => (3 * s * (2 - s)) / 2;

      // ---------- motion model ----------
      const Q = (t) => (t < L3 ? 1 : t < L4 ? 0.7 : t < L5 ? 0.7 - 0.45 * prog(t, tThe, 2) : 0.1);
      const quake = (t) => Q(t) * (0.06 * Math.sin(23 * t) + 0.045 * Math.sin(37 * t + 1) + 0.03 * Math.sin(51 * t + 2));
      const Eat = (t) => {
        if (t < L2) return 0.9 + 0.25 * prog(t, 2.3, 1.5);
        if (t < L3) return 0;
        if (t < L4) return 0.3 + 1.9 * eio(prog(t, L3 + 0.25, L4 - L3 - 0.25));
        if (t < L5) return 2.2 * (1 - 0.4 * eio(prog(t, tLags, tDrops + 0.6 - tLags)));
        return 1.32 - 1.0 * eio(prog(t, L5, 2.0));
      };
      const Uat = (t) => (t >= L2 && t < L3 ? 0.07 * Math.sin(t * 19) + 0.04 * Math.sin(t * 31) : Eat(t) * Math.sin(OM * t));
      const Ebat = (t) => (t < L4 ? 0 : 0.5 * eo(prog(t, tSways - 0.4, 0.9)) * (t < L5 ? 1 : 1 - 0.7 * prog(t, L5, 2)));
      const ballX = (t) => -Ebat(t) * Math.cos(OM * t); // lags the tower by a quarter swing
      const frame = (s, U, g) => [g + U * f(s), s * H, -Math.atan((U * fp(s)) / H)];

      // ---------- materials ----------
      const winTex = canvasTex(256, 32, (g, w, h) => {
        g.fillStyle = "#1d2c3c"; g.fillRect(0, 0, w, h);
        for (let i = 0; i < 8; i++) { const lit = rnd() < 0.3; g.fillStyle = lit ? "#ffd89a" : rnd() < 0.5 ? "#4f7090" : "#3b5a78"; g.fillRect(i * 32 + 3, 5, 26, 22); }
      });
      winTex.wrapS = T.RepeatWrapping; winTex.repeat.set(4, 1);
      const CUT = new T.Plane(V(0, 0, -1), 1000);
      const glassM = std({ map: winTex, metalness: 0.55, roughness: 0.2, flatShading: true, emissive: 0xffffff, emissiveMap: winTex, emissiveIntensity: 0.25 });
      const glassCutM = std({ map: winTex, metalness: 0.55, roughness: 0.2, flatShading: true, emissive: 0xffffff, emissiveMap: winTex, emissiveIntensity: 0.25, side: T.DoubleSide, clippingPlanes: [CUT] });
      const bandM = std({ color: 0x9aa6b4, metalness: 0.6, roughness: 0.35, flatShading: true });
      const bandCutM = std({ color: 0x9aa6b4, metalness: 0.6, roughness: 0.35, flatShading: true, side: T.DoubleSide, clippingPlanes: [CUT] });

      // ---------- the tower: 48 floor slices that bend like a cantilever ----------
      const SL = [];
      const SC0 = 0.74, SC1 = 0.93; // the cut-open section around the ball
      for (let i = 0; i < NS; i++) {
        const s = (i + 0.5) / NS, w = wAt(s), cut = s > SC0 && s < SC1;
        const g = new T.Group(); scene.add(g);
        const hs = H / NS;
        const wall = new T.Mesh(new T.CylinderGeometry(w / Math.SQRT2, w / Math.SQRT2, hs * 0.82, 4, 1, true), cut ? glassCutM : glassM); wall.rotation.y = Math.PI / 4; g.add(wall);
        const band = new T.Mesh(new T.CylinderGeometry((w + 0.08) / Math.SQRT2, (w + 0.08) / Math.SQRT2, hs * 0.18, 4, 1, true), cut ? bandCutM : bandM); band.rotation.y = Math.PI / 4; band.position.y = hs * 0.41; g.add(band);
        SL.push({ g, s });
      }
      const crown = new T.Group(); scene.add(crown);
      box(wAt(1) * 0.98, 0.15, wAt(1) * 0.98, bandM, 0, 0.0, 0, crown);
      box(1.2, 0.9, 1.2, bandM, 0, 0.5, 0, crown);
      const spire = new T.Mesh(new T.CylinderGeometry(0.05, 0.16, 4.0, 8), std({ color: 0xc8d0da, metalness: 0.8, roughness: 0.25 })); spire.position.y = 2.9; crown.add(spire);
      const beacon = sprite(glowTex, true, crown); beacon.position.y = 4.95; beacon.scale.setScalar(0.9);
      // the room inside the cut: floor slab, ceiling, warm light
      const ROOM = new T.Group(); scene.add(ROOM);
      const slabM = std({ color: 0x7b828c, roughness: 0.8, clippingPlanes: [CUT], side: T.DoubleSide });
      const sa = 0.905, sf = 0.765, sb = 0.825; // anchor (ceiling), damper floor, ball centre
      box(wAt(sf) * 0.96, 0.14, wAt(sf) * 0.96, slabM, 0, (sf - sb) * H, 0, ROOM);
      box(wAt(sa) * 0.96, 0.14, wAt(sa) * 0.96, slabM, 0, (sa - sb) * H, 0, ROOM);
      const roomLight = new T.PointLight(0xffd7a0, 0, 7, 1.6); roomLight.position.set(0, 0.6, -0.2); ROOM.add(roomLight);
      // the 660 t ball, cables, dampers
      const ballM = std({ color: 0xf2c14e, metalness: 0.85, roughness: 0.25 });
      const ball = new T.Mesh(new T.SphereGeometry(0.58, 40, 28), ballM); scene.add(ball);
      const ring = new T.Mesh(new T.TorusGeometry(0.6, 0.05, 8, 40), std({ color: 0x5a616c, metalness: 0.8, roughness: 0.3 })); ring.rotation.x = Math.PI / 2; ball.add(ring);
      const cylG = new T.CylinderGeometry(1, 1, 1, 10, 1);
      const mkLine = (r, m) => { const mesh = new T.Mesh(cylG, m); mesh.userData.r = r; scene.add(mesh); return mesh; };
      const setLine = (m, a, b) => { const d = b.clone().sub(a); const L = d.length(); m.visible = L > 0.01; if (!m.visible) return; m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(UP, d.multiplyScalar(1 / L)); m.scale.set(m.userData.r, L, m.userData.r); };
      const cableM = std({ color: 0x2b2f36, metalness: 0.8, roughness: 0.4 });
      const CAB = [0, 1, 2, 3].map(() => mkLine(0.035, cableM));
      const heatM = std({ color: 0x3a3f47, metalness: 0.6, roughness: 0.35, emissive: 0xff5a1a, emissiveIntensity: 0 });
      const rodM = std({ color: 0xd6dde6, metalness: 0.9, roughness: 0.2 });
      const DMP = [[-1, -1], [1, -1], [-1, 1], [1, 1]].map(([sx, sz]) => ({ sx, sz, h: mkLine(0.1, heatM), r: mkLine(0.04, rodM), glow: sprite(glowTex, true) }));

      // ---------- ground, city, sky, rain ----------
      const roadTex = canvasTex(256, 256, (g, w) => { g.fillStyle = "#2b2e33"; g.fillRect(0, 0, w, w); g.fillStyle = "#3d4148"; g.fillRect(0, 0, w, 40); g.fillRect(0, 0, 40, w); g.fillStyle = "#c9c27a"; for (let i = 0; i < 8; i++) g.fillRect(i * 32 + 50, 18, 16, 4); });
      roadTex.wrapS = roadTex.wrapT = T.RepeatWrapping; roadTex.repeat.set(60, 60);
      const GRD = new T.Group(); scene.add(GRD);
      const ground = new T.Mesh(new T.PlaneGeometry(800, 800), std({ map: roadTex, roughness: 0.6, metalness: 0.2 })); ground.rotation.x = -Math.PI / 2; GRD.add(ground);
      box(7, 0.3, 7, std({ color: 0x8c939c, roughness: 0.8 }), 0, 0.15, 0, GRD);
      const cityTex = canvasTex(64, 128, (g, w, h) => { g.fillStyle = "#2a3340"; g.fillRect(0, 0, w, h); for (let y = 4; y < h; y += 10) for (let x = 4; x < w; x += 10) { g.fillStyle = rnd() < 0.25 ? "#e8c88a" : "#3f4c5c"; g.fillRect(x, y, 6, 6); } });
      const CITY = [];
      for (let i = 0; i < 160; i++) {
        const a = rnd() * Math.PI * 2, r = 7 + rnd() * 70, x = Math.cos(a) * r, z = Math.sin(a) * r;
        if (z > -4 && Math.abs(x) < 9) continue;
        const h = 1.5 + rnd() * (r < 20 ? 6 : 10), w = 1.2 + rnd() * 2.2;
        const m = box(w, h, w, std({ map: cityTex, roughness: 0.7, metalness: 0.3, emissive: 0xffffff, emissiveMap: cityTex, emissiveIntensity: 0.3 }), x, h / 2, z, GRD);
        CITY.push(m);
      }
      const cloudTex = radial([[0, "rgba(70,76,88,0.95)"], [0.5, "rgba(60,66,78,0.6)"], [1, "rgba(50,56,68,0)"]]);
      const CLOUDS = [];
      for (let i = 0; i < 60; i++) { const s = new T.Sprite(new T.SpriteMaterial({ map: cloudTex, transparent: true, opacity: 0.9, depthWrite: false })); s.position.set(-90 + rnd() * 180, 30 + rnd() * 18, -80 + rnd() * 70); const sc = 20 + rnd() * 25; s.scale.set(sc * 1.6, sc * 0.6, 1); scene.add(s); CLOUDS.push({ s, x: s.position.x, sp: 1 + rnd() * 2 }); }
      const NR = 1300, RU = [];
      const rainM = new T.MeshBasicMaterial({ color: 0xc8d4e6, transparent: true, opacity: 0.35, depthWrite: false });
      const rain = new T.InstancedMesh(new T.BoxGeometry(0.02, 0.9, 0.02), rainM, NR); rain.instanceMatrix.setUsage(T.DynamicDrawUsage); rain.frustumCulled = false; scene.add(rain);
      for (let i = 0; i < NR; i++) RU.push([rnd() * 30, rnd() * 30, rnd() * 30, 0.8 + rnd() * 0.4]);
      const M4 = new T.Matrix4(), QR = new T.Quaternion().setFromEuler(new T.Euler(0, 0, 0.3)), S1 = V(1, 1, 1);

      // ---------- cracks (l02) ----------
      const CR = [];
      const crackM = new T.MeshBasicMaterial({ color: 0x0b0c0e });
      for (let k = 0; k < 7; k++) {
        const face = k % 2, pts = []; let x = -1.1 + rnd() * 2.2, y = 0.05;
        for (let j = 0; j < 14; j++) { pts.push(face ? V(wAt(y / H) / 2 + 0.03, y, x) : V(x, y, wAt(y / H) / 2 + 0.03)); x += (rnd() - 0.5) * 0.7; y += 0.25 + rnd() * 0.45; }
        const g = new T.TubeGeometry(new T.CatmullRomCurve3(pts, false, "catmullrom", 0.1), 120, 0.03 + rnd() * 0.02, 5, false);
        const m = new T.Mesh(g, crackM); scene.add(m); CR.push({ m, n: g.index.count, d: rnd() * 0.5 });
      }

      // ---------- particles ----------
      const PARTS = [];
      const addP = (o) => { o.spr = sprite(o.tex, o.add, scene); if (o.col) o.spr.material.color.set(o.col); PARTS.push(o); };
      for (let i = 0; i < 70; i++) { const b = tCracks - 0.1 + rnd() * 1.2, face = rnd() < 0.5; const y = 0.3 + rnd() * 5; addP({ b, life: 1.4, o: face ? V(wAt(0) / 2 + 0.1, y, -1.3 + rnd() * 2.6) : V(-1.3 + rnd() * 2.6, y, wAt(0) / 2 + 0.1), v: V((rnd() - 0.2) * 1.2, rnd() * 0.8, 0.6 + rnd() * 1.4), g: 7, s0: 0.12, s1: 0.1, op: 0.9, tex: glowTex, add: true, col: 0xa8d8ff }); }
      for (let i = 0; i < 26; i++) { const b = tCracks - 0.05 + rnd() * 1.0; addP({ b, life: 2.0, o: V(-1.6 + rnd() * 3.2, 0.2 + rnd() * 1.5, 1.6 + rnd() * 0.3), v: V((rnd() - 0.5) * 1.5, 0.4 + rnd() * 0.6, 0.5 + rnd()), g: 0, s0: 0.6, s1: 2.5, op: 0.6, tex: smokeTex, add: false, col: 0xb8b0a4 }); }

      // ---------- camera ----------
      const CAM = [
        [0, V(4.5, 1.0, 9.0), V(0, 9.0, 0)],
        [2.2, V(6.0, 7.0, 21.0), V(0, 11.0, 0)],
        [L2 - 1e-4, V(4.5, 10.0, 31.0), V(0, 10.8, 0)],
        [L2, V(3.5, 2.6, 10.5), V(0, 2.8, 0)],
        [tCracks, V(4.5, 3.2, 11.5), V(0, 3.0, 0)],
        [L3 - 1e-4, V(5.5, 4.5, 14.0), V(0, 3.8, 0)],
        [L3, V(6.0, 10.0, 31.0), V(0, 10.8, 0)],
        [L4 - 1e-4, V(3.0, 10.0, 34.0), V(0, 10.8, 0)],
        [L4, V(4.0, 17.5, 15.0), V(0.4, 16.0, 0)],
        [tBall + 0.2, V(2.2, 16.8, 9.5), V(0.5, 16.3, 0)],
        [tLags, V(2.6, 16.8, 10.5), V(0.7, 16.2, 0)],
        [tDampers + 0.2, V(1.8, 16.2, 9.0), V(0.7, 15.9, 0)],
        [tThe - 0.1, V(2.4, 16.5, 10.5), V(0.7, 16.0, 0)],
        [tThe + 0.6, V(4.0, 10.0, 33.0), V(0, 10.6, 0)],
        [L5 - 1e-4, V(3.0, 10.0, 35.0), V(0, 10.6, 0)],
        [L5, V(-4.0, 6.0, 46.0), V(-6.7, 6.0, 0)],
        [END, V(-4.6, 6.0, 47.0), V(-6.7, 6.0, 0)],
      ];
      const camAt = (t) => {
        let k = 0; while (k < CAM.length - 1 && t >= CAM[k + 1][0]) k++;
        if (k === CAM.length - 1) return [CAM[k][1].clone(), CAM[k][2].clone()];
        const [t0, p0, q0] = CAM[k], [t1, p1, q1] = CAM[k + 1];
        const a = eio(prog(t, t0, t1 - t0));
        return [p0.clone().lerp(p1, a), q0.clone().lerp(q1, a)];
      };

      // ---------- labels ----------
      let BALLP = V(0, 16.5, 0), DMPP = V(0, 15.5, 0), TOPP = V(0, 19, 0);
      const LB = {
        stiff: [() => V(0, 4.2, wAt(0.2) / 2), 150, -260],
        flex: [() => TOPP, -200, 230],
        ball: [() => BALLP.clone().add(V(-0.3, 0.3, 0.3)), -150, -300],
        damper: [() => DMPP, 190, 280],
      };
      const proj = (v) => { const p = v.clone().project(camera); return [(p.x + 1) * 540, (1 - p.y) * 960]; };
      const placeLabels = () => {
        for (const id in LB) {
          const [anchor, dx0, dy] = LB[id];
          const el = document.getElementById("lb-" + id);
          const [x, y] = proj(anchor());
          const dx = id === "ball" ? (x < 540 ? 160 : -160) : dx0;
          el.style.transform = "translate(" + x.toFixed(1) + "px," + y.toFixed(1) + "px)";
          const ln = el.children[1], txt = el.children[2];
          ln.style.width = Math.hypot(dx, dy).toFixed(1) + "px";
          ln.style.transform = "rotate(" + Math.atan2(dy, dx) + "rad)";
          txt.style.left = dx + (dx < 0 ? 10 : -10) + "px"; txt.style.transform = dx < 0 ? "translateX(-100%)" : "none";
          txt.style.top = dy - 26 + "px";
        }
      };

      const barEl = document.getElementById("v-spd");
      const flashEl = document.getElementById("v-flash");
      const FLASH = [0.0, 3.3, 8.2];
      const renderAt = (t) => {
        const g = quake(t), U = Uat(t);
        GRD.position.x = g;
        SL.forEach((sl) => { const [x, y, r] = frame(sl.s, U, g); sl.g.position.set(x, y - H / NS / 2 + H / NS / 2, 0); sl.g.rotation.z = r; });
        const [cx0, cy0, cr0] = frame(1, U, g); crown.position.set(cx0, cy0, 0); crown.rotation.z = cr0;
        const [rx, ry, rr] = frame(sb, U, g); ROOM.position.set(rx, ry, 0); ROOM.rotation.z = rr;
        TOPP = V(cx0, cy0 - 1.5, 0);
        // cutaway + ball only in l04
        const on4 = t >= L4 && t < L5;
        CUT.constant = on4 ? 0 : 1000;
        ROOM.visible = on4; roomLight.intensity = on4 ? 6 : 0;
        const drop = 1 - eo(prog(t, tHang - 0.05, 0.8));
        const bx = rx + ballX(t), by = ry - 0.0 + 2.2 * drop;
        ball.visible = on4; ball.position.set(bx, by, 0); ball.rotation.z = ballX(t) * 0.4;
        BALLP = ball.position.clone();
        const [ax, ay] = frame(sa, U, g);
        [[-0.35, -0.35], [0.35, -0.35], [-0.35, 0.35], [0.35, 0.35]].forEach(([dx, dz], k) => { if (!on4) { CAB[k].visible = false; return; } setLine(CAB[k], V(ax + dx * 1.3, ay - 0.07, dz * 1.3), V(bx + dx * 0.5, by + 0.4, dz * 0.5)); });
        const [fx, fy] = frame(sf, U, g);
        const heat = on4 ? prog(t, tDampers - 0.1, 0.5) * (1 - prog(t, tThe + 0.5, 1.0)) : 0;
        const vel = Math.abs(Math.sin(OM * t));
        heatM.emissiveIntensity = heat * (0.6 + 1.4 * vel);
        DMP.forEach((d) => {
          d.h.visible = d.r.visible = on4; d.glow.visible = on4 && heat > 0.01;
          if (!on4) return;
          const foot = V(fx + d.sx * 0.95, fy + 0.07, d.sz * 0.7), tip = V(bx + d.sx * 0.3, by - 0.42, d.sz * 0.3);
          const mid = foot.clone().lerp(tip, 0.55);
          setLine(d.h, foot, mid); setLine(d.r, mid, tip);
          if (d.glow.visible) { d.glow.position.copy(foot.clone().lerp(mid, 0.5)); d.glow.scale.setScalar(0.9 + 0.4 * vel); d.glow.material.opacity = 0.8 * heat; d.glow.material.color.set(0xff7a2a); }
        });
        DMPP = V(fx - 0.95, fy + 0.3, 0.7);
        // cracks
        CR.forEach((c) => { const p = t >= L2 && t < L3 ? eo(prog(t, tCracks - 0.15 + c.d * 0.4, 0.7)) : 0; c.m.visible = p > 0.01; c.m.geometry.setDrawRange(0, Math.floor(c.n * p / 3) * 3); c.m.position.x = g; });
        // particles
        for (const p of PARTS) {
          const a = t - p.b;
          if (a < 0 || a >= p.life || t >= L3) { p.spr.visible = false; continue; }
          const u = a / p.life, pos = p.o.clone().addScaledVector(p.v, a); pos.y -= 0.5 * p.g * a * a;
          if (pos.y < 0.05) { p.spr.visible = false; continue; }
          p.spr.visible = true; p.spr.position.copy(pos);
          const s = p.s0 + (p.s1 - p.s0) * u; p.spr.scale.set(s, s, 1);
          p.spr.material.opacity = p.op * Math.min(1, u * 8) * (1 - u * u);
        }
        // camera
        const [co, cl] = camAt(t);
        const shk = 0.5 * Q(t) * (t < L5 ? 1 : 0) * (0.04 * Math.sin(t * 41) + 0.03 * Math.sin(t * 29 + 1)) + (t >= tCracks && t < tCracks + 0.6 ? 0.12 * Math.exp(-(t - tCracks) * 5) * Math.sin((t - tCracks) * 50) : 0);
        const fol = t >= L4 && t < L5 ? 0.8 * U * f(sb) * (1 - prog(t, tThe - 0.1, 0.7)) : 0; cl.x += fol; camera.position.set(co.x + fol + shk, co.y + shk * 0.6, co.z); camera.lookAt(cl); camera.updateMatrixWorld();
        // sky, rain, flashes
        CLOUDS.forEach((c) => (c.s.position.x = c.x + c.sp * t));
        const cp = camera.position;
        for (let i = 0; i < NR; i++) { const r = RU[i]; const wrap = (v, c) => ((((v - c + 15) % 30) + 30) % 30) + c - 15; M4.compose(V(wrap(r[0] + 6 * t, cp.x), wrap(r[1] - 18 * r[3] * t, cp.y), wrap(r[2], cp.z - 12)), QR, S1); rain.setMatrixAt(i, M4); }
        rain.instanceMatrix.needsUpdate = true; rainM.opacity = t < L5 ? 0.35 : 0.35 * (1 - prog(t, L5, 1.5));
        let fl = 0; FLASH.forEach((f0) => { const a = t - f0; if (a >= 0 && a < 0.5) fl = Math.max(fl, (a < 0.06 ? 1 : a < 0.12 ? 0.3 : a < 0.18 ? 0.8 : 0) * (1 - a * 1.2)); });
        flashEl.style.opacity = (0.55 * fl).toFixed(3); hemi.intensity = 1.0 + 3 * fl;
        beacon.material.opacity = 0.5 + 0.5 * (Math.sin(t * 6) > 0 ? 1 : 0.2);
        // sway meter
        const sw = t >= L2 && t < L3 ? 0.06 : clamp(Eat(t) / 2.2, 0, 1);
        barEl.style.width = (sw * 100).toFixed(1) + "%"; barEl.style.background = sw > 0.75 ? "#ff5a4f" : sw > 0.45 ? "#ffd23f" : "#5ee08a";
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      tl.set("#v-hook", { opacity: 1, scale: 1 }, 0);
      tl.fromTo("#v-hook", { scale: 1.12 }, { scale: 1, duration: 0.35, ease: "back.out(2)" }, 0);
      tl.to("#v-hook", { opacity: 0, duration: 0.2 }, 1.85);
      tl.fromTo("#v-hud", { opacity: 0 }, { opacity: 1, duration: 0.25 }, 1.9);
      tl.to("#v-hud", { opacity: 0, duration: 0.2 }, L5 - 0.25);
      show("stiff", tStiff, L3 - 0.1);
      pill("#v-p0", tCracks + 0.05, L3 - 0.05);
      show("flex", tFlex, L4 - 0.1);
      pill("#v-p1", tFurther - 0.05, L4 - 0.05);
      show("ball", tBall + 0.15, tDampers - 0.1);
      show("damper", tDampers, tThe - 0.05);
      pill("#v-p2", t40 - 0.15, L5 - 0.3);
      pop("#v-title", W("l05", "tuned") - 0.15);
      fade("#v-pat", W("l05", "damper") + 0.3);
      pop("#v-daily", W("l05", "damper") + 0.65);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("mass-damper", body, ["v-bg", "v-lbls"], js)
print("ok")
