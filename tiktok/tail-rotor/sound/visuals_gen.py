from common import write

PILL = "background: rgba(10, 12, 20, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("tail", "TAIL ROTOR", "#ffd23f"), ("main", "MAIN ROTOR", "#6fd3ff"), ("heavy", "HEAVIER BODY", "#ff6b5e"), ("push", "SIDE PUSH", "#ffd23f"),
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
    <div id="v-bg" class="beat" style="background: linear-gradient(180deg, #3f78b8 0%, #6fa0d4 40%, #a9c9e6 70%, #d4e4f0 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
        <div id="v-hud" class="center mono" style="top: 1580px; font-size: 50px; color: #ffffff; opacity: 0"><span style="{PILL}">BODY SPIN <span id="v-spin" style="display: inline-block; width: 110px; text-align: right; color: #5ee08a">0</span>°/s</span></div>
{pill(0, "✗ rotor one way → body the other", "red", 50)}{pill(1, "✗ still spins · barely lifts", "red", 54)}{pill(2, "✓ the spin stops", "", 58)}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">TAIL ROTOR</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #c9cfdc; opacity: 0"><span style="{PILL}">first flew 1939 · Igor Sikorsky</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
    <div id="v-hook"><div style="font-size: 96px; color: #ffffff; white-space: nowrap; line-height: 1.05">WHY DOES A<br>HELICOPTER NEED</div><div style="font-size: 70px; color: #ffce3d; margin-top: 14px; white-space: nowrap">THAT TINY TAIL ROTOR?</div></div>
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

      // ---------- a helipad on an airfield, daylight ----------
      camera.far = 400; camera.updateProjectionMatrix();
      scene.fog = new T.Fog(0xcfe0ee, 45, 170);
      sun.intensity = 2.6; sun.position.set(6, 12, 8);
      hemi.color.set(0xcfe4ff); hemi.groundColor.set(0x3d4a2a); hemi.intensity = 0.9;
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      const tTail = W("l01", "tail"), tThat = W("l01", "that");
      const tSpins = W("l02", "spins"), tBody = W("l02", "body"), tOther = W("l02", "other");
      const tHeavier = W("l03", "heavier"), tStill = W("l03", "still"), tBarely = W("l03", "barely");
      const tSide = W("l04", "side"), tPushes = W("l04", "pushes"), tHolds = W("l04", "holds");
      // ---------- ground ----------
      const grass = new T.Mesh(new T.PlaneGeometry(400, 400), std({ color: 0x5d7a3a, roughness: 0.95 })); grass.rotation.x = -Math.PI / 2; scene.add(grass);
      const padTex = canvasTex(512, 512, (g, w) => {
        g.fillStyle = "#7d8288"; g.beginPath(); g.arc(w / 2, w / 2, w / 2, 0, Math.PI * 2); g.fill();
        g.strokeStyle = "#f2f2ee"; g.lineWidth = 16; g.beginPath(); g.arc(w / 2, w / 2, w / 2 - 40, 0, Math.PI * 2); g.stroke();
        g.fillStyle = "#f2f2ee"; g.fillRect(170, 140, 44, 232); g.fillRect(298, 140, 44, 232); g.fillRect(170, 234, 172, 44);
      });
      const pad = new T.Mesh(new T.CircleGeometry(5.5, 48), std({ map: padTex, roughness: 0.85, transparent: true })); pad.rotation.x = -Math.PI / 2; pad.position.y = 0.01; scene.add(pad);
      const treeM = std({ color: 0x2f5a2e, roughness: 0.9 });
      const trees = new T.InstancedMesh(new T.ConeGeometry(1.3, 4.5, 8), treeM, 70);
      for (let i = 0; i < 70; i++) { const a = rnd() * Math.PI * 2, r = 16 + rnd() * 30; trees.setMatrixAt(i, new T.Matrix4().setPosition(Math.cos(a) * r, 2.25, Math.sin(a) * r)); }
      scene.add(trees);
      const hangM = std({ color: 0xb8bec6, roughness: 0.7, metalness: 0.3 });
      box(14, 6, 9, hangM, -16, 3, -20); box(14.4, 0.6, 9.4, std({ color: 0x8a2f2a, roughness: 0.6 }), -16, 6.2, -20);
      box(9, 4, 7, hangM, 18, 2, -16);
      const sock = box(0.12, 5, 0.12, std({ color: 0xdddddd }), 9, 2.5, 4); box(1.4, 0.4, 0.4, std({ color: 0xff7a1a }), 9.7, 4.7, 4);
      // ---------- the helicopter (nose towards +x) ----------
      const H = new T.Group(); scene.add(H);
      const bodyM = std({ color: 0xe8a317, roughness: 0.35, metalness: 0.35 });
      const darkM = std({ color: 0x2a2d33, roughness: 0.6, metalness: 0.5 });
      const glassM = std({ color: 0x7fb6d9, roughness: 0.05, metalness: 0.4, transparent: true, opacity: 0.75 });
      const cab = new T.Mesh(new T.SphereGeometry(1, 28, 20), bodyM); cab.scale.set(1.55, 1.05, 0.95); cab.position.set(0, 1.25, 0); H.add(cab);
      const bubble = new T.Mesh(new T.SphereGeometry(0.98, 28, 20, 0, Math.PI * 2, 0, Math.PI * 0.62), glassM); bubble.scale.set(1.0, 0.95, 0.9); bubble.rotation.z = -Math.PI / 2.3; bubble.position.set(0.75, 1.35, 0); H.add(bubble);
      const boomG = new T.CylinderGeometry(0.16, 0.3, 4.2, 14); boomG.rotateZ(Math.PI / 2);
      const boom = new T.Mesh(boomG, bodyM); boom.position.set(-3.2, 1.45, 0); H.add(boom);
      box(0.7, 1.1, 0.08, bodyM, -5.15, 1.95, 0, H).rotation.z = -0.35;
      box(0.9, 0.06, 0.9, bodyM, -4.6, 1.5, 0, H);
      for (const z of [-0.85, 0.85]) {
        const sk = new T.Mesh(new T.CylinderGeometry(0.06, 0.06, 3.4, 10), darkM); sk.rotation.z = Math.PI / 2; sk.position.set(0.1, 0.06, z); H.add(sk);
        for (const x of [-0.8, 0.9]) box(0.08, 0.5, 0.08, darkM, x, 0.3, z * 0.82, H);
      }
      box(0.3, 0.45, 0.3, darkM, 0, 2.38, 0, H);
      // main rotor
      const ROT = new T.Group(); ROT.position.set(0, 2.68, 0); H.add(ROT);
      box(0.45, 0.16, 0.45, darkM, 0, 0, 0, ROT);
      for (let i = 0; i < 4; i++) { const b = box(3.6, 0.04, 0.26, darkM, 1.9, 0, 0, null); const g = new T.Group(); g.rotation.y = (i * Math.PI) / 2; g.add(b); ROT.add(g); }
      const blur = new T.Mesh(new T.CircleGeometry(3.75, 48), new T.MeshBasicMaterial({ color: 0x20242a, transparent: true, opacity: 0.14, depthWrite: false, side: T.DoubleSide })); blur.rotation.x = -Math.PI / 2; blur.position.y = 2.69; H.add(blur);
      // tail rotor (on the +z side of the fin, spinning about z)
      const TR = new T.Group(); TR.position.set(-5.2, 1.95, 0.12); H.add(TR);
      box(0.12, 0.12, 0.08, darkM, 0, 0, 0, TR);
      for (let i = 0; i < 2; i++) { const g = new T.Group(); g.rotation.z = i * Math.PI; box(0.07, 0.62, 0.03, std({ color: 0xf2f2f2, roughness: 0.5 }), 0, 0.32, 0, g); TR.add(g); }
      const trBlur = new T.Mesh(new T.CircleGeometry(0.66, 32), new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false, side: T.DoubleSide })); trBlur.position.copy(TR.position).add(V(0, 0, 0.03)); H.add(trBlur);
      // the extra weight (l03)
      const WT = new T.Group(); H.add(WT);
      const wM = std({ color: 0x3b3f46, roughness: 0.5, metalness: 0.8 });
      box(1.6, 0.42, 1.2, wM, 0, 0.42, 0, WT); box(1.1, 0.3, 0.9, wM, 0, 0.78, 0, WT);
      // smoke from the failing tail rotor
      const PUFF = []; for (let i = 0; i < 8; i++) { const s = sprite(smokeTex, false); PUFF.push(s); }
      // downwash dust on the ground
      const dustTex = radial([[0, "rgba(220,200,160,0)"], [0.55, "rgba(220,200,160,0.35)"], [0.8, "rgba(210,190,150,0.18)"], [1, "rgba(200,180,140,0)"]]);
      const dust = new T.Mesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map: dustTex, transparent: true, depthWrite: false })); dust.rotation.x = -Math.PI / 2; dust.position.y = 0.03; scene.add(dust);
      // arrows
      const arc = (r, color, dir, rad = 0.07, A = 4.3) => {
        const g = new T.Group(); const pts = [];
        for (let i = 0; i <= 40; i++) { const f = (i / 40) * A * dir; pts.push(V(r * Math.cos(f), 0, -r * Math.sin(f))); }
        const m = new T.MeshBasicMaterial({ color, transparent: true, opacity: 0, depthTest: false });
        const tube = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 60, rad, 8, false), m); tube.renderOrder = 5; g.add(tube);
        const cone = new T.Mesh(new T.ConeGeometry(rad * 3, rad * 7, 12), m); cone.renderOrder = 5;
        const e = pts[40], tng = pts[40].clone().sub(pts[39]).normalize(); cone.position.copy(e); cone.quaternion.setFromUnitVectors(UP, tng); g.add(cone);
        g.userData.m = m; scene.add(g); return g;
      };
      const aRot = arc(4.3, 0x6fd3ff, 1, 0.09);
      const aBody = arc(2.4, 0xff5a4f, -1, 0.09);
      const pushM = new T.MeshBasicMaterial({ color: 0xffd23f, transparent: true, opacity: 0, depthTest: false });
      const PUSH = new T.Group(); H.add(PUSH); PUSH.position.set(-5.2, 1.95, 0.25);
      const ps = new T.Mesh(new T.CylinderGeometry(0.08, 0.08, 1.5, 10), pushM); ps.rotation.x = Math.PI / 2; ps.position.z = 0.75; ps.renderOrder = 6; PUSH.add(ps);
      const ph = new T.Mesh(new T.ConeGeometry(0.24, 0.5, 12), pushM); ph.rotation.x = Math.PI / 2; ph.position.z = 1.7; ph.renderOrder = 6; PUSH.add(ph);

      // ---------- motion: spin rate (deg/s), integrated per run ----------
      const runAt = (t) => (t < L2 ? 0 : t < L3 ? 1 : t < L4 ? 2 : t < L5 ? 3 : 4);
      const RS = [0, L2, L3, L4, L5];
      const omega = (t) => {
        const r = runAt(t);
        if (r === 0) return t < tTail ? 0 : 150 * Math.pow(prog(t, tTail, 1.0), 1.4);
        if (r === 1) return 150 + 90 * prog(t, L2, 3.6);
        if (r === 2) return t < tStill ? 0 : 55 * eo(prog(t, tStill, 1.6));
        if (r === 3) return 200 * (1 - eio(prog(t, tPushes, 2.2)));
        return 0;
      };
      const yawAt = (t) => { const r = runAt(t); let y = 0; const dt = 1 / 240; for (let u = RS[r]; u < t; u += dt) y += omega(u) * Math.min(dt, t - u); return (y * Math.PI) / 180; };
      const YAW0 = [0.35, 0.3, 0.4, 0.6 - yawAt(L5 - 1e-3), 0.15];
      const altAt = (t) => {
        const r = runAt(t);
        if (r === 2) return t < tBarely ? 0 : 0.35 * eo(prog(t, tBarely, 0.7));
        return 2.6 + (r === 4 ? 0.4 * eio(prog(t, L5, 3)) : 0);
      };
      const trOn = (t) => { const r = runAt(t); return r === 0 ? (t < tTail ? 1 : 1 - prog(t, tTail, 0.35)) : r === 3 ? prog(t, tSide - 0.1, 0.5) : r === 4 ? 1 : 0; };

      // ---------- camera ----------
      const CAMS = [
        [V(5.5, 3.0, 15.5), V(5.0, 2.9, 14.2), V(-1.4, 5.6, 0)],
        [V(8.0, 14.0, 14), V(7.4, 13.4, 12.8), V(-0.8, 3.6, 0)],
        [V(6.5, 3.0, 8.5), V(5.8, 2.6, 7.6), V(-0.5, 2.0, 0)],
        [V(-1.0, 11.5, 18), V(-1.2, 11.0, 16.6), V(-1.6, 3.4, 0)],
        [V(5.5, 4.2, 15), V(6.0, 4.6, 16.5), V(-0.8, 5.4, 0)],
      ];
      const camAt = (t) => {
        const r = runAt(t); const [p0, p1, lk] = CAMS[r];
        const end = r < 4 ? RS[r + 1] : END;
        const a = eio(prog(t, RS[r], end - RS[r]));
        return [p0.clone().lerp(p1, a), lk.clone()];
      };

      // ---------- labels ----------
      const LB = {
        tail: [() => H.localToWorld(V(-5.2, 1.95, 0.12)), 60, 280],
        main: [() => H.localToWorld(V(0, 2.75, 0)), -150, -230],
        heavy: [() => H.localToWorld(V(0, 0.9, 0.6)), -160, -260],
        push: [() => H.localToWorld(V(-5.2, 1.95, 1.9)), 120, -250],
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

      const spinEl = document.getElementById("v-spin");
      const renderAt = (t) => {
        const r = runAt(t);
        const yaw = YAW0[r] + yawAt(t);
        const alt = altAt(t) + (r === 2 ? 0.03 * Math.sin(t * 23) * prog(t, tBarely, 0.3) : 0.07 * Math.sin(t * 1.8));
        H.position.set(0, alt, 0);
        H.rotation.set(0.03 * Math.sin(t * 1.3), -yaw, 0.03 * Math.sin(t * 1.1 + 1));
        ROT.rotation.y = t * 7.5; blur.material.opacity = 0.16;
        const on = trOn(t);
        TR.rotation.z = -t * 6.0 * on - (r === 0 && t > tTail ? (tTail * 6.0) : 0);
        trBlur.material.opacity = 0.35 * on;
        WT.visible = r === 2;
        // smoke from the failing tail rotor (hook)
        for (let i = 0; i < PUFF.length; i++) {
          const s = PUFF[i]; const u = t - tTail - i * 0.08;
          if (r === 0 && u > 0) { const tp = H.localToWorld(V(-5.2, 1.95, 0)); s.position.copy(tp).add(V(-0.3 * u, 0.5 * u + 0.1 * i, 0.2 * Math.sin(i))); s.scale.setScalar(0.4 + 1.1 * u); s.material.opacity = 0.75 * Math.exp(-u * 1.2); } else s.material.opacity = 0;
        }
        const dz = clamp(1 - alt / 5, 0, 1); dust.scale.setScalar(9 + 2 * Math.sin(t * 3)); dust.material.opacity = 0.9 * dz; dust.rotation.z = t * 0.8;
        // arrows: the rotor one way, the body the other way (l02)
        aRot.position.set(0, alt + 3.0, 0); aRot.rotation.y = t * 0.6;
        aRot.userData.m.opacity = r === 1 ? 0.95 * prog(t, tSpins - 0.1, 0.3) : 0;
        aBody.position.set(0, alt + 1.25, 0); aBody.rotation.y = -t * 0.6;
        aBody.userData.m.opacity = r === 1 ? 0.95 * prog(t, tBody - 0.1, 0.3) : r === 0 ? 0.9 * prog(t, tTail + 0.25, 0.3) : 0;
        pushM.opacity = r === 3 ? 0.95 * prog(t, tPushes - 0.1, 0.3) : 0;
        PUSH.scale.set(1, 1, r === 3 ? 0.7 + 0.3 * Math.sin(t * 9) ** 2 : 1);
        const [co, cl] = camAt(t);
        camera.position.copy(co); camera.lookAt(cl); camera.updateMatrixWorld();
        const w = Math.round(omega(t)); spinEl.textContent = w; spinEl.style.color = w > 20 ? "#ff5a4f" : "#5ee08a";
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
      show("tail", tThat, L2 - 0.1);
      show("main", tSpins, L3 - 0.1);
      pill("#v-p0", tOther + 0.2, L3 - 0.05);
      show("heavy", tHeavier - 0.1, L4 - 0.1);
      pill("#v-p1", tBarely, L4 - 0.05);
      show("push", tPushes, L5 - 0.2);
      pill("#v-p2", tHolds, L5 - 0.25);
      pop("#v-title", W("l05", "tail") - 0.15);
      fade("#v-pat", W("l05", "rotor") + 0.3);
      pop("#v-daily", W("l05", "rotor") + 0.65);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("tail-rotor", body, ["v-bg", "v-lbls"], js)
print("ok")
