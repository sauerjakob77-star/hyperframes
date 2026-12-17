from common import write

PILL = "background: rgba(10, 12, 20, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("q", "THIS?", "#ffd23f"), ("vx", "WINGTIP WHIRL", "#6fd3ff"), ("drag", "DRAG", "#ff5a4f"),
    ("long", "LONGER WING", "#ffffff"), ("gate", "GATE LIMIT", "#ff5a4f"), ("wl", "BENT UP", "#ffd23f"),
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
    <div id="v-bg" class="beat" style="background: linear-gradient(180deg, #2f6fc0 0%, #5e9ee0 40%, #a9d0f2 75%, #dceefb 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
        <div id="v-hud" class="center mono" style="top: 1580px; font-size: 50px; color: #ffffff; opacity: 0"><span style="{PILL}">FUEL <span style="display: inline-block; width: 320px; height: 30px; background: rgba(255, 255, 255, 0.16); border-radius: 8px; vertical-align: middle; overflow: hidden"><span id="v-spd" style="display: block; height: 100%; width: 0; background: #ffd23f"></span></span></span></div>
{pill(0, "⚠ up to 40% of cruise drag", "red", 54)}{pill(1, "✗ too wide for the gate", "red", 54)}{pill(2, "✓ about 5% less fuel", "", 56)}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">WINGLET</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #c9cfdc; opacity: 0"><span style="{PILL}">airliners: ~4–6% less fuel</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
    <div id="v-hook"><div style="font-size: 112px; color: #ffffff; white-space: nowrap">WHY BENT UP?</div><div style="font-size: 88px; color: #ffce3d; margin-top: 10px; white-space: nowrap">THE WINGTIPS</div></div>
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

      // ---------- high above the clouds ----------
      camera.far = 900; camera.updateProjectionMatrix();
      scene.fog = new T.Fog(0xcfe4f6, 80, 420);
      sun.position.set(-6, 12, 6); sun.intensity = 2.8;
      hemi.color.set(0xe2f0ff); hemi.groundColor.set(0x6b7f99); hemi.intensity = 1.1;
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      const tEvery = W("l02", "every"), tWhirl = W("l02", "whirl"), tDrags = W("l02", "drags"), tBurns = W("l02", "burns");
      const tLonger = W("l03", "longer"), tWeaker = W("l03", "weaker"), tBut = W("l03", "but"), tGate = W("l03", "gate");
      const tBend = W("l04", "bend"), tUp = W("l04", "up"), tSame = W("l04", "Same"), tShrinks = W("l04", "shrinks"), tFive = W("l04", "five");
      const VP = 22; // flight speed (units/s), the air flows backwards (+z)
      const HS = 6.2, EXT = 1.15; // half span, extension

      // ---------- the airliner ----------
      const whiteM = std({ color: 0xf4f6f8, roughness: 0.35, metalness: 0.15 });
      const greyM = std({ color: 0xbfc6cf, roughness: 0.45, metalness: 0.35 });
      const blueM = std({ color: 0x1f4fa8, roughness: 0.4, metalness: 0.2 });
      const goldM = std({ color: 0xffc83d, roughness: 0.35, metalness: 0.3, emissive: 0x4a3200 });
      const darkM = new T.MeshBasicMaterial({ color: 0x18202c });
      const wingGeo = (root, tip, len, sweep, th) => {
        const s = new T.Shape(); s.moveTo(0, -root / 2); s.lineTo(len, -root / 2 + sweep); s.lineTo(len, -root / 2 + sweep + tip); s.lineTo(0, root / 2); s.closePath();
        const g = new T.ExtrudeGeometry(s, { depth: th, bevelEnabled: false }); g.rotateX(Math.PI / 2); g.translate(0, th / 2, 0); return g;
      };
      const makePlane = () => {
        const P = new T.Group();
        const body = new T.Mesh(new T.CylinderGeometry(0.62, 0.62, 10, 28), whiteM); body.rotation.x = Math.PI / 2; P.add(body);
        const nose = new T.Mesh(new T.SphereGeometry(0.62, 28, 16, 0, Math.PI * 2, 0, Math.PI / 2), whiteM); nose.scale.set(1, 1.9, 1); nose.rotation.x = -Math.PI / 2; nose.position.z = -5; P.add(nose);
        const tail = new T.Mesh(new T.ConeGeometry(0.62, 3.2, 28), whiteM); tail.rotation.x = Math.PI / 2; tail.position.set(0, 0.18, 6.6); tail.scale.set(1, 1, 0.75); P.add(tail);
        const belly = new T.Mesh(new T.CylinderGeometry(0.63, 0.63, 10, 28, 1, true, Math.PI * 0.62, Math.PI * 0.76), blueM); belly.rotation.x = Math.PI / 2; P.add(belly);
        for (let i = 0; i < 18; i++) box(0.02, 0.12, 0.16, darkM, 0.615, 0.22, -3.6 + i * 0.45, P), box(0.02, 0.12, 0.16, darkM, -0.615, 0.22, -3.6 + i * 0.45, P);
        box(0.02, 0.22, 0.5, darkM, 0.5, 0.33, -5.45, P).rotation.y = 0.5; box(0.02, 0.22, 0.5, darkM, -0.5, 0.33, -5.45, P).rotation.y = -0.5;
        const fin = new T.Mesh(wingGeo(2.4, 0.9, 2.6, 1.6, 0.14), blueM); fin.rotation.z = Math.PI / 2; fin.position.set(0, 0.45, 6.3); P.add(fin);
        for (const sd of [1, -1]) { const st = new T.Mesh(wingGeo(1.6, 0.6, 2.3, 1.0, 0.1), greyM); st.scale.x = sd; st.position.set(0, 0.25, 6.9); P.add(st); }
        const W = {};
        for (const sd of [1, -1]) {
          const wing = new T.Group(); wing.scale.x = sd; wing.position.set(0, -0.3, 0.3); wing.rotation.z = sd * 0.06; P.add(wing);
          const main = new T.Mesh(wingGeo(3.4, 1.1, HS - 0.4, 2.6, 0.2), greyM); main.position.x = 0.4; wing.add(main);
          const eng = new T.Group(); eng.position.set(2.3, -0.55, -0.9); wing.add(eng);
          const nac = new T.Mesh(new T.CylinderGeometry(0.42, 0.36, 1.9, 24), whiteM); nac.rotation.x = Math.PI / 2; eng.add(nac);
          const inl = new T.Mesh(new T.CircleGeometry(0.36, 24), darkM); inl.position.z = -0.96; inl.rotation.y = Math.PI; eng.add(inl);
          // the extension: a hinged outer piece (long wing in l03, bent up in l04)
          const hinge = new T.Group(); hinge.position.set(HS, 0, 2.6 * ((HS - 0.4) / (HS - 0.4)) - 0.3); wing.add(hinge);
          const ext = new T.Mesh(wingGeo(0.95, 0.45, EXT, 0.5, 0.12), goldM); ext.position.z = -0.25; hinge.add(ext);
          W[sd] = { wing, hinge, ext };
        }
        scene.add(P); return { P, W };
      };
      const plane = makePlane();
      // a second scene for the airport (top view), far below
      const AP = new T.Group(); AP.position.set(0, -300, 0); scene.add(AP);
      const apM = std({ color: 0x7d838b, roughness: 0.95 });
      const apron = new T.Mesh(new T.PlaneGeometry(120, 120), apM); apron.rotation.x = -Math.PI / 2; AP.add(apron);
      const lineM = new T.MeshBasicMaterial({ color: 0xffd23f });
      const term = box(80, 3, 8, std({ color: 0xb8c2cc, roughness: 0.6 }), 0, 1.5, -14, AP);
      box(80, 0.2, 8.2, std({ color: 0x5b7fa8, roughness: 0.3, metalness: 0.4 }), 0, 3.05, -14, AP);
      const gateBox = [];
      for (const gx of [-13.5, 0, 13.5]) { for (const sd of [-1, 1]) gateBox.push(box(0.18, 0.02, 22, lineM, gx + sd * 6.75, 0.02, 1, AP)); box(0.18, 0.02, 20, lineM, gx, 0.02, 0, AP); }
      const parked = [];
      const mkParked = (x) => { const q = makePlane(); scene.remove(q.P); q.P.position.set(x, 1.4, -3.5); q.P.rotation.y = Math.PI; AP.add(q.P); parked.push(q); return q; };
      const ours = mkParked(0); mkParked(-13.5); mkParked(13.5);
      const warn = new T.Mesh(new T.PlaneGeometry(2.4, 2.4), new T.MeshBasicMaterial({ map: radial([[0, "rgba(255,90,79,1)"], [0.5, "rgba(255,90,79,0.4)"], [1, "rgba(255,90,79,0)"]]), transparent: true, depthWrite: false }));
      warn.rotation.x = -Math.PI / 2; AP.add(warn);

      // ---------- clouds (sea of clouds below, puffs streaming past) ----------
      const cloudTex = radial([[0, "rgba(255,255,255,0.95)"], [0.45, "rgba(250,252,255,0.6)"], [1, "rgba(245,250,255,0)"]]);
      const deck = new T.Mesh(new T.PlaneGeometry(1600, 1600), new T.MeshBasicMaterial({ color: 0xe3edf7, fog: true })); deck.rotation.x = -Math.PI / 2; deck.position.y = -40; scene.add(deck);
      const CL = [];
      for (let i = 0; i < 150; i++) { const s = sprite(cloudTex, false); s.material.opacity = 0.9; const sc = 10 + rnd() * 16; s.scale.set(sc, sc * 0.45, 1); CL.push({ s, x: (rnd() - 0.5) * 160, y: -39 + rnd() * 3, z0: rnd() * 420 - 300 }); }
      const PUFF = [];
      for (let i = 0; i < 0; i++) { const s = sprite(cloudTex, false); const sc = 2 + rnd() * 4; s.scale.set(sc, sc * 0.6, 1); PUFF.push({ s, x: (rnd() - 0.5) * 40, y: -5 + rnd() * 10, z0: rnd() * 240, op: 0.25 + rnd() * 0.3 }); }

      // ---------- wingtip vortices: particles spiralling back from each tip ----------
      const NV = 1400;
      const vGeo = new T.SphereGeometry(0.075, 6, 4);
      const vMesh = new T.InstancedMesh(vGeo, new T.MeshBasicMaterial({ color: 0x2fa8ff, fog: false }), NV * 2);
      vMesh.frustumCulled = false; scene.add(vMesh);
      const VU = Array.from({ length: NV }, (_, i) => [((i / 3) | 0) / (NV / 3) + rnd() * 0.002, (i % 3) * 2.094 + (rnd() - 0.5) * 0.15, 0.95 + rnd() * 0.1]);
      const vStr = (t) => {
        if (t < L2) return 0.6;
        if (t < L3) return 0.6 + 0.6 * eio(prog(t, tEvery, 1.6));
        if (t < L4) return 1.2 - 0.5 * eio(prog(t, tWeaker - 0.1, 0.8));
        return 1.2 - 0.85 * eio(prog(t, tShrinks - 0.15, 0.9));
      };
      const extAt = (t) => (t < L2 ? 1 : t < L3 ? 0 : t < L4 ? eio(prog(t, tLonger - 0.35, 0.8)) : 1);
      const bendAt = (t) => (t < L2 ? 1 : t < L4 ? 0 : eio(prog(t, tBend + 0.1, tUp - tBend + 0.2)));
      // drag arrow
      const dragA = new T.Group(); scene.add(dragA);
      const dM = new T.MeshBasicMaterial({ color: 0xff5a4f, transparent: true, opacity: 0, fog: false });
      const dShaft = new T.Mesh(new T.CylinderGeometry(0.14, 0.14, 4.5, 14), dM); dShaft.rotation.x = Math.PI / 2; dShaft.position.z = 2.25; dragA.add(dShaft);
      const dHead = new T.Mesh(new T.ConeGeometry(0.42, 1.1, 18), dM); dHead.rotation.x = Math.PI / 2; dHead.position.z = 5.0; dragA.add(dHead);
      dragA.position.set(0, 1.6, 7.2);

      // ---------- camera ----------
      const CAM = [
        [0, V(HS + 2.6, 1.0, 10.5), V(HS - 0.6, 2.1, 2.6)],
        [1.2, V(HS + 2.2, 0.9, 11.0), V(HS - 0.9, 1.9, 2.6)],
        [L2 - 1e-4, V(HS + 2.1, 0.9, 11.1), V(HS - 1.0, 1.9, 2.6)],
        [L2, V(24, 7.0, 32), V(1.0, -1.4, 8)],
        [tDrags, V(27, 5.0, 26), V(0, -0.8, 7)],
        [L3 - 1e-4, V(28, 5.0, 25), V(0, -0.8, 7)],
        [L3, V(13, 7.5, -12), V(3.5, -0.4, 1)],
        [tBut - 1e-4, V(15, 6.0, -8), V(4.5, -0.6, 2)],
        [tBut, V(7, -300 + 50, 10), V(7, -300, -1)],
        [L4 - 1e-4, V(7, -300 + 45, 9.5), V(7, -300, -1)],
        [L4, V(HS + 2.8, 1.4, 10.5), V(HS - 0.6, 1.2, 2.6)],
        [tSame, V(HS + 2.6, 1.2, 11.5), V(HS - 1.0, 1.3, 2.6)],
        [tShrinks + 0.4, V(25, 6.5, 32), V(0.5, -1.2, 8)],
        [L5 - 1e-4, V(26, 6.0, 30), V(0.5, -1.0, 8)],
        [L5, V(12, 2.5, 40), V(0, 4.6, 0)],
        [END, V(11, 2.7, 42), V(0, 4.6, 0)],
      ];
      const camAt = (t) => {
        let k = 0; while (k < CAM.length - 1 && t >= CAM[k + 1][0]) k++;
        if (k === CAM.length - 1) return [CAM[k][1].clone(), CAM[k][2].clone()];
        const [t0, p0, q0] = CAM[k], [t1, p1, q1] = CAM[k + 1];
        const a = eio(prog(t, t0, t1 - t0));
        return [p0.clone().lerp(p1, a), q0.clone().lerp(q1, a)];
      };
      const tipW = (sd, t) => plane.P.localToWorld(V(sd * (HS + EXT * extAt(t) * (1 - bendAt(t))), -0.3 + EXT * bendAt(t) * 0.95, 0.9));

      // ---------- labels ----------
      const LB = {
        q: [() => plane.W[1].ext.localToWorld(V(EXT * 0.7, 0, 0.1)), -170, -220],
        vx: [() => plane.P.localToWorld(V(HS + 0.2, -0.6, 9)), -150, 230],
        drag: [() => dragA.localToWorld(V(0, 0, 5)), 150, -170],
        long: [() => plane.W[1].ext.localToWorld(V(EXT * 0.6, 0, 0.1)), -160, -220],
        gate: [() => ours.W[-1].ext.localToWorld(V(EXT * 0.6, 0, 0)), 130, 250],
        wl: [() => plane.W[1].ext.localToWorld(V(EXT * 0.8, 0, 0.1)), -180, -200],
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
      const M4 = new T.Matrix4(), QI = new T.Quaternion();
      const setWing = (q, e, b) => { for (const sd of [1, -1]) { const w = q.W[sd]; w.ext.scale.x = Math.max(0.001, e); w.ext.visible = e > 0.01; w.hinge.rotation.z = b * 1.45; } };
      const renderAt = (t) => {
        const inAP = t >= tBut && t < L4;
        // plane: gentle bob and roll; the wing shape follows the story
        plane.P.position.y = 0.12 * Math.sin(t * 1.1); plane.P.rotation.z = 0.025 * Math.sin(t * 0.7); plane.P.rotation.x = 0.01 * Math.sin(t * 0.9);
        const e = extAt(t), b = bendAt(t);
        setWing(plane, e, b);
        for (const q of parked) setWing(q, q === ours ? 1 : 0, 0);
        const wpos = AP.worldToLocal(ours.W[-1].ext.localToWorld(V(EXT * 0.6, 0, 0))); warn.position.set(wpos.x, 0.05 + 1.6, wpos.z); warn.material.opacity = inAP ? 0.5 + 0.5 * Math.abs(Math.sin((t - tBut) * 7)) : 0;
        // clouds stream past
        for (const c of CL) { const z = ((c.z0 + t * VP * 0.4) % 420 + 420) % 420 - 300; c.s.position.set(c.x, c.y, z); c.s.visible = !inAP; }
        for (const c of PUFF) { const z = ((c.z0 + t * VP) % 240 + 240) % 240 - 120; c.s.position.set(c.x, c.y, z); c.s.material.opacity = c.op * clamp(1 - Math.abs(z) / 120, 0, 1); c.s.visible = !inAP && Math.abs(c.x) > 3; }
        // camera with a little turbulence
        const [co, cl] = camAt(t);
        camera.position.copy(co); camera.position.y += inAP ? 0 : 0.06 * Math.sin(t * 2.3) + 0.03 * Math.sin(t * 5.1); camera.lookAt(cl); camera.updateMatrixWorld();
        // vortices
        const V0 = vStr(t);
        for (const sd of [1, -1]) {
          const tp = tipW(sd, t);
          for (let i = 0; i < NV; i++) {
            const [u0, ph, rr] = VU[i]; const u = (u0 + t * 0.55) % 1; const s = u * 34;
            const R = V0 * rr * (0.25 + 0.9 * (1 - Math.exp(-s / 3))) * 0.9;
            const ang = ph - sd * (s * 0.9 + t * 7);
            const sz = (1 - 0.6 * u) * (u < 0.03 ? u / 0.03 : 1) * clamp(V0 / 0.5, 0.45, 1.5);
            const pp = V(tp.x + R * Math.cos(ang) - sd * s * 0.02, tp.y + R * Math.sin(ang) - s * 0.03, tp.z + s); const cd = pp.distanceTo(camera.position); const k = sz * clamp((cd - 4) / 6, 0, 1); M4.compose(pp, QI, V(k, k, k * 2)); 
            vMesh.setMatrixAt(i + (sd > 0 ? 0 : NV), M4);
          }
        }
        vMesh.instanceMatrix.needsUpdate = true; vMesh.visible = !inAP;
        // drag arrow
        dM.opacity = t >= tDrags - 0.1 && t < L3 - 0.1 ? prog(t, tDrags - 0.1, 0.25) * (1 - prog(t, L3 - 0.3, 0.2)) : 0;
        dragA.scale.setScalar(1 + 0.08 * Math.sin(t * 9));
        scene.fog.near = inAP ? 400 : 80; scene.fog.far = inAP ? 900 : 420;
        // fuel gauge
        const fuel = t < L2 ? 0.6 : t < L3 ? 0.6 + 0.3 * eio(prog(t, tBurns - 0.1, 0.8)) : t < L4 ? 0.9 - 0.12 * eio(prog(t, tWeaker, 0.8)) : 0.78 - 0.08 * eio(prog(t, tShrinks, 0.8)) - 0.06 * eio(prog(t, tFive, 0.8));
        barEl.style.width = (fuel * 100).toFixed(1) + "%"; barEl.style.background = fuel > 0.85 ? "#ff5a4f" : "#ffd23f";
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      tl.set("#v-hook", { opacity: 1, scale: 1 }, 0);
      tl.fromTo("#v-hook", { scale: 1.12 }, { scale: 1, duration: 0.35, ease: "back.out(2)" }, 0);
      tl.to("#v-hook", { opacity: 0, duration: 0.2 }, L2 - 0.1);
      show("q", 0.3, L2 - 0.1);
      show("vx", tWhirl - 0.1, tDrags - 0.1);
      show("drag", tDrags + 0.1, L3 - 0.2);
      pill("#v-p0", tBurns + 0.1, L3 - 0.05);
      tl.fromTo("#v-hud", { opacity: 0 }, { opacity: 1, duration: 0.25 }, tDrags);
      tl.to("#v-hud", { opacity: 0, duration: 0.2 }, L5 - 0.25);
      show("long", tLonger + 0.1, tBut - 0.1);
      show("gate", tGate - 0.3, L4 - 0.1);
      pill("#v-p1", tGate + 0.2, L4 - 0.05);
      show("wl", tUp + 0.1, tShrinks + 0.3);
      pill("#v-p2", tFive - 0.1, L5 - 0.3);
      pop("#v-title", W("l05", "winglet") - 0.15);
      fade("#v-pat", W("l05", "winglet") + 0.3);
      pop("#v-daily", W("l05", "winglet") + 0.65);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("winglet", body, ["v-bg", "v-lbls"], js)
print("ok")
