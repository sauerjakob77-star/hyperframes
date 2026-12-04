from common import write

PILL = "background: rgba(10, 12, 20, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("rod", "METAL ROD", "#dfe6f0"), ("cable", "COPPER CABLE", "#ffb36b"), ("ground", "GROUND ROD", "#ffb36b"),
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
    <div id="v-bg" class="beat" style="background: linear-gradient(180deg, #04060c 0%, #0b1324 50%, #162033 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-flash" style="position: absolute; inset: 0; background: #dfe8ff; opacity: 0"></div>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
    <div id="v-sun" class="center mono" style="top: 1460px; font-size: 50px; color: #ffffff; opacity: 0"><span style="{PILL}">☀ 5,500 °C <span style="color: #8a93a6">vs</span> <span class="yellow">⚡ 30,000 °C</span></span></div>
{pill(0, "✗ the roof catches fire", "red", 54)}{pill(1, "✗ it jumps into the house", "red", 54)}{pill(2, "✓ around the house, into the earth", "", 48)}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">LIGHTNING ROD</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #c9cfdc; opacity: 0"><span style="{PILL}">Benjamin Franklin, 1752</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
    <div id="v-hook"><div style="font-size: 132px; color: #ffffff; white-space: nowrap">30,000 °C</div><div style="font-size: 88px; color: #ffce3d; margin-top: 10px; white-space: nowrap">WHY NO FIRE?</div></div>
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


      // ---------- night storm ----------
      sun.color.set(0x9fb4ff); sun.position.set(-4, 8, 6);
      const BASE = { sun: 0.55, hemi: 0.35, exp: 0.95 };
      const flashL = new T.DirectionalLight(0xdfe8ff, 0); flashL.position.set(2, 12, 5); scene.add(flashL);

      // ground: a soil block cut open at the front (z = ZF), grass on top, more grass behind
      const ZF = 1.95;
      const soilTex = canvasTex(256, 256, (g, w, h) => {
        const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#5a3d27"); gr.addColorStop(1, "#2c1d12"); g.fillStyle = gr; g.fillRect(0, 0, w, h);
        for (let i = 0; i < 260; i++) { g.fillStyle = rnd() < 0.5 ? "rgba(30,20,12,0.5)" : "rgba(120,90,60,0.35)"; g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 4, 2 + rnd() * 3); }
      });
      soilTex.wrapS = soilTex.wrapT = T.RepeatWrapping; soilTex.repeat.set(4, 1);
      const grassM = std({ color: 0x2c4a2a, roughness: 0.95 });
      const soil = new T.Mesh(new T.BoxGeometry(18, 4, 14), [std({ map: soilTex, roughness: 1 }), std({ map: soilTex, roughness: 1 }), grassM, std({ color: 0x2c1d12 }), std({ map: soilTex, roughness: 1 }), std({ map: soilTex, roughness: 1 })]);
      soil.position.set(0, -2, ZF - 7); scene.add(soil);
      const grassStrip = box(18, 0.06, 0.08, std({ color: 0x3a5c34, roughness: 0.9 }), 0, -0.02, ZF - 0.03);
      const far = new T.Mesh(new T.PlaneGeometry(200, 120), grassM); far.rotation.x = -Math.PI / 2; far.position.set(0, -0.01, ZF - 14 - 60); scene.add(far);
      // trees
      const tree = (x, z, s) => { box(0.18 * s, 1.0 * s, 0.18 * s, std({ color: 0x3b2a1c, roughness: 0.9 }), x, 0.5 * s, z); const c = new T.Mesh(new T.ConeGeometry(0.9 * s, 2.4 * s, 10), std({ color: 0x1d3524, roughness: 0.9 })); c.position.set(x, 2.0 * s, z); scene.add(c); };
      tree(-4.2, -2.5, 1.3); tree(-5.6, -5, 1.6); tree(4.6, -4, 1.5); tree(6.5, -7, 1.9); tree(-8, -9, 2.0);

      // ---------- the house ----------
      const HW = 2.0, HD = 1.6, WH = 2.2, RIDGE = 3.4, SLP = (RIDGE - WH) / HD;
      const house = new T.Group(); scene.add(house);
      const wallM = std({ color: 0xd9cdb6, roughness: 0.85 });
      box(HW * 2, WH, HD * 2, wallM, 0, WH / 2, 0, house);
      const gab = new T.Shape(); gab.moveTo(-HD, WH); gab.lineTo(HD, WH); gab.lineTo(0, RIDGE); gab.lineTo(-HD, WH);
      [-1, 1].forEach((sd) => { const m = new T.Mesh(new T.ShapeGeometry(gab), std({ color: 0xd9cdb6, roughness: 0.85, side: T.DoubleSide })); m.rotation.y = -Math.PI / 2; m.position.x = sd * HW; house.add(m); });
      const shTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = "#5b2a22"; g.fillRect(0, 0, w, h); for (let r = 0; r < 10; r++) for (let c = 0; c < 10; c++) { g.fillStyle = (r + c) % 3 ? "#6a3128" : "#552520"; g.fillRect(c * 26 + (r % 2) * 13, r * 26, 24, 24); } });
      shTex.wrapS = shTex.wrapT = T.RepeatWrapping; shTex.repeat.set(3, 2);
      const roofM = std({ map: shTex, roughness: 0.8 });
      const RA = Math.atan(SLP), OVZ = 0.25, RL = (HD + OVZ) / Math.cos(RA);
      const roofY = (z) => RIDGE - SLP * Math.abs(z) + 0.07; // top surface of the roof above z
      [-1, 1].forEach((sd) => { const m = new T.Mesh(new T.BoxGeometry(HW * 2 + 0.4, 0.08, RL), roofM); m.rotation.x = sd * RA; m.position.set(0, RIDGE - SLP * (HD + OVZ) / 2 + 0.03, sd * (HD + OVZ) / 2); house.add(m); });
      box(HW * 2 + 0.42, 0.1, 0.12, std({ color: 0x3d1c17, roughness: 0.8 }), 0, RIDGE + 0.07, 0, house);
      box(0.4, 0.9, 0.4, std({ color: 0x7a4b3a, roughness: 0.9 }), -1.2, RIDGE - 0.1, -0.7, house);
      // door and windows (lit from inside)
      box(0.6, 1.1, 0.05, std({ color: 0x4a3020, roughness: 0.7 }), -0.25, 0.55, HD + 0.02, house);
      const WINS = [V(-1.25, 1.25, HD + 0.02), V(0.75, 1.25, HD + 0.02), V(-1.25, 1.25, -HD - 0.02)];
      const winMs = WINS.map((p, i) => { const m = new T.MeshBasicMaterial({ color: 0xffc46a, toneMapped: false }); const w = new T.Mesh(new T.PlaneGeometry(0.62, 0.62), m); w.position.copy(p); if (i === 2) w.rotation.y = Math.PI; house.add(w); box(0.7, 0.05, 0.06, std({ color: 0xf0ece4 }), p.x, p.y - 0.33, p.z, house); box(0.05, 0.62, 0.04, std({ color: 0xf0ece4 }), p.x, p.y, p.z, house); box(0.62, 0.05, 0.04, std({ color: 0xf0ece4 }), p.x, p.y, p.z, house); return m; });
      const winL = new T.PointLight(0xffb24a, 1.2, 3, 2); winL.position.set(0, 1.3, HD + 0.6); scene.add(winL);

      // ---------- the rod and the copper cable ----------
      const RX = 1.35;
      const ROD0 = V(RX, roofY(0) + 0.02, 0), RODT = V(RX, roofY(0) + 1.25, 0);
      const rodG = new T.Group(); scene.add(rodG);
      const rodM = std({ color: 0xc7ccd4, metalness: 0.95, roughness: 0.25 });
      const rod = new T.Mesh(new T.CylinderGeometry(0.018, 0.03, 1.25, 12), rodM); rod.position.set(RX, ROD0.y + 0.625, 0); rodG.add(rod);
      const tip = new T.Mesh(new T.ConeGeometry(0.03, 0.12, 12), rodM); tip.position.set(RX, RODT.y + 0.05, 0); rodG.add(tip);
      const foot = new T.Mesh(new T.CylinderGeometry(0.07, 0.09, 0.08, 12), rodM); foot.position.set(RX, ROD0.y + 0.02, 0); rodG.add(foot);
      const XC = 1.7, ZC = HD + OVZ + 0.06;
      const CPTS = [V(RX, ROD0.y + 0.05, 0.05), V(XC, roofY(0.15), 0.15), V(XC, roofY(HD + OVZ - 0.02), HD + OVZ - 0.02), V(XC, roofY(HD + OVZ) - 0.06, ZC), V(XC, 0.0, ZC), V(XC, -0.02, ZF + 0.035), V(XC, -1.0, ZF + 0.035)];
      const cpath = new T.CurvePath(); for (let i = 0; i < CPTS.length - 1; i++) cpath.add(new T.LineCurve3(CPTS[i], CPTS[i + 1]));
      const CSEG = 220, CRAD = 8;
      const copM = std({ color: 0xc8743a, metalness: 0.85, roughness: 0.3, emissive: 0x000000 });
      const cable = new T.Mesh(new T.TubeGeometry(cpath, CSEG, 0.028, CRAD, false), copM); scene.add(cable);
      const GR0 = V(XC, -0.95, ZF + 0.035), GR1 = V(XC, -2.9, ZF + 0.035);
      const grod = new T.Mesh(new T.CylinderGeometry(0.05, 0.05, GR0.y - GR1.y, 14), copM); grod.position.set(XC, (GR0.y + GR1.y) / 2, ZF + 0.035); scene.add(grod);
      const gtip = new T.Mesh(new T.ConeGeometry(0.05, 0.16, 14), copM); gtip.rotation.x = Math.PI; gtip.position.set(XC, GR1.y - 0.08, ZF + 0.035); scene.add(gtip);
      const clen = cpath.getLength();
      // cable length fraction at which the cable reaches given points (for the growth)
      const cumLen = [0]; for (let i = 0; i < CPTS.length - 1; i++) cumLen.push(cumLen[i] + CPTS[i].distanceTo(CPTS[i + 1]));
      const fracAt = (k) => cumLen[k] / clen;
      const setCable = (f) => { const n = Math.round(clamp(f, 0, 1) * CSEG); cable.geometry.setDrawRange(0, n * CRAD * 6); cable.visible = n > 0; };

      // ---------- lightning bolts ----------
      const cylG = new T.CylinderGeometry(1, 1, 1, 6, 1, true);
      const coreM = new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 1, toneMapped: false, depthWrite: false });
      const glowM = new T.MeshBasicMaterial({ color: 0x7fa6ff, transparent: true, opacity: 0.35, toneMapped: false, depthWrite: false, blending: T.AdditiveBlending });
      const segMesh = (a, b, r, mat, parent) => { const m = new T.Mesh(cylG, mat); const d = b.clone().sub(a); m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(UP, d.clone().normalize()); m.scale.set(r, d.length(), r); parent.add(m); return m; };
      const jag = (a, b, n, amp) => { const pts = [a.clone()]; for (let i = 1; i < n; i++) { const p = a.clone().lerp(b, i / n); const k = amp * Math.sin(Math.PI * i / n) + amp * 0.3; p.x += (rnd() - 0.5) * k; p.z += (rnd() - 0.5) * k * 0.6; p.y += (rnd() - 0.5) * k * 0.3; pts.push(p); } pts.push(b.clone()); return pts; };
      const makeBolt = (from, to, n, amp, rc, branches) => {
        const g = new T.Group(); scene.add(g); g.visible = false;
        const add = (pts, s) => { for (let i = 0; i < pts.length - 1; i++) { segMesh(pts[i], pts[i + 1], rc * s, coreM, g); segMesh(pts[i], pts[i + 1], rc * s * 5, glowM, g); } };
        const main = jag(from, to, n, amp); add(main, 1);
        for (let b = 0; b < branches; b++) { const i = 2 + Math.floor(rnd() * (n * 0.6)); const p = main[i]; const q = p.clone().add(V((rnd() - 0.5) * amp * 1.6, -(0.15 + rnd() * 0.25) * from.distanceTo(to), (rnd() - 0.5) * amp)); add(jag(p, q, 7, amp * 0.4), 0.5); }
        const glow = sprite(glowTex, true); glow.position.copy(to); glow.material.color.set(0xbfd2ff);
        return { g, glow };
      };
      // a return-stroke flicker: three bright pulses
      const flick = (dt) => (dt < 0 ? 0 : dt < 0.09 ? 1 : dt < 0.14 ? 0.15 : dt < 0.22 ? 0.9 : dt < 0.27 ? 0.1 : dt < 0.33 ? 0.6 : dt < 0.5 ? 0.6 * (1 - (dt - 0.33) / 0.17) : 0);

      // ---------- roof hit: hole, debris, fire ----------
      const IMP = V(-0.7, roofY(0.55), 0.55);
      const hole = new T.Mesh(new T.CircleGeometry(0.3, 20), new T.MeshBasicMaterial({ color: 0x0b0806 })); hole.rotation.x = -Math.PI / 2 + RA; hole.position.copy(IMP).add(V(0, 0.012, 0)); scene.add(hole);
      const DEB = []; for (let i = 0; i < 34; i++) { const m = box(0.05 + rnd() * 0.09, 0.02, 0.05 + rnd() * 0.08, rnd() < 0.7 ? roofM : std({ color: 0x8a5a36 }), 0, 0, 0); DEB.push({ m, v: V((rnd() - 0.5) * 3.2, 1.5 + rnd() * 2.8, (rnd() - 0.2) * 2.6), r: V(rnd() * 12, rnd() * 12, rnd() * 12) }); }
      const SPK = []; for (let i = 0; i < 40; i++) { const s = sprite(glowTex); SPK.push({ s, v: V((rnd() - 0.5) * 4, 1 + rnd() * 3.5, (rnd() - 0.3) * 3), o: rnd() }); }
      const NF = 50, FIRE = [];
      for (let i = 0; i < NF; i++) FIRE.push({ s: sprite(flameTex), o: rnd(), a: rnd() - 0.5, b: rnd() - 0.5, c: 0.6 + rnd() * 0.7 });
      const SMK = []; for (let i = 0; i < 14; i++) SMK.push({ s: sprite(smokeTex, false), o: rnd(), a: rnd() - 0.5, b: rnd() - 0.5 });
      const fireL = new T.PointLight(0xff7a2a, 0, 5, 2); scene.add(fireL);
      const FC = new T.Color(), FY1 = new T.Color(0xffe0a0), FR = new T.Color(0xff5a1a);
      const updFire = (t, size, inten) => {
        const H = 0.3 + 1.3 * size, Wd = 0.15 + 0.9 * size;
        FIRE.forEach((p, i) => {
          const k = (t * (1.4 + 0.4 * p.c) + p.o) % 1; p.s.visible = inten > 0.01;
          p.s.position.set(IMP.x + p.a * Wd * (1 - 0.6 * k) + 0.03 * Math.sin(t * 7 + i), IMP.y + 0.05 + H * k * p.c, IMP.z + p.b * Wd * 0.6 * (1 - 0.6 * k));
          const sc = (0.15 + 0.55 * size) * p.c * (1 - 0.55 * k); p.s.scale.set(sc, sc * 1.7, 1);
          FC.copy(FY1).lerp(FR, k); p.s.material.color.copy(FC); p.s.material.opacity = inten * Math.pow(Math.sin(Math.PI * k), 0.7) * 0.85;
        });
        SMK.forEach((p) => {
          const k = (t * 0.45 + p.o) % 1; p.s.visible = inten > 0.01;
          p.s.position.set(IMP.x + p.a * 0.8 * k - 0.4 * k, IMP.y + 0.4 + 2.2 * k, IMP.z + p.b * 0.6 * k);
          p.s.scale.setScalar(0.3 + 1.0 * k * (0.5 + size)); p.s.material.opacity = 0.5 * inten * Math.sin(Math.PI * k);
        });
        fireL.position.copy(IMP).add(V(0, 0.5, 0.5)); fireL.intensity = (2 + 8 * size) * inten * (0.85 + 0.15 * Math.sin(t * 31) * Math.sin(t * 17 + 1));
      };

      // ---------- side flash sparks at the window ----------
      const WT = WINS[1].clone().add(V(0, 0, 0.03));
      const WSP = []; for (let i = 0; i < 30; i++) { const s = sprite(glowTex); s.material.color.set(0xcfe0ff); WSP.push({ s, v: V((rnd() - 0.5) * 3, rnd() * 2.5, 0.5 + rnd() * 2.5) }); }

      // ---------- current pulse along the cable, then into the earth ----------
      const zapTex = radial([[0, "rgba(255,255,255,1)"], [0.3, "rgba(200,220,255,0.8)"], [0.65, "rgba(120,160,255,0.25)"], [1, "rgba(90,130,255,0)"]]);
      const PUL = []; for (let i = 0; i < 16; i++) { const s = sprite(zapTex); s.material.color.set(0xd8e4ff); PUL.push(s); }
      const EARTH = []; for (let i = 0; i < 9; i++) { const a = -Math.PI * (0.08 + 0.84 * (i / 8)); const p0 = V(XC, -1.2 - 1.5 * rnd(), ZF + 0.04); const p1 = p0.clone().add(V(Math.cos(a) * (0.9 + rnd()), Math.sin(a) * (0.5 + rnd() * 0.6), 0)); const b = new T.Group(); scene.add(b); const pts = jag(p0, p1, 6, 0.25); pts.forEach((p) => (p.z = ZF + 0.04)); for (let k = 0; k < pts.length - 1; k++) { segMesh(pts[k], pts[k + 1], 0.012, coreM, b); segMesh(pts[k], pts[k + 1], 0.05, glowM, b); } b.visible = false; EARTH.push(b); }

      // ---------- rain and clouds ----------
      const NR = 900, RU = [];
      const rain = new T.InstancedMesh(new T.BoxGeometry(0.008, 0.38, 0.008), new T.MeshBasicMaterial({ color: 0xa9bde0, transparent: true, opacity: 0.4, depthWrite: false }), NR);
      rain.instanceMatrix.setUsage(T.DynamicDrawUsage); scene.add(rain);
      for (let i = 0; i < NR; i++) RU.push({ x: (rnd() - 0.5) * 16, y: rnd(), z: -8 + rnd() * 18 });
      const RQ = new T.Quaternion().setFromAxisAngle(V(0, 0, 1), 0.12);
      const CLOUD = []; for (let i = 0; i < 14; i++) { const s = sprite(smokeTex, false); s.position.set(-12 + 24 * (i / 13) + (rnd() - 0.5) * 2, 9 + rnd() * 2.5, -6 + rnd() * 4); s.scale.set(9 + rnd() * 5, 4 + rnd() * 2, 1); CLOUD.push({ s, o: rnd() }); }

      // ---------- timeline ----------
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      const tFive = W("l01", "five"), tWhy = W("l01", "Why");
      const tBlasts = W("l02", "blasts"), tRoof = W("l02", "roof"), tWood = W("l02", "wood"), tFire = W("l02", "fire");
      const tRod = W("l03", "rod"), tBut = W("l03", "But"), tJumps = W("l03", "jumps"), tHouse3 = W("l03", "house");
      const tCopper = W("l04", "copper"), tDown = W("l04", "down"), tGround = W("l04", "ground"), tCurrent = W("l04", "current"), tEasy = W("l04", "easy"), tAround = W("l04", "around"), tEarth = W("l04", "earth");
      // strikes: [time, from, to, segments, jaggedness, core radius, branches]
      const sky = (p, dx, dz) => V(p.x + dx, 15, p.z + dz);
      const ST = [
        [0.0, sky(RODT, -1.2, -3), RODT, 26, 1.3, 0.032, 5],
        [2.75, V(-9, 14, -22), V(-7.5, 0, -18), 20, 1.6, 0.05, 3],
        [tBlasts - 0.06, sky(IMP, 1.4, -3), IMP, 26, 1.3, 0.03, 4],
        [tJumps - 0.12, sky(RODT, -1.0, -3), RODT, 26, 1.3, 0.03, 3],
        [tCurrent - 0.05, sky(RODT, 1.2, -3), RODT, 26, 1.3, 0.03, 4],
        [L5 + 0.55, sky(RODT, -1.4, -3), RODT, 26, 1.3, 0.03, 4],
      ].map(([ts, a, b, n, amp, rc, br]) => ({ ts, ...makeBolt(a, b, n, amp, rc, br) }));
      const EAVE = V(0.95, roofY(HD + OVZ) + 0.03, HD + OVZ + 0.03);
      const SIDE2 = makeBolt(V(RX, ROD0.y + 0.05, 0.05), EAVE, 12, 0.3, 0.018, 1);
      const SIDE = { ts: tJumps + 0.0, ...makeBolt(EAVE, WT, 7, 0.25, 0.018, 1) };
      SIDE2.glow.visible = false;
      // the house state per phase
      const rodOn = (t) => t < L2 || t >= tRod - 0.35;
      const cableF = (t) => (t < L2 ? 1 : t < L4 ? 0 : t < L5 ? eio(prog(t, W("l04", "run") - 0.05, tGround + 0.3 - W("l04", "run"))) : 1);
      const fireAt = (t) => (t >= tBlasts && t < L3 ? [0.15 + 0.85 * eo(prog(t, tRoof - 0.1, tFire + 0.3 - tRoof)), Math.min(1, (t - tBlasts) * 4)] : [0, 0]);
      const pulse = (t) => { // returns [cable fraction or -1, earth glow]
        const P = [[ST[4].ts + 0.05, tAround + 0.4 - ST[4].ts, tEarth + 0.8], [ST[5].ts + 0.05, 0.7, L5 + 2.2]];
        for (const [a, d, e] of P) { if (t >= a && t < a + d) return [eio((t - a) / d), 0]; if (t >= a + d && t < e) return [-1, 1 - 0.6 * prog(t, e - 0.4, 0.4)]; }
        return [-1, 0];
      };

      // ---------- camera ----------
      const at = (o, x, y, z) => o.clone().add(V(x, y, z));
      const HC = V(0.3, 2.1, 0);
      const CAM = [
        [0, V(0.9, 2.0, 12.6), V(0.4, 3.3, 0)],
        [tWhy - 0.2, V(0.7, 2.0, 10.4), V(0.3, 2.8, 0)],
        [L2 - 1e-4, V(0.6, 2.0, 9.4), V(0.3, 2.6, 0)],
        [L2, V(-1.8, 3.2, 8.8), V(0.0, 2.6, 0)],
        [tBlasts, V(-1.4, 3.1, 8.2), V(-0.2, 2.6, 0)],
        [tWood, at(IMP, 0.7, 0.5, 4.4), at(IMP, 0.1, 0.4, 0)],
        [L3 - 1e-4, at(IMP, 0.8, 0.45, 4.1), at(IMP, 0.1, 0.5, 0)],
        [L3, V(1.2, 3.0, 8.6), V(0.8, 3.1, 0)],
        [tRod + 0.3, at(RODT, -0.2, -0.6, 4.6), at(RODT, 0, -0.9, 0)],
        [tBut, at(RODT, -0.3, -0.7, 3.9), at(RODT, 0, -0.8, 0)],
        [tJumps - 0.35, V(1.3, 2.7, 7.4), V(0.9, 2.5, 0)],
        [L4 - 1e-4, V(1.4, 2.6, 7.0), V(0.9, 2.45, 0)],
        [L4, at(ROD0, 2.4, 0.5, 5.2), at(ROD0, 0.3, -0.6, 0.8)],
        [tDown - 0.2, at(CPTS[3], 2.2, 0.1, 5.0), at(CPTS[3], 0, -0.8, 0)],
        [tGround - 0.3, at(GR0, 1.4, 0.6, 4.4), at(GR0, -0.2, -0.3, 0)],
        [tGround + 0.4, at(GR0, 1.3, 0.4, 4.5), at(GR0, -0.2, -0.5, 0)],
        [tCurrent - 0.4, V(0.4, 1.0, 12.4), V(0.4, 1.1, 0)],
        [L5 - 1e-4, V(0.3, 1.0, 12.8), V(0.4, 1.1, 0)],
        [L5, V(-0.5, 1.8, 18.0), V(0.3, 2.5, 0)],
        [END, V(-0.8, 1.8, 18.6), V(0.3, 2.5, 0)],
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
        rod: [() => RODT.clone().add(V(0, -0.4, 0)), -170, -150],
        cable: [() => cpath.getPointAt(Math.min(0.42, Math.max(0.05, cableF(tl.time()) - 0.08))), -240, 170],
        ground: [() => GR0.clone().add(V(0, -1.0, 0)), -150, 150],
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

      const flashEl = document.getElementById("v-flash");
      const WARM = new T.Color(0xffc46a), COLD = new T.Color(0xe6efff), DARK = new T.Color(0x101418);
      const renderAt = (t) => {
        // strikes
        let F = 0;
        ST.forEach((s, i) => { const f = flick(t - s.ts); s.g.visible = f > 0.05; coreM.opacity = 1; s.glow.visible = f > 0.05; s.glow.scale.setScalar(1.2 + 1.5 * f); s.glow.material.opacity = f; F = Math.max(F, i === 1 ? 0.45 * f : f); });
        const fs = flick(t - SIDE.ts); SIDE.g.visible = fs > 0.05; SIDE.glow.visible = fs > 0.05; SIDE.glow.scale.setScalar(0.3 + 0.4 * fs); SIDE2.g.visible = SIDE.g.visible; SIDE.glow.material.opacity = fs;
        F = Math.max(F, 0.7 * fs);
        flashL.intensity = 5 * F; hemi.intensity = BASE.hemi + 1.2 * F; sun.intensity = BASE.sun; renderer.toneMappingExposure = BASE.exp + 0.25 * F;
        flashEl.style.opacity = (0.32 * F).toFixed(3);
        CLOUD.forEach((c) => { c.s.material.opacity = 0.85; c.s.material.color.setScalar(0.35 + 2.2 * F); });
        // house state
        rodG.visible = rodOn(t); rodG.position.y = t >= L3 && t < L4 ? 2.6 * (1 - eio(prog(t, tRod - 0.4, 0.4))) : 0; setCable(cableF(t)); grod.visible = gtip.visible = t < L2 || t >= tGround - 0.1;
        const burnt = t >= tBlasts && t < L3; hole.visible = burnt;
        const db = t - tBlasts; DEB.forEach((d) => { d.m.visible = burnt && db < 1.6; if (!d.m.visible) return; d.m.position.set(IMP.x + d.v.x * db, IMP.y + d.v.y * db - 4.9 * db * db, IMP.z + d.v.z * db); d.m.rotation.set(d.r.x * db, d.r.y * db, d.r.z * db); });
        SPK.forEach((p) => { const k = db * (0.8 + 0.4 * p.o); p.s.visible = burnt && db < 0.7; if (!p.s.visible) return; p.s.position.set(IMP.x + p.v.x * k, IMP.y + p.v.y * k - 4.9 * k * k, IMP.z + p.v.z * k); p.s.scale.setScalar(0.12); p.s.material.opacity = 1 - db / 0.7; });
        const [fz, fi] = fireAt(t); updFire(t, fz, fi);
        // side flash: the window flashes, sparks fly, then the lights are out
        const ws = t - SIDE.ts, out = t >= SIDE.ts && t < L4;
        WSP.forEach((p) => { p.s.visible = ws >= 0 && ws < 0.8 && t < L4; if (!p.s.visible) return; p.s.position.set(WT.x + p.v.x * ws, WT.y + p.v.y * ws - 4.9 * ws * ws, WT.z + p.v.z * ws); p.s.scale.setScalar(0.1); p.s.material.opacity = 1 - ws / 0.8; });
        winMs.forEach((m, i) => { if (out) m.color.copy(ws < 0.35 && i === 1 ? COLD : DARK); else m.color.copy(WARM); });
        winL.intensity = out ? 0 : 1.2;
        // current pulse and the earth
        const [pf, eg] = pulse(t);
        PUL.forEach((s, i) => { const u = pf - i * 0.012; s.visible = pf >= 0 && u > 0; if (!s.visible) return; s.position.copy(cpath.getPointAt(Math.min(1, u))); s.scale.setScalar((0.55 - i * 0.025)); s.material.opacity = 1 - i / 16; });
        copM.emissive.setRGB(0.9 * (pf >= 0 ? 1 : eg), 0.55 * (pf >= 0 ? 1 : eg), 0.25 * (pf >= 0 ? 1 : eg)); copM.emissiveIntensity = 1;
        EARTH.forEach((b, i) => { b.visible = eg > 0.05 && (Math.floor(t * 18 + i * 3) % 3 !== 0); });
        // rain
        for (let i = 0; i < NR; i++) { const u = RU[i]; const y = 9.5 - ((u.y * 10 + t * 9) % 10); M4.compose(V(u.x + 0.12 * (9.5 - y) * 0.1, y, u.z), RQ, y > -0.1 ? S1 : S0); rain.setMatrixAt(i, M4); }
        rain.instanceMatrix.needsUpdate = true;
        // camera with a jolt on each close strike
        const [cp, ct] = camAt(t);
        let sh = 0; [ST[0], ST[2], ST[3], ST[4], ST[5]].forEach((s) => { const d = t - s.ts; if (d >= 0 && d < 0.5) sh += 0.06 * (1 - d / 0.5) * Math.sin(d * 70); });
        cp.x += sh; cp.y += sh * 0.6;
        camera.position.copy(cp); camera.lookAt(ct); camera.updateMatrixWorld();
        renderer.render(scene, camera);
        placeLabels();
      };
      const M4 = new T.Matrix4(), QI = new T.Quaternion(), S1 = V(1, 1, 1), S0 = V(0, 0, 0);

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      tl.set("#v-hook", { opacity: 1, scale: 1 }, 0);
      tl.fromTo("#v-hook", { scale: 1.12 }, { scale: 1, duration: 0.35, ease: "back.out(2)" }, 0);
      tl.to("#v-hook", { opacity: 0, duration: 0.2 }, 1.85);
      pill("#v-sun", 1.95, L2 - 0.1);
      pill("#v-p0", tFire - 0.05, L3 - 0.05);
      show("rod", tRod + 0.35, tBut + 0.2);
      pill("#v-p1", tJumps + 0.15, L4 - 0.05);
      show("cable", tCopper, tDown + 0.5);
      show("ground", tGround + 0.05, tCurrent - 0.45);
      pill("#v-p2", tAround - 0.1, L5 - 0.3);
      pop("#v-title", W("l05", "lightning") - 0.15);
      fade("#v-pat", W("l05", "rod") + 0.3);
      pop("#v-daily", W("l05", "rod") + 0.65);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("lightning-rod", body, ["v-bg", "v-lbls"], js)
print("ok")
