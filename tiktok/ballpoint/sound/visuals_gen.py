from common import write

PILL = "background: rgba(16, 12, 10, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("ink", "INK", "#8fb4ff"), ("tube", "TUBE"), ("thick", "THICK INK", "#8fb4ff"),
    ("ball", "METAL BALL", "#dfe6ee"), ("top", "ink on top", "#8fb4ff"), ("paper", "onto the paper", "#8fb4ff"),
]

def pill(i, text, color="", size=54):
    cls = "center big red" if color == "red" else "center big"
    st = "" if color == "red" else "color: #5ee08a; "
    return f'    <div id="v-p{i}" class="{cls}" style="top: 1460px; font-size: {size}px; {st}opacity: 0"><span style="{PILL}">{text}</span></div>\n'

body = f'''
    <style>
      .lbl {{ position: absolute; left: 0; top: 0; width: 0; height: 0; }}
      .lbl-dot {{ position: absolute; left: -7px; top: -7px; width: 14px; height: 14px; border-radius: 50%; box-shadow: 0 0 0 4px rgba(0, 0, 0, 0.45); }}
      .lbl-line {{ position: absolute; left: 0; top: -1.5px; height: 3px; transform-origin: 0 50%; }}
      .lbl-txt {{ position: absolute; white-space: nowrap; font-family: "JetBrains Mono", monospace; font-weight: 700; font-size: 36px; letter-spacing: 2px;
                  background: rgba(16, 12, 10, 0.82); padding: 4px 16px; border-radius: 12px; }}
    </style>
    <div id="v-bg" class="beat" style="background: radial-gradient(ellipse at 50% 38%, #4d433b 0%, #2a221e 55%, #0f0c0b 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
{pill(0, "✗ it drips", "red", 60)}{pill(1, "✓ no drips")}{pill(2, "✗ too thick: it clogs", "red")}{pill(3, "✓ sealed: no drips")}{pill(4, "✓ it writes", "", 60)}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">BALLPOINT PEN</span></span></div>
    <div id="v-biro" class="center mono" style="top: 815px; font-size: 30px; color: #cdbfb2; opacity: 0"><span style="{PILL}">László Bíró · patented 1938</span></div>
    <div id="v-part2" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">part 2: why it won't write upside down 🙃</span></div>
'''

js = r'''
      tl.set(["#v-bg", "#v-lbls"], { opacity: 1 }, 0);
      const T = THREE;
      const END = TIMING.duration + 1.5;
      const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
      const prog = (t, a, d) => clamp((t - a) / d, 0, 1);
      const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
      const eo = (x) => 1 - Math.pow(1 - x, 3);
      const ei = (x) => x * x * x;
      const back = (x) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
      let seed = 11;
      const rnd = () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let r = Math.imul(seed ^ (seed >>> 15), 1 | seed); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; };

      // ---------- renderer, camera, light ----------
      const canvas = document.getElementById("v-gl");
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
      renderer.setPixelRatio(1);
      renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace;
      renderer.toneMapping = T.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.2;
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = T.PCFShadowMap;
      const scene = new T.Scene();
      scene.fog = new T.Fog(0x2a221e, 22, 60);
      const camera = new T.PerspectiveCamera(34, 1080 / 1920, 0.02, 300);

      const pmrem = new T.PMREMGenerator(renderer);
      const envScene = new T.Scene();
      envScene.add(new T.Mesh(new T.BoxGeometry(20, 20, 20), new T.MeshBasicMaterial({ color: 0x6a6058, side: T.BackSide })));
      const softbox = (w, h, x, y, z, rx, ry, k) => {
        const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(k, k * 0.96, k * 0.9), side: T.DoubleSide }));
        m.position.set(x, y, z); m.rotation.set(rx, ry, 0); envScene.add(m);
      };
      softbox(9, 4, 0, 9.5, 1, Math.PI / 2, 0, 10);
      softbox(4, 7, -9.5, 3, 2, 0, Math.PI / 2, 5);
      softbox(4, 7, 9.5, 2, -2, 0, -Math.PI / 2, 1.4);
      softbox(6, 3, 0, 2, 9.5, 0, Math.PI, 4);
      scene.environment = pmrem.fromScene(envScene, 0.04).texture;

      const key = new T.DirectionalLight(0xffe9d2, 2.3);
      key.castShadow = true;
      key.shadow.mapSize.set(1024, 1024);
      key.shadow.camera.left = -7; key.shadow.camera.right = 7; key.shadow.camera.top = 8; key.shadow.camera.bottom = -4;
      key.shadow.camera.near = 1; key.shadow.camera.far = 40;
      key.shadow.bias = -0.0004;
      key.shadow.radius = 4;
      scene.add(key, key.target);
      scene.add(new T.HemisphereLight(0xffe7cf, 0x2a1f19, 0.6));

      // ---------- textures + materials ----------
      const std = (o) => new T.MeshStandardMaterial(o);
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t; };
      const paperTex = canvasTex(512, 704, (g, w, h) => {
        g.fillStyle = "#f6f3ec"; g.fillRect(0, 0, w, h);
        g.strokeStyle = "rgba(90,140,210,0.45)"; g.lineWidth = 2;
        for (let y = 60; y < h; y += 34) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
        g.strokeStyle = "rgba(220,70,70,0.5)"; g.beginPath(); g.moveTo(70, 0); g.lineTo(70, h); g.stroke();
      });
      const fabric = (base, stitch) => canvasTex(512, 512, (g, w, h) => {
        g.fillStyle = base; g.fillRect(0, 0, w, h);
        for (let y = 0; y < h; y += 4) { g.fillStyle = "rgba(255,255,255," + (0.04 + 0.05 * rnd()) + ")"; g.fillRect(0, y, w, 2); }
        for (let x = 0; x < w; x += 4) { g.fillStyle = "rgba(0,0,40," + (0.03 + 0.04 * rnd()) + ")"; g.fillRect(x, 0, 2, h); }
        if (stitch) {
          g.strokeStyle = "rgba(240,246,255,0.85)"; g.lineWidth = 5; g.setLineDash([16, 10]);
          g.strokeRect(22, 22, w - 44, h - 44);
          g.beginPath(); g.moveTo(22, 64); g.lineTo(w - 22, 64); g.stroke();
        }
      });
      const ballTex = canvasTex(256, 128, (g, w, h) => {
        g.fillStyle = "#cfd5dc"; g.fillRect(0, 0, w, h);
        for (let i = 0; i < 46; i++) {
          g.fillStyle = "rgba(20,32,110," + (0.55 + 0.4 * rnd()) + ")";
          g.beginPath(); g.ellipse(rnd() * w, rnd() * h, 8 + rnd() * 26, 4 + rnd() * 10, rnd() * 3, 0, Math.PI * 2); g.fill();
        }
      });
      const INK_THIN = new T.Color(0x2f6dff), INK_THICK = new T.Color(0x16207a);
      const MAT = {
        brass: std({ color: 0xd8ab4a, metalness: 1, roughness: 0.28, side: T.DoubleSide }),
        brassCut: std({ color: 0xb88a35, metalness: 0.6, roughness: 0.55, side: T.DoubleSide }),
        steel: std({ color: 0xdfe4ea, metalness: 1, roughness: 0.16 }),
        inkyBall: std({ map: ballTex, metalness: 0.85, roughness: 0.25 }),
        ink: std({ color: 0x16207a, roughness: 0.12, metalness: 0.05 }),
        inkCh: std({ color: 0x16207a, roughness: 0.12, metalness: 0.05, side: T.DoubleSide, transparent: true }),
        drop: std({ color: 0x2f6dff, roughness: 0.08, metalness: 0.05 }),
        glass: std({ color: 0xdfeaf2, metalness: 0, roughness: 0.05, transparent: true, opacity: 0.2, depthWrite: false, side: T.DoubleSide }),
        barrel: std({ color: 0xe8f0f6, metalness: 0, roughness: 0.04, transparent: true, opacity: 0.32, depthWrite: false, side: T.DoubleSide }),
        rim: std({ color: 0xeaf2fa, metalness: 0, roughness: 0.1, transparent: true, opacity: 0.5 }),
        blue: std({ color: 0x1f3fb8, roughness: 0.35 }),
        paper: std({ map: paperTex, roughness: 0.9 }),
        desk: std({ color: 0x2b1d15, roughness: 0.75 }),
        shirt: std({ map: fabric("#9fc3e6", false), roughness: 0.95 }),
        pocket: std({ map: fabric("#94badf", true), roughness: 0.95, transparent: true }),
      };
      const mesh = (geo, mat, cast = true) => { const m = new T.Mesh(geo, mat); m.castShadow = cast; m.receiveShadow = true; return m; };

      // =====================================================================
      // the pen: a refill tube, later a metal tip with a ball, then a barrel.
      // local origin = ball centre; tip shapes are drawn from the tip bottom (y = -0.14)
      // =====================================================================
      const RB = 0.14, TB = 1.01, TH = 4.0;
      const makePen = () => {
        const pen = new T.Group();
        const tube = mesh(new T.CylinderGeometry(0.3, 0.3, TH, 48, 1, true), MAT.glass, false); tube.position.y = TB + TH / 2; tube.renderOrder = 3; pen.add(tube);
        [TB, TB + TH].forEach((y) => { const r = mesh(new T.TorusGeometry(0.3, 0.012, 8, 48), MAT.rim, false); r.rotation.x = Math.PI / 2; r.position.y = y; pen.add(r); });
        const icg = new T.CylinderGeometry(0.265, 0.265, 1, 40); icg.translate(0, 0.5, 0);
        const inkCol = mesh(icg, MAT.ink, false); inkCol.position.y = TB + 0.002; pen.add(inkCol);
        // tip (cut away so we can look inside)
        const tip = new T.Group(); tip.position.y = -RB; pen.add(tip);
        const prof = [[0.11, 0.05], [0.13, 0.035], [0.17, 0.13], [0.3, 0.95], [0.3, 1.15], [0.25, 1.15], [0.25, 0.97], [0.06, 0.6], [0.06, 0.27], [0.145, 0.2], [0.145, 0.1], [0.11, 0.05]];
        tip.add(mesh(new T.LatheGeometry(prof.map(([r, y]) => new T.Vector2(r, y)), 64, Math.PI / 2, Math.PI), MAT.brass));
        [1, -1].forEach((s) => {
          const sh = new T.Shape(prof.map(([r, y]) => new T.Vector2(s * r, y)));
          const m = mesh(new T.ShapeGeometry(sh), MAT.brassCut, false); m.position.z = 0.001; tip.add(m);
        });
        const inkP = [[0, 0.281], [0.03, 0.277], [0.06, 0.266], [0.06, 0.6], [0.25, 0.97], [0.25, 1.16], [0, 1.16]];
        const chInk = mesh(new T.LatheGeometry(inkP.map(([r, y]) => new T.Vector2(r, y)), 48, Math.PI / 2, Math.PI), MAT.inkCh, false); tip.add(chInk);
        const inkFace = new T.Shape([...inkP.slice(0, 6).map(([r, y]) => new T.Vector2(r, y)), ...inkP.slice(0, 6).reverse().map(([r, y]) => new T.Vector2(-r, y))]);
        const chFace = mesh(new T.ShapeGeometry(inkFace), MAT.inkCh, false); chFace.position.z = 0.002; tip.add(chFace);
        const ball = mesh(new T.SphereGeometry(RB, 48, 32), MAT.steel); pen.add(ball);
        // barrel with clip and end cap
        const bar = new T.Group(); pen.add(bar);
        const bp = [[0.17, 0.62], [0.2, 0.62], [0.45, 1.5], [0.45, 6.2]];
        const bm = mesh(new T.LatheGeometry(bp.map(([r, y]) => new T.Vector2(r, y)), 56), MAT.barrel, false); bm.renderOrder = 4; bar.add(bm);
        const cap = mesh(new T.CylinderGeometry(0.43, 0.45, 0.45, 48), MAT.blue); cap.position.y = 6.42; bar.add(cap);
        const clip = mesh(new T.BoxGeometry(0.18, 3.7, 0.06), MAT.blue); clip.position.set(0, 4.45, 0.6); bar.add(clip);
        const clipB = mesh(new T.BoxGeometry(0.18, 0.06, 0.2), MAT.blue); clipB.position.set(0, 6.25, 0.52); bar.add(clipB);
        return { pen, tube, inkCol, tip, chInk, chFace, ball, bar };
      };

      // ---------- hook scene: a pen in a shirt pocket (far away at x = -40) ----------
      const HX = -40;
      const H = new T.Group(); H.position.x = HX; scene.add(H);
      const shirt = mesh(new T.PlaneGeometry(16, 18), MAT.shirt, false); shirt.position.set(0, 3, -0.6); H.add(shirt);
      const pocket = mesh(new T.PlaneGeometry(2.1, 2.5), MAT.pocket, false); pocket.position.set(0, 1.25, 0.52); pocket.renderOrder = 5; H.add(pocket);
      const hp = makePen(); hp.inkCol.scale.y = 3.6; H.add(hp.pen);

      // ---------- build scene: paper on a desk ----------
      const desk = mesh(new T.PlaneGeometry(400, 400), MAT.desk, false); desk.rotation.x = -Math.PI / 2; scene.add(desk);
      const paper = mesh(new T.PlaneGeometry(8.5, 11.5), MAT.paper, false); paper.rotation.x = -Math.PI / 2; paper.position.set(0.6, 0.004, -2.2); scene.add(paper);
      const P = makePen(); scene.add(P.pen);
      P.bar.rotation.y = Math.PI;
      // drips + splats
      const ND = 7;
      const dropG = new T.SphereGeometry(0.12, 24, 16);
      const drops = [], splats = [];
      for (let i = 0; i < ND; i++) {
        const d = mesh(dropG, MAT.drop, false); scene.add(d); drops.push(d);
        const sm = new T.MeshStandardMaterial({ color: 0x2f6dff, roughness: 0.15, transparent: true });
        const s = new T.Mesh(new T.CircleGeometry(1, 40), sm); s.rotation.x = -Math.PI / 2;
        s.position.set((rnd() - 0.5) * 0.5, 0.008 + i * 0.0006, (rnd() - 0.5) * 0.5); s.userData.r = 0.3 + rnd() * 0.18; scene.add(s); splats.push(s);
      }
      const blob = mesh(new T.SphereGeometry(0.27, 32, 20), MAT.ink, false); scene.add(blob);
      // the written line, revealed as the pen moves
      const X0 = -1.3, X1 = 1.9, NL = 260;
      const pathAt = (s) => [X0 + (X1 - X0) * s, 0.16 * Math.sin(s * Math.PI * 5)];
      const lp = [], li = [];
      for (let k = 0; k <= NL; k++) {
        const s = k / NL, [x, z] = pathAt(s), [x2, z2] = pathAt(Math.min(1, s + 0.001));
        let nx = -(z2 - z), nz = x2 - x; const n = Math.hypot(nx, nz) || 1; nx /= n; nz /= n;
        lp.push(x + nx * 0.065, 0.012, z + nz * 0.065, x - nx * 0.065, 0.012, z - nz * 0.065);
        if (k < NL) { const a = 2 * k; li.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); }
      }
      const lg = new T.BufferGeometry(); lg.setAttribute("position", new T.Float32BufferAttribute(lp, 3)); lg.setIndex(li); lg.computeVertexNormals();
      const line = new T.Mesh(lg, new T.MeshStandardMaterial({ color: 0x16207a, roughness: 0.3, side: T.DoubleSide })); scene.add(line);
      const flash = new T.Mesh(new T.SphereGeometry(0.3, 24, 16), new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false })); flash.renderOrder = 9; scene.add(flash);

      // ---------- word times ----------
      const tAway = S("l02");
      const tFill = W("l02", "Fill"), tDrip = W("l02", "But") - 0.15;
      const tThick = W("l03", "thick"), tNo = W("l03", "No"), tDrag = W("l03", "But"), tClog = W("l03", "clogs");
      const tPlug = W("l04", "plug"), tBall = W("l04", "ball"), tSeal = W("l04", "seals");
      const tWrite = W("l05", "write"), tRoll = W("l05", "rolls"), tTop = W("l05", "top"), tPaper = W("l05", "paper");
      const tYou = W("l06", "You"), tEnd5 = tPaper + 0.7;
      const HY = 1.6;

      // ---------- pen pose at time t (build scene) ----------
      const penPose = (t) => {
        let x = 0, y = HY, z = 0, tilt = 0;
        // step 2: lower the open tube onto the paper and drag it
        const dn = eio(prog(t, tDrag, 0.45)), up = eio(prog(t, tPlug - 0.2, 0.5));
        y = HY + (-(TB) + 0.01 - HY) * dn * (1 - up);
        const dr = eio(prog(t, tDrag + 0.45, Math.max(0.6, tClog - tDrag - 0.3)));
        x = (-0.5 + 1.6 * dr) * (1 - up) + 0 * up;
        x = dn > 0 ? x : 0;
        if (dn > 0 && dr < 1) x += 0.012 * Math.sin(t * 70) * (1 - up);
        // step 4: write
        const w = eio(prog(t, tWrite - 0.1, 0.55));
        const s = eio(prog(t, tRoll, tEnd5 - tRoll));
        if (w > 0) {
          const [px, pz] = pathAt(s);
          x = x * (1 - w) + px * w; z = pz * w; y = y * (1 - w) + RB * w; tilt = -0.32 * w;
        }
        // ending: stand up, keep the tip on the paper
        const st = eio(prog(t, tYou - 0.1, 0.8));
        tilt *= 1 - st;
        return { x, y, z, tilt, s, w, st };
      };

      // ---------- camera ----------
      const V = (x, y, z) => new T.Vector3(x, y, z);
      const VH = (x, y, z) => new T.Vector3(HX + x, y, z);
      // follow = how much the camera rides along with the pen (writing phase)
      const CAM = [
        [0, VH(0.5, 4.0, 10.6), VH(0, 3.4, 0), eio, 0],
        [tAway, VH(0.3, 1.8, 5.2), VH(0, 1.3, 0), eio, 0],
        [tAway + 0.0001, V(0.2, 3.0, 4.2), V(0, 3.0, 0), eio, 0],
        [tAway + 1.2, V(0.6, 4.6, 13.6), V(0.2, 3.2, 0), eo, 0],
        [tDrag - 0.1, V(0.8, 4.4, 13.0), V(0.3, 2.9, 0), eio, 0],
        [tDrag + 0.7, V(2.0, 5.2, 9.8), V(0.5, 0.9, 0), eio, 0],
        [tPlug, V(1.0, 3.6, 9.4), V(0.2, 2.3, 0), eio, 0],
        [tBall + 0.1, V(0.35, 2.0, 4.6), V(0, 1.75, 0), eio, 0],
        [tSeal + 0.7, V(0.25, 1.85, 3.0), V(0, 1.72, 0), eio, 0],
        [tWrite + 0.5, V(0.3, 1.35, 3.6), V(0.05, 0.55, 0), eio, 1],
        [tRoll + 0.5, V(0.3, 1.0, 3.2), V(0.0, 0.45, 0), eio, 1],
        [tPaper + 0.4, V(0.35, 1.05, 3.3), V(-0.15, 0.45, 0), eio, 1],
        [tYou + 0.9, V(2.6, 4.9, 17.0), V(0.5, 2.9, 0), eio, 0],
        [END, V(2.3, 4.7, 17.6), V(0.5, 2.85, 0), eio, 0],
      ];
      const camAt = (t, pose) => {
        let k = 0; while (k < CAM.length - 1 && t >= CAM[k + 1][0]) k++;
        const fo = (kk) => CAM[kk][4] ? V(pose.x, 0, pose.z) : V(0, 0, 0);
        if (k === CAM.length - 1) return [CAM[k][1].clone().add(fo(k)), CAM[k][2].clone().add(fo(k))];
        const [t0, p0, q0] = CAM[k], [t1, p1, q1, e] = CAM[k + 1];
        const a = e(prog(t, t0, t1 - t0));
        const f0 = fo(k), f1 = fo(k + 1);
        return [p0.clone().add(f0).lerp(p1.clone().add(f1), a), q0.clone().add(f0).lerp(q1.clone().add(f1), a)];
      };

      // ---------- labels pinned to 3D points ----------
      const LB = {
        ink: [() => hp.pen.localToWorld(V(0.2, 3.3, 0.2)), 190, -150],
        tube: [() => P.pen.localToWorld(V(0.3, 4.3, 0)), 150, -120],
        thick: [() => P.pen.localToWorld(V(0.25, 2.2, 0.2)), 170, -140],
        ball: [() => P.pen.localToWorld(V(0.1, -0.05, 0.1)), 170, 170],
        top: [() => P.pen.localToWorld(V(-0.02, 0.15, 0.02)), -240, -300],
        paper: [() => { const [x, z] = pathAt(Math.max(0, P.pen.userData.s - 0.12)); return V(x, 0.01, z); }, 40, 230],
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

      // ---------- the frame at time t ----------
      const renderAt = (t) => {
        const inH = t < tAway;
        H.visible = inH; desk.visible = !inH; P.pen.visible = !inH; paper.visible = !inH; line.visible = !inH;
        const pose = penPose(t);
        P.pen.userData.s = pose.s;
        const [cp, ct] = camAt(t, pose);
        camera.position.copy(cp); camera.lookAt(ct); camera.updateMatrixWorld();
        const base = inH ? VH(0, 0, 0) : V(0, 0, 0);
        key.position.copy(base).add(V(5, 12, 9)); key.target.position.copy(base); key.target.updateMatrixWorld();

        // ink colour: thin and bright for the first try, thick and dark from then on
        const th = prog(t, tThick, 0.5);
        MAT.ink.color.copy(inH ? INK_THICK : INK_THIN.clone().lerp(INK_THICK, th));
        MAT.inkCh.opacity = inH ? 1 : eo(prog(t, tSeal - 0.15, 0.45));
        const inky = inH || t > tSeal + 0.2;
        P.ball.material = inky ? MAT.inkyBall : MAT.steel; hp.ball.material = MAT.inkyBall;

        if (inH) {
          // the pen slides into the pocket, then the pocket turns see-through
          const sl = eo(prog(t, 0, 0.9));
          hp.pen.position.set(0, 0.45 + 0.7 * (1 - sl), 0.0);
          hp.pen.rotation.y = 0;
          MAT.pocket.opacity = 1 - 0.72 * eio(prog(t, 0.95, 0.5));
          drops.forEach((d) => (d.visible = false)); splats.forEach((s) => (s.visible = false)); blob.visible = false; flash.material.opacity = 0;
          line.geometry.setDrawRange(0, 0);
        } else {
          P.pen.position.set(pose.x, pose.y, pose.z); P.pen.rotation.z = pose.tilt;
          // step 1: tube appears, fills with thin ink, ink drips out
          const ap = back(prog(t, tAway + 0.05, 0.5));
          P.tube.scale.setScalar(Math.max(0.001, ap));
          const fill = eio(prog(t, tFill, 0.9));
          const used = clamp((t - tDrip) / (ND * 0.3), 0, 1) * (1 - eio(th));
          P.inkCol.visible = fill > 0.01; P.inkCol.scale.y = Math.max(0.001, 3.6 * fill - 1.0 * used);
          const tb = HY + TB - RB * 0;
          drops.forEach((d, i) => {
            const t0 = tDrip + i * 0.3, u = t - t0;
            const grow = clamp(u / 0.22, 0, 1), fall = Math.max(0, u - 0.22);
            const yb = tb - 0.1 * grow, y = yb - 7 * fall * fall;
            d.visible = u > 0 && y > 0.05 && t < tThick + 0.3;
            d.position.set(splats[i].position.x * 0.25, y, splats[i].position.z * 0.25);
            d.scale.set(0.7 + 0.3 * grow, (0.7 + 0.3 * grow) * (1 + Math.min(0.5, fall * 2)), 0.7 + 0.3 * grow);
            const land = t0 + 0.22 + Math.sqrt(yb / 7);
            const g = eo(prog(t, land, 0.22));
            const s = splats[i]; s.visible = g > 0; s.scale.setScalar(Math.max(0.001, g * s.userData.r));
            s.material.opacity = 1 - eio(prog(t, tThick + 0.2, 0.5));
          });
          // step 2: thick ink bulges at the opening but does not fall
          const bl = back(prog(t, tThick + 0.35, 0.5)) * (1 - eio(prog(t, tDrag, 0.3)));
          blob.visible = bl > 0.01 && t < tPlug;
          blob.position.set(pose.x, pose.y + TB - 0.04, 0);
          blob.scale.set(bl * (1 + 0.04 * Math.sin(t * 6)), bl * 0.45 * (1 + 0.06 * Math.sin(t * 6 + 1)), bl);
          // step 3: the metal tip and its ball
          const tp = back(prog(t, tPlug, 0.5));
          P.tip.visible = t >= tPlug; P.tip.position.y = -RB - 2.6 * (1 - tp);
          const bb = eio(prog(t, tBall, 0.45));
          P.ball.visible = t >= tBall; P.ball.position.set(0.9 * (1 - bb), -1.9 * (1 - bb), 0.4 * (1 - bb));
          const fl = prog(t, tBall + 0.45, 0.45);
          flash.position.copy(P.pen.localToWorld(V(0, 0, 0))); flash.material.opacity = fl > 0 && fl < 1 ? 0.8 * (1 - fl) : 0; flash.scale.setScalar(0.5 + fl * 1.5);
          // step 4: the ball rolls along the line it draws
          const [lx, lz] = pathAt(pose.s);
          P.ball.rotation.set(pose.w > 0 ? (lz - pathAt(0)[1]) / RB : 0, 0, pose.w > 0 ? -(lx - X0) / RB : 0);
          const k = pose.w > 0 && t > tRoll ? Math.floor(pose.s * NL) : 0;
          line.geometry.setDrawRange(0, 6 * k);
          // ending: the barrel slides over the refill
          const bs = eio(prog(t, tYou, 0.7));
          P.bar.visible = bs > 0; P.bar.position.y = 7.5 * (1 - bs);
        }
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      show("ink", 1.15, tAway - 0.05);
      show("tube", tAway + 0.9, tDrip + 0.3);
      pill("#v-p0", W("l02", "drips"), S("l03") + 0.3);
      show("thick", tThick + 0.3, tDrag);
      pill("#v-p1", tNo, tDrag);
      pill("#v-p2", tClog, tPlug);
      show("ball", tBall + 0.5, tWrite - 0.2);
      pill("#v-p3", tSeal + 0.3, S("l05"));
      show("top", tTop - 0.3, tYou - 0.2);
      show("paper", W("l05", "paints"), tYou - 0.2);
      pill("#v-p4", tPaper, tYou + 0.1);
      pop("#v-title", W("l06", "ballpoint") - 0.1);
      fade("#v-biro", W("l06", "pen") + 0.2);
      pop("#v-part2", W("l06", "Follow"));
      tl.to(["#v-title", "#v-biro", "#v-part2"], { opacity: 0, duration: 0.25 }, TIMING.duration - 0.2);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("ballpoint", body, ["v-bg", "v-lbls"], js)
print("ok")
