from common import write

PILL = "background: rgba(10, 12, 20, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("plate", "STEEL PLATE", "#dfe6f0"), ("cloth", "ONE LAYER OF FABRIC", "#dfe6f0"), ("fiber", "ARAMID FIBER", "#ffd23f"),
    ("x20", "20 LAYERS", "#ffd23f"), ("xtorn", "TORN", "#ff8a3a"), ("xnet", "STRETCH LIKE A NET", "#ffd23f"),
    ("xspread", "HIT SPREADS OUT", "#ffd23f"), ("xflat", "FLATTENED", "#ff8a3a"), ("xstop", "STOPPED ✓", "#5ee08a"),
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
    <div id="v-bg" class="beat" style="background: linear-gradient(180deg, #05060a 0%, #0b0f18 50%, #141a26 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
    <div id="v-slow" class="center mono" style="top: 1460px; font-size: 46px; color: #dfe6f0; opacity: 0"><span style="{PILL}">SLOW MOTION</span></div>
{pill(0, "✓ it stops the bullet")}{pill(1, "✗ way too heavy", "red", 60)}{pill(2, "✗ rips right through", "red", 60)}{pill(3, "5× stronger than steel (by weight)", "y", 44)}{pill(4, "× <span id='v-cnt'>0</span> layers", "y", 60)}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">BULLETPROOF VEST</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #c9cfdc; opacity: 0"><span style="{PILL}">Kevlar fiber: Stephanie Kwolek, 1965</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
    <div id="v-hook"><div style="font-size: 132px; color: #ffffff; white-space: nowrap">1,300 KM/H</div><div style="font-size: 104px; color: #ffce3d; margin-top: 6px; white-space: nowrap">VS. A VEST?</div></div>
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
      let seed = 11;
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
      const sun = new T.DirectionalLight(0xfff4e6, 2.4); sun.position.set(-3, 6, 5); scene.add(sun);
      const rim = new T.DirectionalLight(0x9fc0ff, 1.2); rim.position.set(4, 3, -4); scene.add(rim);
      scene.add(new T.HemisphereLight(0x9fb8ff, 0x0a0d18, 0.5));

      const std = (o) => new T.MeshStandardMaterial(o);
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      const V = (x, y, z) => new T.Vector3(x, y, z);
      const UP = V(0, 1, 0);
      const glowMat = (c, o = 0) => new T.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthWrite: false, toneMapped: false, blending: T.AdditiveBlending, side: T.DoubleSide });
      const radial = (stops) => canvasTex(256, 256, (g, w) => { const gr = g.createRadialGradient(w / 2, w / 2, 0, w / 2, w / 2, w / 2); stops.forEach(([k, c]) => gr.addColorStop(k, c)); g.fillStyle = gr; g.fillRect(0, 0, w, w); });
      const glowTex = radial([[0, "rgba(255,255,255,1)"], [0.25, "rgba(255,210,130,0.8)"], [0.6, "rgba(255,120,40,0.25)"], [1, "rgba(255,80,20,0)"]]);
      const smokeTex = radial([[0, "rgba(200,205,215,0.9)"], [0.5, "rgba(170,175,185,0.4)"], [1, "rgba(150,155,165,0)"]]);
      const sprite = (map, add = true) => new T.Sprite(new T.SpriteMaterial({ map, transparent: true, opacity: 0, depthWrite: false, blending: add ? T.AdditiveBlending : T.NormalBlending, toneMapped: !add }));
      // woven aramid pattern (golden yarns, over-under)
      const weaveTex = (n, base, hi, lo) => {
        const tx = canvasTex(256, 256, (g, w) => {
          const c = w / n; g.fillStyle = lo; g.fillRect(0, 0, w, w);
          for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) {
            const horiz = (i + j) % 2 === 0, x = i * c, y = j * c;
            const gr = horiz ? g.createLinearGradient(x, y, x, y + c) : g.createLinearGradient(x, y, x + c, y);
            gr.addColorStop(0, lo); gr.addColorStop(0.5, hi); gr.addColorStop(1, lo); g.fillStyle = gr;
            g.fillRect(x + 1, y + 1, c - 2, c - 2);
            g.strokeStyle = base; g.globalAlpha = 0.35; g.lineWidth = 1;
            for (let k = 1; k < 5; k++) { g.beginPath(); if (horiz) { g.moveTo(x + 2, y + (k * c) / 5); g.lineTo(x + c - 2, y + (k * c) / 5); } else { g.moveTo(x + (k * c) / 5, y + 2); g.lineTo(x + (k * c) / 5, y + c - 2); } g.stroke(); }
            g.globalAlpha = 1;
          }
        });
        tx.wrapS = tx.wrapT = T.RepeatWrapping; return tx;
      };

      // ---------- shooting range: floor, back wall, lane lines, lights ----------
      const floorTex = canvasTex(512, 512, (g, w) => { g.fillStyle = "#24272d"; g.fillRect(0, 0, w, w); for (let i = 0; i < 1400; i++) { g.fillStyle = rnd() < 0.5 ? "#2c3037" : "#1e2126"; g.globalAlpha = 0.6; g.fillRect(rnd() * w, rnd() * w, 2 + rnd() * 5, 2 + rnd() * 5); } g.globalAlpha = 0.5; g.strokeStyle = "#16181c"; g.lineWidth = 3; for (let i = 0; i <= 4; i++) { g.beginPath(); g.moveTo(i * 128, 0); g.lineTo(i * 128, w); g.stroke(); g.beginPath(); g.moveTo(0, i * 128); g.lineTo(w, i * 128); g.stroke(); } });
      floorTex.wrapS = floorTex.wrapT = T.RepeatWrapping; floorTex.repeat.set(8, 8);
      const floor = new T.Mesh(new T.PlaneGeometry(32, 32), std({ map: floorTex, roughness: 0.9 })); floor.rotation.x = -Math.PI / 2; floor.position.set(-4, 0, 0); scene.add(floor);
      const wallTex = canvasTex(512, 256, (g, w, h) => { g.fillStyle = "#1a1e26"; g.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) { g.fillStyle = i % 2 ? "#202532" : "#1c212b"; g.fillRect(i * 32, 0, 30, h); } });
      wallTex.wrapS = T.RepeatWrapping; wallTex.repeat.set(4, 1);
      const wall = new T.Mesh(new T.PlaneGeometry(32, 4.5), std({ map: wallTex, roughness: 0.95 })); wall.position.set(-4, 2.25, -3.2); scene.add(wall);
      [-1.6, 1.6].forEach((z) => { const ln = new T.Mesh(new T.PlaneGeometry(24, 0.06), std({ color: 0xd4a017, roughness: 0.7 })); ln.rotation.x = -Math.PI / 2; ln.position.set(-5, 0.003, z); scene.add(ln); });
      for (let i = 0; i < 5; i++) { const b = new T.Mesh(new T.BoxGeometry(1.6, 0.06, 0.06), new T.MeshBasicMaterial({ color: 0xe8eefc, toneMapped: false })); b.position.set(-10 + i * 3, 3.6, -3.1); scene.add(b); }

      // ---------- mannequin on a stand, chest facing -x (the gun) ----------
      const BY = 1.45;
      const plastic = std({ color: 0xd8d2c8, roughness: 0.42, metalness: 0 });
      const standM = std({ color: 0x3a3e46, metalness: 0.7, roughness: 0.35 });
      const base = new T.Mesh(new T.CylinderGeometry(0.3, 0.33, 0.05, 40), standM); base.position.y = 0.025; scene.add(base);
      const pole = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 0.95, 16), standM); pole.position.y = 0.5; scene.add(pole);
      const torso = new T.Group(); torso.position.set(0, 0.95, 0); scene.add(torso);
      const chestM = new T.Mesh(new T.CapsuleGeometry(0.26, 0.42, 12, 32), plastic); chestM.position.y = 0.45; chestM.scale.set(0.75, 1, 1.25); torso.add(chestM);
      [-1, 1].forEach((s) => { const sh = new T.Mesh(new T.SphereGeometry(0.12, 24, 16), plastic); sh.position.set(0, 0.74, s * 0.3); sh.scale.set(0.9, 0.8, 1); torso.add(sh); });
      const neck = new T.Mesh(new T.CylinderGeometry(0.065, 0.075, 0.16, 20), plastic); neck.position.y = 0.95; torso.add(neck);
      const head = new T.Mesh(new T.SphereGeometry(0.15, 32, 24), plastic); head.position.y = 1.13; head.scale.set(0.95, 1.18, 0.88); torso.add(head);
      // the vest (dark fabric shell + shoulder straps + a front panel)
      const vestM = std({ color: 0x1d2636, roughness: 0.92 });
      const vest = new T.Group(); torso.add(vest);
      const vshell = new T.Mesh(new T.CapsuleGeometry(0.272, 0.26, 12, 32), vestM); vshell.position.y = 0.43; vshell.scale.set(0.84, 1, 1.32); vest.add(vshell);
      [-1, 1].forEach((s) => { const st = new T.Mesh(new T.BoxGeometry(0.44, 0.03, 0.1), vestM); st.position.set(0, 0.79, s * 0.2); vest.add(st); });
      const vpanel = new T.Mesh(new T.BoxGeometry(0.02, 0.07, 0.3), std({ color: 0x0f141d, roughness: 1 })); vpanel.position.set(-0.232, 0.62, 0); vest.add(vpanel);
      // steel plate with straps
      const plateM = std({ color: 0xb8c0ca, metalness: 0.45, roughness: 0.32 });
      const plate = new T.Group(); torso.add(plate);
      const plateBox = new T.Mesh(new T.BoxGeometry(0.06, 0.5, 0.5), plateM); plate.add(plateBox);
      [-1, 1].forEach((s) => { const st = new T.Mesh(new T.BoxGeometry(0.36, 0.03, 0.07), std({ color: 0x2b2f36, roughness: 0.8 })); st.position.set(0.17, 0.27, s * 0.17); plate.add(st); });
      const dent = new T.Mesh(new T.CircleGeometry(0.035, 24), std({ color: 0x4a4f58, metalness: 0.9, roughness: 0.5 })); dent.rotation.y = -Math.PI / 2; dent.position.x = -0.0305; plate.add(dent);
      const PLX = -0.235; // plate centre (local x); its front face is at PLX - 0.03
      // one layer of light fabric (local plane: normal +z -> world -x)
      const clothTex = canvasTex(256, 256, (g, w) => { g.fillStyle = "#c9d2df"; g.fillRect(0, 0, w, w); g.strokeStyle = "#aab5c6"; g.lineWidth = 1; for (let i = 0; i < w; i += 4) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i, w); g.stroke(); g.beginPath(); g.moveTo(0, i); g.lineTo(w, i); g.stroke(); } });
      const holeTex = canvasTex(256, 256, (g, w) => { g.fillStyle = "#fff"; g.fillRect(0, 0, w, w); g.fillStyle = "#000"; g.beginPath(); for (let k = 0; k <= 28; k++) { const a = (k / 28) * Math.PI * 2, r = (k % 2 ? 22 : 34) + rnd() * 8; g.lineTo(w / 2 + r * Math.cos(a), w / 2 + r * Math.sin(a)); } g.fill(); });
      const clothA = std({ map: clothTex, roughness: 0.95, side: T.DoubleSide });
      const clothB = std({ map: clothTex, roughness: 0.95, side: T.DoubleSide, alphaMap: holeTex, alphaTest: 0.5 });
      const clothGeo = new T.PlaneGeometry(0.5, 0.56, 30, 30);
      const cloth0 = Float32Array.from(clothGeo.attributes.position.array);
      const cloth = new T.Mesh(clothGeo, clothA); cloth.rotation.y = -Math.PI / 2; cloth.position.set(-0.25, 0.5, 0); torso.add(cloth);
      const crackTex = canvasTex(256, 256, (g, w) => { g.clearRect(0, 0, w, w); g.strokeStyle = "rgba(30,28,26,0.95)"; g.lineCap = "round"; for (let k = 0; k < 9; k++) { const a = (k / 9) * Math.PI * 2 + rnd() * 0.4; let x = w / 2, y = w / 2; g.lineWidth = 5; g.beginPath(); g.moveTo(x, y); for (let s = 0; s < 5; s++) { x += Math.cos(a + (rnd() - 0.5) * 0.8) * 20; y += Math.sin(a + (rnd() - 0.5) * 0.8) * 20; g.lineTo(x, y); g.lineWidth = 4 - s * 0.6; } g.stroke(); } g.fillStyle = "rgba(20,18,16,1)"; g.beginPath(); g.arc(w / 2, w / 2, 16, 0, Math.PI * 2); g.fill(); });
      const crack = new T.Mesh(new T.PlaneGeometry(0.2, 0.2), new T.MeshBasicMaterial({ map: crackTex, transparent: true, depthWrite: false })); crack.rotation.y = -Math.PI / 2; crack.position.set(-0.2, 0.5, 0); torso.add(crack);

      // ---------- the pistol (muzzle at the group origin, pointing +x) ----------
      const MUZ = V(-6.95, BY, 0);
      const gun = new T.Group(); gun.position.copy(MUZ); scene.add(gun);
      const gunPoly = std({ color: 0x1c1e22, roughness: 0.55, metalness: 0.1 });
      const gunMetal = std({ color: 0x30343a, roughness: 0.32, metalness: 0.75 });
      const slide = new T.Group(); gun.add(slide);
      const slideBox = new T.Mesh(new T.BoxGeometry(0.95, 0.17, 0.13), gunMetal); slideBox.position.x = -0.475; slide.add(slideBox);
      for (let i = 0; i < 6; i++) { const s = new T.Mesh(new T.BoxGeometry(0.012, 0.12, 0.134), gunPoly); s.position.set(-0.86 + i * 0.024, 0, 0); slide.add(s); }
      const port = new T.Mesh(new T.BoxGeometry(0.2, 0.07, 0.01), std({ color: 0x0b0c0e, roughness: 0.6 })); port.position.set(-0.36, 0.03, 0.066); slide.add(port);
      [[-0.06, 0.03], [-0.88, 0.045]].forEach(([x, h]) => { const s = new T.Mesh(new T.BoxGeometry(0.05, h, 0.04), gunPoly); s.position.set(x, 0.085 + h / 2, 0); slide.add(s); });
      const bore = new T.Mesh(new T.CircleGeometry(0.03, 20), new T.MeshBasicMaterial({ color: 0x050505 })); bore.rotation.y = Math.PI / 2; bore.position.x = 0.001; slide.add(bore);
      const frame = new T.Mesh(new T.BoxGeometry(0.82, 0.09, 0.12), gunPoly); frame.position.set(-0.5, -0.125, 0); gun.add(frame);
      const grip = new T.Mesh(new T.BoxGeometry(0.19, 0.6, 0.125), gunPoly); grip.position.set(-0.8, -0.42, 0); grip.rotation.z = -0.28; gun.add(grip);
      const guard = new T.Mesh(new T.TorusGeometry(0.075, 0.013, 8, 24, Math.PI), gunPoly); guard.position.set(-0.43, -0.17, 0); guard.rotation.z = Math.PI; gun.add(guard);
      const trig = new T.Mesh(new T.BoxGeometry(0.025, 0.08, 0.03), gunMetal); trig.position.set(-0.45, -0.2, 0); trig.rotation.z = 0.25; gun.add(trig);
      // muzzle flash, light, smoke, casing
      const flashTex = canvasTex(256, 128, (g, w, h) => { const gr = g.createRadialGradient(40, h / 2, 0, 40, h / 2, w * 0.8); gr.addColorStop(0, "rgba(255,255,240,1)"); gr.addColorStop(0.2, "rgba(255,220,120,0.9)"); gr.addColorStop(0.5, "rgba(255,130,30,0.45)"); gr.addColorStop(1, "rgba(255,80,10,0)"); g.fillStyle = gr; g.beginPath(); g.moveTo(0, h / 2); g.lineTo(w, h * 0.18); g.lineTo(w * 0.8, h / 2); g.lineTo(w, h * 0.82); g.closePath(); g.fill(); g.beginPath(); g.ellipse(40, h / 2, 50, h / 2.2, 0, 0, Math.PI * 2); g.fill(); });
      const flashPlane = new T.Mesh(new T.PlaneGeometry(1.0, 0.5), new T.MeshBasicMaterial({ map: flashTex, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, side: T.DoubleSide }));
      flashPlane.position.set(0.48, 0, 0); gun.add(flashPlane);
      const flashCore = sprite(glowTex); flashCore.position.set(0.06, 0, 0); gun.add(flashCore);
      const flashL = new T.PointLight(0xffb060, 0, 5, 2); flashL.position.set(0.2, 0.1, 0.3); gun.add(flashL);
      const SMK = []; for (let i = 0; i < 10; i++) { const s = sprite(smokeTex, false); s.material.color.set(0x9aa0aa); scene.add(s); SMK.push({ s, a: rnd(), b: rnd(), c: rnd() }); }
      const casing = new T.Mesh(new T.CylinderGeometry(0.03, 0.03, 0.09, 16), std({ color: 0xd8a640, metalness: 0.9, roughness: 0.28 })); scene.add(casing);

      // ---------- bullet: lathe profile along +y, morphs from round nose to mushroom ----------
      const P0 = [[0, 0], [0.05, 0], [0.05, 0.085], [0.047, 0.11], [0.038, 0.13], [0.024, 0.145], [0.001, 0.155]];
      const P1 = [[0, 0], [0.05, 0], [0.052, 0.045], [0.068, 0.065], [0.086, 0.08], [0.082, 0.092], [0.001, 0.095]];
      const bulGeo = {};
      const bulletGeo = (m) => { const q = Math.round(m * 50) / 50; if (!bulGeo[q]) bulGeo[q] = new T.LatheGeometry(P0.map((p, i) => new T.Vector2(p[0] + (P1[i][0] - p[0]) * q, p[1] + (P1[i][1] - p[1]) * q)), 40); return bulGeo[q]; };
      const bulLen = (m) => 0.155 + (0.095 - 0.155) * m;
      const copper = std({ color: 0xc8743a, metalness: 0.9, roughness: 0.28 });
      const mkBullet = (s) => { const g = new T.Group(), inner = new T.Mesh(bulletGeo(0), copper); g.rotation.z = -Math.PI / 2; g.scale.setScalar(s); g.add(inner); scene.add(g); return { g, inner }; };
      const B1 = mkBullet(1);
      // air rings and a pale trail behind the flying bullet
      const RINGS = []; for (let i = 0; i < 5; i++) { const r = new T.Mesh(new T.TorusGeometry(1, 0.012, 6, 48), glowMat(0xcfe0ff)); r.rotation.y = Math.PI / 2; scene.add(r); RINGS.push(r); }
      const trailTex = canvasTex(256, 16, (g, w, h) => { const gr = g.createLinearGradient(0, 0, w, 0); gr.addColorStop(0, "rgba(200,220,255,0)"); gr.addColorStop(1, "rgba(220,235,255,0.55)"); g.fillStyle = gr; g.fillRect(0, 0, w, h); });
      const trail = new T.Mesh(new T.PlaneGeometry(0.9, 0.022), new T.MeshBasicMaterial({ map: trailTex, transparent: true, opacity: 0, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, side: T.DoubleSide })); scene.add(trail);
      const motes = []; for (let i = 0; i < 160; i++) motes.push(-7 + rnd() * 7.5, BY - 0.8 + rnd() * 1.6, -1.2 + rnd() * 2.4);
      const moteG = new T.BufferGeometry(); moteG.setAttribute("position", new T.Float32BufferAttribute(motes, 3));
      const moteP = new T.Points(moteG, new T.PointsMaterial({ color: 0xc8d4ea, size: 2.5, sizeAttenuation: false, transparent: true, opacity: 0.45, depthWrite: false })); scene.add(moteP);
      // hit flash, sparks (steel), threads (fabric), chips (mannequin)
      const hitF = sprite(glowTex); scene.add(hitF);
      const PS = [];
      const addPS = (n, geo, color, kind, add) => { for (let i = 0; i < n; i++) { const m = new T.Mesh(geo, new T.MeshBasicMaterial({ color, transparent: true, depthWrite: false, toneMapped: !add, blending: add ? T.AdditiveBlending : T.NormalBlending })); scene.add(m); PS.push({ m, kind, a: rnd(), b: rnd(), c: rnd(), d: rnd() }); } };
      addPS(80, new T.SphereGeometry(0.005, 6, 4), 0xffc060, "spark", true);
      addPS(46, new T.BoxGeometry(0.06, 0.004, 0.004), 0xdfe6f2, "thread", false);
      addPS(20, new T.BoxGeometry(0.014, 0.01, 0.012), 0xcfc8bd, "chip", false);

      // ---------- woven fibre close-up (far rig) ----------
      const WV = V(0, 40, 0), WS = 0.2, NY = 12, AMP = 0.065;
      const wv = new T.Group(); wv.position.copy(WV); scene.add(wv);
      const yarnTex = canvasTex(64, 64, (g, w) => { g.fillStyle = "#e3ad35"; g.fillRect(0, 0, w, w); g.strokeStyle = "#b9851c"; g.lineWidth = 3; for (let i = -w; i < w * 2; i += 9) { g.beginPath(); g.moveTo(i, 0); g.lineTo(i + w * 0.6, w); g.stroke(); } });
      yarnTex.wrapS = yarnTex.wrapT = T.RepeatWrapping; yarnTex.repeat.set(24, 1);
      const yarnM = std({ map: yarnTex, roughness: 0.5, metalness: 0.15 });
      const yarn = (fn) => { const pts = []; for (let k = 0; k <= 120; k++) pts.push(fn(-1.3 + (2.6 * k) / 120)); const m = new T.Mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts), 160, 0.072, 10, false), yarnM); m.scale.z = 0.42; wv.add(m); return m; };
      const off = (NY - 1) / 2;
      const WARP = [], WEFT = [];
      for (let i = 0; i < NY; i++) { const y0 = (i - off) * WS; WARP.push(yarn((x) => V(x, y0, AMP * Math.cos((Math.PI * (x + off * WS)) / WS + i * Math.PI)))); }
      for (let j = 0; j < NY; j++) { const x0 = (j - off) * WS; WEFT.push(yarn((y) => V(x0, y, -AMP * Math.cos((Math.PI * (y + off * WS)) / WS + j * Math.PI)))); }
      // ---------- stack of 20 sheets ----------
      const ST = V(0, 40, 14), NS = 20;
      const sheetTex = weaveTex(8, "#8a5d12", "#f0c050", "#b8841f");
      sheetTex.repeat.set(3, 3);
      const sheetM = std({ map: sheetTex, roughness: 0.6, metalness: 0.1 });
      const SHEETS = []; for (let i = 0; i < NS; i++) { const s = new T.Mesh(new T.BoxGeometry(1.5, 0.022, 1.5), sheetM); s.position.copy(ST); scene.add(s); SHEETS.push(s); }
      const table = new T.Mesh(new T.BoxGeometry(2.6, 0.1, 2.6), std({ color: 0x2a2e36, roughness: 0.8 })); table.position.copy(ST).add(V(0, -0.06, 0)); scene.add(table);

      // ---------- cutaway of the 20 layers, bullet travels +x (far rig) ----------
      const XC = V(0, 80, 0), NL = 20, GAP = 0.05, TH = 0.034, NB = 4, HR = 1.3;
      const xs = new T.Group(); xs.position.copy(XC); scene.add(xs);
      const layTex = weaveTex(8, "#8a5d12", "#f0c050", "#b8841f"); layTex.repeat.set(5, 5);
      const layM = std({ map: layTex, roughness: 0.6, metalness: 0.1, side: T.DoubleSide, vertexColors: true });
      const edgeM = std({ color: 0xf2c24e, roughness: 0.55, metalness: 0.1, vertexColors: true, side: T.DoubleSide });
      const NU = 26, NV = 52;
      const LAY = [];
      for (let i = 0; i < NL; i++) {
        const pos = [], uv = [], col = [], idx = [];
        for (let a = 0; a <= NU; a++) for (let b = 0; b <= NV; b++) { pos.push(0, -HR + (2 * HR * b) / NV, -HR + (HR * a) / NU); uv.push(a / NU, b / NV); col.push(1, 1, 1); }
        for (let a = 0; a < NU; a++) for (let b = 0; b < NV; b++) { const p = a * (NV + 1) + b; idx.push(p, p + 1, p + NV + 1, p + 1, p + NV + 2, p + NV + 1); }
        const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); g.setAttribute("uv", new T.Float32BufferAttribute(uv, 2)); g.setAttribute("color", new T.Float32BufferAttribute(col, 3)); g.setIndex(idx);
        const m = new T.Mesh(g, layM); xs.add(m);
        const ep = [], ec = [], ei = [];
        for (let b = 0; b <= NV; b++) { ep.push(0, -HR + (2 * HR * b) / NV, 0.001, TH, -HR + (2 * HR * b) / NV, 0.001); ec.push(1, 1, 1, 1, 1, 1); }
        for (let b = 0; b < NV; b++) { const p = 2 * b; ei.push(p, p + 1, p + 2, p + 1, p + 3, p + 2); }
        const eg = new T.BufferGeometry(); eg.setAttribute("position", new T.Float32BufferAttribute(ep, 3)); eg.setAttribute("color", new T.Float32BufferAttribute(ec, 3)); eg.setIndex(ei);
        const e = new T.Mesh(eg, edgeM); xs.add(e);
        const bk = new T.Mesh(g, layM); bk.position.x = TH; xs.add(bk);
        LAY.push({ m, e, bk, x0: i * GAP });
      }
      const B2 = mkBullet(2); B2.g.removeFromParent(); xs.add(B2.g);
      const BITS = []; for (let i = 0; i < NB * 8; i++) { const m = new T.Mesh(new T.BoxGeometry(0.07, 0.008, 0.008), std({ color: 0xf0c050, roughness: 0.6 })); xs.add(m); BITS.push({ m, L: Math.floor(i / 8), a: rnd(), b: rnd(), c: rnd() }); }
      const xsHot = new T.PointLight(0xffd080, 0, 2.5, 2); xs.add(xsHot);

      // ---------- timeline ----------
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      const tSteel = W("l02", "steel"), tStops = W("l02", "stops"), tWay = W("l02", "way"), tHeavy = W("l02", "heavy");
      const tFabric = W("l03", "fabric"), tOne = W("l03", "One"), tRips = W("l03", "rips"), tThrough = W("l03", "through");
      const tWeave = W("l04", "weave"), tFibers = W("l04", "fibers"), tFive = W("l04", "five"), tStack = W("l04", "stack"), tTwenty = W("l04", "twenty");
      const tThey = W("l04", "They"), tStretch = W("l04", "stretch"), tNet = W("l04", "net"), tSpread = W("l04", "spread"), tFlat = W("l04", "flatten"), tStop = W("l04", "stop");
      // hook bullet: a short burst out of the muzzle, then slow motion
      const bxHook = (t) => MUZ.x + 0.45 * eo(prog(t, 0.02, 0.18)) + 1.05 * Math.max(0, t - 0.2);
      // steel: hits the plate face at tStops; fabric: hits the cloth at tRips
      const PFACE = PLX - 0.03, CFACE = -0.25;
      // cutaway: tip position along x
      const XT0 = tStretch - 0.05, XP = LAY[NB].x0 + 0.38, XDUR = tStop + 0.05 - XT0;
      const tipX = (t) => (t < XT0 ? (t - XT0) * (2 * XP / XDUR) : XP * (1 - Math.pow(1 - prog(t, XT0, XDUR), 2)));
      const tearT = []; for (let i = 0; i < NB; i++) { let tt = XT0; while (tipX(tt) < LAY[i].x0 + 0.05 && tt < 40) tt += 0.002; tearT.push(tt); }

      // ---------- camera keyframes (positions may be functions of t) ----------
      const BH = (t) => V(bxHook(t), BY, 0);
      const rel = (dx, dy, dz) => (t) => BH(t).add(V(dx, dy, dz));
      const at = (o, x, y, z) => o.clone().add(V(x, y, z));
      const CAM = [
        [0, V(-7.2, 1.62, 3.2), V(-7.2, 1.5, 0)],
        [0.3, V(-7.15, 1.6, 3.1), V(-7.1, 1.5, 0)],
        [1.1, rel(-0.35, 0.18, 1.15), rel(0.05, 0.02, 0)],
        [2.9, rel(-0.2, 0.15, 1.05), rel(0.08, 0.02, 0)],
        [3.6, rel(-0.3, 0.3, 1.9), rel(0.35, 0.05, 0)],
        [L2 - 1e-4, V(-1.0, 1.75, 5.3), V(-0.95, 1.4, 0)],
        [L2, V(-2.3, 1.8, 2.5), V(-0.3, 1.3, 0)],
        [tStops - 0.35, V(-1.75, 1.62, 1.75), V(-0.35, 1.42, 0)],
        [tWay - 0.2, V(-1.95, 1.6, 2.05), V(-0.35, 1.32, 0)],
        [L3 - 1e-4, V(-2.5, 1.5, 2.7), V(-0.3, 1.05, 0)],
        [L3, V(-2.1, 1.65, 2.3), V(-0.3, 1.3, 0)],
        [tOne, V(-1.6, 1.55, 1.6), V(-0.35, 1.42, 0)],
        [tRips - 0.1, V(-1.05, 1.5, 1.05), V(-0.3, 1.45, 0)],
        [L4 - 1e-4, V(-1.15, 1.52, 1.2), V(-0.28, 1.45, 0)],
        [L4, at(WV, -1.0, -1.4, 2.4), at(WV, 0, 0.05, 0)],
        [tStack - 0.15 - 1e-4, at(WV, 0.9, -0.95, 2.0), at(WV, 0.1, 0.1, 0)],
        [tStack - 0.15, at(ST, 2.0, 2.1, 3.0), at(ST, 0, 0.2, 0)],
        [tThey - 1e-4, at(ST, 1.6, 1.7, 2.5), at(ST, 0, 0.3, 0)],
        [tThey, at(XC, -1.3, 0.9, 3.7), at(XC, 0.45, 0, -0.2)],
        [tNet, at(XC, -0.9, 0.8, 3.2), at(XC, 0.5, 0, -0.2)],
        [tSpread + 0.45, at(XC, -0.5, 1.3, 3.0), at(XC, 0.6, 0, -0.3)],
        [tFlat - 0.1, at(XC, -0.4, 0.6, 2.8), at(XC, 0.5, 0, -0.1)],
        [tFlat + 0.4, at(XC, -0.3, 0.45, 2.5), at(XC, 0.5, 0, 0)],
        [L5 - 1e-4, at(XC, -0.25, 0.42, 2.35), at(XC, 0.5, 0, 0)],
        [L5, V(-4.21, 1.84, 2.07), V(0.12, 2.32, 0.67)],
        [END, V(-4.4, 1.86, 2.17), V(0.12, 2.32, 0.67)],
      ];
      const ev = (p, t) => (typeof p === "function" ? p(t) : p);
      const camAt = (t) => {
        let k = 0; while (k < CAM.length - 1 && t >= CAM[k + 1][0]) k++;
        if (k === CAM.length - 1) return [ev(CAM[k][1], t), ev(CAM[k][2], t)];
        const [t0, p0, q0] = CAM[k], [t1, p1, q1] = CAM[k + 1];
        const a = eio(prog(t, t0, t1 - t0));
        return [ev(p0, t).lerp(ev(p1, t), a), ev(q0, t).lerp(ev(q1, t), a)];
      };

      // ---------- labels ----------
      const LB = {
        plate: [() => torso.localToWorld(V(PFACE, 0.62, -0.2)), -80, -260],
        cloth: [() => torso.localToWorld(V(CFACE, 0.66, -0.2)), -40, -300],
        fiber: [() => wv.localToWorld(V(0.1, 0.3, 0.06)), 60, -330],
        x20: [() => xs.localToWorld(V(LAY[NL - 1].x0 + TH, -0.7, 0)), 40, 300],
        xtorn: [() => xs.localToWorld(V(LAY[1].x0, 0.17, 0)), -160, -260],
        xnet: [() => xs.localToWorld(V(LAY[NB + 2].x0 + 0.2, -0.3, 0)), 40, 330],
        xspread: [() => xs.localToWorld(V(LAY[NL - 1].x0 + TH + 0.05, ringNow, 0)), -120, -200],
        xflat: [() => B2.g.localToWorld(V(0, bulLen(1) * 0.8, 0)), -40, -300],
        xstop: [() => B2.g.localToWorld(V(0, bulLen(1) * 0.5, 0)), 40, 280],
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

      // ---------- per-frame state ----------
      const setBullet = (B, x, y, z, m, spin, vis) => {
        B.g.visible = vis; if (!vis) return;
        B.inner.geometry = bulletGeo(m); B.g.position.set(x, y, z); B.inner.rotation.y = spin;
      };
      const cnt = document.getElementById("v-cnt");
      let ringNow = 0.5;
      const WH = new T.Color(1, 1, 1);
      const renderAt = (t) => {
        const hook = t < L2, steel = t >= L2 && t < L3, fab = t >= L3 && t < L4, macro = t >= L4 && t < L5, fin = t >= L5;
        // range scene only outside the macro shots
        // ----- gun, flash, smoke, casing -----
        gun.visible = hook;
        const fk = prog(t, 0.02, 0.16), fl = t >= 0.02 ? Math.pow(1 - fk, 2) : 0;
        flashPlane.material.opacity = fl; flashPlane.scale.set(0.6 + 0.8 * fk, 0.7 + 0.6 * fk, 1);
        flashCore.material.opacity = fl; flashCore.scale.setScalar(0.35 + 0.5 * fk);
        flashL.intensity = 30 * fl;
        const kick = t > 0.03 ? Math.exp(-(t - 0.03) / 0.12) * Math.min(1, (t - 0.03) / 0.025) : 0;
        gun.rotation.z = 0.16 * kick; slide.position.x = -0.2 * (t > 0.03 ? Math.exp(-(t - 0.03) / 0.07) * Math.min(1, (t - 0.03) / 0.02) : 0);
        SMK.forEach((p) => {
          const age = t - 0.05 - p.a * 0.15, k = clamp(age / 2.6, 0, 1); p.s.visible = hook && age > 0;
          p.s.position.set(MUZ.x + 0.1 + (0.2 + 0.7 * p.b) * Math.sqrt(Math.max(0, age)), MUZ.y + 0.02 + 0.25 * age * p.c, (p.c - 0.5) * 0.3 * age);
          p.s.scale.setScalar(0.12 + 0.7 * Math.sqrt(k)); p.s.material.opacity = 0.32 * (1 - k) * (age > 0 ? 1 : 0);
        });
        const ca = t - 0.06; casing.visible = hook && ca > 0 && ca < 1.2;
        casing.position.set(MUZ.x - 0.36 - 0.5 * ca, MUZ.y + 0.05 + 2.2 * ca - 4.9 * ca * ca, 0.07 + 1.1 * ca); casing.rotation.set(ca * 22, ca * 9, ca * 15);
        // ----- mannequin -----
        const range = !macro;
        torso.visible = base.visible = pole.visible = range; floor.visible = wall.visible = range;
        vest.visible = hook || fin;
        const heavy = steel ? back(prog(t, tWay - 0.15, 0.45)) : 0;
        const rec = fab ? 1 - eo(prog(t, L3 + 0.05, 0.5)) : 0;
        const sink = steel ? heavy : fab ? rec : 0;
        torso.position.y = 0.95 - 0.26 * sink; torso.rotation.z = 0.2 * sink;
        // plate: slides down onto the chest at "steel", falls off when the fabric arrives
        plate.visible = steel || (fab && t < L3 + 0.9);
        const pin = back(prog(t, tSteel - 0.3, 0.4));
        plate.position.set(PLX, 0.5 + 1.2 * (1 - pin), 0);
        if (fab) { const a = t - L3; plate.position.set(PLX - 0.25 * a, 0.5 - 2.2 * a * a, 0); plate.rotation.set(0, 0, 1.2 * a); } else plate.rotation.set(0, 0, 0);
        dent.visible = t >= tStops;
        // fabric
        cloth.visible = fab && t >= tFabric - 0.2;
        const cin = back(prog(t, tFabric - 0.2, 0.4)); cloth.scale.setScalar(Math.max(0.001, cin));
        cloth.material = t >= tRips ? clothB : clothA;
        { const p = clothGeo.attributes.position.array, bk = Math.exp(-Math.max(0, t - tRips) / 0.12) * (t >= tRips - 0.02 ? 1 : 0);
          for (let i = 0; i < p.length; i += 3) { const x = cloth0[i], y = cloth0[i + 1], r2 = x * x + y * y; p[i + 2] = 0.008 * Math.sin(9 * x + 5 * t) * Math.cos(7 * y + 3 * t) - 0.06 * bk * Math.exp(-r2 / 0.006); }
          clothGeo.attributes.position.needsUpdate = true; clothGeo.computeVertexNormals(); }
        crack.visible = fab && t >= tRips + 0.03;
        // ----- bullets -----
        const spin = t * 14;
        B1.g.rotation.set(0, 0, -Math.PI / 2);
        if (hook) {
          const x = bxHook(t); setBullet(B1, x, BY, 0, 0, spin, t > 0.03);
        } else if (steel) {
          if (t < tStops) setBullet(B1, PFACE - 0.155 + (t - tStops) * 3.2, BY, 0, 0, spin, t > tStops - 0.9);
          else { const a = Math.max(0, t - tStops - 0.18), y = Math.max(0.03, BY - 4.9 * a * a); B1.g.visible = true; B1.inner.geometry = bulletGeo(1); B1.g.position.set(PFACE - 0.09 - 0.25 * a, y, 0.06 * a); B1.inner.rotation.y = 0; B1.g.rotation.set(0, 0, -Math.PI / 2 + (y > 0.03 ? 3 * a : 0)); }
        } else if (fab) {
          B1.g.rotation.set(0, 0, -Math.PI / 2);
          const chest = -0.2 + 0.035; // tip slightly buried in the mannequin
          const x = Math.min(chest - 0.155, CFACE - 0.155 + (t - tRips) * 3.2);
          setBullet(B1, x, BY, 0, 0, x < chest - 0.155 ? spin : 0, t > tRips - 0.9);
        } else if (fin) {
          B1.g.rotation.set(0, 0, -Math.PI / 2); setBullet(B1, -0.235 - 0.09 + 0.01, BY + 0.06, 0.05, 1, 0.4, true);
        } else B1.g.visible = false;
        // air rings + trail behind the flying bullet
        const flyX = hook ? bxHook(t) : steel && t < tStops ? B1.g.position.x : fab && t < tRips + 0.02 ? B1.g.position.x : null;
        const flyOn = flyX !== null && B1.g.visible ? 1 : 0;
        RINGS.forEach((r, k) => { const a = (t * 2.2 + k / 5) % 1; r.visible = flyOn > 0; r.position.set((flyX || 0) + 0.1 - a * 0.45, BY, 0); r.scale.setScalar(0.04 + 0.16 * a); r.material.opacity = 0.28 * (1 - a) * flyOn; });
        trail.visible = flyOn > 0; trail.position.set((flyX || 0) - 0.45, BY, 0); trail.material.opacity = 0.6 * flyOn;
        moteP.visible = hook;
        // hit flash + particles
        const hitT = steel ? tStops : fab ? tRips : -9, hitX = steel ? PFACE : CFACE;
        const hf = Math.exp(-Math.max(0, t - hitT) / 0.08) * (t >= hitT ? 1 : 0);
        hitF.visible = hf > 0.01; hitF.position.set(hitX - 0.02, BY, 0.02); hitF.scale.setScalar(steel ? 0.7 : 0.35); hitF.material.opacity = hf;
        PS.forEach((p) => {
          const m = p.m; m.visible = false;
          if (p.kind === "spark" && steel) {
            const age = t - tStops - p.d * 0.06, life = 0.35 + 0.35 * p.a; if (age < 0 || age > life) return;
            m.position.set(PFACE - 0.01 - (0.3 + 1.3 * p.a) * age, BY + (p.b - 0.35) * 2.2 * age - 2.5 * age * age, (p.c - 0.5) * 2.6 * age);
            m.scale.setScalar(1.6 * (1 - age / life) + 0.3); m.material.opacity = 1 - age / life; m.visible = true;
          } else if (p.kind === "thread" && fab) {
            const age = t - tRips, life = 0.8 + 0.3 * p.a; if (age < 0 || age > life) return;
            const ang = p.b * Math.PI * 2, rr = (0.15 + 0.35 * p.c) * age;
            m.position.set(CFACE + (0.05 - 0.35 * p.a) * age, BY + rr * Math.sin(ang) - 0.6 * age * age, rr * Math.cos(ang));
            m.rotation.set(age * 9 * p.a, age * 7, ang); m.material.opacity = 1 - age / life; m.visible = true;
          } else if (p.kind === "chip" && fab) {
            const age = t - tRips - 0.03, life = 0.9; if (age < 0 || age > life) return;
            const ang = p.b * Math.PI * 2;
            m.position.set(-0.22 - (0.3 + 0.5 * p.a) * age, BY + 0.2 * Math.sin(ang) * age + (0.4 * p.c) * age - 2.5 * age * age, 0.25 * Math.cos(ang) * age);
            m.rotation.set(age * 12, age * 8 * p.a, 0); m.material.opacity = 1; m.visible = true;
          }
        });
        // ----- weave close-up -----
        const weaveOn = macro && t < tStack - 0.15; wv.visible = weaveOn;
        if (weaveOn) {
          wv.rotation.set(0, 0, 0.05 * (t - L4));
          WARP.forEach((m, i) => { m.position.x = -3.2 * (1 - eo(prog(t, L4 - 0.1 + i * 0.015, 0.35))); });
          WEFT.forEach((m, j) => { const k = eo(prog(t, tWeave - 0.15 + j * 0.1, 0.45)); m.position.y = -3.2 * (1 - k); m.visible = k > 0; });
        }
        // ----- stack of sheets -----
        const stackOn = macro && t >= tStack - 0.15 && t < tThey; table.visible = stackOn; let landed = 0;
        SHEETS.forEach((s, i) => {
          const t0 = tStack - 0.12 + i * 0.038, k = prog(t, t0, 0.2); s.visible = stackOn && k > 0; if (k >= 1) landed++;
          s.position.set(ST.x + 0.03 * Math.sin(i * 2.1), ST.y + 0.011 + i * 0.024 + 2.2 * Math.pow(1 - k, 2), ST.z + 0.03 * Math.cos(i * 1.7)); s.rotation.y = 0.04 * Math.sin(i * 3.3);
        });
        cnt.textContent = String(landed);
        // ----- cutaway -----
        const xsOn = macro && t >= tThey; xs.visible = xsOn;
        if (xsOn) {
          const tip = tipX(t), m = eo(prog(t, tFlat - 0.1, 0.8)), D = Math.max(0, tip - LAY[NB].x0);
          const w = 0.14 + 1.6 * D; const ring = 0.1 + 1.1 * prog(t, tSpread - 0.2, 1.1), rAmt = prog(t, tSpread - 0.2, 0.2) * (1 - prog(t, tSpread + 0.8, 0.3)); ringNow = ring;
          LAY.forEach((Ly, i) => {
            const p = Ly.m.geometry.attributes.position.array, c = Ly.m.geometry.attributes.color.array, ep = Ly.e.geometry.attributes.position.array, ec = Ly.e.geometry.attributes.color.array;
            const torn = i < NB && t >= tearT[i], kt = torn ? eo(prog(t, tearT[i], 0.25)) : 0;
            const dI = i < NB ? Math.max(0, tip - Ly.x0) : D, wI = i < NB ? 0.1 + 0.6 * dI : w * (1 + 0.06 * (i - NB));
            const disp = (y, z) => {
              const r = Math.sqrt(y * y + z * z);
              if (torn) { const rh = 0.13 * kt + 0.02; return [0.05 + 0.07 * Math.max(0, 1 - (r - rh) / 0.12), r < rh ? rh / Math.max(r, 1e-4) : 1]; }
              const rip = i >= NB ? 0.03 * rAmt * Math.exp(-Math.pow((r - ring) / 0.1, 2)) : 0;
              return [dI * Math.exp(-(r * r) / (wI * wI)) + rip, 1];
            };
            const glow = (y, z) => { const r = Math.sqrt(y * y + z * z); return 1 + (i >= NB ? 4.5 * rAmt * Math.exp(-Math.pow((r - ring) / 0.16, 2)) + 1.2 * Math.min(1, D * 4) * Math.exp(-(r * r) / 0.03) : 0); };
            for (let v = 0; v < p.length; v += 3) {
              const a = Math.floor(v / 3 / (NV + 1)), b = (v / 3) % (NV + 1);
              const y0 = -HR + (2 * HR * b) / NV, z0 = -HR + (HR * a) / NU, [dx, s] = disp(y0, z0);
              p[v] = Ly.x0 + dx; p[v + 1] = y0 * s; p[v + 2] = z0 * s; const g = glow(y0, z0); c[v] = g; c[v + 1] = g; c[v + 2] = g * 0.9;
            }
            for (let b = 0; b <= NV; b++) {
              const y0 = -HR + (2 * HR * b) / NV, [dx, s] = disp(y0, 0), g = glow(y0, 0);
              ep[6 * b] = Ly.x0 + dx; ep[6 * b + 1] = y0 * s; ep[6 * b + 3] = Ly.x0 + dx + TH; ep[6 * b + 4] = y0 * s;
              for (let q = 0; q < 6; q++) ec[6 * b + q] = q % 3 === 2 ? 0.9 * g : g;
            }
            Ly.m.geometry.attributes.position.needsUpdate = true; Ly.m.geometry.attributes.color.needsUpdate = true; Ly.m.geometry.computeVertexNormals();
            Ly.e.geometry.attributes.position.needsUpdate = true; Ly.e.geometry.attributes.color.needsUpdate = true;
          });
          setBullet(B2, tip - 2 * bulLen(m), 0, 0, m, t < tStop ? t * 10 : tStop * 10, true);
          xsHot.position.set(tip, 0.3, 0.5); xsHot.intensity = 1.5 * Math.exp(-Math.max(0, t - XT0) / 1.5) * (t > XT0 ? 1 : 0);
          BITS.forEach((q) => {
            const age = t - tearT[q.L], life = 1.4; q.m.visible = age > 0 && age < life; if (!q.m.visible) return;
            const ang = Math.PI * (0.5 + q.a), rr = (0.25 + 0.5 * q.b) * age;
            q.m.position.set(LAY[q.L].x0 - (0.1 + 0.3 * q.c) * age, rr * Math.sin(ang) - 0.3 * age * age, rr * Math.cos(ang) * 0.5 + 0.05);
            q.m.rotation.set(age * 6 * q.a, age * 5, age * 8 * q.b);
          });
        } else B2.g.visible = false;
        // ----- camera -----
        const [cp, ct] = camAt(t);
        const shk = 0.02 * (Math.exp(-Math.max(0, t - 0.03) / 0.1) * (t > 0.03 ? 1 : 0) + (steel ? Math.exp(-Math.max(0, t - tStops) / 0.12) * (t > tStops ? 1 : 0) : 0));
        camera.position.copy(cp).add(V(shk * Math.sin(t * 91), shk * Math.sin(t * 77 + 2), 0));
        camera.lookAt(ct); camera.updateMatrixWorld();
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      tl.set("#v-hook", { opacity: 1, scale: 1 }, 0);
      tl.fromTo("#v-hook", { scale: 1 }, { scale: 1.04, duration: 1.7, ease: "sine.inOut" }, 0);
      tl.to("#v-hook", { opacity: 0, duration: 0.2 }, 1.85);
      tl.fromTo("#v-slow", { opacity: 0 }, { opacity: 1, duration: 0.25 }, 0.5);
      tl.to("#v-slow", { opacity: 0, duration: 0.2 }, L2 - 0.2);
      show("plate", tSteel + 0.15, tStops - 0.1);
      pill("#v-p0", tStops + 0.1, tWay - 0.25);
      pill("#v-p1", tWay - 0.1, L3 - 0.05);
      show("cloth", tFabric + 0.1, tRips - 0.25);
      pill("#v-p2", tRips + 0.15, L4 - 0.05);
      show("fiber", tFibers, tStack - 0.2);
      pill("#v-p3", tFive - 0.05, tStack - 0.2);
      pill("#v-p4", tStack - 0.12, tThey - 0.05);
      show("x20", tThey + 0.1, tStretch + 0.5);
      show("xtorn", tearT[1] + 0.05, tSpread - 0.1);
      show("xnet", tNet - 0.3, tSpread - 0.1);
      show("xspread", tSpread + 0.1, tFlat - 0.15);
      show("xflat", tFlat + 0.35, tStop - 0.1);
      show("xstop", tStop + 0.05, L5 - 0.05);
      pop("#v-title", W("l05", "bulletproof") - 0.15);
      fade("#v-pat", W("l05", "vest") + 0.3);
      pop("#v-daily", W("l05", "vest") + 0.65);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("bullet-vest", body, ["v-bg", "v-lbls"], js)
print("ok")
