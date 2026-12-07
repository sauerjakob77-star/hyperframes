from common import write

PILL = "background: rgba(10, 12, 20, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("q", "NO POWER?", "#ffd23f"), ("line", "PAINTED LINE", "#ffffff"), ("mir", "MIRROR", "#ffffff"),
    ("lens", "GLASS LENS", "#6fd3ff"), ("back", "MIRROR BEHIND", "#ffd23f"),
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
    <div id="v-bg" class="beat" style="background: linear-gradient(180deg, #03060d 0%, #07101f 45%, #0d1a2e 75%, #142338 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
        <div id="v-hud" class="center mono" style="top: 1580px; font-size: 50px; color: #ffffff; opacity: 0"><span style="{PILL}">VISIBLE <span style="display: inline-block; width: 320px; height: 30px; background: rgba(255, 255, 255, 0.16); border-radius: 8px; vertical-align: middle; overflow: hidden"><span id="v-spd" style="display: block; height: 100%; width: 0; background: #ffd23f"></span></span> <span id="v-pct" style="display: inline-block; width: 110px; text-align: right">100%</span></span></div>
{pill(0, "✗ the light bounces away", "red", 54)}{pill(1, "✗ it misses the driver", "red", 54)}{pill(2, "✓ light comes straight back", "", 56)}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">CAT'S EYE</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #c9cfdc; opacity: 0"><span style="{PILL}">invented 1934 · no power needed</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
    <div id="v-hook"><div style="font-size: 96px; color: #ffffff; white-space: nowrap; line-height: 1.05">WHY DO THESE<br>ROAD STUDS GLOW</div><div style="font-size: 80px; color: #ffce3d; margin-top: 12px; white-space: nowrap">WITH NO POWER?</div></div>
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

      // ---------- a country road at night, in the rain ----------
      camera.far = 600; camera.updateProjectionMatrix();
      scene.fog = new T.Fog(0x0a1322, 12, 150);
      sun.color.set(0x9fb6ff); sun.intensity = 0.35; sun.position.set(-4, 10, 6);
      hemi.color.set(0x3a4f7a); hemi.groundColor.set(0x05070c); hemi.intensity = 0.45;
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      const tPainted = W("l02", "painted"), tVanish = W("l02", "vanish"), tYour = W("l02", "Your"), tBounce = W("l02", "bounce");
      const tMirror = W("l03", "mirror"), tShines = W("l03", "shines"), tAway = W("l03", "away");
      const tLenses = W("l04", "lenses"), tMirror2 = W("l04", "mirror"), tThey = W("l04", "They"), tStraight = W("l04", "straight"), tRight = W("l04", "right");
      const LANE = 1.7, SP = 6;
      // car speed and distance (integrated, deterministic)
      const vAt = (t) => (t < L3 ? 12 : t < L4 ? 3 : t < tRight ? 0 : t < L5 ? 12 : 7);
      const offAt = (t) => { let o = 0; const dt = 1 / 120; for (let u = 0; u < t; u += dt) o += vAt(u) * Math.min(dt, t - u); return o; };
      // ---------- road ----------
      const roadM = std({ color: 0x15171c, roughness: 0.3, metalness: 0.35, envMapIntensity: 0.25 });
      const road = new T.Mesh(new T.PlaneGeometry(9, 520), roadM); road.rotation.x = -Math.PI / 2; road.position.set(0, 0, -240); scene.add(road);
      const vergeM = std({ color: 0x0c140e, roughness: 0.95, envMapIntensity: 0.1 });
      for (const sd of [-1, 1]) { const v = new T.Mesh(new T.PlaneGeometry(60, 520), vergeM); v.rotation.x = -Math.PI / 2; v.position.set(sd * 34.5, -0.02, -240); scene.add(v); }
      const paintM = new T.MeshStandardMaterial({ color: 0xe8e8e0, roughness: 0.6, transparent: true, opacity: 1, envMapIntensity: 0.2 });
      const dashes = new T.InstancedMesh(new T.PlaneGeometry(0.14, 3), paintM, 90);
      for (let i = 0; i < 90; i++) { dashes.setMatrixAt(i, new T.Matrix4().makeRotationX(-Math.PI / 2).setPosition(0, 0.012, 4 - i * 6 - 1.5)); }
      scene.add(dashes);
      for (const sd of [-1, 1]) { const e = new T.Mesh(new T.PlaneGeometry(0.16, 520), paintM); e.rotation.x = -Math.PI / 2; e.position.set(sd * 4.1, 0.012, -240); scene.add(e); }
      // trees and posts at the roadside for speed
      const treeM = std({ color: 0x0b1a12, roughness: 0.9 });
      const trees = new T.InstancedMesh(new T.ConeGeometry(1.4, 5, 8), treeM, 120);
      for (let i = 0; i < 120; i++) { const sd = i % 2 ? 1 : -1; trees.setMatrixAt(i, new T.Matrix4().setPosition(sd * (7 + rnd() * 9), 2.5, 6 - i * 4.2 - rnd() * 2)); }
      scene.add(trees);
      const postM = std({ color: 0xdcdcdc, roughness: 0.6 });
      const posts = new T.InstancedMesh(new T.BoxGeometry(0.12, 1.0, 0.12), postM, 60);
      for (let i = 0; i < 60; i++) posts.setMatrixAt(i, new T.Matrix4().setPosition((i % 2 ? 1 : -1) * 5.0, 0.5, 2 - i * 9));
      scene.add(posts);
      // ---------- the studs (cat's eyes) ----------
      const NS = 80;
      const eyeTex = radial([[0, "rgba(255,255,255,1)"], [0.18, "rgba(255,248,225,0.95)"], [0.45, "rgba(255,225,160,0.35)"], [1, "rgba(255,200,120,0)"]]);
      const studG = new T.Group(); scene.add(studG);
      const studs = [];
      const ironM = std({ color: 0x2b2e33, roughness: 0.5, metalness: 0.6 });
      const rubM = std({ color: 0x55595e, roughness: 0.8 });
      for (let i = 0; i < NS; i++) {
        const g = new T.Group(); g.position.set(0, 0, -i * SP - 3); studG.add(g);
        box(0.42, 0.05, 0.3, ironM, 0, 0.025, 0, g); box(0.3, 0.07, 0.14, rubM, 0, 0.08, 0, g);
        const gl = sprite(eyeTex, true, g); gl.position.set(0, 0.11, 0.08);
        studs.push({ g, gl, z: -i * SP - 3 });
      }
      // ---------- the mirror tile (l03) ----------
      const mirM = std({ color: 0xffffff, roughness: 0.05, metalness: 1.0, envMapIntensity: 1.4 });
      const tile = box(0.7, 0.03, 0.7, mirM, 0, 0.02, 0);
      // ---------- the car ----------
      const CAR = new T.Group(); scene.add(CAR);
      const paintCar = std({ color: 0xc0392b, roughness: 0.35, metalness: 0.5 });
      const glassM = std({ color: 0x0b0f16, roughness: 0.1, metalness: 0.8 });
      box(1.8, 0.55, 4.2, paintCar, 0, 0.55, 0, CAR);
      box(1.5, 0.48, 2.0, glassM, 0, 1.06, 0.25, CAR);
      const wheelG = new T.CylinderGeometry(0.34, 0.34, 0.26, 18); wheelG.rotateZ(Math.PI / 2);
      for (const [x, z] of [[-0.85, -1.35], [0.85, -1.35], [-0.85, 1.35], [0.85, 1.35]]) { const w = new T.Mesh(wheelG, std({ color: 0x111111, roughness: 0.8 })); w.position.set(x, 0.34, z); CAR.add(w); }
      const headM = new T.MeshBasicMaterial({ color: 0xfff6de });
      const tailM = new T.MeshBasicMaterial({ color: 0xff2a2a });
      for (const sd of [-1, 1]) { box(0.38, 0.14, 0.04, headM, sd * 0.62, 0.66, -2.11, CAR); box(0.38, 0.12, 0.04, tailM, sd * 0.62, 0.68, 2.11, CAR); }
      const coneM = new T.MeshBasicMaterial({ color: 0xfff1c8, transparent: true, opacity: 0.07, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, fog: false });
      for (const sd of [-1, 1]) {
        const c = new T.Mesh(new T.ConeGeometry(2.6, 26, 24, 1, true), coneM); c.rotation.x = Math.PI / 2 + 0.06; c.position.set(sd * 0.62, 0.5, -2.1 - 13); CAR.add(c);
        const sp = new T.SpotLight(0xfff2d6, 9, 90, 0.42, 0.6, 0.4); sp.position.set(sd * 0.62, 0.7, -2.1); sp.target.position.set(sd * 0.9, 0, -30); CAR.add(sp); CAR.add(sp.target);
        const hg = sprite(eyeTex, true, CAR); hg.position.set(sd * 0.62, 0.66, -2.2); hg.scale.set(1.4, 1.4, 1); hg.material.opacity = 0.9;
      }
      for (const sd of [-1, 1]) { const tg = sprite(glowTex, true, CAR); tg.position.set(sd * 0.62, 0.68, 2.2); tg.scale.set(0.8, 0.8, 1); tg.material.opacity = 0.6; tg.material.color.set(0xff3030); }
      // ---------- rain ----------
      const NR = 1600;
      const rain = new T.InstancedMesh(new T.BoxGeometry(0.012, 0.5, 0.012), new T.MeshBasicMaterial({ color: 0xaecbff, transparent: true, opacity: 0.45, fog: false }), NR);
      rain.frustumCulled = false; scene.add(rain);
      const RU = Array.from({ length: NR }, () => [rnd() * 16 - 7, rnd() * 10, rnd() * 50 - 40]);
      const M4 = new T.Matrix4(), QI = new T.Quaternion(), ONE = V(1, 1, 1);
      // ---------- light rays (beams) ----------
      const beamG = new T.CylinderGeometry(1, 1, 1, 10, 1, true); beamG.translate(0, 0.5, 0);
      const mkBeam = (col, r) => { const m = new T.Mesh(beamG, new T.MeshBasicMaterial({ color: col, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending, fog: false })); m.userData.r = r; scene.add(m); return m; };
      const setBeam = (m, a, b, f, op) => {
        const d = b.clone().sub(a); const L = d.length() * clamp(f, 0, 1);
        m.visible = op > 0.01 && L > 0.01; if (!m.visible) return;
        m.position.copy(a); m.quaternion.setFromUnitVectors(UP, d.normalize()); m.scale.set(m.userData.r, L, m.userData.r); m.material.opacity = op;
      };
      const bIn = mkBeam(0xffd23f, 0.045), bOut = mkBeam(0xff7a4f, 0.045);
      const xIn = mkBeam(0xffd23f, 0.035), xMid = mkBeam(0xffd23f, 0.035), xBack = mkBeam(0x9ff3ff, 0.04);
      const backs = Array.from({ length: 7 }, () => mkBeam(0x9ff3ff, 0.03));
      // ---------- the cutaway (l04), far away from the road ----------
      const XS = new T.Group(); XS.position.set(400, 0, 0); XS.scale.setScalar(2.2); scene.add(XS);
      box(7, 1.4, 5, std({ color: 0x1c1e23, roughness: 0.8 }), 0, -0.7, 0, XS);
      box(1.8, 0.5, 1.3, ironM, 0, -0.15, 0, XS);
      const dome = new T.Mesh(new T.CylinderGeometry(0.62, 0.62, 1.5, 32, 1, false, -Math.PI / 2, Math.PI), rubM); dome.rotation.z = Math.PI / 2; dome.rotation.y = Math.PI / 2; dome.position.y = 0.08; dome.scale.set(1, 1, 0.55); XS.add(dome);
      const LP = V(0, 0.3, 0.5), LR = 0.26;
      const lens = new T.Mesh(new T.SphereGeometry(LR, 32, 20), std({ color: 0xbfefff, roughness: 0.05, metalness: 0.1, transparent: true, opacity: 0.55, emissive: 0x0b3a4a })); lens.position.copy(LP); XS.add(lens);
      const cup = new T.Mesh(new T.SphereGeometry(LR + 0.03, 32, 20, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), std({ color: 0xe8eef5, roughness: 0.08, metalness: 1, side: T.DoubleSide })); cup.rotation.x = -Math.PI / 2; cup.position.copy(LP); XS.add(cup);
      const lensGlow = sprite(eyeTex, true, XS); lensGlow.position.set(LP.x, LP.y, LP.z + 0.1);
      const xsW = (v) => XS.localToWorld(v.clone());

      // ---------- camera (keys relative to the car "c", or absolute "x") ----------
      const carPos = (t) => V(LANE, 0, -offAt(t));
      const CAM = [
        [0, "c", V(-1.5, 2.0, 7.0), V(-1.2, 0.3, -24)],
        [L2 - 1e-4, "c", V(-1.3, 2.1, 7.4), V(-1.2, 0.3, -24)],
        [L2, "c", V(3.2, 3.4, 9.5), V(-1.2, 0, -13)],
        [tYour, "c", V(2.6, 2.6, 8.5), V(-1.0, 0.2, -14)],
        [L3 - 1e-4, "c", V(2.4, 2.4, 8.2), V(-1.0, 0.2, -14)],
        [L3, "c", V(-6.5, 6.5, 9), V(-1.4, 0.2, -13)],
        [L4 - 1e-4, "c", V(-6.0, 5.5, 6), V(-1.4, 0.4, -12)],
        [L4, "x", V(400 + 4.8, 2.6, 7.5), V(400, 0.4, 1.9)],
        [tStraight, "x", V(400 + 4.0, 2.2, 6.8), V(400, 0.5, 1.8)],
        [tRight - 1e-4, "x", V(400 + 3.8, 2.1, 6.6), V(400, 0.5, 1.8)],
        [tRight, "c", V(-1.4, 1.9, 6.6), V(-1.2, 0.4, -24)],
        [L5 - 1e-4, "c", V(-1.4, 1.9, 6.0), V(-1.2, 0.4, -24)],
        [L5, "c", V(5, 13, 26), V(-1.5, 6.5, -20)],
        [END, "c", V(5, 13.5, 27), V(-1.5, 6.5, -20)],
      ];
      const absK = (k, t) => { const [, m, p, q] = CAM[k]; if (m === "x") return [p.clone(), q.clone()]; const c = carPos(t); return [p.clone().add(c), q.clone().add(c)]; };
      const camAt = (t) => {
        let k = 0; while (k < CAM.length - 1 && t >= CAM[k + 1][0]) k++;
        if (k === CAM.length - 1) return absK(k, t);
        const a = eio(prog(t, CAM[k][0], CAM[k + 1][0] - CAM[k][0]));
        const [p0, q0] = absK(k, t), [p1, q1] = absK(k + 1, t);
        return [p0.lerp(p1, a), q0.lerp(q1, a)];
      };
      const studOn = (t) => t < L2 || t >= tRight;
      const zTile = -offAt(L3) - 22;
      tile.position.z = zTile;

      // ---------- labels ----------
      const qS = studs.find((s) => carPos(3.6).z - s.z > 8);
      const LB = {
        q: [() => V(0, 0.12, qS.z), 170, -200],
        line: [() => { const c = carPos(tPainted); return V(0, 0.02, c.z - 14); }, -160, -200],
        mir: [() => V(0, 0.04, zTile), -150, -210],
        lens: [() => xsW(V(0, LP.y + 0.1, LP.z + 0.2)), -170, -230],
        back: [() => xsW(V(0, LP.y, LP.z - 0.25)), -60, 300],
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

      const barEl = document.getElementById("v-spd"); const pctEl = document.getElementById("v-pct");
      const renderAt = (t) => {
        const cp = carPos(t); CAR.position.copy(cp); CAR.position.y = 0.015 * Math.sin(t * 9);
        const [co, cl] = camAt(t);
        camera.position.copy(co); camera.position.y += 0.025 * Math.sin(t * 7.3); camera.lookAt(cl); camera.updateMatrixWorld();
        const inXS = t >= L4 && t < tRight;
        scene.fog.near = inXS ? 300 : 12; scene.fog.far = inXS ? 800 : 150;
        // painted lines vanish in the rain
        paintM.opacity = t < L2 ? 0.85 : t < L4 ? 0.85 - 0.75 * eio(prog(t, tVanish - 0.2, 0.7)) : 0.35;
        // studs: glow when the headlights reach them
        studG.visible = studOn(t);
        const lit = t >= tRight ? prog(t, tRight - 0.05, 0.25) : 1;
        for (let i = 0; i < NS; i++) {
          const s = studs[i]; const dz = cp.z - s.z;
          const on = dz > 1.5 && dz < 110 ? clamp(1.2 - dz / 110, 0, 1) * clamp((dz - 1.5) / 3, 0, 1) : 0;
          s.gl.visible = on > 0.01; const sz = 0.9 + 0.012 * dz; s.gl.scale.set(sz, sz * 0.7, 1); s.gl.material.opacity = on * lit;
        }
        tile.visible = t >= L3 && t < L4 ? true : false;
        tile.scale.setScalar(t >= L3 && t < L4 ? eo(prog(t, tMirror - 0.1, 0.35)) + 0.001 : 0.001);
        // rays: off the wet road (l02) and off the flat mirror (l03), both away from the driver
        const H = cp.clone().add(V(-0.62, 0.66, -2.15));
        if (t >= tBounce - 0.1 && t < L3) {
          const hit = V(cp.x - 0.9, 0.01, cp.z - 11); const out = hit.clone().add(hit.clone().sub(H).setY(H.y - hit.y).normalize().multiplyScalar(14));
          const f = prog(t, tBounce - 0.1, 0.45);
          setBeam(bIn, H, hit, f * 1.0, 0.9); setBeam(bOut, hit, out, prog(t, tBounce + 0.35, 0.5), 0.9 * (1 - prog(t, L3 - 0.3, 0.2)));
          bIn.material.opacity *= 1 - prog(t, L3 - 0.3, 0.2);
        } else if (t >= tShines - 0.1 && t < L4) {
          const hit = V(0, 0.04, zTile); const d = hit.clone().sub(H); const out = hit.clone().add(V(d.x, -d.y, d.z).normalize().multiplyScalar(16));
          setBeam(bIn, H, hit, prog(t, tShines - 0.1, 0.45), 0.95 * (1 - prog(t, L4 - 0.3, 0.2))); setBeam(bOut, hit, out, prog(t, tShines + 0.35, 0.6), 0.95 * (1 - prog(t, L4 - 0.3, 0.2)));
        } else { setBeam(bIn, H, H, 0, 0); setBeam(bOut, H, H, 0, 0); }
        // cutaway: in through the lens, off the mirror, straight back
        const src = xsW(V(0, 1.6, 3.6)), front = xsW(V(0, LP.y + 0.04, LP.z + LR)), rear = xsW(V(0, LP.y + 0.01, LP.z - LR + 0.02));
        if (inXS) {
          setBeam(xIn, src, front, prog(t, tLenses - 0.1, 0.5), 0.95); setBeam(xMid, front, rear, prog(t, tMirror2 - 0.05, 0.3), 0.95);
          const sb = xsW(V(0, LP.y + 0.09, LP.z + LR)), se = xsW(V(0, 1.66, 3.6));
          setBeam(xBack, sb, se, prog(t, tStraight - 0.25, 0.6), 1);
          lensGlow.material.opacity = 0.8 * prog(t, tStraight - 0.25, 0.4); lensGlow.scale.setScalar(0.9);
        } else { setBeam(xIn, src, src, 0, 0); setBeam(xMid, src, src, 0, 0); setBeam(xBack, src, src, 0, 0); lensGlow.material.opacity = 0; }
        // the payoff: every stud ahead sends the light straight back to the driver's eyes
        const E = cp.clone().add(V(-0.35, 1.15, -0.2));
        let bi = 0;
        for (let i = 0; i < NS && bi < backs.length; i++) {
          const dz = cp.z - studs[i].z;
          if (dz > 9 && dz < 70 && (i % 2 === 0)) { const sp = V(0, 0.12, studs[i].z); setBeam(backs[bi], sp, E, 1, t >= tRight && t < L5 ? 0.5 * prog(t, tRight + 0.1 + bi * 0.08, 0.3) * (1 - prog(t, L5 - 0.3, 0.3)) : 0); bi++; }
        }
        for (; bi < backs.length; bi++) setBeam(backs[bi], E, E, 0, 0);
        // rain around the car
        for (let i = 0; i < NR; i++) {
          const [x, y0, z] = RU[i]; const y = ((y0 - t * 16) % 10 + 10) % 10;
          M4.compose(V(cp.x + x - 1.5, y, cp.z + z), QI, ONE); rain.setMatrixAt(i, M4);
        }
        rain.instanceMatrix.needsUpdate = true; rain.visible = !inXS;
        // visibility gauge
        const vis = t < L2 ? 1 : t < tRight ? 1 - 0.75 * eio(prog(t, tVanish - 0.2, 0.8)) : 0.25 + 0.75 * eio(prog(t, tRight, 0.8));
        barEl.style.width = (vis * 100).toFixed(1) + "%"; pctEl.textContent = Math.round(vis * 100) + "%"; barEl.style.background = vis < 0.5 ? "#ff5a4f" : vis > 0.9 ? "#3ddc84" : "#ffd23f";
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      tl.set("#v-hook", { opacity: 1, scale: 1 }, 0);
      tl.fromTo("#v-hook", { scale: 1.12 }, { scale: 1, duration: 0.35, ease: "back.out(2)" }, 0);
      tl.to("#v-hook", { opacity: 0, duration: 0.2 }, L2 - 0.1);
      tl.fromTo("#v-hud", { opacity: 0 }, { opacity: 1, duration: 0.25 }, W("l02", "rain") - 0.1);
      tl.to("#v-hud", { opacity: 0, duration: 0.2 }, L5 - 0.25);
      show("line", tPainted, tYour - 0.1);
      pill("#v-p0", tBounce + 0.3, L3 - 0.05);
      show("mir", tMirror + 0.15, L4 - 0.1);
      pill("#v-p1", tAway - 0.1, L4 - 0.05);
      show("lens", tLenses + 0.05, tThey);
      show("back", tMirror2 + 0.05, tRight - 0.1);
      pill("#v-p2", tStraight + 0.1, L5 - 0.3);
      pop("#v-title", W("l05", "cat") - 0.15);
      fade("#v-pat", W("l05", "eye") + 0.3);
      pop("#v-daily", W("l05", "eye") + 0.65);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("cats-eye", body, ["v-bg", "v-lbls"], js)
print("ok")
