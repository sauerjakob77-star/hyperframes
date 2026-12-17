from common import write

PILL = "background: rgba(10, 12, 20, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("this", "THIS ONE?", "#ffd23f"), ("switch", "SWITCH", "#dfe6f0"), ("plug", "PLUG", "#dfe6f0"),
    ("bulb", "GLASS BULB", "#9fd8ff"), ("liquid", "LIQUID", "#ff6a5a"), ("bubble", "AIR BUBBLE", "#dfe6f0"),
    ("only", "ONLY THIS ONE ✓", "#5ee08a"),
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
    <div id="v-bg" class="beat" style="background: linear-gradient(180deg, #05070c 0%, #0b1220 55%, #121a2a 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
    <div id="v-hud" class="center mono" style="top: 1460px; font-size: 64px; color: #ffd23f; opacity: 0"><span style="{PILL}">🌡 <span id="v-temp">20</span> °C</span></div>
{pill(0, "✗ the whole building floods", "red", 54)}{pill(1, "✗ nobody flips it", "red", 60)}{pill(2, "✓ only the one above the fire")}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">FIRE SPRINKLER</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #c9cfdc; opacity: 0"><span style="{PILL}">most fires are held by 1 or 2 sprinklers</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
    <div id="v-hook"><div style="font-size: 132px; color: #ffffff; white-space: nowrap">FIRE!</div><div style="font-size: 88px; color: #ffce3d; margin-top: 10px; white-space: nowrap">HOW DOES IT KNOW?</div></div>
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

      // ---------- a sprinkler head (pendent, local y up; ~1.9 units from pipe to deflector) ----------
      const brass = std({ color: 0xc9a04a, metalness: 0.9, roughness: 0.3 });
      const pipeM = std({ color: 0xb3261e, metalness: 0.3, roughness: 0.45 });
      const defTex = canvasTex(256, 256, (g, w) => { g.fillStyle = "#000"; g.fillRect(0, 0, w, w); g.fillStyle = "#fff"; g.beginPath(); g.arc(w / 2, w / 2, w / 2 - 2, 0, Math.PI * 2); g.fill(); g.fillStyle = "#000"; for (let k = 0; k < 16; k++) { g.save(); g.translate(w / 2, w / 2); g.rotate((k / 16) * Math.PI * 2); g.fillRect(70, -6, 60, 12); g.restore(); } });
      const makeHead = (parent, s) => {
        const g = new T.Group(); g.scale.setScalar(s); parent.add(g);
        const add = (geo, m, y) => { const o = new T.Mesh(geo, m); o.position.y = y; g.add(o); return o; };
        add(new T.CylinderGeometry(0.17, 0.17, 0.6, 24), pipeM, 0.95);
        add(new T.CylinderGeometry(0.2, 0.2, 0.15, 6), brass, 0.58);
        add(new T.CylinderGeometry(0.13, 0.15, 0.2, 24), brass, 0.4);
        const cap = add(new T.CylinderGeometry(0.075, 0.075, 0.04, 24), std({ color: 0xe8ecf2, metalness: 0.6, roughness: 0.3 }), 0.28);
        [-1, 1].forEach((sd) => { const pts = [V(sd * 0.14, 0.38, 0), V(sd * 0.17, 0.05, 0), V(sd * 0.1, -0.32, 0), V(0, -0.45, 0)]; g.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 24, 0.028, 8, false), brass)); });
        add(new T.CylinderGeometry(0.035, 0.04, 0.06, 12), brass, -0.45);
        const def = new T.Mesh(new T.CircleGeometry(0.32, 48), std({ color: 0xc9a04a, metalness: 0.9, roughness: 0.3, alphaMap: defTex, alphaTest: 0.5, side: T.DoubleSide })); def.rotation.x = Math.PI / 2; def.position.y = -0.5; g.add(def);
        const glass = add(new T.CapsuleGeometry(0.055, 0.56, 8, 20), std({ color: 0xeaf6ff, metalness: 0.1, roughness: 0.05, transparent: true, opacity: 0.28, depthWrite: false }), -0.09);
        const liq = add(new T.CapsuleGeometry(0.043, 0.54, 8, 20), std({ color: 0xe4231b, roughness: 0.2, emissive: 0x9a0d08, emissiveIntensity: 0.6, transparent: true, opacity: 0.88 }), -0.09);
        const bub = add(new T.SphereGeometry(0.034, 16, 12), std({ color: 0xffd8d4, roughness: 0.1, transparent: true, opacity: 0.9 }), 0.16);
        return { g, cap, glass, liq, bub };
      };

      // ---------- the building: 2 rooms x 3 floors, front wall cut away ----------
      const RW = 2.0, RH = 1.4, RD = 1.6, SL = 0.1;
      const COLS = [-1.025, 1.025], YB = [0, 1.5, 3.0];
      const wallM = std({ color: 0xe2d6c2, roughness: 0.9 }), slabM = std({ color: 0x9aa0aa, roughness: 0.8 });
      const woodTex = canvasTex(256, 256, (g, w) => { g.fillStyle = "#8a6440"; g.fillRect(0, 0, w, w); for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? "#7b5836" : "#94704a"; g.fillRect(0, i * 32, w, 30); } });
      const floorM = std({ map: woodTex, roughness: 0.75 });
      const bld = new T.Group(); scene.add(bld);
      box(4.2, SL, RD + 0.1, slabM, 0, -SL / 2, 0, bld);
      YB.forEach((yb) => { box(4.1, 0.012, RD, floorM, 0, yb + 0.006, 0, bld); box(4.2, SL, RD + 0.1, slabM, 0, yb + RH + SL / 2, 0, bld); });
      box(4.2, 4.5, 0.05, wallM, 0, 2.25, -RD / 2 - 0.025, bld);
      [-2.075, 0, 2.075].forEach((x) => box(0.05, 4.5, RD, wallM, x, 2.25, 0, bld));
      box(4.3, 0.06, RD + 0.2, std({ color: 0x5a3a2a, roughness: 0.8 }), 0, 4.53, 0, bld);
      // windows (day / night)
      const skyTex = canvasTex(128, 96, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#5aa6e8"); gr.addColorStop(1, "#bfe2ff"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
      const nightTex = canvasTex(128, 96, (g, w, h) => { g.fillStyle = "#0a1230"; g.fillRect(0, 0, w, h); g.fillStyle = "#fff"; for (let i = 0; i < 14; i++) g.fillRect(rnd() * w, rnd() * h, 2, 2); g.fillStyle = "#f3eccc"; g.beginPath(); g.arc(90, 30, 14, 0, Math.PI * 2); g.fill(); g.fillStyle = "#0a1230"; g.beginPath(); g.arc(96, 26, 12, 0, Math.PI * 2); g.fill(); });
      const WIN = [];
      COLS.forEach((x) => YB.forEach((yb) => {
        const d = new T.Mesh(new T.PlaneGeometry(0.7, 0.5), new T.MeshBasicMaterial({ map: skyTex })); d.position.set(x + 0.45, yb + 0.85, -RD / 2 + 0.002); bld.add(d);
        const n = new T.Mesh(new T.PlaneGeometry(0.7, 0.5), new T.MeshBasicMaterial({ map: nightTex })); n.position.copy(d.position); n.position.z += 0.001; bld.add(n);
        box(0.74, 0.04, 0.03, std({ color: 0xf4f4f4 }), x + 0.45, yb + 1.11, -RD / 2 + 0.01, bld); box(0.74, 0.04, 0.03, std({ color: 0xf4f4f4 }), x + 0.45, yb + 0.59, -RD / 2 + 0.01, bld);
        WIN.push({ d, n });
      }));
      // furniture
      const C = (c) => std({ color: c, roughness: 0.8 });
      const furn = [
        [0, 0, () => { box(0.9, 0.22, 0.45, C(0x4a6fa5), -1.4, 0.2, -0.45, bld); box(0.9, 0.35, 0.12, C(0x3f5f8f), -1.4, 0.4, -0.66, bld); box(0.5, 0.3, 0.35, C(0x7a5233), -0.5, 0.15, 0.1, bld); }],
        [1, 0, () => { box(1.2, 0.5, 0.45, C(0xd8d8d8), 1.2, 0.25, -0.55, bld); box(1.2, 0.04, 0.47, C(0x333333), 1.2, 0.52, -0.55, bld); box(0.4, 0.75, 0.4, C(0xe8e8e8), 0.35, 0.37, -0.55, bld); }],
        [0, 1, () => { box(1.0, 0.25, 0.75, C(0xe6e2da), -1.3, 1.62, -0.35, bld); box(1.0, 0.12, 0.2, C(0x8a5c8a), -1.3, 1.8, -0.65, bld); box(0.3, 0.45, 0.3, C(0x6b4a30), -0.45, 1.72, -0.6, bld); }],
        [1, 1, () => { box(0.95, 0.24, 0.48, C(0x9c4a3a), 0.6, 1.7, -0.45, bld); box(0.95, 0.38, 0.13, C(0x873f31), 0.6, 1.9, -0.66, bld); box(0.55, 0.28, 0.35, C(0x6b4a30), 0.75, 1.64, 0.15, bld); }],
        [0, 2, () => { box(1.0, 0.04, 0.5, C(0x7a5233), -1.3, 3.42, -0.5, bld); box(0.45, 0.5, 0.45, C(0x3b3b3b), -1.4, 3.25, -0.05, bld); box(0.5, 1.0, 0.3, C(0x6b4a30), -0.4, 3.5, -0.6, bld); }],
        [1, 2, () => { box(1.0, 0.25, 0.75, C(0xe6e2da), 1.3, 3.12, -0.35, bld); box(1.0, 0.12, 0.2, C(0x4a8a6a), 1.3, 3.3, -0.65, bld); box(0.35, 0.6, 0.35, C(0xd0b080), 0.4, 3.3, -0.6, bld); }],
      ];
      furn.forEach((f) => f[2]());
      // the fire room: middle floor, right column; a waste basket that catches fire
      const FX = 1.025, FY = 1.5;
      const BASK = V(FX + 0.55, FY, 0.25);
      box(0.001, 0.001, 0.001, C(0), 0, 0, 0, bld);
      const basket = new T.Mesh(new T.CylinderGeometry(0.11, 0.09, 0.24, 20, 1, true), std({ color: 0x3a3f48, metalness: 0.5, roughness: 0.5, side: T.DoubleSide })); basket.position.copy(BASK).add(V(0, 0.12, 0)); scene.add(basket);
      // switch on the back wall of the fire room
      const SWP = V(FX - 0.7, FY + 0.75, -RD / 2 + 0.03);
      box(0.16, 0.26, 0.03, std({ color: 0xf2f2f2, roughness: 0.5 }), SWP.x, SWP.y, SWP.z);
      const lever = box(0.05, 0.14, 0.05, std({ color: 0xd8261c, roughness: 0.4 }), SWP.x, SWP.y + 0.04, SWP.z + 0.03);
      // sprinklers in every room
      const HS = 0.075;
      const HEADS = []; COLS.forEach((x, ci) => YB.forEach((yb, fi) => { const g = new T.Group(); g.position.set(x, yb + RH - 0.08, 0); scene.add(g); HEADS.push({ h: makeHead(g, HS), pos: V(x, yb + RH - 0.08 - 0.5 * HS, 0), floor: yb, fire: ci === 1 && fi === 1 }); }));
      const FIREHEAD = HEADS.find((h) => h.fire);
      // water spray (per head) + flood boxes
      const NDROP = 110;
      const dropG = new T.BoxGeometry(0.008, 0.06, 0.008);
      const dropM = new T.MeshBasicMaterial({ color: 0xbfe2ff, transparent: true, opacity: 0.85, depthWrite: false, toneMapped: false });
      const SPRAY = HEADS.map((hd) => { const im = new T.InstancedMesh(dropG, dropM, NDROP); im.instanceMatrix.setUsage(T.DynamicDrawUsage); scene.add(im); const U = []; for (let i = 0; i < NDROP; i++) U.push({ ph: (i / NDROP) * Math.PI * 2 + rnd() * 0.2, o: rnd(), v: 1.1 + rnd() * 0.8 }); return { im, U, hd }; });
      const M4 = new T.Matrix4(), QI = new T.Quaternion(), S1 = V(1, 1, 1), S0 = V(0, 0, 0);
      const updSpray = (sp, t, on) => {
        for (let i = 0; i < NDROP; i++) {
          const u = sp.U[i]; let ok = on > 0.001;
          if (ok) {
            const a = ((t * 1.7 + u.o) % 1) * 0.6, y = sp.hd.pos.y - 0.05 - 0.6 * a - 4.9 * a * a, r = u.v * a * 0.9;
            ok = y > sp.hd.floor + 0.02 && u.o < on;
            M4.compose(V(sp.hd.pos.x + r * Math.cos(u.ph), y, r * Math.sin(u.ph) * 0.75), QI, ok ? S1 : S0);
          } else M4.compose(S0, QI, S0);
          sp.im.setMatrixAt(i, M4);
        }
        sp.im.instanceMatrix.needsUpdate = true;
      };
      const waterM = new T.MeshStandardMaterial({ color: 0x2f86d0, roughness: 0.15, metalness: 0.1, transparent: true, opacity: 0.6, depthWrite: false });
      const FLOOD = HEADS.map((hd) => { const m = new T.Mesh(new T.BoxGeometry(RW - 0.02, 1, RD - 0.02), waterM); m.position.set(hd.pos.x, hd.floor, 0); scene.add(m); return m; });

      // ---------- fire (sprites, pure functions of t) ----------
      const NF = 46, FIRE = [];
      for (let i = 0; i < NF; i++) FIRE.push({ s: sprite(flameTex), o: rnd(), a: rnd() - 0.5, b: rnd() - 0.5, c: 0.6 + rnd() * 0.7 });
      const SMK = []; for (let i = 0; i < 12; i++) SMK.push({ s: sprite(smokeTex, false), o: rnd(), a: rnd() - 0.5, b: rnd() - 0.5 });
      const smokeLayer = new T.Mesh(new T.BoxGeometry(RW - 0.02, 0.35, RD - 0.02), new T.MeshBasicMaterial({ color: 0x2a2a2e, transparent: true, opacity: 0, depthWrite: false })); smokeLayer.position.set(FX, FY + RH - 0.18, 0); scene.add(smokeLayer);
      const fireL = new T.PointLight(0xff7a2a, 0, 4, 2); scene.add(fireL);
      const FC = new T.Color(), FY1 = new T.Color(0xffe0a0), FR = new T.Color(0xff5a1a);
      const updFire = (t, size, inten) => {
        const H = 0.25 + 0.95 * size, Wd = 0.12 + 0.55 * size;
        FIRE.forEach((p, i) => {
          const k = (t * (1.4 + 0.4 * p.c) + p.o) % 1; p.s.visible = inten > 0.01;
          p.s.position.set(BASK.x + p.a * Wd * (1 - 0.6 * k) + 0.03 * Math.sin(t * 7 + i), BASK.y + 0.18 + H * k * p.c, BASK.z + p.b * Wd * 0.7 * (1 - 0.6 * k));
          const sc = (0.12 + 0.42 * size) * p.c * (1 - 0.55 * k); p.s.scale.set(sc, sc * 1.7, 1);
          FC.copy(FY1).lerp(FR, k); p.s.material.color.copy(FC); p.s.material.opacity = inten * Math.pow(Math.sin(Math.PI * k), 0.7) * 0.85;
        });
        SMK.forEach((p, i) => {
          const k = (t * 0.5 + p.o) % 1; p.s.visible = inten > 0.01;
          p.s.position.set(BASK.x + p.a * 0.6 * k - 0.3 * k, Math.min(FY + RH - 0.12, BASK.y + 0.3 + 1.3 * k), BASK.z + p.b * 0.5 * k);
          p.s.scale.setScalar(0.2 + 0.6 * k * (0.5 + size)); p.s.material.opacity = 0.35 * inten * Math.sin(Math.PI * k);
        });
        const fl = 0.85 + 0.15 * Math.sin(t * 31) * Math.sin(t * 17 + 1);
        fireL.position.copy(BASK).add(V(-0.1, 0.4 + 0.3 * size, 0.3)); fireL.intensity = (2 + 6 * size) * inten * fl;
      };

      // ---------- macro sprinkler rig ----------
      const SPK = V(0, 40, 0);
      const mac = new T.Group(); mac.position.copy(SPK); scene.add(mac);
      const MH = makeHead(mac, 1);
      const ceil = new T.Mesh(new T.PlaneGeometry(10, 10), std({ color: 0xe9e6e0, roughness: 0.9, side: T.DoubleSide })); ceil.rotation.x = Math.PI / 2; ceil.position.y = 1.25; mac.add(ceil);
      const rosette = new T.Mesh(new T.CylinderGeometry(0.34, 0.34, 0.03, 32), std({ color: 0xf2f2f2, metalness: 0.4, roughness: 0.3 })); rosette.position.y = 1.235; mac.add(rosette);
      const heatGlow = sprite(glowTex, true, mac); heatGlow.position.set(0, -2.2, -0.5); heatGlow.scale.setScalar(4.5);
      const heatL = new T.PointLight(0xff7a2a, 0, 6, 2); heatL.position.set(0.4, -1.6, 1.0); mac.add(heatL);
      const WISP = []; for (let i = 0; i < 10; i++) { const s = sprite(smokeTex, false, mac); WISP.push({ s, o: rnd(), a: rnd() - 0.5, b: rnd() }); }
      const shardMat = std({ color: 0xdff0ff, metalness: 0.1, roughness: 0.05, transparent: true, opacity: 0.6, side: T.DoubleSide, depthWrite: false });
      const SH = [];
      for (let i = 0; i < 40; i++) {
        const s = 0.025 + rnd() * 0.045, g = new T.BufferGeometry();
        g.setAttribute("position", new T.Float32BufferAttribute([0, 0, 0, s, rnd() * s * 0.5, 0, rnd() * s * 0.6, s * (0.6 + rnd() * 0.6), 0], 3)); g.computeVertexNormals();
        const m = new T.Mesh(g, shardMat); mac.add(m); const ph = rnd() * Math.PI * 2;
        SH.push({ m, ph, y0: -0.38 + rnd() * 0.58, v: 0.5 + rnd() * 0.9, rx: rnd() * 8, ry: rnd() * 8 });
      }
      const LD = []; for (let i = 0; i < 26; i++) { const m = new T.Mesh(new T.SphereGeometry(0.012, 8, 6), std({ color: 0xe4231b, roughness: 0.2, emissive: 0x7a0a06 })); mac.add(m); LD.push({ m, ph: rnd() * Math.PI * 2, y0: -0.35 + rnd() * 0.5, v: 0.4 + rnd() * 0.7 }); }
      const jet = new T.Mesh(new T.CylinderGeometry(0.04, 0.06, 1, 16, 1, true), new T.MeshBasicMaterial({ color: 0xcfe8ff, transparent: true, opacity: 0, depthWrite: false, toneMapped: false })); mac.add(jet);
      const NMS = 320, MU = [];
      const mstreakG = new T.BoxGeometry(0.012, 0.012, 0.14);
      const mspray = new T.InstancedMesh(mstreakG, new T.MeshBasicMaterial({ color: 0xd2ebff, transparent: true, opacity: 0.9, depthWrite: false, toneMapped: false }), NMS); mspray.instanceMatrix.setUsage(T.DynamicDrawUsage); mac.add(mspray);
      for (let i = 0; i < NMS; i++) MU.push({ ph: (i / NMS) * Math.PI * 2 + rnd() * 0.05, o: rnd(), v: 0.8 + rnd() * 0.9, d: rnd() });
      const MIST = []; for (let i = 0; i < 8; i++) { const s = sprite(mistTex, true, mac); MIST.push({ s, ph: rnd() * Math.PI * 2, o: rnd() }); }
      const ZV = V(0, 0, 1);
      const updMacSpray = (t, on) => {
        for (let i = 0; i < NMS; i++) {
          const u = MU[i]; const a = ((t * 1.3 + u.o) % 1);
          const ok = on > 0.001 && u.d < on;
          const r = 0.3 + u.v * 2.0 * a, y = -0.5 - 0.25 * a - 1.4 * a * a;
          const dir = V(Math.cos(u.ph) * u.v * 2.0, -0.25 - 2.8 * a, Math.sin(u.ph) * u.v * 2.0).normalize();
          QI.setFromUnitVectors(ZV, dir);
          M4.compose(V(r * Math.cos(u.ph), y, r * Math.sin(u.ph)), QI, ok ? S1 : S0); mspray.setMatrixAt(i, M4);
        }
        mspray.instanceMatrix.needsUpdate = true;
        MIST.forEach((m, i) => { const a = (t * 0.6 + m.o) % 1; m.s.visible = on > 0.01; m.s.position.set((0.5 + 1.4 * a) * Math.cos(m.ph), -0.6 - 0.8 * a, (0.5 + 1.4 * a) * Math.sin(m.ph)); m.s.scale.setScalar(0.6 + 1.2 * a); m.s.material.opacity = 0.35 * on * Math.sin(Math.PI * a); });
      };

      // ---------- timeline ----------
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      const tSpr = W("l01", "sprinkler"), tOnly1 = W("l01", "fire");
      const tAll = W("l02", "all"), tOn = W("l02", "on"), tNow = W("l02", "Now"), tFloods = W("l02", "floods");
      const tSwitch = W("l03", "switch"), tNight = W("l03", "night"), tNobody = W("l03", "nobody");
      const tPlug = W("l04", "plug"), tTiny = W("l04", "tiny"), tGlass = W("l04", "glass"), tBulb = W("l04", "bulb"), tLiquid = W("l04", "liquid"), tAt = W("l04", "At");
      const tLiq2 = W("l04", "liquid", 1), tExp = W("l04", "expands"), tBursts = W("l04", "bursts"), tOnly = W("l04", "only"), tAbove = W("l04", "above"), tOpens = W("l04", "opens");
      // fire size and intensity per phase
      const fireAt = (t) => {
        if (t < L2) return [0.15 + 0.35 * eo(prog(t, 0, 3.5)), Math.min(1, 0.3 + t * 6)];
        if (t < L3) return [0.5, 1 - prog(t, tOn + 0.6, 0.9)];
        if (t < L4) return [0.45 + 0.6 * eo(prog(t, tNight - 0.2, 1.8)), 1];
        if (t >= tAbove - 1e-4 && t < L5) return [0.9, 1 - eo(prog(t, tAbove + 0.25, 1.1))];
        return [0, 0];
      };

      // ---------- camera ----------
      const at = (o, x, y, z) => o.clone().add(V(x, y, z));
      const SPW = FIREHEAD.pos;
      const CAM = [
        [0, at(BASK, -0.55, 0.3, 1.25), at(BASK, -0.05, 0.3, 0)],
        [0.7, at(BASK, -0.6, 0.45, 1.3), at(BASK, -0.1, 0.45, 0)],
        [tSpr + 0.8, at(SPW, 0.45, -0.75, 1.15), at(SPW, 0.05, -0.12, 0)],
        [tOnly1 - 0.2, at(SPW, 0.5, -0.7, 1.35), at(SPW, 0.05, -0.15, 0)],
        [L2 - 0.1, V(0.2, 2.55, 10.6), V(0, 2.45, 0)],
        [L3 - 1e-4, V(0.5, 2.6, 9.6), V(0, 2.4, 0)],
        [L3, at(SWP, 0.15, 0.15, 1.9), at(SWP, 0.1, -0.1, 0)],
        [tNight - 0.1, at(SWP, 0.35, 0.15, 2.3), at(SWP, 0.3, -0.15, 0)],
        [tNobody + 0.6, V(FX, FY + 0.8, 3.6), V(FX, FY + 0.65, 0)],
        [L4 - 1e-4, V(FX - 0.1, FY + 0.8, 3.9), V(FX, FY + 0.65, 0)],
        [L4, at(SPK, 1.5, 0.35, 2.7), at(SPK, 0, 0.1, 0)],
        [tTiny, at(SPK, 0.75, 0.0, 1.75), at(SPK, 0, -0.08, 0)],
        [tAt, at(SPK, -0.55, -0.05, 1.7), at(SPK, 0, -0.1, 0)],
        [tExp + 0.3, at(SPK, -0.3, -0.08, 1.3), at(SPK, 0, -0.1, 0)],
        [tBursts, at(SPK, -0.25, -0.1, 1.25), at(SPK, 0, -0.12, 0)],
        [tAbove - 1e-4, at(SPK, 0.4, -0.35, 2.7), at(SPK, 0, -0.45, 0)],
        [tAbove, V(0.4, 2.5, 9.4), V(0.2, 2.35, 0)],
        [tOpens + 0.2, V(FX + 0.1, FY + 0.75, 4.2), V(FX, FY + 0.6, 0)],
        [L5 - 1e-4, V(FX + 0.1, FY + 0.75, 4.0), V(FX, FY + 0.6, 0)],
        [L5, at(SPK, 0.0, 0.25, 4.2), at(SPK, 0.55, 0.4, 0)],
        [END, at(SPK, -0.15, 0.25, 4.4), at(SPK, 0.55, 0.4, 0)],
      ];
      const camAt = (t) => {
        let k = 0; while (k < CAM.length - 1 && t >= CAM[k + 1][0]) k++;
        if (k === CAM.length - 1) return [CAM[k][1].clone(), CAM[k][2].clone()];
        const [t0, p0, q0] = CAM[k], [t1, p1, q1] = CAM[k + 1];
        const a = eio(prog(t, t0, t1 - t0));
        return [p0.clone().lerp(p1, a), q0.clone().lerp(q1, a)];
      };

      // ---------- labels ----------
      const LB = {
        this: [() => SPW.clone(), -120, 230],
        switch: [() => SWP.clone().add(V(0.08, 0.1, 0)), 60, -240],
        plug: [() => mac.localToWorld(V(0.075, 0.28, 0)), 130, -150],
        bulb: [() => mac.localToWorld(V(0.05, -0.2, 0)), 170, 60],
        liquid: [() => mac.localToWorld(V(-0.04, -0.05, 0)), -170, -110],
        bubble: [() => mac.localToWorld(V(0.02, 0.16, 0)), 160, -280],
        only: [() => FIREHEAD.pos.clone(), -110, -230],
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

      const tempEl = document.getElementById("v-temp");
      const renderAt = (t) => {
        const macro = (t >= L4 && t < tAbove) || t >= L5;
        const night = t >= L3 && t < L4 ? prog(t, tNight - 0.25, 0.5) : 0;
        bld.visible = basket.visible = !macro;
        WIN.forEach((w) => { w.n.visible = night > 0.5; w.d.visible = !w.n.visible; });
        renderer.toneMappingExposure = 1.1 - 0.5 * night; sun.intensity = 2.2 * (1 - 0.75 * night); hemi.intensity = 0.6 * (1 - 0.7 * night);
        lever.rotation.z = 0;
        // fire
        const [fs, fi] = fireAt(t); updFire(t, fs, macro ? 0 : fi);
        smokeLayer.visible = !macro; smokeLayer.material.opacity = macro ? 0 : 0.5 * fi * clamp(fs * 1.3, 0, 1);
        // building sprinklers and floods
        const allOn = t >= L2 && t < L3 ? prog(t, tOn - 0.05, 0.25) : 0;
        const oneOn = t >= tAbove && t < L5 ? 1 : 0;
        SPRAY.forEach((sp, k) => { const on = macro ? 0 : Math.max(allOn, sp.hd.fire ? oneOn : 0); updSpray(sp, t, on); sp.im.visible = on > 0; });
        const fl = t >= L2 && t < L3 ? 0.95 * eio(prog(t, tOn + 0.3, tFloods + 0.5 - tOn)) : 0;
        FLOOD.forEach((m, k) => { const h = macro ? 0 : (fl > 0 ? fl : HEADS[k].fire && oneOn ? 0.04 * prog(t, tAbove + 0.3, 1) : 0); m.visible = h > 0.002; m.scale.y = Math.max(0.001, h); m.position.y = HEADS[k].floor + h / 2 + 0.008; });
        HEADS.forEach((hd) => { const burst = (hd.fire && t >= tAbove && t < L5) || (t >= L2 && t < L3 && t >= tOn); hd.h.glass.visible = hd.h.liq.visible = hd.h.bub.visible = !burst; hd.h.cap.visible = !burst; });
        // macro sprinkler
        mac.visible = macro;
        const heat = t >= L4 && t < L5 ? prog(t, tAt - 0.2, 1.0) : 0;
        heatGlow.material.opacity = 0.45 * heat; heatL.intensity = 6 * heat;
        WISP.forEach((w, i) => { const a = (t * 0.35 + w.o) % 1; w.s.visible = heat > 0.01; w.s.position.set(w.a * 2.2, -1.8 + 3.0 * a, -0.6 + w.b * 0.4); w.s.scale.setScalar(0.6 + 0.8 * a); w.s.material.opacity = 0.3 * heat * Math.sin(Math.PI * a); });
        const temp = 20 + 48 * eio(prog(t, tAt, 1.2));
        tempEl.textContent = String(Math.round(temp));
        const expand = prog(t, tLiq2 - 0.1, tExp + 0.5 - tLiq2);
        MH.bub.scale.setScalar(Math.max(0.001, 1 - expand));
        const burstT = tBursts - 0.06, br = t >= burstT, brFly = br && t < L5;
        const shake = t >= tExp + 0.5 && t < burstT ? 0.004 * Math.sin(t * 140) : 0;
        MH.glass.position.x = MH.liq.position.x = shake;
        MH.glass.visible = MH.liq.visible = MH.bub.visible = !br;
        MH.liq.material.emissiveIntensity = 0.6 + 1.2 * heat;
        const ab = Math.max(0, t - burstT);
        SH.forEach((s) => { s.m.visible = brFly; if (!brFly) return; const r = 0.055 + s.v * ab; s.m.position.set(r * Math.cos(s.ph), s.y0 - 0.25 * ab - 1.6 * ab * ab, r * Math.sin(s.ph)); s.m.rotation.set(s.rx * ab, s.ry * ab, s.ph); });
        LD.forEach((s) => { s.m.visible = brFly && ab < 1.5; if (!s.m.visible) return; const r = 0.045 + s.v * ab; s.m.position.set(r * Math.cos(s.ph), s.y0 - 0.2 * ab - 2.0 * ab * ab, r * Math.sin(s.ph)); });
        const ca = Math.max(0, t - burstT - 0.04);
        MH.cap.visible = !(t >= L5); MH.cap.position.set(br ? 0.22 * ca : 0, br ? 0.28 - 0.4 * ca - 2.2 * ca * ca : 0.28, br ? 0.12 * ca : 0); MH.cap.rotation.set(br ? 5 * ca : 0, 0, br ? 3 * ca : 0);
        const won = t >= L5 ? 1 : br ? prog(t, burstT + 0.05, 0.25) : 0;
        jet.visible = won > 0; jet.scale.set(1, 0.77 * won + 0.001, 1); jet.position.y = 0.27 - 0.385 * won; jet.material.opacity = 0.55 * won;
        const spOn = t >= L5 ? 1 : br ? prog(t, burstT + 0.2, 0.5) : 0;
        mspray.visible = spOn > 0; updMacSpray(t, spOn);
        // camera
        const [cp, ct] = camAt(t);
        camera.position.copy(cp); camera.lookAt(ct); camera.updateMatrixWorld();
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      tl.set("#v-hook", { opacity: 1, scale: 1 }, 0);
      tl.fromTo("#v-hook", { scale: 1 }, { scale: 1.04, duration: 2.0, ease: "sine.inOut" }, 0);
      tl.to("#v-hook", { opacity: 0, duration: 0.2 }, L2 - 0.15);
      show("this", tSpr + 0.35, L2 - 0.2);
      pill("#v-p0", tFloods - 0.1, L3 - 0.05);
      show("switch", tSwitch, tNight + 0.3);
      pill("#v-p1", tNobody + 0.1, L4 - 0.05);
      show("plug", tPlug + 0.05, tGlass - 0.1);
      show("bulb", tGlass, tAt - 0.1);
      show("liquid", tLiquid, tAt - 0.1);
      show("bubble", tLiq2 - 0.1, burstT0());
      function burstT0() { return W("l04", "bursts") - 0.1; }
      tl.fromTo("#v-hud", { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.25 }, tAt - 0.05);
      tl.to("#v-hud", { color: "#ff5a4a", duration: 0.2 }, tAt + 1.2);
      tl.to("#v-hud", { opacity: 0, duration: 0.2 }, tBursts + 0.6);
      show("only", tAbove + 0.25, L5 - 0.1);
      pill("#v-p2", tOpens - 0.1, L5 - 0.3);
      pop("#v-title", W("l05", "fire") - 0.15);
      fade("#v-pat", W("l05", "sprinkler") + 0.3);
      pop("#v-daily", W("l05", "sprinkler") + 0.65);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("sprinkler", body, ["v-bg", "v-lbls"], js)
print("ok")
