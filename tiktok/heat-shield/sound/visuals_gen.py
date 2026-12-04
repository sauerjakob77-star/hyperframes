from common import write

PILL = "background: rgba(10, 12, 20, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("nose", "SHARP METAL NOSE", "#dfe6f0"), ("shock", "SHOCK WAVE", "#ffd23f"),
    ("hot", "HOTTEST AIR", "#ff8a3a"), ("layer", "NEW LAYER", "#ffd23f"),
    ("xgas", "HOT AIR", "#ff8a3a"), ("xchar", "CHAR", "#dfe6f0"), ("xpyro", "GAS", "#ffd23f"),
    ("xav", "AVCOAT", "#e8c08a"), ("xsteel", "STEEL", "#c9cfdc"), ("xcrew", "CREW: COOL", "#6ec8ff"),
]

def pill(i, text, red=False, size=54):
    cls = "center big red" if red else "center big"
    st = "" if red else "color: #5ee08a; "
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
    <div id="v-bg" class="beat" style="background: linear-gradient(180deg, #02030a 0%, #060b1c 45%, #0c1a3a 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
    <div id="v-hud" class="center mono" style="top: 1460px; font-size: 58px; color: #ffd23f; opacity: 0"><span style="{PILL}">SPEED <span id="v-spd">28,000</span> km/h</span></div>
{pill(0, "✗ the tip melts", True, 60)}{pill(1, "✓ hot air stays off")}{pill(2, "✗ still glows", True, 60)}{pill(3, "✓ the crew stays cool")}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">HEAT SHIELD</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #c9cfdc; opacity: 0"><span style="{PILL}">blunt-body idea: Allen &amp; Eggers, 1951</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
    <div id="v-hook"><div style="font-size: 132px; color: #ffffff; white-space: nowrap">28,000 KM/H</div><div style="font-size: 104px; color: #ffce3d; margin-top: 6px; white-space: nowrap">WHY NO MELT?</div></div>
'''

js = r'''
      tl.set(["#v-bg", "#v-lbls"], { opacity: 1 }, 0);
      const T = THREE;
      const END = TIMING.duration + 1.5;
      const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
      const prog = (t, a, d) => clamp((t - a) / d, 0, 1);
      const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
      const eo = (x) => 1 - Math.pow(1 - x, 3);
      const back = (x) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
      let seed = 7;
      const rnd = () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let r = Math.imul(seed ^ (seed >>> 15), 1 | seed); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; };

      const canvas = document.getElementById("v-gl");
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
      renderer.setPixelRatio(1);
      renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace;
      renderer.toneMapping = T.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.1;
      const scene = new T.Scene();
      const camera = new T.PerspectiveCamera(45, 1080 / 1920, 0.05, 400);
      const pmrem = new T.PMREMGenerator(renderer);
      const envScene = new T.Scene();
      envScene.add(new T.Mesh(new T.BoxGeometry(20, 20, 20), new T.MeshBasicMaterial({ color: 0x2a3550, side: T.BackSide })));
      const softbox = (w, h, x, y, z, rx, ry, k) => {
        const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(k, k, k), side: T.DoubleSide }));
        m.position.set(x, y, z); m.rotation.set(rx, ry, 0); envScene.add(m);
      };
      softbox(9, 4, 0, 9.5, 1, Math.PI / 2, 0, 7);
      softbox(4, 7, 9.5, 3, 2, 0, -Math.PI / 2, 5);
      softbox(8, 3, 0, -9.5, 0, -Math.PI / 2, 0, 1.5);
      scene.environment = pmrem.fromScene(envScene, 0.04).texture;
      const sun = new T.DirectionalLight(0xfff4e6, 2.6); sun.position.set(6, 5, 6); scene.add(sun);
      scene.add(new T.HemisphereLight(0x9fb8ff, 0x0a0d18, 0.45));
      const fire = new T.PointLight(0xff7a2a, 0, 3.5, 2); scene.add(fire);

      const std = (o) => new T.MeshStandardMaterial(o);
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      const V = (x, y, z) => new T.Vector3(x, y, z);
      const UP = V(0, 1, 0);

      // ---------- Earth far below, atmosphere rim, stars ----------
      const earthTex = canvasTex(1024, 512, (g, w, h) => {
        const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "#0d3a78"); gr.addColorStop(1, "#06204a");
        g.fillStyle = gr; g.fillRect(0, 0, w, h);
        for (let i = 0; i < 26; i++) { g.fillStyle = i % 2 ? "#3c6b3a" : "#6b6a3e"; g.globalAlpha = 0.85; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 30 + rnd() * 90, 18 + rnd() * 50, rnd() * 3, 0, Math.PI * 2); g.fill(); }
        for (let i = 0; i < 260; i++) { g.fillStyle = "#ffffff"; g.globalAlpha = 0.12 + rnd() * 0.3; g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 6 + rnd() * 30, 3 + rnd() * 8, rnd() * 0.4, 0, Math.PI * 2); g.fill(); }
        g.globalAlpha = 1;
      });
      earthTex.wrapS = T.RepeatWrapping;
      const earth = new T.Mesh(new T.SphereGeometry(50, 96, 64), std({ map: earthTex, roughness: 0.85, metalness: 0 }));
      const EC = V(0, -56, -62); earth.position.copy(EC); scene.add(earth);
      const atm = new T.Mesh(new T.SphereGeometry(51.6, 96, 64), new T.MeshBasicMaterial({ color: 0x4fa3ff, transparent: true, opacity: 0.22, side: T.BackSide, blending: T.AdditiveBlending, depthWrite: false, toneMapped: false }));
      atm.position.copy(EC); scene.add(atm);
      const sp = [];
      for (let i = 0; i < 700; i++) { const a = rnd() * Math.PI * 2, b = rnd() * 0.9 + 0.05; sp.push(160 * Math.cos(a) * Math.cos(b), 160 * Math.sin(b) - 20, -Math.abs(160 * Math.sin(a) * Math.cos(b)) - 20); }
      const sg = new T.BufferGeometry(); sg.setAttribute("position", new T.Float32BufferAttribute(sp, 3));
      scene.add(new T.Points(sg, new T.PointsMaterial({ color: 0xdfe8ff, size: 2.2, sizeAttenuation: false, transparent: true, opacity: 0.8 })));

      // ---------- the capsule: local +y = direction of travel ----------
      const D = V(-1, -0.45, 0).normalize();
      const cap = new T.Group(); cap.quaternion.setFromUnitVectors(UP, D); scene.add(cap);
      const lathe = (pts, mat, seg = 80) => { const m = new T.Mesh(new T.LatheGeometry(pts.map((p) => new T.Vector2(p[0], p[1])), seg), mat); return m; };
      const MAT = {
        metal: std({ color: 0xd0d5dc, metalness: 0.55, roughness: 0.35, emissive: 0xff5a1a, emissiveIntensity: 0 }),
        tip: std({ color: 0xd0d5dc, metalness: 0.55, roughness: 0.35, emissive: 0xffa040, emissiveIntensity: 0 }),
        shell: std({ color: 0xd9dce2, metalness: 0.55, roughness: 0.38 }),
        band: std({ color: 0x5a606b, metalness: 0.7, roughness: 0.4 }),
        face: std({ color: 0xb5bac3, metalness: 0.85, roughness: 0.32, emissive: 0xff3a10, emissiveIntensity: 0 }),
        layer: std({ color: 0xb38a58, metalness: 0.05, roughness: 0.85, emissive: 0xff6a1a, emissiveIntensity: 0 }),
        glow: (c) => new T.MeshBasicMaterial({ color: c, transparent: true, opacity: 0, depthWrite: false, toneMapped: false, blending: T.AdditiveBlending, side: T.DoubleSide }),
      };
      // sharp version: frustum body + separate tip that heats and melts
      const sharp = new T.Group(); cap.add(sharp);
      sharp.add(lathe([[0, -0.7], [0.56, -0.7], [0.56, -0.62], [0.2, 0.45], [0, 0.45]], MAT.metal));
      const tipM = lathe([[0, 0], [0.2, 0], [0, 0.75]], MAT.tip); tipM.position.y = 0.45; sharp.add(tipM);
      const attached = lathe([[0.001, 1.28], [0.08, 1.05], [0.28, 0.45], [0.62, -0.62], [0.75, -1.1]], MAT.glow(0xff8a30)); sharp.add(attached);
      // blunt version: metal face (spherical cap) + back shell + ablative layer on top of the face
      const RS = 1.5, YF = 0.26, RE = 0.8;
      const capY = (r, th) => YF + th - (r * r) / (2 * RS);
      const capPts = (th, n = 24) => { const p = []; for (let i = 0; i <= n; i++) { const r = (i / n) * RE; p.push([r, capY(r, th)]); } return p; };
      const blunt = new T.Group(); cap.add(blunt);
      const yEdge = capY(RE, 0);
      blunt.add(lathe(capPts(0).concat([[RE, yEdge - 0.02], [0, yEdge - 0.02]]).reverse(), MAT.face));
      blunt.add(lathe([[0.001, -1.08], [0.24, -1.08], [0.27, -1.02], [0.74, yEdge - 0.12], [0.8, yEdge - 0.04], [0.8, yEdge - 0.02]], MAT.shell));
      const ring = lathe([[0.77, yEdge - 0.16], [0.805, yEdge - 0.14], [0.805, yEdge - 0.06], [0.77, yEdge - 0.04]], MAT.band); blunt.add(ring);
      const win = new T.Mesh(new T.CircleGeometry(0.08, 24), std({ color: 0x10151f, metalness: 0.2, roughness: 0.15 }));
      win.position.set(0, -0.45, 0.62); win.rotation.x = -0.42; blunt.add(win);
      const layerGeo = {};
      const layerM = new T.Mesh(new T.BufferGeometry(), MAT.layer); blunt.add(layerM);
      const setLayer = (th) => {
        const q = Math.round(th * 400) / 400; layerM.visible = q > 0.002;
        if (!layerM.visible) return;
        if (!layerGeo[q]) layerGeo[q] = new T.LatheGeometry(capPts(q).concat([[RE + 0.004, yEdge - 0.005], [0, yEdge]]).map((p) => new T.Vector2(p[0], p[1])).reverse(), 80);
        layerM.geometry = layerGeo[q];
      };
      // bow shock standing off in front of the blunt face
      const SH0 = 0.68, SA = 0.42;
      const shockY = (r) => SH0 - SA * r * r;
      const shPts = []; for (let i = 0; i <= 30; i++) { const r = (i / 30) * 1.55; shPts.push([Math.max(0.001, r), shockY(r)]); }
      const shock = lathe(shPts, MAT.glow(0xffc070)); cap.add(shock);
      const shock2 = lathe(shPts.map((p) => [p[0] * 0.93, p[1] - 0.06]), MAT.glow(0xff6a20)); cap.add(shock2);
      // plasma glow sprites
      const glowTex = canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); gr.addColorStop(0, "rgba(255,255,255,1)"); gr.addColorStop(0.25, "rgba(255,200,120,0.75)"); gr.addColorStop(0.6, "rgba(255,90,30,0.25)"); gr.addColorStop(1, "rgba(255,60,20,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
      const spr = (s) => { const m = new T.Sprite(new T.SpriteMaterial({ map: glowTex, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false })); m.scale.setScalar(s); cap.add(m); return m; };
      const gFront = spr(2.6), gTip = spr(1.1), gWake = [spr(1.6), spr(1.3), spr(1.0)];

      // ---------- air streaks: pure functions of t, in capsule space (rho, y, phi) ----------
      const NST = 150, SPAN = 8.2, YTOP = 3.6, VEL = 6.5;
      const streakG = new T.CylinderGeometry(0.012, 0.012, 1, 5, 1);
      const streakMat = new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 1, depthWrite: false, toneMapped: false, blending: T.AdditiveBlending });
      const streaks = new T.InstancedMesh(streakG, streakMat, NST); streaks.renderOrder = 8; cap.add(streaks);
      streaks.instanceMatrix.setUsage(T.DynamicDrawUsage);
      const SU = []; for (let i = 0; i < NST; i++) SU.push({ o: rnd(), r: 0.05 + Math.sqrt(rnd()) * 1.45, ph: rnd() * Math.PI * 2, l: 0.35 + rnd() * 0.5 });
      const coneR = (y) => clamp(0.56 * (1.2 - y) / 1.82, 0, 0.6);
      // sharp: air hugs the nose; blunt: deflected at the shock, a gap of hot gas stays in front of the face
      const pathRho = (u, y, mode) => {
        if (mode === 0) { const c = coneR(y) + 0.025; return y < 1.2 && u.r < c ? c : u.r; }
        const ys = shockY(u.r);
        if (y > ys) return u.r;
        return Math.sqrt(u.r * u.r + 1.9 * (ys - y)) ;
      };
      const isHot = (u, y, mode) => (mode === 0 ? y < 1.2 && u.r < coneR(y) + 0.03 : y < shockY(u.r));
      const CC = new T.Color(), M4 = new T.Matrix4(), QQ = new T.Quaternion(), SCV = V(1, 1, 1);
      const COLD = new T.Color(0xbfd6ff), HOT = new T.Color(0xff9a3c);
      const updateStreaks = (t, mode, amt, hotAmt) => {
        for (let i = 0; i < NST; i++) {
          const u = SU[i];
          const y = YTOP - ((t * VEL + u.o * SPAN) % SPAN);
          const y2 = y + 0.05;
          const r1 = pathRho(u, y, mode), r2 = pathRho(u, y2, mode);
          const p1 = V(r1 * Math.cos(u.ph), y, r1 * Math.sin(u.ph)), p2 = V(r2 * Math.cos(u.ph), y2, r2 * Math.sin(u.ph));
          const dir = p2.clone().sub(p1).normalize();
          const hot = isHot(u, y, mode);
          const len = u.l * (hot ? 1.3 : 1) * (amt > 0.001 ? 1 : 0.0001);
          QQ.setFromUnitVectors(UP, dir); SCV.set(hot ? 1.8 : 1, len, hot ? 1.8 : 1);
          M4.compose(p1.add(dir.clone().multiplyScalar(len / 2)), QQ, SCV); streaks.setMatrixAt(i, M4);
          const fadeEnds = clamp((YTOP - y) / 0.8, 0, 1) * clamp((y + 4.6) / 1.2, 0, 1);
          CC.copy(hot ? HOT : COLD).multiplyScalar((hot ? 1.2 * hotAmt + 0.15 : 0.55) * amt * fadeEnds);
          streaks.setColorAt(i, CC);
        }
        streaks.instanceMatrix.needsUpdate = true; if (streaks.instanceColor) streaks.instanceColor.needsUpdate = true;
      };

      // ---------- flakes (char) and drops (molten tip), each a pure function of t ----------
      const flakeG = new T.BoxGeometry(0.045, 0.012, 0.035);
      const FL = []; for (let i = 0; i < 90; i++) { const m = new T.Mesh(flakeG, new T.MeshBasicMaterial({ color: 0xff8a30, transparent: true, depthWrite: false, toneMapped: false })); m.renderOrder = 9; cap.add(m); FL.push({ m, o: rnd(), r: Math.sqrt(rnd()) * 0.75, ph: rnd() * Math.PI * 2, a: rnd(), b: rnd() }); }
      const dropG = new T.SphereGeometry(0.03, 8, 6);
      const DR = []; for (let i = 0; i < 40; i++) { const m = new T.Mesh(dropG, new T.MeshBasicMaterial({ color: 0xffd080, transparent: true, depthWrite: false, toneMapped: false, blending: T.AdditiveBlending })); m.renderOrder = 9; cap.add(m); DR.push({ m, o: rnd(), ph: rnd() * Math.PI * 2, a: rnd(), b: rnd() }); }
      const FPER = 0.9, DPER = 0.7;
      const updateFlakes = (t, rate, th) => {
        FL.forEach((f) => {
          f.m.visible = false; if (rate <= 0.001) return;
          const age = ((t + f.o * FPER) % FPER), k = age / FPER;
          if (f.o > rate) return;
          const y0 = capY(f.r, th), rr = f.r + 0.25 * age + 1.4 * k * k;
          f.m.position.set(rr * Math.cos(f.ph), y0 - (2.2 + f.a * 2.5) * age, rr * Math.sin(f.ph));
          f.m.rotation.set(t * (3 + f.a * 6), t * (2 + f.b * 5), f.ph);
          f.m.material.color.setRGB(1.6 * (1 - k) + 0.12, 0.62 * (1 - k) * (1 - k) + 0.08, 0.2 * (1 - k) + 0.06);
          f.m.material.opacity = 1 - k * 0.6; f.m.visible = true;
        });
      };
      const updateDrops = (t, rate, tipTop) => {
        DR.forEach((d) => {
          d.m.visible = false; if (rate <= 0.001 || d.o > rate) return;
          const age = ((t + d.o * DPER) % DPER), k = age / DPER;
          const y = tipTop - (1.0 + d.a * 1.6) * age - 2.2 * age * age, rr = coneR(Math.min(y, 1.2)) + 0.04 + 0.5 * age * (0.4 + d.b);
          d.m.position.set(rr * Math.cos(d.ph), y, rr * Math.sin(d.ph));
          d.m.scale.setScalar(1.3 * (1 - k) + 0.3); d.m.material.opacity = 1 - k; d.m.visible = true;
        });
      };

      // ---------- timeline ----------
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      const tSharp = W("l02", "sharp"), tSlams = W("l02", "slams"), tTip = W("l02", "tip"), tMelts = W("l02", "melts");
      const tBlunt = W("l03", "blunt"), tShock = W("l03", "shock"), tHottest = W("l03", "hottest"), tAway = W("l03", "away");
      const tGlows = W("l04", "glows"), tLayer = W("l04", "layer"), tChars = W("l04", "chars"), tFlakes = W("l04", "flakes");
      const tOff = W("l04", "off"), tGas = W("l04", "gas"), tBlasts = W("l04", "blasts"), tCrew = W("l04", "crew"), tCut = tOff + 0.05;
      const st = (t) => {
        const o = { mode: 1, sharpS: 0, bluntS: 1, tipHeat: 0, melt: 0, shock: 1, air: 1, hotAir: 1, face: 0, th: 0.055, char: 1, lglow: 1, flakes: 1, drops: 0, front: 1 };
        if (t >= L2 && t < L3) {
          o.mode = 0; o.sharpS = 1; o.bluntS = 0; o.shock = 0; o.flakes = 0; o.th = 0;
          o.air = prog(t, tSharp - 0.3, 0.6); o.hotAir = prog(t, tSlams - 0.1, 0.5);
          o.tipHeat = prog(t, tSlams - 0.05, 0.9); o.melt = eo(prog(t, tMelts - 0.1, 0.7)); o.drops = prog(t, tMelts - 0.1, 0.3);
          o.front = 0;
        } else if (t >= L3 && t < L4) {
          const m = prog(t, tBlunt - 0.35, 0.3), g = prog(t, tBlunt - 0.2, 0.5);
          o.mode = m < 1 ? 0 : 1; o.sharpS = 1 - m; o.bluntS = g > 0 ? Math.max(0.001, back(g)) : 0;
          o.tipHeat = 1; o.melt = 1; o.drops = 1 - m;
          o.th = 0; o.flakes = 0; o.shock = prog(t, tShock - 0.1, 0.45); o.hotAir = 0.4 + 0.6 * o.shock; o.front = 0.55 * o.shock;
          o.face = 0.25 * o.shock;
        } else if (t >= L4 && t < L5) {
          o.face = 0.25 + 0.75 * prog(t, tGlows - 0.35, 0.4);
          const lg = prog(t, tLayer - 0.05, 0.5);
          o.th = 0.07 * (lg > 0 ? back(lg) : 0) - 0.012 * prog(t, tFlakes, 2.0);
          o.char = prog(t, tChars - 0.05, 0.45); o.lglow = 0.25 + 0.75 * prog(t, tChars + 0.1, 0.5);
          o.flakes = prog(t, tFlakes - 0.1, 0.6); o.front = 0.7 + 0.3 * o.flakes;
        }
        return o;
      };


      // ---------- cross-section of the shield (a cutaway slab far from the capsule) ----------
      const XS = V(0, 30, 30), XW = 1.2, XD = 0.5;
      const xs = new T.Group(); xs.position.copy(XS); scene.add(xs);
      const hexTex = (base, line) => canvasTex(256, 256, (g, w, h) => {
        g.fillStyle = base; g.fillRect(0, 0, w, h); g.strokeStyle = line; g.lineWidth = 4;
        const r = 18, dx = r * 1.5, dy = r * Math.sqrt(3);
        for (let i = -1; i < w / dx + 1; i++) for (let j = -1; j < h / dy + 1; j++) {
          const cx = i * dx, cy = j * dy + (i % 2 ? dy / 2 : 0); g.beginPath();
          for (let k = 0; k <= 6; k++) { const a = (k / 6) * Math.PI * 2; g.lineTo(cx + r * Math.cos(a), cy + r * Math.sin(a)); } g.stroke();
        }
      });
      const slab = (y0, y1, mat) => { const m = new T.Mesh(new T.BoxGeometry(2 * XW, y1 - y0, 2 * XD), mat); m.position.y = (y0 + y1) / 2; xs.add(m); return m; };
      const XM = {
        cabin: std({ color: 0xbcc6d4, roughness: 0.6, emissive: 0x3a9cff, emissiveIntensity: 0 }),
        steel: std({ map: hexTex("#8d939c", "#4b5059"), metalness: 0.7, roughness: 0.35 }),
        av: std({ map: hexTex("#c89a5e", "#8a6436"), roughness: 0.85 }),
        pyro: std({ color: 0x5a2c14, roughness: 0.8, emissive: 0xff5a10, emissiveIntensity: 0.6 }),
        char: std({ color: 0x0d0b0a, roughness: 0.95, emissive: 0xff4a0a, emissiveIntensity: 0 }),
      };
      slab(-1.6, 0, XM.cabin); slab(0, 0.14, XM.steel); slab(0.14, 0.52, XM.av); slab(0.52, 0.7, XM.pyro); slab(0.7, 0.92, XM.char);
      const crust = new T.Mesh(new T.BoxGeometry(2 * XW, 0.02, 2 * XD), MAT.glow(0xff7a20)); crust.position.y = 0.93; xs.add(crust);
      const gasTex = canvasTex(64, 256, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, "rgba(255,90,20,0)"); gr.addColorStop(0.5, "rgba(255,140,40,0.6)"); gr.addColorStop(0.85, "rgba(255,220,150,0.95)"); gr.addColorStop(1, "rgba(255,200,120,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); g.globalCompositeOperation = "destination-in"; const hx = g.createLinearGradient(0, 0, w, 0); hx.addColorStop(0, "rgba(0,0,0,0)"); hx.addColorStop(0.15, "rgba(0,0,0,1)"); hx.addColorStop(0.85, "rgba(0,0,0,1)"); hx.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = hx; g.fillRect(0, 0, w, h); });
      const gas = new T.Mesh(new T.PlaneGeometry(2 * XW + 0.6, 0.9), new T.MeshBasicMaterial({ map: gasTex, transparent: true, opacity: 0, depthWrite: false, toneMapped: false, blending: T.AdditiveBlending }));
      gas.position.set(0, 1.4, XD + 0.02); xs.add(gas);
      const coolL = new T.PointLight(0x4aa8ff, 0, 2.5, 2); coolL.position.set(0.3, -0.3, 1.2); xs.add(coolL);
      const hotL = new T.PointLight(0xff7a2a, 0, 3, 2); hotL.position.set(0.3, 1.3, 1.0); xs.add(hotL);
      const XP = [];
      const dashG = new T.BoxGeometry(0.16, 0.014, 0.014), bubG = new T.SphereGeometry(0.022, 8, 6), chipG = new T.BoxGeometry(0.05, 0.014, 0.04);
      const addP = (n, geo, color, kind, add = true) => { for (let i = 0; i < n; i++) { const m = new T.Mesh(geo, new T.MeshBasicMaterial({ color, transparent: true, depthWrite: false, toneMapped: false, blending: add ? T.AdditiveBlending : T.NormalBlending })); m.renderOrder = 9; xs.add(m); XP.push({ m, kind, o: rnd(), a: rnd(), b: rnd(), c: rnd() }); } };
      addP(46, dashG, 0xffa040, "air"); addP(70, bubG, 0xfff0c0, "jet"); addP(36, chipG, 0xff8a30, "chip", false);
      let xLift = 0;
      const updateXS = (t) => {
        const on = t >= tCut && t < L5; xs.visible = on; if (!on) return;
        const flick = 0.88 + 0.12 * Math.sin(t * 37) * Math.sin(t * 23 + 1);
        const jets = prog(t, tGas - 0.1, 0.4), cool = prog(t, tCrew - 0.05, 0.5);
        xLift = 0.32 * eo(prog(t, tBlasts - 0.1, 0.6));
        gas.position.y = 1.4 + xLift; gas.material.opacity = 0.9 * flick;
        crust.material.opacity = 0.75 * flick; XM.char.emissiveIntensity = 0.06 * flick; XM.pyro.emissiveIntensity = 0.3 + 0.25 * jets;
        hotL.intensity = 2.2 * flick; coolL.intensity = 2.5 * cool; XM.cabin.emissiveIntensity = 0.55 * cool;
        XP.forEach((p) => {
          const m = p.m; m.visible = false;
          if (p.kind === "air") {
            const per = 0.55, k = ((t + p.o * per) % per) / per;
            m.position.set(-XW - 0.3 + k * (2 * XW + 0.6), 1.02 + xLift + p.a * 0.6, -XD + p.b * 2 * XD + 0.05);
            m.material.opacity = Math.sin(Math.PI * k) * 0.9; m.visible = true;
          } else if (p.kind === "jet") {
            if (p.o > jets) return;
            const per = 0.6, k = ((t + p.o * per) % per) / per;
            m.position.set(-XW + p.a * 2 * XW, 0.6 + k * (0.95 + xLift), -XD + 0.08 + p.b * (2 * XD - 0.1));
            m.scale.setScalar(0.7 + 1.2 * k); m.material.opacity = (k < 0.55 ? 0.9 : 0.9 * (1 - (k - 0.55) / 0.45)); m.visible = true;
          } else {
            const per = 0.9, age = (t + p.o * per) % per, k = age / per;
            m.position.set(-XW + p.a * 2 * XW + 1.1 * age, 0.93 + (0.6 + p.b * 0.8) * age, -XD + p.c * 2 * XD);
            m.rotation.set(t * (3 + p.a * 5), t * (2 + p.b * 4), 0);
            m.material.color.setRGB(1.5 * (1 - k) + 0.1, 0.55 * (1 - k) + 0.07, 0.15 * (1 - k) + 0.05); m.material.opacity = 1 - 0.7 * k; m.visible = true;
          }
        });
      };
      // ---------- camera keyframes, world space (the capsule sits at the origin, nose down-left) ----------
      const CAM = [
        [0, V(2.3, 1.1, 4.4), V(-0.35, -0.05, 0)],
        [L2 - 1e-4, V(-0.4, 1.0, 4.9), V(-0.3, -0.1, 0)],
        [L2, V(1.0, 0.6, 5.6), V(-0.2, -0.1, 0)],
        [tSlams - 0.25, V(0.6, 0.4, 4.8), V(-0.35, -0.12, 0)],
        [tTip + 0.1, V(-0.35, 0.05, 3.1), V(-0.75, -0.33, 0)],
        [L3 - 1e-4, V(-0.45, 0.05, 3.0), V(-0.78, -0.35, 0)],
        [L3, V(0.4, 0.45, 4.6), V(-0.3, -0.1, 0)],
        [tShock - 0.2, V(0.6, 0.55, 5.4), V(-0.45, -0.18, 0)],
        [L4 - 1e-4, V(0.2, 0.5, 5.2), V(-0.5, -0.2, 0)],
        [L4, V(-2.9, 0.55, 4.3), V(-0.35, -0.12, 0)],
        [tFlakes, V(-2.6, 0.7, 4.6), V(-0.25, -0.08, 0)],
        [tCut - 1e-4, V(-2.4, 0.8, 4.8), V(-0.2, -0.06, 0)],
        [tCut, XS.clone().add(V(-0.5, 1.9, 5.0)), XS.clone().add(V(0.8, 0.65, 0))],
        [tCrew - 0.35, XS.clone().add(V(-0.3, 1.6, 4.6)), XS.clone().add(V(0.8, 0.55, 0))],
        [tCrew + 0.35, XS.clone().add(V(-0.3, 0.9, 4.5)), XS.clone().add(V(0.8, 0.2, 0))],
        [L5 - 1e-4, XS.clone().add(V(-0.3, 0.85, 4.3)), XS.clone().add(V(0.8, 0.15, 0))],
        [L5, V(-0.6, -0.2, 9.8), V(-0.95, 0.45, 0)],
        [END, V(-0.9, -0.25, 10.3), V(-0.95, 0.45, 0)],
      ];
      const camAt = (t) => {
        let k = 0; while (k < CAM.length - 1 && t >= CAM[k + 1][0]) k++;
        if (k === CAM.length - 1) return [CAM[k][1], CAM[k][2]];
        const [t0, p0, q0] = CAM[k], [t1, p1, q1] = CAM[k + 1];
        const a = eio(prog(t, t0, t1 - t0));
        return [p0.clone().lerp(p1, a), q0.clone().lerp(q1, a)];
      };

      // ---------- labels ----------
      const LB = {
        nose: [() => cap.localToWorld(V(0, 0.45 + 0.75 * tipM.scale.y * 0.6, 0)), 60, -330],
        shock: [() => cap.localToWorld(V(0, shockY(0.95), 0.95)), 120, -300],
        hot: [() => cap.localToWorld(V(0, capY(0.35, 0) + 0.18, 0.35)), -80, 230],
        layer: [() => cap.localToWorld(V(0, capY(0.55, 0.07), 0.55)), 40, 330],
        xgas: [() => xs.localToWorld(V(XW, 1.25 + xLift, XD)), 40, 0],
        xchar: [() => xs.localToWorld(V(XW, 0.81, XD)), 40, 0],
        xpyro: [() => xs.localToWorld(V(XW, 0.61, XD)), 40, 0],
        xav: [() => xs.localToWorld(V(XW, 0.33, XD)), 40, 0],
        xsteel: [() => xs.localToWorld(V(XW, 0.07, XD)), 40, 10],
        xcrew: [() => xs.localToWorld(V(XW - 0.05, -0.3, XD)), -60, 0],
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

      const spd = document.getElementById("v-spd");
      const BLACK = new T.Color(0x16110d), TAN = new T.Color(0xb38a58);
      const renderAt = (t) => {
        const o = st(t);
        const flick = 0.88 + 0.12 * Math.sin(t * 37) * Math.sin(t * 23 + 1);
        // shapes
        sharp.visible = o.sharpS > 0.001; sharp.scale.set(1 + 0.3 * (1 - o.sharpS), Math.max(0.001, o.sharpS), 1 + 0.3 * (1 - o.sharpS));
        blunt.visible = o.bluntS > 0.001; blunt.scale.set(o.bluntS, o.bluntS, o.bluntS);
        tipM.scale.set(1, Math.max(0.05, 1 - 0.72 * o.melt), 1);
        MAT.tip.emissiveIntensity = 3.2 * o.tipHeat * flick; MAT.tip.emissive.setRGB(1, 0.35 + 0.45 * o.tipHeat, 0.1 + 0.4 * o.tipHeat * o.tipHeat);
        MAT.metal.emissiveIntensity = 0.9 * o.tipHeat;
        MAT.glow && 0;
        attached.material.opacity = 0.5 * o.hotAir * (o.mode === 0 ? 1 : 0) * flick * o.sharpS;
        // blunt face, layer
        MAT.face.emissiveIntensity = 1.6 * o.face * flick;
        setLayer(Math.max(0, o.th));
        MAT.layer.color.copy(TAN).lerp(BLACK, o.char);
        MAT.layer.emissiveIntensity = 1.4 * o.lglow * o.char * flick;
        shock.material.opacity = 0.32 * o.shock * flick; shock2.material.opacity = 0.22 * o.shock * flick;
        shock.visible = shock2.visible = o.shock > 0.001;
        // glows
        gFront.position.set(0, YF + 0.22, 0); gFront.material.opacity = 0.85 * o.front * flick * (o.bluntS > 0 ? 1 : 0);
        const tipTop = 0.45 + 0.75 * tipM.scale.y;
        gTip.position.set(0, tipTop, 0); gTip.material.opacity = 0.9 * o.tipHeat * flick * o.sharpS;
        gWake.forEach((g, i) => { g.position.set(0, -1.4 - i * 0.9, 0); g.material.opacity = (0.35 - i * 0.08) * Math.max(o.front, o.tipHeat * o.sharpS) * flick; });
        fire.intensity = 3.0 * Math.max(o.front, o.tipHeat * o.sharpS, o.face * 0.6) * flick;
        fire.position.copy(cap.localToWorld(V(0, o.sharpS > 0.5 ? 1.1 : 0.7, 0.2)));
        updateStreaks(t, o.mode, o.air, o.hotAir);
        updateFlakes(t, o.flakes, Math.max(0, o.th));
        updateDrops(t, o.drops, tipTop);
        updateXS(t);
        // Earth sweeps by below
        earth.rotation.set(0.35, 0, -0.02 * t);
        // speed readout
        spd.textContent = (27900 + Math.round(60 + 45 * Math.sin(t * 5.3) + 20 * Math.sin(t * 13.1))).toLocaleString("en-US");
        // camera with a fine shake (re-entry buffeting)
        const [cp, ct] = camAt(t);
        const shk = 0.008 * Math.max(o.front, o.tipHeat * o.sharpS);
        camera.position.copy(cp).add(V(shk * Math.sin(t * 61), shk * Math.sin(t * 47 + 2), 0));
        camera.lookAt(ct); camera.updateMatrixWorld();
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      tl.set("#v-hook", { opacity: 1, scale: 1 }, 0);
      tl.fromTo("#v-hook", { scale: 1 }, { scale: 1.04, duration: 1.6, ease: "sine.inOut" }, 0);
      tl.to("#v-hook", { opacity: 0, duration: 0.2 }, 1.75);
      tl.fromTo("#v-hud", { opacity: 1 }, { opacity: 1, duration: 0.01 }, 0);
      tl.to("#v-hud", { opacity: 0, duration: 0.2 }, L2 - 0.2);
      show("nose", tSharp + 0.25, tSlams + 0.35);
      pill("#v-p0", tMelts, L3 - 0.05);
      show("shock", tShock + 0.25, L4 - 0.15);
      show("hot", tHottest + 0.1, L4 - 0.15);
      pill("#v-p1", tAway - 0.05, L4 - 0.05);
      pill("#v-p2", tGlows, tLayer - 0.05);
      show("layer", tLayer + 0.3, tFlakes + 0.2);
      show("xgas", tCut + 0.15, L5 - 0.1);
      show("xchar", tCut + 0.35, L5 - 0.1);
      show("xav", tCut + 0.55, L5 - 0.1);
      show("xsteel", tCut + 0.75, L5 - 0.1);
      show("xpyro", tGas - 0.05, L5 - 0.1);
      show("xcrew", tCrew + 0.1, L5 - 0.1);
      pill("#v-p3", tCrew + 0.2, L5 - 0.45);
      pop("#v-title", W("l05", "heat") - 0.15);
      fade("#v-pat", W("l05", "shield") + 0.4);
      pop("#v-daily", W("l05", "Follow"));
      tl.to(["#v-title", "#v-pat", "#v-daily"], { opacity: 0, duration: 0.25 }, TIMING.duration - 0.2);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("heat-shield", body, ["v-bg", "v-lbls"], js)
print("ok")
