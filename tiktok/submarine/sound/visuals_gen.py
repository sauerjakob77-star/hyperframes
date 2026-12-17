from common import write

PILL = "background: rgba(10, 12, 20, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("solid", "SOLID STEEL", "#dfe6f0"), ("hollow", "HOLLOW", "#ffffff"), ("tank", "BALLAST TANK", "#6fd3ff"),
    ("vent", "VENT OPEN", "#ffd23f"), ("air", "COMPRESSED AIR", "#ffd23f"),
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
    <div id="v-bg" class="beat" style="background: linear-gradient(180deg, #2a86b8 0%, #0f4c74 40%, #062841 75%, #031524 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
    <div id="v-hud" class="center mono" style="top: 1580px; font-size: 60px; color: #ffffff; opacity: 0"><span style="{PILL}">DEPTH <span id="v-spd" class="yellow">0</span> m</span></div>
{pill(0, "✗ sinks like a stone", "red", 58)}{pill(1, "✗ floats, but can't dive", "red", 56)}{pill(2, "💧 water in → it dives", "", 56)}{pill(3, "💨 air in → it rises", "", 56)}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">SUBMARINE</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #c9cfdc; opacity: 0"><span style="{PILL}">Virginia class: ~7,800 t submerged</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
    <div id="v-hook"><div style="font-size: 132px; color: #ffffff; white-space: nowrap">7,800 TONS</div><div style="font-size: 88px; color: #ffce3d; margin-top: 10px; white-space: nowrap">FLOAT &amp; DIVE?</div></div>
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

      // ---------- underwater world ----------
      camera.far = 600; camera.updateProjectionMatrix();
      renderer.localClippingEnabled = true;
      scene.fog = new T.FogExp2(0x0e4f74, 0.035);
      sun.position.set(2, 10, 5); sun.intensity = 2.8; sun.color.set(0xe8f6ff);
      hemi.color.set(0x9fd8ff); hemi.groundColor.set(0x06121e); hemi.intensity = 1.1;
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      const tSolid = W("l02", "solid"), tSinks = W("l02", "sinks"), tStone = W("l02", "stone");
      const tHollow = W("l03", "hollow"), tCant = W("l03", "can't");
      const tTanks = W("l04", "tanks"), tOpen = W("l04", "Open"), tWater = W("l04", "water"), tDives = W("l04", "dives"), tBlow = W("l04", "Blow"), tComp = W("l04", "compressed"), tPushed = W("l04", "pushed"), tRises = W("l04", "rises");
      const SB = -20, RH = 0.9;

      // ---------- submarine motion ----------
      const fillAt = (t, d) => { if (t < L4) return 0; const fi = eio(prog(t, tWater - 0.35 + d, 1.9)), fo = eio(prog(t, tComp + 0.2 + d, 1.9)); return fi * (1 - 0.94 * fo); };
      const y2 = (t) => Math.max(SB + RH + 0.05, -0.6 - 0.8 * (t - L2) - 8 * Math.pow(Math.max(0, t - (tSinks - 0.5)), 2));
      let tImp = L3; for (let t = L2; t < L3; t += 0.005) if (y2(t) <= SB + RH + 0.05) { tImp = t; break; }
      const tDv0 = tDives - 0.25, tRu0 = tPushed - 0.55;
      const subState = (t) => {
        if (t < L2) return [3.0 * t, Math.min(-0.4, -1.6 - 1.6 * t), -0.14];
        const x = 3.0 * L2 + 0.25 * (Math.min(t, L5) - L2) + 1.4 * Math.max(0, t - L5);
        if (t < L3) return [x, y2(t), -0.1 * prog(t, tSinks - 0.5, 0.6)];
        if (t < L4) {
          const a = t - L3, dip = Math.sin(Math.PI * prog(t, tCant - 0.1, 0.9));
          return [x, -0.45 + 0.6 * Math.exp(-3 * a) * Math.cos(6 * a) + 0.03 * Math.sin(t * 3) - 0.32 * dip, -0.11 * dip];
        }
        if (t < L5) {
          const f = fillAt(t, 0), dv = eio(prog(t, tDv0, 1.4)), ru = eio(prog(t, tRu0, L5 - tRu0));
          return [x, -0.45 - 0.45 * Math.min(1, f) * (1 - dv) + 0.03 * Math.sin(t * 3) * (1 - dv) - 6.55 * dv + 4.4 * ru, -0.12 * Math.sin(Math.PI * dv) + 0.12 * Math.sin(Math.PI * ru)];
        }
        return [x, -2.6, 0];
      };

      // ---------- clipping (cutaway + water level in each tank) ----------
      const CUT = new T.Plane(V(0, 0, -1), 1000);
      const LVF = new T.Plane(V(0, -1, 0), -100), LVA = new T.Plane(V(0, -1, 0), -100);

      // ---------- the submarine ----------
      const SUB = new T.Group(); scene.add(SUB);
      const rAt = (x) => (x > 2.6 ? RH * Math.sqrt(Math.max(0, 1 - ((x - 2.6) / 0.9) ** 2)) : x < -1.6 ? Math.max(0.1, RH * Math.pow(Math.max(0, 1 - ((-1.6 - x) / 1.9) ** 2), 0.7)) : RH);
      const prof = [new T.Vector2(0, -3.5)]; for (let i = 0; i <= 80; i++) { const x = -3.5 + (7 * i) / 80; prof.push(new T.Vector2(rAt(x), x)); } prof.push(new T.Vector2(0, 3.5));
      const hullG = new T.LatheGeometry(prof, 48); hullG.rotateZ(-Math.PI / 2);
      const hullM = std({ color: 0x2a3038, metalness: 0.55, roughness: 0.42, clippingPlanes: [CUT] });
      SUB.add(new T.Mesh(hullG, hullM));
      const innerG = new T.LatheGeometry(prof.map((p) => new T.Vector2(p.x * 0.95, p.y * 0.985)), 48); innerG.rotateZ(-Math.PI / 2);
      const inner = new T.Mesh(innerG, std({ color: 0x8e99a5, roughness: 0.75, metalness: 0.15, side: T.BackSide, clippingPlanes: [CUT] })); SUB.add(inner);
      const darkM = std({ color: 0x252a31, metalness: 0.5, roughness: 0.45, side: T.DoubleSide, clippingPlanes: [CUT] });
      box(1.25, 0.8, 0.34, darkM, 1.0, RH + 0.32, 0, SUB);
      box(0.5, 0.04, 1.1, darkM, 1.05, RH + 0.45, 0, SUB);
      box(0.55, 1.3, 0.04, darkM, -3.05, 0, 0, SUB); box(0.55, 0.04, 1.3, darkM, -3.05, 0, 0, SUB);
      const prop = new T.Group(); prop.position.x = -3.55; SUB.add(prop);
      for (let i = 0; i < 7; i++) { const b = new T.Mesh(new T.BoxGeometry(0.03, 0.34, 0.11), std({ color: 0xb08a3a, metalness: 0.8, roughness: 0.3 })); b.position.y = 0.17; const g = new T.Group(); g.rotation.x = (i / 7) * Math.PI * 2; b.rotation.y = 0.5; g.add(b); prop.add(g); }
      // solid-steel face (l02)
      const capSh = new T.Shape(); prof.forEach((p, i) => (i ? capSh.lineTo(p.y, p.x) : capSh.moveTo(p.y, p.x))); for (let i = prof.length - 1; i >= 0; i--) capSh.lineTo(prof[i].y, -prof[i].x);
      const steelTex = canvasTex(256, 256, (g, w) => { g.fillStyle = "#8d96a1"; g.fillRect(0, 0, w, w); for (let i = 0; i < 400; i++) { g.strokeStyle = "rgba(255,255,255," + (0.05 + rnd() * 0.1) + ")"; const y = rnd() * w; g.beginPath(); g.moveTo(0, y); g.lineTo(w, y + (rnd() - 0.5) * 6); g.stroke(); } });
      const capM = std({ color: 0xffffff, map: steelTex, metalness: 0.6, roughness: 0.35, side: T.DoubleSide });
      const cap = new T.Group(); SUB.add(cap);
      const capMesh = new T.Mesh(new T.ShapeGeometry(capSh), capM); capMesh.position.z = 0.003; cap.add(capMesh);
      box(1.25, 0.8, 0.006, capM, 1.0, RH + 0.32, 0.003, cap);
      // interior (l04): deck, air flasks, pipes
      const INT = new T.Group(); SUB.add(INT);
      box(2.5, 0.05, 1.5, std({ color: 0x58626e, roughness: 0.8 }), 0, -0.68, -0.05, INT);
      const flaskM = std({ color: 0x4fae5c, metalness: 0.4, roughness: 0.35, emissive: 0xffd23f, emissiveIntensity: 0 });
      const flaskG = new T.CapsuleGeometry(0.12, 1.3, 6, 14); flaskG.rotateZ(-Math.PI / 2);
      const FL = [[0, -0.52, -0.2], [0, -0.52, -0.5], [0, -0.28, -0.35]].map(([x, y, z]) => { const m = new T.Mesh(flaskG, flaskM); m.position.set(x, y, z); INT.add(m); return m; });
      const pipeM = std({ color: 0xffd23f, metalness: 0.5, roughness: 0.4, emissive: 0xffa000, emissiveIntensity: 0.2 });
      const PIPES = [
        new T.CatmullRomCurve3([V(0.75, -0.4, -0.25), V(1.05, -0.2, -0.25), V(1.15, 0.45, -0.25), V(1.45, 0.62, -0.25), V(1.95, 0.6, -0.25)]),
        new T.CatmullRomCurve3([V(-0.75, -0.4, -0.25), V(-1.0, -0.2, -0.25), V(-1.1, 0.42, -0.25), V(-1.4, 0.58, -0.25), V(-1.85, 0.52, -0.25)]),
      ];
      PIPES.forEach((c) => INT.add(new T.Mesh(new T.TubeGeometry(c, 40, 0.035, 8, false), pipeM)));
      // ballast tanks
      const TK = [{ x: 2.15, r: 0.66, l: 0.7, lv: LVF, d: 0 }, { x: -2.0, r: 0.6, l: 0.5, lv: LVA, d: 0.15 }];
      TK.forEach((k) => {
        k.g = new T.Group(); k.g.position.x = k.x; SUB.add(k.g);
        const sg = new T.CapsuleGeometry(k.r, k.l, 10, 28); sg.rotateZ(-Math.PI / 2);
        k.g.add(new T.Mesh(sg, std({ color: 0xb9c4cc, metalness: 0.2, roughness: 0.6, side: T.BackSide, clippingPlanes: [CUT] })));
        const rim = new T.Mesh(new T.TorusGeometry(1, 0.025, 6, 40), std({ color: 0x6fd3ff, emissive: 0x1d6f9a, emissiveIntensity: 0.6 }));
        const wg = new T.CapsuleGeometry(k.r * 0.95, k.l, 10, 28); wg.rotateZ(-Math.PI / 2);
        k.wm = std({ color: 0x2a9cf0, emissive: 0x0b4f86, emissiveIntensity: 0.7, roughness: 0.15, transparent: true, opacity: 0.9, side: T.DoubleSide, clippingPlanes: [CUT, k.lv] });
        k.water = new T.Mesh(wg, k.wm); k.g.add(k.water);
        // outline of the cut edge (stadium shape)
        const ol = new T.Shape(); const hl = k.l / 2, r = k.r;
        ol.moveTo(-hl, -r); ol.lineTo(hl, -r); ol.absarc(hl, 0, r, -Math.PI / 2, Math.PI / 2, false); ol.lineTo(-hl, r); ol.absarc(-hl, 0, r, Math.PI / 2, (3 * Math.PI) / 2, false);
        const olPts = ol.getPoints(40).map((p) => V(p.x, p.y, 0.004));
        k.g.add(new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(olPts, true), 120, 0.03, 6, true), std({ color: 0x6fd3ff, emissive: 0x2a8fd6, emissiveIntensity: 0.8 })));
        // vent flap on top and flood port below
        const yt = rAt(k.x);
        k.vent = new T.Group(); k.vent.position.set(k.x - 0.15, yt + 0.01, 0); SUB.add(k.vent);
        const vf = new T.Mesh(new T.BoxGeometry(0.3, 0.05, 0.22), std({ color: 0xffc83d, metalness: 0.4, roughness: 0.4 })); vf.position.x = 0.15; k.vent.add(vf);
        box(0.55, 0.07, 0.3, new T.MeshBasicMaterial({ color: 0x05080c }), k.x, -rAt(k.x) + 0.01, 0, SUB);
      });

      // ---------- sea: surface, rays, seabed, snow, fish ----------
      const surfTex = canvasTex(256, 256, (g, w) => { g.fillStyle = "#3d9cc8"; g.fillRect(0, 0, w, w); g.lineWidth = 3; for (let i = 0; i < 70; i++) { g.strokeStyle = "rgba(220,250,255," + (0.25 + rnd() * 0.45) + ")"; g.beginPath(); const x = rnd() * w, y = rnd() * w; g.moveTo(x, y); g.bezierCurveTo(x + 30 * rnd(), y + 40 * (rnd() - 0.5), x + 60 * rnd(), y + 40 * (rnd() - 0.5), x + 70 * (rnd() - 0.3), y + 50 * (rnd() - 0.5)); g.stroke(); } });
      surfTex.wrapS = surfTex.wrapT = T.RepeatWrapping; surfTex.repeat.set(70, 70);
      const surf = new T.Mesh(new T.PlaneGeometry(700, 700), new T.MeshBasicMaterial({ map: surfTex, transparent: true, opacity: 0.62, side: T.DoubleSide, depthWrite: false })); surf.rotation.x = -Math.PI / 2; scene.add(surf);
      const rayTex = canvasTex(64, 256, (g, w, h) => { const gv = g.createLinearGradient(0, 0, 0, h); gv.addColorStop(0, "rgba(200,240,255,1)"); gv.addColorStop(1, "rgba(200,240,255,0)"); g.fillStyle = gv; g.fillRect(0, 0, w, h); g.globalCompositeOperation = "destination-in"; const gh = g.createLinearGradient(0, 0, w, 0); gh.addColorStop(0, "rgba(0,0,0,0)"); gh.addColorStop(0.5, "rgba(0,0,0,1)"); gh.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gh; g.fillRect(0, 0, w, h); });
      const RAYS = [];
      for (let i = 0; i < 70; i++) {
        const m = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map: rayTex, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide }));
        const w = 0.8 + rnd() * 2.4, h = 22 + rnd() * 10; m.scale.set(w, h, 1);
        const g = new T.Group(); g.position.set(-15 + rnd() * 110, 0, -22 + rnd() * 26); g.rotation.set(0, rnd() * Math.PI, 0); const gt = new T.Group(); gt.rotation.z = 0.22; g.add(gt); m.position.y = -h / 2; gt.add(m); scene.add(g);
        RAYS.push({ m, o: 0.08 + rnd() * 0.14, ph: rnd() * 6, f: 0.6 + rnd() });
      }
      const sandTex = canvasTex(256, 256, (g, w) => { g.fillStyle = "#b9a679"; g.fillRect(0, 0, w, w); for (let i = 0; i < 3000; i++) { g.fillStyle = "rgba(" + (rnd() < 0.5 ? "90,80,60" : "235,225,190") + "," + rnd() * 0.25 + ")"; g.fillRect(rnd() * w, rnd() * w, 2, 2); } });
      sandTex.wrapS = sandTex.wrapT = T.RepeatWrapping; sandTex.repeat.set(60, 60);
      const bed = new T.Mesh(new T.PlaneGeometry(500, 500), std({ map: sandTex, roughness: 1 })); bed.rotation.x = -Math.PI / 2; bed.position.y = SB; scene.add(bed);
      const rockM = std({ color: 0x5b6168, roughness: 0.9 });
      for (let i = 0; i < 60; i++) { const r = new T.Mesh(new T.DodecahedronGeometry(0.3 + rnd() * 1.2, 0), rockM); r.position.set(-10 + rnd() * 100, SB + 0.1, -20 + rnd() * 21); r.scale.y = 0.5 + rnd() * 0.5; r.rotation.set(rnd() * 3, rnd() * 3, 0); scene.add(r); }
      const WEED = [];
      const weedM = std({ color: 0x3f8a4a, roughness: 0.8 });
      for (let i = 0; i < 90; i++) { const h = 1 + rnd() * 2.5; const m = new T.Mesh(new T.ConeGeometry(0.08, h, 5), weedM); m.geometry.translate(0, h / 2, 0); m.position.set(-5 + rnd() * 90, SB, -16 + rnd() * 15); scene.add(m); WEED.push({ m, ph: rnd() * 6 }); }
      const dotTex = radial([[0, "rgba(255,255,255,1)"], [0.4, "rgba(230,245,255,0.6)"], [1, "rgba(220,240,255,0)"]]);
      const NSN = 1600, snowP = new Float32Array(NSN * 3), snowB = [];
      for (let i = 0; i < NSN; i++) snowB.push([rnd() * 24, rnd() * 24, rnd() * 24, 0.03 + rnd() * 0.08]);
      const snowG = new T.BufferGeometry(); snowG.setAttribute("position", new T.BufferAttribute(snowP, 3));
      const snow = new T.Points(snowG, new T.PointsMaterial({ map: dotTex, size: 0.07, transparent: true, opacity: 0.55, depthWrite: false, color: 0xcfe8ff })); snow.frustumCulled = false; scene.add(snow);
      const fishG = new T.ConeGeometry(0.09, 0.34, 6); fishG.rotateZ(-Math.PI / 2); fishG.scale(1, 1, 0.45);
      const NF = 44, fish = new T.InstancedMesh(fishG, std({ color: 0xa9c2d4, metalness: 0.7, roughness: 0.3 }), NF); fish.instanceMatrix.setUsage(T.DynamicDrawUsage); scene.add(fish);
      const FU = []; for (let i = 0; i < NF; i++) FU.push({ o: rnd(), y: -2.5 - rnd() * 4, z: -7 - rnd() * 5, sp: 1.6 + rnd() * 0.5, ph: rnd() * 6 });
      const M4 = new T.Matrix4(), QI = new T.Quaternion(), EU = new T.Euler();

      // ---------- particles (deterministic: each has a birth time) ----------
      const bubTex = canvasTex(64, 64, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); gr.addColorStop(0, "rgba(200,240,255,0.12)"); gr.addColorStop(0.68, "rgba(210,240,255,0.3)"); gr.addColorStop(0.88, "rgba(240,252,255,0.95)"); gr.addColorStop(1, "rgba(240,250,255,0)"); g.fillStyle = gr; g.fillRect(0, 0, w, w); g.fillStyle = "rgba(255,255,255,0.95)"; g.beginPath(); g.arc(w * 0.36, w * 0.34, w * 0.09, 0, Math.PI * 2); g.fill(); });
      const TMP = new T.Object3D();
      const subWorld = (t, lp) => { const [x, y, p] = subState(t); TMP.position.set(x, y, 0); TMP.rotation.set(0, 0, p); TMP.updateMatrixWorld(true); return TMP.localToWorld(lp.clone()); };
      const PARTS = [];
      const addP = (o) => { o.spr = sprite(o.tex, o.add, scene); if (o.col) o.spr.material.color.set(o.col); PARTS.push(o); };
      const emit = (t0, t1, rate, fn) => { for (let b = t0; b < t1; b += 1 / rate) addP(fn(b)); };
      const bub = (b, lp, life, s, up) => ({ k: "w", b, life, o: subWorld(b, lp), v: V((rnd() - 0.5) * 0.4, up * (0.8 + rnd() * 0.6), (rnd() - 0.5) * 0.4), s0: s * (0.6 + rnd() * 0.8), s1: s * (1.2 + rnd()), op: 0.95, tex: bubTex, add: false, wob: 0.06 + rnd() * 0.08, ph: rnd() * 6, cap: true });
      // l01: bubble trails from both vents and the propeller (start before 0 so the trail is already there)
      [V(2.1, RH, 0.2), V(-2.0, 0.85, 0.2), V(-3.5, 0, 0)].forEach((lp, i) => emit(-2.2, L2, i === 2 ? 28 : 24, (b) => bub(b, lp.clone().add(V((rnd() - 0.5) * 0.3, 0, (rnd() - 0.5) * 0.3)), 2.4, i === 2 ? 0.12 : 0.15, 1.1)));
      // l02: air escaping while it sinks
      emit(L2 + 0.4, tImp + 0.2, 30, (b) => bub(b, V(-3 + rnd() * 6, RH * 0.9, (rnd() - 0.5) * 0.8), 1.6, 0.12, 1.7));
      // l03: splash bubbles when it is dropped in
      emit(L3, L3 + 0.7, 50, (b) => bub(b, V(-3 + rnd() * 6, -RH, (rnd() - 0.2) * 0.9), 1.3, 0.1, 1.3));
      // l04: spray from the open vents (above the surface)
      TK.forEach((k) => emit(tOpen + 0.05 + k.d, tWater + 0.9, 26, (b) => ({ k: "w", b, life: 0.9, o: subWorld(b, V(k.x, rAt(k.x) + 0.05, 0.1)), v: V((rnd() - 0.5) * 0.8, 2.2 + rnd() * 1.4, (rnd() - 0.5) * 0.8), s0: 0.25, s1: 0.9 + rnd() * 0.5, op: 0.8, tex: mistTex, add: false, wob: 0, ph: 0, cap: false })));
      // l04: water rushing in through the flood ports (local to the moving sub)
      TK.forEach((k) => emit(tWater - 0.35 + k.d, tDives + 0.3, 34, (b) => ({ k: "l", b, life: 0.55, o: V(k.x + (rnd() - 0.5) * 0.9, -RH - 0.9 - rnd() * 0.5, 0.15 + rnd() * 0.3), e: V(k.x + (rnd() - 0.5) * 0.3, -RH + 0.15, 0.1), s0: 0.16, s1: 0.3, op: 0.75, tex: mistTex, add: true, col: 0x8fdcff })));
      // l04: water pushed out by the air
      TK.forEach((k) => emit(tComp + 0.25 + k.d, tPushed + 0.6, 34, (b) => ({ k: "l", b, life: 0.6, o: V(k.x + (rnd() - 0.5) * 0.3, -RH + 0.1, 0.12), e: V(k.x + (rnd() - 0.5) * 1.4, -RH - 1.2 - rnd() * 0.6, 0.2 + rnd() * 0.3), s0: 0.2, s1: 0.45, op: 0.75, tex: mistTex, add: true, col: 0x8fdcff })));
      // propeller trail while diving and rising, and at the end
      emit(tDv0, END, 18, (b) => bub(b, V(-3.5, (rnd() - 0.5) * 0.2, (rnd() - 0.5) * 0.2), 2.0, 0.1, 0.9));
      // sand cloud at the impact
      const impP = subWorld(tImp, V(0, -RH, 0));
      for (let i = 0; i < 30; i++) addP({ k: "w", b: tImp + rnd() * 0.08, life: 2.2, o: impP.clone().add(V((rnd() - 0.5) * 5, 0.2, (rnd() - 0.5) * 2)), v: V((rnd() - 0.5) * 3, 0.5 + rnd() * 0.9, (rnd() - 0.5) * 1.5), s0: 0.8, s1: 3.2 + rnd() * 1.5, op: 0.85, tex: smokeTex, add: false, col: 0xd8c49a, wob: 0, ph: 0, cap: false });
      // air bubbles inside the tanks while blowing
      const TB = [];
      TK.forEach((k) => { for (let i = 0; i < 36; i++) { const s = sprite(bubTex, false, SUB); TB.push({ k, s, x: k.x + (rnd() - 0.5) * (k.l + k.r), z: -0.05 - rnd() * 0.45, u: rnd(), sz: 0.06 + rnd() * 0.08, ph: rnd() * 6 }); } });
      // air pulses along the pipes
      const PP = []; PIPES.forEach((c) => { for (let i = 0; i < 6; i++) PP.push({ c, u: i / 6, s: sprite(glowTex, true, SUB) }); });

      // ---------- camera (offsets from the sub) ----------
      const CAM = [
        [0, V(6.0, -3.0, 12.5), V(0.4, 1.6, 0)],
        [2.5, V(-1.5, -2.2, 13.0), V(0.6, 0.5, 0)],
        [L2 - 1e-4, V(-4.0, -6.0, 16.0), V(0.5, 1.8, 0)],
        [L2, V(0.6, 0.6, 17.0), V(0.2, -0.6, 0)],
        [L3 - 1e-4, V(1.2, 2.0, 17.5), V(0.2, -1.0, 0)],
        [L3, V(1.6, -1.0, 17.5), V(0.1, 0.1, 0)],
        [L4 - 1e-4, V(-0.6, -1.1, 17.0), V(0.1, 0.1, 0)],
        [L4, V(0.6, -0.8, 17.5), V(0.1, 0.0, 0)],
        [tOpen - 0.3, V(1.8, -0.6, 12.0), V(1.0, 0.2, 0)],
        [tWater + 0.6, V(0.4, -0.5, 17.0), V(0.1, 0.0, 0)],
        [tDives + 0.9, V(-0.6, -0.2, 17.5), V(0.0, 0.0, 0)],
        [tBlow + 0.5, V(0.0, 0.2, 16.5), V(0.0, -0.1, 0)],
        [L5 - 1e-4, V(1.6, -0.8, 17.5), V(0.0, 0.2, 0)],
        [L5, V(10.5, -0.3, 19.0), V(0.9, 0.85, 0)],
        [END, V(9.8, -0.3, 19.6), V(0.9, 0.85, 0)],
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
        solid: [() => SUB.localToWorld(V(-0.6, 0.1, 0)), 170, -260],
        hollow: [() => SUB.localToWorld(V(-0.4, -0.2, -0.6)), -160, -270],
        tank: [() => SUB.localToWorld(V(2.15, 0.2, -0.2)), -150, -280],
        vent: [() => SUB.localToWorld(V(2.15, rAt(2.15) + 0.1, 0)), -170, -250],
        air: [() => SUB.localToWorld(V(-0.2, -0.45, -0.3)), -120, 250],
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
      const renderAt = (t) => {
        const [sx, sy, sp] = subState(t);
        SUB.position.set(sx, sy, 0); SUB.rotation.set(0, 0, sp);
        const cutOn = t >= L2 && t < L5;
        CUT.constant = cutOn ? 0 : 1000;
        cap.visible = t >= L2 && t < L3;
        inner.visible = cutOn;
        INT.visible = t >= L4 && t < L5;
        const tk = t >= L4 && t < L5 ? eo(prog(t, tTanks - 0.15, 0.5)) : 0;
        prop.rotation.x = t * (t < L2 ? 14 : t < L3 ? 2 : t < L4 ? 1 : 7);
        SUB.updateMatrixWorld(true);
        TK.forEach((k) => {
          k.g.visible = tk > 0.01; k.g.scale.setScalar(Math.max(0.01, tk));
          const f = fillAt(t, k.d), c = k.g.localToWorld(V(0, 0, 0));
          k.lv.constant = f > 0.002 ? c.y - k.r * 0.95 + 2 * k.r * 0.95 * Math.min(1, f) + 0.02 * Math.sin(t * 9 + k.x) * (f < 0.98 ? 1 : 0) : -1000;
          const vo = eo(prog(t, tOpen + k.d * 0.5, 0.3)) * (1 - eo(prog(t, tDives + 0.3, 0.3)));
          k.vent.visible = t >= L4 && t < L5; k.vent.rotation.z = 1.2 * vo;
          k.f = f;
        });
        // air: flasks glow, pulses run through the pipes, bubbles fill the tanks
        const blow = t >= L4 ? prog(t, tBlow, 0.3) * (1 - prog(t, tPushed + 0.5, 0.5)) : 0;
        flaskM.emissiveIntensity = 0.55 * blow * (0.75 + 0.25 * Math.sin(t * 18));
        pipeM.emissiveIntensity = 0.2 + 1.2 * blow;
        PP.forEach((p) => { p.s.visible = blow > 0.01; if (!p.s.visible) return; const u = (p.u + t * 1.4) % 1; p.s.position.copy(p.c.getPoint(u)); p.s.scale.setScalar(0.32); p.s.material.opacity = blow; p.s.material.color.set(0xffe27a); });
        TB.forEach((b) => {
          const k = b.k; const ac = blow * prog(t, tComp, 0.3);
          if (ac < 0.01 || !k.g.visible) { b.s.visible = false; return; }
          const yl = -k.r * 0.95 + 2 * k.r * 0.95 * Math.min(1, k.f);
          const y = -k.r + ((b.u + t * 0.7) % 1) * 2 * k.r;
          const dx = Math.max(0, Math.abs(b.x - k.x) - k.l / 2), inside = dx * dx + y * y + b.z * b.z < (k.r * 0.9) ** 2;
          b.s.visible = inside && y > yl + 0.04; if (!b.s.visible) return;
          b.s.position.set(b.x + 0.03 * Math.sin(t * 8 + b.ph), y, b.z); b.s.scale.setScalar(b.sz * 1.4); b.s.material.opacity = ac * 0.95;
        });
        // particles
        for (const p of PARTS) {
          const a = t - p.b;
          if (a < 0 || a >= p.life) { p.spr.visible = false; continue; }
          const u = a / p.life; let pos;
          if (p.k === "w") { pos = p.o.clone().addScaledVector(p.v, a); pos.x += p.wob * Math.sin(a * 7 + p.ph); if (p.cap && pos.y > -0.08) { p.spr.visible = false; continue; } }
          else pos = SUB.localToWorld(p.o.clone().lerp(p.e, u));
          p.spr.visible = true; p.spr.position.copy(pos);
          const s = p.s0 + (p.s1 - p.s0) * u; p.spr.scale.set(s, s, 1);
          p.spr.material.opacity = p.op * Math.min(1, u * 8) * (1 - u * u);
        }
        // camera follows the sub
        const [co, cl] = camAt(t);
        const sh = t >= tImp && t < tImp + 0.7 ? 0.25 * Math.exp(-(t - tImp) * 6) * Math.sin((t - tImp) * 55) : 0;
        const cx = sx + co.x, cy = Math.min(-0.2, sy + co.y + sh), cz = co.z;
        camera.position.set(cx + sh * 0.6, cy, cz); camera.lookAt(sx + cl.x, sy + cl.y, cl.z); camera.updateMatrixWorld();
        // sea life
        surfTex.offset.set(t * 0.03, t * 0.02);
        RAYS.forEach((r) => (r.m.material.opacity = r.o * (0.6 + 0.4 * Math.sin(t * r.f + r.ph))));
        WEED.forEach((w) => (w.m.rotation.z = 0.15 * Math.sin(t * 1.3 + w.ph)));
        for (let i = 0; i < NSN; i++) { const b = snowB[i]; const wrap = (v, c) => ((((v - c + 12) % 24) + 24) % 24) + c - 12; snowP[i * 3] = wrap(b[0] + 0.1 * t, cx); snowP[i * 3 + 1] = wrap(b[1] - b[3] * t, cy); snowP[i * 3 + 2] = wrap(b[2], cz - 8); }
        snowG.attributes.position.needsUpdate = true;
        for (let i = 0; i < NF; i++) { const f = FU[i]; const x = cx + ((((f.o * 50 + t * f.sp) % 50) + 50) % 50) - 25; EU.set(0, 0.25 * Math.sin(t * 9 + f.ph), 0); QI.setFromEuler(EU); M4.compose(V(x, f.y + 0.2 * Math.sin(t + f.ph) + Math.min(0, sy + 3), f.z), QI, V(1, 1, 1)); fish.setMatrixAt(i, M4); }
        fish.instanceMatrix.needsUpdate = true;
        spdEl.textContent = String(Math.max(0, Math.round((-sy - 0.45) * 16)));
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
      show("solid", tSolid, L3 - 0.1);
      pill("#v-p0", tStone - 0.1, L3 - 0.05);
      show("hollow", tHollow + 0.05, L4 - 0.1);
      pill("#v-p1", tCant - 0.05, L4 - 0.05);
      show("tank", tTanks + 0.1, tOpen - 0.1);
      show("vent", tOpen + 0.05, tWater + 0.4);
      pill("#v-p2", tDives - 0.1, tBlow - 0.1);
      show("air", tComp, tPushed + 0.4);
      pill("#v-p3", tRises - 0.1, L5 - 0.3);
      pop("#v-title", W("l05", "submarine") - 0.15);
      fade("#v-pat", W("l05", "submarine") + 0.4);
      pop("#v-daily", W("l05", "submarine") + 0.75);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("submarine", body, ["v-bg", "v-lbls"], js)
print("ok")
