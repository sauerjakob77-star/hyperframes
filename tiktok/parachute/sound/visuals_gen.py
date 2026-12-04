from common import write

PILL = "background: rgba(10, 12, 20, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("sheet", "SMALL SHEET", "#ffffff"), ("pilot", "PILOT CHUTE", "#ffd23f"), ("slider", "SLIDER", "#ffd23f"),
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
    <div id="v-bg" class="beat" style="background: linear-gradient(180deg, #2f6fc4 0%, #6fa8e6 55%, #b9dcff 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
    <div id="v-hud" class="center mono" style="top: 1580px; font-size: 60px; color: #ffffff; opacity: 0"><span style="{PILL}">⬇ <span id="v-spd" class="yellow">200</span> km/h</span></div>
{pill(0, "✗ barely slower", "red", 58)}{pill(1, "✗ the jolt tears it", "red", 58)}{pill(2, "✓ 10× slower", "", 64)}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">PARACHUTE</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #c9cfdc; opacity: 0"><span style="{PILL}">200 km/h → ~20 km/h</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
    <div id="v-hook"><div style="font-size: 132px; color: #ffffff; white-space: nowrap">200 KM/H</div><div style="font-size: 88px; color: #ffce3d; margin-top: 10px; white-space: nowrap">ONLY CLOTH?</div></div>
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


      // ---------- daylight sky ----------
      camera.far = 4000; camera.updateProjectionMatrix();
      scene.fog = new T.Fog(0xa9cff5, 60, 900);
      sun.position.set(4, 10, 6); sun.intensity = 2.6; hemi.intensity = 0.9;
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      const tSheet = W("l02", "Hold"), tBarely = W("l02", "barely");
      const tHuge = W("l03", "huge"), tFull = W("l03", "full"), tJolt = W("l03", "jolt"), tRips = W("l03", "rips");
      const tPack = W("l04", "pack"), tPilot = W("l04", "pilot"), tPulls = W("l04", "pulls"), tSlider = W("l04", "slider"), tOpen = W("l04", "open"), tSlowly = W("l04", "slowly"), tTen = W("l04", "ten");
      const tOpen3 = tFull - 0.05, tRip = tRips;
      const tIn0 = tSlider - 0.25, tIn1 = tSlowly + 0.7; // inflation of the real canopy

      // ---------- speed (m/s) and fall distance ----------
      const VF = 55.6, VC = 5.6, K = 0.12;
      const vAt = (t) => {
        if (t < L2) return VF;
        if (t < L3) return VF - 3 * eio(prog(t, tSheet + 0.2, 0.6));
        if (t < L4) { if (t < tOpen3) return VF; if (t < tRip) return VF - 36 * eo(prog(t, tOpen3, 0.25)) + 4 * Math.sin((t - tOpen3) * 9) * Math.exp(-(t - tOpen3) * 2); return VF - 36 + 36 * eio(prog(t, tRip, 0.9)); }
        return VF - (VF - VC) * eio(prog(t, tIn0 + 0.15, tIn1 - tIn0));
      };
      const DT = 0.01, NT = Math.ceil((TIMING.duration + 3) / DT), YT = new Float32Array(NT + 1);
      for (let i = 1; i <= NT; i++) YT[i] = YT[i - 1] - K * vAt((i - 0.5) * DT) * DT;
      const yAt = (t) => { const f = clamp(t / DT, 0, NT - 1e-3), i = Math.floor(f); return YT[i] + (YT[i + 1] - YT[i]) * (f - i); };

      // ---------- ground and clouds ----------
      const fieldTex = canvasTex(512, 512, (g, w) => {
        const cols = ["#6f9a4a", "#8bb05a", "#a9b866", "#5d8a3e", "#c2b07a", "#7da653", "#93a84f"];
        for (let i = 0; i < 16; i++) for (let j = 0; j < 16; j++) { g.fillStyle = cols[Math.floor(rnd() * cols.length)]; g.fillRect(i * 32, j * 32, 32, 32); }
        g.strokeStyle = "rgba(60,70,40,0.25)"; g.lineWidth = 1; for (let i = 0; i <= 16; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32, w); g.stroke(); g.beginPath(); g.moveTo(0, i * 32); g.lineTo(w, i * 32); g.stroke(); }
        g.strokeStyle = "#d8d0c0"; g.lineWidth = 4; g.beginPath(); g.moveTo(0, 200); g.bezierCurveTo(150, 260, 300, 120, 512, 300); g.stroke();
        g.fillStyle = "#3f78b0"; g.beginPath(); g.ellipse(360, 400, 60, 30, 0.3, 0, Math.PI * 2); g.fill();
      });
      fieldTex.wrapS = fieldTex.wrapT = T.RepeatWrapping; fieldTex.repeat.set(30, 30);
      const ground = new T.Mesh(new T.PlaneGeometry(6000, 6000), new T.MeshStandardMaterial({ map: fieldTex, roughness: 1 })); ground.rotation.x = -Math.PI / 2; ground.position.y = -340; scene.add(ground);
      const cloudTex = radial([[0, "rgba(255,255,255,1)"], [0.45, "rgba(250,252,255,0.85)"], [0.75, "rgba(240,246,255,0.35)"], [1, "rgba(235,242,255,0)"]]);
      const CLOUDS = [];
      for (let i = 0; i < 60; i++) {
        const a = rnd() * Math.PI * 2, r = 20 + rnd() * 30, y = 12 - rnd() * 140, n = 3 + Math.floor(rnd() * 3);
        for (let k = 0; k < n; k++) { const s = new T.Sprite(new T.SpriteMaterial({ map: cloudTex, transparent: true, opacity: 0.85, depthWrite: false })); s.position.set(r * Math.cos(a) + (rnd() - 0.5) * 3, y + (rnd() - 0.5) * 0.8, r * Math.sin(a) + (rnd() - 0.5) * 3); const sc = 2.5 + rnd() * 3.5; s.scale.set(sc * 1.6, sc, 1); scene.add(s); CLOUDS.push(s); }
      }
      // a cloud deck far below
      for (let i = 0; i < 40; i++) { const s = new T.Sprite(new T.SpriteMaterial({ map: cloudTex, transparent: true, opacity: 0.9, depthWrite: false })); s.position.set((rnd() - 0.5) * 300, -200 - rnd() * 20, (rnd() - 0.5) * 300 - 60); s.scale.set(60 + rnd() * 40, 25 + rnd() * 10, 1); scene.add(s); }
      // wind streaks around the jumper
      const NWS = 160, WSU = [];
      const wsM = new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.55, depthWrite: false });
      const wstreak = new T.InstancedMesh(new T.BoxGeometry(0.01, 1.2, 0.01), wsM, NWS); wstreak.instanceMatrix.setUsage(T.DynamicDrawUsage); scene.add(wstreak);
      for (let i = 0; i < NWS; i++) { const a = rnd() * Math.PI * 2, r = 0.9 + rnd() * 4; WSU.push({ x: r * Math.cos(a), z: r * Math.sin(a), o: rnd() }); }
      const M4 = new T.Matrix4(), QI = new T.Quaternion(), S1 = V(1, 1, 1), S0 = V(0, 0, 0);

      // ---------- the jumper ----------
      const JW = new T.Group(); scene.add(JW);       // follows the fall (world axes)
      const JY = new T.Group(); JW.add(JY); JY.rotation.y = Math.PI / 2; // head towards +x when lying
      const JB = new T.Group(); JY.add(JB);          // pitch: rotation.x = PI/2 lying belly-down, 0 hanging
      const suitM = std({ color: 0xe8432e, roughness: 0.6 }), suit2 = std({ color: 0x1d2a44, roughness: 0.6 }), skinM = std({ color: 0xe0a77f, roughness: 0.7 });
      const cap = (r, l, m) => new T.Mesh(new T.CapsuleGeometry(r, l, 6, 14), m);
      const torso = cap(0.17, 0.42, suitM); JB.add(torso);
      const hips = cap(0.15, 0.1, suit2); hips.position.y = -0.3; JB.add(hips);
      const head = new T.Mesh(new T.SphereGeometry(0.12, 20, 16), skinM); head.position.y = 0.5; JB.add(head);
      const helm = new T.Mesh(new T.SphereGeometry(0.135, 20, 14, 0, Math.PI * 2, 0, Math.PI * 0.55), std({ color: 0xf2f2f2, roughness: 0.3, metalness: 0.2 })); helm.position.y = 0.52; JB.add(helm);
      const gog = new T.Mesh(new T.BoxGeometry(0.2, 0.06, 0.06), std({ color: 0x15181f, roughness: 0.1, metalness: 0.6 })); gog.position.set(0, 0.52, 0.1); JB.add(gog);
      const pack = new T.Mesh(new T.BoxGeometry(0.34, 0.46, 0.16), std({ color: 0x23262e, roughness: 0.7 })); pack.position.set(0, 0.05, -0.2); JB.add(pack);
      const limb = (px, py, l1, l2, m) => { const a = new T.Group(); a.position.set(px, py, 0); JB.add(a); const u = cap(0.06, l1, m); u.position.y = -l1 / 2 - 0.04; a.add(u); const b = new T.Group(); b.position.y = -l1 - 0.06; a.add(b); const lo = cap(0.055, l2, m); lo.position.y = -l2 / 2 - 0.04; b.add(lo); const end = new T.Object3D(); end.position.y = -l2 - 0.1; b.add(end); return { a, b, end }; };
      const ARM = [limb(-0.24, 0.28, 0.26, 0.24, suitM), limb(0.24, 0.28, 0.26, 0.24, suitM)];
      const LEG = [limb(-0.1, -0.4, 0.36, 0.36, suit2), limb(0.1, -0.4, 0.36, 0.36, suit2)];
      const shoulder = [new T.Object3D(), new T.Object3D()]; shoulder[0].position.set(-0.14, 0.3, -0.12); shoulder[1].position.set(0.14, 0.3, -0.12); JB.add(shoulder[0]); JB.add(shoulder[1]);
      const backPt = new T.Object3D(); backPt.position.set(0, 0.15, -0.3); JB.add(backPt);
      // pose: 0 = belly-to-earth arch, 1 = hanging under the canopy (hands up on the toggles)
      const pose = (h, t) => {
        JB.rotation.x = (Math.PI / 2) * (1 - h);
        ARM.forEach((A, i) => { const s = i ? 1 : -1; A.a.rotation.set(-0.3 * (1 - h) + 0.15 * h, 0, s * (1.9 * (1 - h) + 2.75 * h)); A.b.rotation.set(0, 0, s * (-1.2 * (1 - h) - 0.3 * h)); });
        LEG.forEach((Lg, i) => { const s = i ? 1 : -1; Lg.a.rotation.set(0.35 * (1 - h) - 0.1 * h, 0, s * 0.18 * (1 - h)); Lg.b.rotation.set(-1.5 * (1 - h) - 0.15 * h + 0.05 * Math.sin(t * 9 + i) * (1 - h), 0, 0); });
      };

      // ---------- lines (thin cylinders updated per frame) ----------
      const cylG = new T.CylinderGeometry(1, 1, 1, 5, 1, true);
      const lineM = std({ color: 0xf4f4f4, roughness: 0.6 });
      const mkLines = (n, r) => { const a = []; for (let i = 0; i < n; i++) { const m = new T.Mesh(cylG, lineM); m.userData.r = r; scene.add(m); a.push(m); } return a; };
      const setLine = (m, a, b) => { const d = b.clone().sub(a); const L = d.length(); m.visible = L > 0.01; if (!m.visible) return; m.position.copy(a).add(b).multiplyScalar(0.5); m.quaternion.setFromUnitVectors(UP, d.multiplyScalar(1 / L)); m.scale.set(m.userData.r, L, m.userData.r); };
      const hide = (arr) => arr.forEach((m) => (m.visible = false));

      // ---------- l02: the small sheet ----------
      const SGx = 14, SGy = 10;
      const sheetG = new T.PlaneGeometry(1.3, 0.95, SGx, SGy); const sheetP0 = sheetG.attributes.position.array.slice();
      const sheet = new T.Mesh(sheetG, std({ color: 0xf2efe6, roughness: 0.8, side: T.DoubleSide })); sheet.rotation.x = -Math.PI / 2; JW.add(sheet);
      const sheetLines = mkLines(2, 0.008);

      // ---------- l03: the huge round canopy that tears ----------
      const NG = 16, RR = 2.6, GORE = [];
      const roundG = new T.Group(); JW.add(roundG);
      for (let k = 0; k < NG; k++) {
        const m = new T.Mesh(new T.SphereGeometry(RR, 4, 10, (k / NG) * Math.PI * 2, (Math.PI * 2) / NG, 0, Math.PI * 0.42), std({ color: k % 2 ? 0xffffff : 0xff7a1a, roughness: 0.7, side: T.DoubleSide }));
        const g = new T.Group(); g.add(m); roundG.add(g); const mid = (k + 0.5) / NG * Math.PI * 2;
        GORE.push({ g, dir: V(Math.sin(mid), 0.4 + rnd() * 0.5, Math.cos(mid)), spin: V(rnd() * 6 - 3, rnd() * 6 - 3, rnd() * 6 - 3), mid });
      }
      const roundLines = mkLines(NG, 0.006);
      const ROUND_H = 3.6; // canopy rim height above the jumper

      // ---------- l04: pack, pilot chute, bag, slider, ram-air canopy ----------
      const bundle = new T.Mesh(new T.BoxGeometry(0.6, 0.35, 0.9), std({ color: 0xf0c419, roughness: 0.7 })); scene.add(bundle);
      const pilot = new T.Mesh(new T.SphereGeometry(0.32, 16, 8, 0, Math.PI * 2, 0, Math.PI * 0.5), std({ color: 0xffd23f, roughness: 0.6, side: T.DoubleSide })); scene.add(pilot);
      const bridle = mkLines(1, 0.012);
      const bag = new T.Mesh(new T.BoxGeometry(0.3, 0.42, 0.18), std({ color: 0x2e3442, roughness: 0.7 })); scene.add(bag);
      const NC = 9, SPAN = 3.4, CH = 1.25, ARC = 0.55;
      const RA = new T.Group(); scene.add(RA);
      const CELL = [];
      const cellCols = [0xe8432e, 0xffd23f, 0x2b7de9];
      for (let i = 0; i < NC; i++) {
        const c = new T.Group(); RA.add(c);
        const cb = new T.Mesh(new T.BoxGeometry(SPAN / NC * 1.01, 0.28, CH), std({ color: cellCols[i % 3], roughness: 0.6 })); c.add(cb);
        const seam = new T.Mesh(new T.BoxGeometry(0.015, 0.29, CH * 1.002), std({ color: 0xf2f2f2, roughness: 0.6 })); seam.position.x = SPAN / NC / 2; c.add(seam);
        const mouth = new T.Mesh(new T.PlaneGeometry(SPAN / NC * 0.9, 0.22), new T.MeshBasicMaterial({ color: 0x14161c })); mouth.position.z = CH / 2 + 0.003; c.add(mouth);
        CELL.push(c);
      }
      const raLines = mkLines(NC * 2 + 2, 0.006);
      const slider = new T.Mesh(new T.PlaneGeometry(0.55, 0.45), std({ color: 0xfafafa, roughness: 0.7, side: T.DoubleSide })); slider.rotation.x = -Math.PI / 2; scene.add(slider);
      const sliderAnchor = new T.Object3D(); scene.add(sliderAnchor);
      // ram-air layout for an inflation 0..1 (local to RA; RA sits above the jumper)
      const layoutRA = (inf, t) => {
        const sw = 0.12 + 0.88 * eo(inf), th = 0.15 + 0.85 * inf;
        CELL.forEach((c, i) => {
          const u = (i - (NC - 1) / 2) / ((NC - 1) / 2); const ang = u * ARC * sw;
          const R = SPAN / (2 * ARC);
          c.position.set(Math.sin(ang) * R * sw, (Math.cos(ang) - 1) * R * 0.55 * sw + 0.04 * Math.sin(t * 7 + i) * (1 - inf), 0);
          c.rotation.z = -ang; c.scale.set(sw, th, 0.35 + 0.65 * inf);
        });
      };
      const cellBottom = (i, side) => { const c = CELL[i]; return c.localToWorld(V(side * SPAN / NC / 2 * 0.9, -0.14, 0.1)); };

      // ---------- timeline helpers ----------
      const hangAt = (t) => (t >= L4 ? eio(prog(t, tIn0 + 0.3, tIn1 - tIn0 - 0.1)) : 0);

      // ---------- camera (offsets from the jumper) ----------
      const CAM = [
        [0, V(2.0, 1.5, 3.6), V(0, 0.55, 0)],
        [2.0, V(-1.0, 1.6, 4.2), V(0, 0.45, 0)],
        [L2 - 1e-4, V(-2.2, 1.5, 4.0), V(0, 0.3, 0)],
        [L2, V(1.2, 1.4, 4.3), V(0, 0.5, 0)],
        [L3 - 1e-4, V(0.2, 1.2, 4.6), V(0, 0.5, 0)],
        [L3, V(1.5, 1.4, 6.2), V(0, 0.9, 0)],
        [tOpen3, V(2.0, 0.8, 14.5), V(0, 2.3, 0)],
        [tRip + 0.8, V(1.2, 0.4, 15.5), V(0, 2.4, 0)],
        [L4 - 1e-4, V(1.0, 0.4, 15.0), V(0, 2.2, 0)],
        [L4, V(1.8, 1.9, 3.0), V(0, 0.45, 0)],
        [tPilot - 0.1, V(2.6, 2.0, 6.0), V(0, 1.4, 0)],
        [tPulls + 0.5, V(4.5, 1.6, 11.5), V(0, 2.4, 0)],
        [tSlider + 0.2, V(5.5, 1.4, 11.0), V(0, 2.5, 0)],
        [tIn1, V(9.5, 0.2, 7.0), V(0, 2.6, 0)],
        [L5 - 1e-4, V(10.0, 0.0, 6.0), V(0, 2.6, 0)],
        [L5, V(34.0, 1.2, 10.3), V(0, 1.76, 5.28)],
        [END, V(34.2, 1.2, 9.3), V(0, 1.76, 5.28)],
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
        sheet: [() => sheet.localToWorld(V(0.4, 0.2, 0)), -170, -170],
        pilot: [() => pilot.position.clone().add(V(0, 0.15, 0)), 170, 120],
        slider: [() => slider.position.clone(), 170, 140],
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

      const spdEl = document.getElementById("v-spd");
      const P = V(0, 0, 0);
      const renderAt = (t) => {
        const y = yAt(t), v = vAt(t);
        JW.position.set(0, y, 0);
        const h = hangAt(t);
        // jolt: the body swings when a canopy grabs the air
        const jo = t >= tOpen3 && t < L4 ? Math.exp(-(t - tOpen3) * 3) * Math.sin((t - tOpen3) * 14) : 0;
        pose(t >= tOpen3 && t < tRip + 0.3 ? 0.55 + 0.25 * jo : h, t);
        JB.position.y = 0.12 * jo;
        JW.updateMatrixWorld(true);
        const sh = shoulder.map((s) => s.localToWorld(V(0, 0, 0)));
        const hands = ARM.map((A) => A.end.localToWorld(V(0, 0, 0)));
        // sheet
        const shOn = t >= tSheet - 0.2 && t < L3;
        sheet.visible = shOn;
        if (shOn) {
          const pp = sheetG.attributes.position.array;
          for (let i = 0; i < pp.length; i += 3) { const x = sheetP0[i], yy = sheetP0[i + 1]; const e = (x + 0.65) / 1.3; pp[i + 2] = (0.06 + 0.16 * e) * Math.sin(9 * x + 2.5 * yy + 22 * t) + 0.05 * Math.sin(17 * yy - 30 * t); }
          sheetG.attributes.position.needsUpdate = true; sheetG.computeVertexNormals();
          sheet.position.set(0.15, 0.75 + 0.03 * Math.sin(t * 13), 0);
          sheet.updateMatrixWorld();
          setLine(sheetLines[0], hands[0], sheet.localToWorld(V(-0.62, -0.45, 0))); setLine(sheetLines[1], hands[1], sheet.localToWorld(V(-0.62, 0.45, 0)));
        } else hide(sheetLines);
        // round canopy: bloom, strain, tear
        const rOn = t >= tOpen3 - 0.25 && t < L4;
        roundG.visible = rOn;
        if (rOn) {
          const bl = eo(prog(t, tOpen3 - 0.25, 0.35)), rip = Math.max(0, t - tRip);
          roundG.position.set(0, ROUND_H * (0.4 + 0.6 * bl) - RR * 0.55, 0);
          const strain = t < tRip ? 0.04 * Math.sin(t * 60) * prog(t, tJolt - 0.4, 0.4) : 0;
          roundG.scale.set(0.15 + 0.85 * bl + strain, 0.25 + 0.75 * bl, 0.15 + 0.85 * bl + strain);
          GORE.forEach((gr) => { if (rip <= 0) { gr.g.position.set(0, 0, 0); gr.g.rotation.set(0, 0, 0); return; } gr.g.position.copy(gr.dir).multiplyScalar(4 * rip).add(V(0, 6 * rip, 0)); gr.g.rotation.set(gr.spin.x * rip, gr.spin.y * rip, gr.spin.z * rip); });
          roundG.updateMatrixWorld(true);
          GORE.forEach((gr, k) => { const m = roundLines[k]; if (rip > 0.05) { m.visible = false; return; } const a = gr.mid; const rim = roundG.localToWorld(V(Math.sin(a) * RR * Math.sin(Math.PI * 0.42), RR * Math.cos(Math.PI * 0.42), Math.cos(a) * RR * Math.sin(Math.PI * 0.42))); setLine(m, sh[k % 2], rim); });
        } else hide(roundLines);
        // packing: a bundle shrinks into the container
        const pk = prog(t, tPack - 0.05, 0.6); bundle.visible = t >= L4 && pk < 1;
        if (bundle.visible) { const bp = backPt.localToWorld(V(0, 0, 0)); bundle.position.copy(bp).add(V(0, 1.2 * (1 - eio(pk)), 0)); bundle.scale.setScalar(Math.max(0.05, 1 - 0.8 * eio(pk))); bundle.rotation.y = 2 * pk; }
        // pilot chute, bag, lines, ram-air canopy
        const back = backPt.localToWorld(V(0, 0, 0));
        const pOn = t >= tPilot - 0.15 && t < L5 + 50;
        pilot.visible = bag.visible = RA.visible = slider.visible = false; hide(bridle); hide(raLines);
        if (t >= L4 && pOn) {
          const pl = eo(prog(t, tPilot - 0.15, 0.4)), pu = eio(prog(t, tPulls - 0.05, 0.6)), inf = eio(prog(t, tIn0, tIn1 - tIn0));
          const canTop = V(0.2 * (1 - h), y + 0.6 + 3.0 * pu, 0);
          RA.position.copy(canTop); RA.rotation.set(0, Math.PI / 2, 0); layoutRA(inf, t); RA.updateMatrixWorld(true);
          RA.visible = pu > 0.4; if (RA.visible) RA.scale.setScalar(0.25 + 0.75 * eo(prog(t, tPulls + 0.15, 0.5)));
          RA.updateMatrixWorld(true);
          pilot.visible = true; pilot.scale.setScalar(0.3 + 0.7 * pl);
          pilot.position.copy(pu > 0 ? canTop.clone().add(V(-0.5 - 0.6 * inf, 1.0 + 0.4 * pu, 0)) : back.clone().add(V(-1.4 * pl, 1.6 * pl, 0)));
          pilot.position.y += 0.05 * Math.sin(t * 11);
          const bagP = pu < 0.999 ? back.clone().lerp(canTop.clone().add(V(0, 0.1, 0)), pu) : canTop.clone();
          bag.visible = t >= tPulls - 0.1 && inf < 0.15; bag.position.copy(bagP);
          setLine(bridle[0], bag.visible ? bagP : RA.localToWorld(V(0, 0.2, 0)), pilot.position);
          if (RA.visible) {
            const sl = eio(prog(t, tSlider - 0.1, tIn1 - tSlider + 0.1));
            const top = RA.localToWorld(V(0, -0.12, 0)), mid = sh[0].clone().lerp(sh[1], 0.5);
            const sp = top.clone().lerp(mid, sl); slider.visible = true; slider.position.copy(sp); slider.scale.setScalar(0.6 + 0.4 * sl);
            const corners = [V(-0.27, 0, -0.22), V(0.27, 0, -0.22), V(-0.27, 0, 0.22), V(0.27, 0, 0.22)].map((c) => sp.clone().add(c.multiplyScalar(0.6 + 0.4 * sl)));
            let k = 0;
            for (let i = 0; i < NC + 1; i++) {
              const ci = Math.min(NC - 1, i), side = i === NC ? 1 : -1; const b = cellBottom(ci, side);
              const left = b.x < sp.x + 0.0001 ? 0 : 1; // jumper looks along -x? use side of the span (world z)
              const wz = b.z < sp.z ? 0 : 1;
              const c = corners[wz * 2 + (b.x < sp.x ? 0 : 1)];
              setLine(raLines[k++], b, c); setLine(raLines[k++], c, sh[1 - wz]);
            }
          }
        }
        // wind streaks (rush past when falling fast)
        const ws = clamp((v - 10) / 45, 0, 1);
        for (let i = 0; i < NWS; i++) { const u = WSU[i]; const a = (u.o + t * (0.4 + 2.2 * ws)) % 1; M4.compose(V(u.x, y - 3 + 7 * a, u.z), QI, ws > 0.02 ? S1 : S0); wstreak.setMatrixAt(i, M4); }
        wstreak.instanceMatrix.needsUpdate = true; wsM.opacity = 0.45 * ws;
        spdEl.textContent = String(Math.round(v * 3.6));
        // camera follows the jumper
        const [co, cl] = camAt(t);
        const shake = 0.04 * ws * Math.sin(t * 37) + (t >= tOpen3 && t < tOpen3 + 0.6 ? 0.15 * Math.exp(-(t - tOpen3) * 6) * Math.sin((t - tOpen3) * 50) : 0);
        camera.position.set(co.x + shake, y + co.y + shake * 0.7, co.z); camera.lookAt(cl.x, y + cl.y, cl.z); camera.updateMatrixWorld();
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
      show("sheet", tSheet + 0.25, L3 - 0.1);
      pill("#v-p0", tBarely, L3 - 0.05);
      pill("#v-p1", tRips + 0.05, L4 - 0.05);
      show("pilot", tPilot, tSlider - 0.1);
      show("slider", tSlider + 0.05, tSlowly + 0.5);
      pill("#v-p2", tTen - 0.05, L5 - 0.3);
      pop("#v-title", W("l05", "parachute") - 0.15);
      fade("#v-pat", W("l05", "parachute") + 0.4);
      pop("#v-daily", W("l05", "parachute") + 0.75);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("parachute", body, ["v-bg", "v-lbls"], js)
print("ok")
