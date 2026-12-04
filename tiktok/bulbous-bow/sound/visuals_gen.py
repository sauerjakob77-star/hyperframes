from common import write

PILL = "background: rgba(10, 12, 20, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("sharp", "RAZOR-SHARP BOW", "#ffffff"), ("engine", "BIGGER ENGINE", "#ffd23f"), ("nose", "ROUND NOSE", "#ffd23f"),
    ("bw", "BOW WAVE", "#ff9f43"), ("ow", "ITS OWN WAVE", "#6fd3ff"),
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
    <div id="v-bg" class="beat" style="background: linear-gradient(180deg, #4f8fd0 0%, #86b9e6 45%, #cfe4f5 75%, #e6f0f8 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
        <div id="v-hud" class="center mono" style="top: 1580px; font-size: 50px; color: #ffffff; opacity: 0"><span style="{PILL}">FUEL <span style="display: inline-block; width: 320px; height: 30px; background: rgba(255, 255, 255, 0.16); border-radius: 8px; vertical-align: middle; overflow: hidden"><span id="v-spd" style="display: block; height: 100%; width: 0; background: #ffd23f"></span></span></span></div>
{pill(0, "✗ the wave is still there", "red", 54)}{pill(1, "✗ bigger wave, more fuel", "red", 54)}{pill(2, "✓ up to 15% less fuel", "", 56)}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">BULBOUS BOW</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #c9cfdc; opacity: 0"><span style="{PILL}">big ships: ~12–15% less fuel</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
    <div id="v-hook"><div style="font-size: 112px; color: #ffffff; white-space: nowrap">HIDDEN BELOW</div><div style="font-size: 88px; color: #ffce3d; margin-top: 10px; white-space: nowrap">WHAT IS IT?</div></div>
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

      // ---------- open sea, daylight ----------
      camera.far = 1500; camera.updateProjectionMatrix();
      renderer.localClippingEnabled = true;
      scene.fog = new T.Fog(0xcfe2f2, 60, 420);
      sun.position.set(8, 14, 10); sun.intensity = 2.6;
      hemi.color.set(0xd8ecff); hemi.groundColor.set(0x1d4058); hemi.intensity = 1.0;
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      const tRazor = W("l02", "razor"), tStill = W("l02", "still");
      const tBigger = W("l03", "bigger"), tNow = W("l03", "Now"), tGrows = W("l03", "grows"), tBill = W("l03", "bill");
      const tSecret = W("l04", "secret"), tRound = W("l04", "round"), tIts = W("l04", "Its"), tCancels = W("l04", "cancels");
      const VS = 4.0; // ship speed through the water (units/s)

      // ---------- wave model ----------
      const sharpAt = (t) => (t >= L2 && t < L3 ? eio(prog(t, tRazor - 0.1, 0.6)) : 0);
      const XB = (t) => 10 + 3.0 * sharpAt(t); // bow tip
      const Aat = (t) => {
        if (t < L2) return 0.75;
        if (t < L3) return 0.75 - 0.08 * sharpAt(t);
        if (t < L4) return 0.75 + 0.7 * eio(prog(t, tNow - 0.2, tBill - tNow + 0.4));
        return 1.45 * (1 - 0.62 * eio(prog(t, tCancels - 0.1, 0.9)));
      };
      const bowH = (x, z, t, A) => {
        const bx = x - XB(t), az = Math.abs(z);
        let h = 0.9 * A * Math.exp(-(((bx + 0.7) / 1.3) ** 2) - ((z / 2.0) ** 2));
        if (bx < 0.8) {
          const s = Math.max(0, -bx), d = az - (1.5 + 0.36 * s);
          h += A * Math.exp(-((d / 0.75) ** 2)) * Math.exp(-s / 24) + 0.45 * A * Math.exp(-(((d - 2.3) / 0.6) ** 2)) * Math.exp(-s / 14);
          h -= 0.35 * A * Math.exp(-(((az - 1.8) / 0.7) ** 2)) * Math.exp(-(((x - XB(t) + 6) / 3.5) ** 2));
        }
        return h;
      };
      const swell = (x, z, t) => 0.14 * Math.sin(0.33 * (x + VS * t) + 0.2 * z) + 0.07 * Math.sin(0.55 * z - 0.4 * (x + VS * t) + 1.3 * t);
      const H = (x, z, t) => swell(x, z, t) + 0.7 * bowH(x, z, t, Aat(t));

      // ---------- clipping: open the water in front of the ship for the underwater cutaway ----------
      const ZC = 2.6;
      const SEA = new T.Plane(V(0, 0, -1), 1000);
      // ---------- water ----------
      const NX = 220, NZ = 130, WX = 70, WZ = 44;
      const waterG = new T.PlaneGeometry(WX, WZ, NX, NZ); waterG.rotateX(-Math.PI / 2);
      const wp = waterG.attributes.position.array, wx0 = Float32Array.from(wp);
      const wcol = new Float32Array(wp.length); waterG.setAttribute("color", new T.BufferAttribute(wcol, 3));
      const waterM = std({ color: 0xffffff, vertexColors: true, roughness: 0.18, metalness: 0.15, transparent: true, opacity: 0.94, clippingPlanes: [SEA], side: T.DoubleSide });
      const water = new T.Mesh(waterG, waterM); scene.add(water);
      const farSea = new T.Mesh(new T.RingGeometry(20, 1400, 64, 1), std({ color: 0x2a6f98, roughness: 0.25, metalness: 0.1, clippingPlanes: [SEA] })); farSea.rotation.x = -Math.PI / 2; farSea.position.y = -0.05; scene.add(farSea);
      // underwater volume, seen through the cut
      const deep = new T.Mesh(new T.BoxGeometry(400, 40, 200), new T.MeshBasicMaterial({ color: 0x0d4a6e, side: T.BackSide, fog: false })); deep.position.set(0, -20.05, -100 + ZC); scene.add(deep);
      const glassG = new T.PlaneGeometry(22, 6, 110, 1);
      const glass = new T.Mesh(glassG, new T.MeshBasicMaterial({ color: 0x2a86b8, transparent: true, opacity: 0.38, depthWrite: false })); scene.add(glass);
      const gp = glassG.attributes.position.array, gx0 = Float32Array.from(gp);
      const rimG = new T.BufferGeometry(); const rimP = new Float32Array(111 * 3); rimG.setAttribute("position", new T.BufferAttribute(rimP, 3));
      const rim = new T.Line(rimG, new T.LineBasicMaterial({ color: 0xe8f6ff })); scene.add(rim);

      // ---------- the ship ----------
      const SHIP = new T.Group(); scene.add(SHIP);
      const BOT = -1.6, TOPY = 1.8, WL = 0.25;
      const paint = (g) => { const p = g.attributes.position, c = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { const y = p.getY(i); const col = y < WL ? [0.62, 0.17, 0.15] : y < WL + 0.18 ? [0.92, 0.92, 0.9] : [0.12, 0.22, 0.38]; c.set(col, i * 3); } g.setAttribute("color", new T.BufferAttribute(c, 3)); };
      const extr = (shape) => { const g = new T.ExtrudeGeometry(shape, { depth: TOPY - BOT, steps: 34, bevelEnabled: false }); g.rotateX(-Math.PI / 2); g.translate(0, BOT, 0); paint(g); return g; };
      const hullM = std({ color: 0xffffff, vertexColors: true, roughness: 0.55, metalness: 0.2 });
      const bodyS = new T.Shape(); bodyS.moveTo(-10, -1.6); bodyS.lineTo(6, -1.6); bodyS.lineTo(6, 1.6); bodyS.lineTo(-10, 1.6); bodyS.lineTo(-10.4, 0.8); bodyS.lineTo(-10.4, -0.8); bodyS.closePath();
      SHIP.add(new T.Mesh(extr(bodyS), hullM));
      const bowS = new T.Shape(); bowS.moveTo(0, -1.6); bowS.quadraticCurveTo(2.6, -1.4, 4, 0); bowS.quadraticCurveTo(2.6, 1.4, 0, 1.6); bowS.closePath();
      const bow = new T.Mesh(extr(bowS), hullM); bow.position.x = 6; SHIP.add(bow);
      const deckM = std({ color: 0x8a5a3c, roughness: 0.8 });
      box(16, 0.06, 3.1, deckM, -2, TOPY + 0.03, 0, SHIP);
      // containers
      const cols = [0xd64541, 0x2e86de, 0xf2c14e, 0x27ae60, 0xe67e22, 0x8e44ad, 0xecf0f1, 0x16a085];
      const NCT = 12 * 3 * 4, cont = new T.InstancedMesh(new T.BoxGeometry(1.15, 0.55, 0.95), std({ roughness: 0.6, metalness: 0.3 }), NCT);
      let ci = 0;
      for (let bx = 0; bx < 12; bx++) for (let r = 0; r < 3; r++) { const hgt = 2 + Math.floor(rnd() * 3); for (let k = 0; k < 4; k++) { const m = new T.Matrix4().makeTranslation(-7.4 + bx * 1.2, TOPY + 0.31 + k * 0.56, -1.0 + r * 1.0); if (k >= hgt) m.makeScale(0, 0, 0); cont.setMatrixAt(ci, m); cont.setColorAt(ci, new T.Color(cols[Math.floor(rnd() * cols.length)])); ci++; } }
      SHIP.add(cont);
      const whiteM = std({ color: 0xf2f2ee, roughness: 0.6 });
      box(1.6, 2.4, 3.0, whiteM, -9.0, TOPY + 1.2, 0, SHIP);
      box(1.7, 0.4, 3.6, whiteM, -9.0, TOPY + 2.6, 0, SHIP);
      const winM = new T.MeshBasicMaterial({ color: 0x1b2633 });
      box(0.02, 0.25, 3.0, winM, -8.19, TOPY + 2.0, 0, SHIP);
      box(0.9, 1.4, 1.0, std({ color: 0xd64541, roughness: 0.5 }), -9.6, TOPY + 3.2, 0, SHIP);
      const funnelTop = V(-9.6, TOPY + 3.95, 0);
      // the secret: the bulb (shown only at the end)
      const bulb = new T.Mesh(new T.SphereGeometry(0.62, 32, 22), std({ color: 0xa02b26, roughness: 0.5, metalness: 0.2 }));
      bulb.scale.set(1.9, 1, 1); bulb.position.set(10.0, -0.95, 0); SHIP.add(bulb);
      const bulbGlow = sprite(glowTex, true, SHIP); bulbGlow.position.set(10.3, -0.95, 0.3); bulbGlow.material.color.set(0xffe08a);
      // propeller wash
      const prop = new T.Group(); prop.position.set(-10.6, -0.9, 0); SHIP.add(prop);
      for (let i = 0; i < 4; i++) { const b = new T.Mesh(new T.BoxGeometry(0.06, 0.7, 0.22), std({ color: 0xc9a24a, metalness: 0.8, roughness: 0.3 })); b.position.y = 0.35; const g = new T.Group(); g.rotation.x = (i / 4) * Math.PI * 2; g.add(b); prop.add(g); }

      // ---------- particles: bow spray, foam, smoke ----------
      const foamTex = radial([[0, "rgba(255,255,255,0.95)"], [0.5, "rgba(245,250,255,0.55)"], [1, "rgba(240,248,255,0)"]]);
      const PARTS = [];
      const addP = (o) => { o.spr = sprite(o.tex, o.add, scene); if (o.col) o.spr.material.color.set(o.col); PARTS.push(o); };
      const emit = (t0, t1, rate, fn) => { for (let b = t0; b < t1; b += 1 / rate) addP(fn(b)); };
      // spray thrown up at the bow (strength follows the wave)
      emit(-1.5, END, 26, (b) => { const sd = rnd() < 0.5 ? -1 : 1; return { k: "spray", b, life: 0.9, sd, o: V(0, 0.3, sd * (1.2 + rnd() * 0.6)), v: V(-1.5 - rnd() * 2, 2.2 + rnd() * 2.2, sd * (1.2 + rnd() * 1.6)), g: 7, s0: 0.25, s1: 0.6 + rnd() * 0.3, op: 0.6, tex: foamTex, add: false }; });
      // foam streaks along the hull, drifting back
      emit(-6, END, 30, (b) => { const sd = rnd() < 0.5 ? -1 : 1; return { k: "foam", b, life: 4.5, sd, o: V(0, 0.05, sd * (1.7 + rnd() * 0.5)), v: V(-VS, 0, sd * (0.25 + rnd() * 0.35)), g: 0, s0: 0.45, s1: 1.2, op: 0.42, tex: foamTex, add: false }; });
      // churned water at the stern
      emit(-6, END, 22, (b) => ({ k: "wake", b, life: 3.5, o: V(-10.8, 0.05, (rnd() - 0.5) * 2.2), v: V(-VS * 0.9, 0, (rnd() - 0.5) * 1.4), g: 0, s0: 0.8, s1: 2.4, op: 0.5, tex: foamTex, add: false }));
      // funnel smoke
      emit(-3, END, 16, (b) => ({ k: "smoke", b, life: 3.0, o: funnelTop.clone(), v: V(-1.6 - rnd() * 0.8, 1.2 + rnd() * 0.6, (rnd() - 0.5) * 0.5), g: 0, s0: 0.6, s1: 2.8, op: 0.7, tex: smokeTex, add: false }));
      const engAt = (t) => (t >= L3 && t < L4 ? 1 + 1.5 * eo(prog(t, tBigger, 0.6)) : t >= L4 ? 2.5 * (1 - 0.25 * prog(t, tCancels, 1)) : 1);

      // ---------- wave infographic (dotted curves along the hull side) ----------
      const NDOT = 90;
      const dotG = new T.SphereGeometry(0.07, 8, 6);
      const dotO = new T.InstancedMesh(dotG, new T.MeshBasicMaterial({ color: 0xff9f43, transparent: true, opacity: 0 }), NDOT);
      const dotB = new T.InstancedMesh(dotG, new T.MeshBasicMaterial({ color: 0x6fd3ff, transparent: true, opacity: 0 }), NDOT);
      dotO.frustumCulled = dotB.frustumCulled = false; scene.add(dotO); scene.add(dotB);
      const M4 = new T.Matrix4(), QI = new T.Quaternion(), SV = V(1, 1, 1);

      // ---------- camera ----------
      const CAM = [
        [0, V(17, 5.5, 17), V(5, 0.2, 0)],
        [2.6, V(21, 3.2, 10), V(7, 0.4, 0)],
        [L2 - 1e-4, V(22, 3.0, 9), V(7.5, 0.4, 0)],
        [L2, V(19, 7.5, 11), V(8, 0.0, 0)],
        [tRazor + 0.6, V(20, 6.0, 9), V(9.5, 0.0, 0)],
        [L3 - 1e-4, V(23, 3.5, 8), V(9, 0.3, 0)],
        [L3, V(-19, 6.5, 13), V(-7, 2.5, 0)],
        [tNow - 0.1, V(-17, 5.5, 12), V(-6, 2.0, 0)],
        [tNow + 0.25, V(22, 7.5, 14), V(7.5, 0.2, 0)],
        [L4 - 1e-4, V(24, 6.0, 12), V(8, 0.2, 0)],
        [L4, V(15.5, 0.45, 16.5), V(8.2, -0.7, 0)],
        [tRound + 0.3, V(15.0, 0.35, 15.0), V(8.8, -0.8, 0)],
        [tIts, V(14.0, 0.45, 17.0), V(7.4, -0.5, 0)],
        [L5 - 1e-4, V(14.0, 0.5, 17.5), V(7.4, -0.4, 0)],
        [L5, V(26, 9.5, 34), V(-1.0, 6.2, 0)],
        [END, V(25, 9.5, 35), V(-1.0, 6.2, 0)],
      ];
      const camAt = (t) => {
        let k = 0; while (k < CAM.length - 1 && t >= CAM[k + 1][0]) k++;
        if (k === CAM.length - 1) return [CAM[k][1].clone(), CAM[k][2].clone()];
        const [t0, p0, q0] = CAM[k], [t1, p1, q1] = CAM[k + 1];
        const a = eio(prog(t, t0, t1 - t0));
        return [p0.clone().lerp(p1, a), q0.clone().lerp(q1, a)];
      };

      // ---------- labels ----------
      let BWP = V(10, 0.8, 2), OWP = V(8, -0.6, 2);
      const LB = {
        sharp: [() => V(XB(tStill) - 1.2, 1.6, 0), -160, -240],
        engine: [() => funnelTop.clone(), 190, 70],
        nose: [() => SHIP.localToWorld(V(10.6, -0.95, 0.4)), -140, 250],
        bw: [() => BWP, -190, 150],
        ow: [() => OWP, 170, 230],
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

      const barEl = document.getElementById("v-spd");
      const cSea = new T.Color(0x1f6a96), cCrest = new T.Color(0x9fd2ea), cTmp = new T.Color();
      const renderAt = (t) => {
        const A = Aat(t), xb = XB(t);
        // ship: bow shape, gentle pitch and heave
        bow.scale.set(1 + 0.75 * sharpAt(t), 1, 1 - 0.35 * sharpAt(t));
        SHIP.position.y = 0.06 * Math.sin(t * 1.3); SHIP.rotation.z = 0.012 * Math.sin(t * 0.9 + 0.5) * (1 + 0.6 * (A - 0.75));
        prop.rotation.x = t * 6 * engAt(t);
        const on4 = t >= L4 && t < L5;
        const bs = t >= L4 ? eo(prog(t, tRound - 0.05, 0.5)) : 0;
        bulb.visible = bs > 0.01; bulb.scale.set(1.9 * bs, bs, bs);
        bulbGlow.visible = on4 && bs > 0.01; bulbGlow.scale.setScalar(2.4); bulbGlow.material.opacity = 0.55 * bs * (1 - prog(t, tIts, 0.6) * 0.6);
        // water surface
        for (let i = 0; i < wp.length; i += 3) {
          const x = wx0[i], z = wx0[i + 2];
          let h = H(x, z, t);
          if (x > -10.6 && x < xb && Math.abs(z) < 1.5) h = Math.min(h, 0.1);
          wp[i + 1] = h;
          const c = clamp((h - 0.3) / 0.9, 0, 1); cTmp.copy(cSea).lerp(cCrest, c);
          wcol[i] = cTmp.r; wcol[i + 1] = cTmp.g; wcol[i + 2] = cTmp.b;
        }
        waterG.attributes.position.needsUpdate = true; waterG.attributes.color.needsUpdate = true; waterG.computeVertexNormals();
        // underwater cutaway
        SEA.constant = on4 ? ZC : 1000;
        glass.visible = rim.visible = deep.visible = on4;
        if (on4) {
          for (let i = 0; i < gp.length; i += 3) { const x = gx0[i] + 2; const top = gx0[i + 1] > 0; gp[i] = x; gp[i + 1] = top ? H(x, ZC, t) : -6; gp[i + 2] = ZC; }
          glassG.attributes.position.needsUpdate = true;
          for (let i = 0; i <= 110; i++) { const x = -9 + (22 * i) / 110; rimP[i * 3] = x; rimP[i * 3 + 1] = H(x, ZC, t) + 0.01; rimP[i * 3 + 2] = ZC + 0.01; }
          rimG.attributes.position.needsUpdate = true;
        }
        // wave infographic: the bow wave (orange) and the bulb's own wave (blue, mirrored) cancel
        const ow = on4 ? prog(t, tIts - 0.1, 0.5) : 0, can = on4 ? eio(prog(t, tCancels - 0.1, 0.9)) : 0;
        const show = on4 ? prog(t, tSecret + 0.2, 0.4) * (1 - prog(t, L5 - 0.4, 0.3)) : 0;
        dotO.material.opacity = show * (1 - 0.7 * can); dotB.material.opacity = ow * (1 - 0.7 * can);
        const zD = ZC + 0.05;
        for (let i = 0; i < NDOT; i++) {
          const x = xb - 9 + (11 * i) / (NDOT - 1); const bw = bowH(x, 1.9, t, 1.45) * (1 - can);
          M4.compose(V(x, 0.15 + bw, zD), QI, show > 0.01 ? SV : V(0, 0, 0)); dotO.setMatrixAt(i, M4);
          M4.compose(V(x, 0.15 - bw * ow, zD), QI, ow > 0.01 ? SV : V(0, 0, 0)); dotB.setMatrixAt(i, M4);
        }
        dotO.instanceMatrix.needsUpdate = dotB.instanceMatrix.needsUpdate = true;
        BWP = V(xb - 0.6, 0.15 + bowH(xb - 0.6, 1.9, t, 1.45) * (1 - can), zD); OWP = V(xb - 1.4, 0.15 - bowH(xb - 1.4, 1.9, t, 1.45) * (1 - can) * ow, zD);
        // particles
        for (const p of PARTS) {
          const a = t - p.b;
          if (a < 0 || a >= p.life) { p.spr.visible = false; continue; }
          const u = a / p.life; let pos, op = p.op, sc = 1;
          if (p.k === "spray") { const A0 = Aat(p.b); pos = V(XB(p.b) - 0.6, 0.3, 0).add(p.o).addScaledVector(p.v, a * (0.5 + 0.6 * A0)); pos.y -= 0.5 * p.g * a * a; if (pos.y < 0) { p.spr.visible = false; continue; } op *= clamp(A0 / 0.9, 0.2, 1.3); }
          else if (p.k === "foam") { pos = V(XB(p.b) - 1.0, 0.06, 0).add(p.o).addScaledVector(p.v, a); pos.y = H(pos.x, pos.z, t) + 0.06; op *= clamp(Aat(p.b) / 0.9, 0.3, 1.2); }
          else if (p.k === "wake") { pos = p.o.clone().addScaledVector(p.v, a); pos.y = 0.08; op *= clamp(engAt(p.b) / 1.5, 0.5, 1.2); sc = 0.8 + 0.3 * engAt(p.b); }
          else { pos = p.o.clone().addScaledVector(p.v, a); const e = engAt(p.b); op *= (p.b >= L3 && p.b < L4 ? 1 : 0.45) * clamp(e / 1.6, 0.5, 1); sc = 0.7 + 0.45 * e; p.spr.material.color.set(p.b >= L3 && p.b < L4 && e > 1.5 ? 0x3a3a3e : 0xb4b4ba); }
          if (on4 && pos.z > ZC && pos.y < 0.3) { p.spr.visible = false; continue; }
          p.spr.visible = true; p.spr.position.copy(pos);
          const s = (p.s0 + (p.s1 - p.s0) * u) * sc; p.spr.scale.set(s, s, 1);
          p.spr.material.opacity = op * Math.min(1, u * 8) * (1 - u * u);
        }
        // camera
        const [co, cl] = camAt(t);
        camera.position.copy(co); camera.position.y += 0.05 * Math.sin(t * 1.1); camera.lookAt(cl); camera.updateMatrixWorld();
        // fuel gauge
        const fuel = t < L3 ? 0.6 : t < L4 ? 0.6 + 0.4 * eio(prog(t, tBigger, 1.2)) : 1 - 0.15 * eio(prog(t, tCancels, 1.0));
        barEl.style.width = (fuel * 100).toFixed(1) + "%"; barEl.style.background = fuel > 0.92 ? "#ff5a4f" : fuel > 0.7 ? "#ffd23f" : "#ffd23f";
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      tl.set("#v-hook", { opacity: 1, scale: 1 }, 0);
      tl.fromTo("#v-hook", { scale: 1.12 }, { scale: 1, duration: 0.35, ease: "back.out(2)" }, 0);
      tl.to("#v-hook", { opacity: 0, duration: 0.2 }, 2.55);
      tl.fromTo("#v-hud", { opacity: 0 }, { opacity: 1, duration: 0.25 }, W("l02", "fuel") - 0.1);
      tl.to("#v-hud", { opacity: 0, duration: 0.2 }, L5 - 0.25);
      show("sharp", tRazor + 0.1, L3 - 0.1);
      pill("#v-p0", tStill - 0.1, L3 - 0.05);
      show("engine", tBigger, tNow + 0.1);
      pill("#v-p1", tGrows, L4 - 0.05);
      show("bw", tSecret + 0.3, L5 - 0.3);
      show("nose", tRound + 0.15, tIts - 0.05);
      show("ow", tIts + 0.2, L5 - 0.3);
      pill("#v-p2", tCancels + 0.7, L5 - 0.3);
      pop("#v-title", W("l05", "bulbous") - 0.15);
      fade("#v-pat", W("l05", "bow") + 0.3);
      pop("#v-daily", W("l05", "bow") + 0.65);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("bulbous-bow", body, ["v-bg", "v-lbls"], js)
print("ok")
