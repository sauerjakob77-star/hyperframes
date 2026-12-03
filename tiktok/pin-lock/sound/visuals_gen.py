from common import write

PILL = "background: rgba(16, 12, 10, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("yours", "YOURS", "#f2c35a"), ("nbr", "NEIGHBOR'S", "#dfe6ee"),
    ("bolt", "BOLT"), ("cyl", "CYLINDER"), ("hous", "HOUSING"), ("plug", "CYLINDER"),
    ("pins", "PINS"), ("spr", "SPRINGS"), ("kp", "KEY PIN", "#f2c35a"), ("dp", "DRIVER PIN", "#dfe6ee"),
    ("edge", "edge of the cylinder", "#ffd23f"),
]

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
    <div id="v-p0" class="center big red" style="top: 1460px; font-size: 54px; opacity: 0"><span style="{PILL}">✗ won't open your door</span></div>
    <div id="v-p1" class="center big red" style="top: 1460px; font-size: 54px; opacity: 0"><span style="{PILL}">✗ anyone can open it</span></div>
    <div id="v-p2" class="center big red" style="top: 1460px; font-size: 54px; opacity: 0"><span style="{PILL}">✗ a screwdriver opens it</span></div>
    <div id="v-p3" class="center big red" style="top: 1460px; font-size: 60px; opacity: 0"><span style="{PILL}">✗ JAMMED</span></div>
    <div id="v-p4" class="center big red" style="top: 1460px; font-size: 54px; opacity: 0"><span style="{PILL}">✗ wrong key: blocked</span></div>
    <div id="v-p5" class="center big" style="top: 1460px; font-size: 60px; color: #5ee08a; opacity: 0"><span style="{PILL}">✓ it turns</span></div>
    <div id="v-title" class="center big" style="top: 760px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE PIN<br /><span class="yellow">TUMBLER LOCK</span></span></div>
    <div id="v-yale" class="center mono" style="top: 975px; font-size: 30px; color: #cdbfb2; opacity: 0">Linus Yale Jr. · patented 1861–65</div>
    <div id="v-part2" class="center big" style="top: 1035px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">part 2: how thieves pick it 🔓</span></div>
'''

js = r'''
      tl.set(["#v-bg", "#v-lbls"], { opacity: 1 }, 0);
      const T = THREE;
      const END = TIMING.duration + 1.5;
      // ---------- tiny deterministic helpers ----------
      const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
      const prog = (t, a, d) => clamp((t - a) / d, 0, 1);
      const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
      const eo = (x) => 1 - Math.pow(1 - x, 3);
      const ei = (x) => x * x * x;
      const back = (x) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
      let seed = 7;
      const rnd = () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let r = Math.imul(seed ^ (seed >>> 15), 1 | seed); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; };

      // ---------- renderer, camera, light ----------
      const canvas = document.getElementById("v-gl");
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
      renderer.setPixelRatio(1);
      renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace;
      renderer.toneMapping = T.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.25;
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = T.PCFShadowMap;
      const scene = new T.Scene();
      scene.fog = new T.Fog(0x2a221e, 26, 70);
      const camera = new T.PerspectiveCamera(34, 1080 / 1920, 0.05, 300);

      // studio environment for metal reflections (softboxes in a dim room)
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

      const key = new T.DirectionalLight(0xffe9d2, 2.4);
      key.castShadow = true;
      key.shadow.mapSize.set(1024, 1024);
      key.shadow.camera.left = -8; key.shadow.camera.right = 8; key.shadow.camera.top = 9; key.shadow.camera.bottom = -2;
      key.shadow.camera.near = 1; key.shadow.camera.far = 40;
      key.shadow.bias = -0.0004;
      key.shadow.radius = 4;
      scene.add(key, key.target);
      scene.add(new T.HemisphereLight(0xffe7cf, 0x2a1f19, 0.55));

      // ---------- materials ----------
      const std = (o) => new T.MeshStandardMaterial(o);
      const woodTex = (() => {
        const c = document.createElement("canvas"); c.width = 256; c.height = 1024;
        const g = c.getContext("2d"); g.fillStyle = "#7b4a2b"; g.fillRect(0, 0, 256, 1024);
        for (let i = 0; i < 90; i++) {
          const x = rnd() * 256, w = 1 + rnd() * 4;
          g.fillStyle = rnd() < 0.5 ? "rgba(60,30,14,0.35)" : "rgba(170,110,70,0.22)";
          g.beginPath(); g.moveTo(x, 0);
          for (let y = 0; y <= 1024; y += 32) g.lineTo(x + Math.sin(y * 0.01 + i) * 6, y);
          g.lineTo(x + w, 1024); g.lineTo(x + w, 0); g.fill();
        }
        const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t;
      })();
      const MAT = {
        brass: std({ color: 0xd8ab4a, metalness: 1, roughness: 0.26 }),
        steel: std({ color: 0xd3d8de, metalness: 1, roughness: 0.2 }),
        chrome: std({ color: 0xe8ecf0, metalness: 1, roughness: 0.12 }),
        dark: std({ color: 0x120e0c, roughness: 0.9 }),
        wood: std({ map: woodTex, roughness: 0.55, metalness: 0, transparent: true }),
        woodPanel: std({ map: woodTex, color: 0xcfb7a6, roughness: 0.5, transparent: true }),
        jamb: std({ color: 0xe7ddd0, roughness: 0.6, transparent: true }),
        wall: std({ color: 0x3a3430, roughness: 0.95 }),
        floor: std({ color: 0x1a1411, roughness: 0.8 }),
        red: std({ color: 0xd2332e, roughness: 0.35 }),
      };
      const mesh = (geo, mat, cast = true) => { const m = new T.Mesh(geo, mat); m.castShadow = cast; m.receiveShadow = true; return m; };

      const floor = mesh(new T.PlaneGeometry(400, 400), MAT.floor, false);
      floor.rotation.x = -Math.PI / 2; scene.add(floor);

      // =====================================================================
      // A) the door
      // =====================================================================
      const A = new T.Group(); scene.add(A);
      const wallL = mesh(new T.BoxGeometry(12, 10, 0.4), MAT.wall); wallL.position.set(-7.95, 5, -0.25); A.add(wallL);
      const wallR = mesh(new T.BoxGeometry(12, 10, 0.4), MAT.wall); wallR.position.set(7.95, 5, -0.25); A.add(wallR);
      const wallT = mesh(new T.BoxGeometry(4, 3.3, 0.4), MAT.wall); wallT.position.set(0, 8.35, -0.25); A.add(wallT);
      const jambL = mesh(new T.BoxGeometry(0.36, 6.75, 0.55), MAT.jamb); jambL.position.set(-1.77, 3.375, 0); A.add(jambL);
      const jambR = mesh(new T.BoxGeometry(0.36, 6.75, 0.55), MAT.jamb); jambR.position.set(1.77, 3.375, 0); A.add(jambR);
      const jambT = mesh(new T.BoxGeometry(3.9, 0.36, 0.55), MAT.jamb); jambT.position.set(0, 6.57, 0); A.add(jambT);
      const keeper = mesh(new T.BoxGeometry(0.06, 0.3, 0.2), MAT.dark, false); keeper.position.set(-1.6, 3.2, 0.2); A.add(keeper);
      const door = mesh(new T.BoxGeometry(3.14, 6.36, 0.22), MAT.wood); door.position.set(0, 3.2, 0); A.add(door);
      [[-0.68, 4.8], [0.68, 4.8], [-0.68, 1.55], [0.68, 1.55]].forEach(([x, y]) => {
        const p = mesh(new T.BoxGeometry(1.0, y > 3 ? 2.3 : 2.1, 0.05), MAT.woodPanel); p.position.set(x, y, 0.13); A.add(p);
      });
      // lever handle under the lock
      const lever = new T.Group(); lever.position.set(-1.05, 2.6, 0.12); A.add(lever);
      const rose = mesh(new T.CylinderGeometry(0.17, 0.17, 0.06, 40), MAT.chrome); rose.rotation.x = Math.PI / 2; lever.add(rose);
      const arm = mesh(new T.BoxGeometry(0.75, 0.09, 0.09), MAT.chrome); arm.position.set(0.33, 0, 0.17); lever.add(arm);
      const neck = mesh(new T.CylinderGeometry(0.05, 0.05, 0.2, 20), MAT.chrome); neck.rotation.x = Math.PI / 2; neck.position.z = 0.1; lever.add(neck);
      // surface bolt (step 1)
      const sb = new T.Group(); A.add(sb);
      const plate = mesh(new T.BoxGeometry(1.0, 0.42, 0.04), MAT.steel); plate.position.set(-0.98, 3.2, 0.13); sb.add(plate);
      const boltS = new T.Group(); boltS.position.set(-1.0, 3.2, 0.2); sb.add(boltS);
      boltS.add(mesh(new T.BoxGeometry(0.85, 0.15, 0.1), MAT.chrome));
      const knob = mesh(new T.CylinderGeometry(0.06, 0.06, 0.22, 20), MAT.chrome); knob.rotation.x = Math.PI / 2; knob.position.set(0.15, 0, 0.12); boltS.add(knob);
      // hidden bolt + cylinder (step 2)
      const boltI = mesh(new T.BoxGeometry(1.1, 0.16, 0.1), MAT.chrome); boltI.position.set(-1.6, 3.2, 0); A.add(boltI);
      const cylA = new T.Group(); cylA.position.set(-1.05, 3.2, 0.11); A.add(cylA);
      const face = mesh(new T.CylinderGeometry(0.27, 0.29, 0.1, 48), MAT.brass); face.rotation.x = Math.PI / 2; face.position.z = 0.05; cylA.add(face);
      const slotA = mesh(new T.BoxGeometry(0.05, 0.26, 0.02), MAT.dark, false); slotA.position.z = 0.105; cylA.add(slotA);
      const sd = new T.Group(); A.add(sd);
      const sdH = mesh(new T.CylinderGeometry(0.11, 0.09, 0.8, 24), MAT.red); sdH.rotation.x = Math.PI / 2; sdH.position.z = 1.35; sd.add(sdH);
      const sdS = mesh(new T.CylinderGeometry(0.035, 0.035, 0.9, 16), MAT.chrome); sdS.rotation.x = Math.PI / 2; sdS.position.z = 0.5; sd.add(sdS);
      const sdT = mesh(new T.BoxGeometry(0.03, 0.18, 0.12), MAT.chrome); sdT.position.z = 0.06; sd.add(sdT);

      // =====================================================================
      // B) the lock, opened up (glass housing, see-through cylinder)
      // =====================================================================
      const BX = 40;
      const B = new T.Group(); B.position.set(BX, 1.42, 0); scene.add(B);
      const PX = [-2, -1, 0, 1, 2];
      const LEN = [0.75, 1.05, 0.85, 1.2, 0.95];
      const RIGHT = LEN.map((l) => 1.0 - l);
      const WRONG = RIGHT.map((h, i) => (i === 2 ? -0.17 : h));
      const REST = -0.25, DRV = 0.7, TOP = 3.1, SHEAR = 1.0;
      // housing: circle around the cylinder plus a tower for the pins, extruded along x
      const hs = new T.Shape();
      const a1 = Math.atan2(1.29, 0.5), a2 = Math.atan2(1.29, -0.5);
      hs.moveTo(0.5, 1.29); hs.lineTo(0.5, 2.85); hs.absarc(0, 2.85, 0.5, 0, Math.PI, false); hs.lineTo(-0.5, 1.29);
      hs.absarc(0, 0, 1.38, a2, a1 + Math.PI * 2, false);
      const hole = new T.Path(); hole.absarc(0, 0, 1.0, 0, Math.PI * 2, true); hs.holes.push(hole);
      const hg = new T.ExtrudeGeometry(hs, { depth: 6.2, bevelEnabled: false, curveSegments: 48 });
      hg.rotateY(Math.PI / 2); hg.translate(-3.1, 0, 0);
      const housing = new T.Mesh(hg, new T.MeshStandardMaterial({ color: 0xbfd6ea, metalness: 0.0, roughness: 0.08, transparent: true, opacity: 0.17, depthWrite: false, side: T.DoubleSide }));
      housing.renderOrder = 3; B.add(housing);
      const hEdges = new T.LineSegments(new T.EdgesGeometry(hg, 25), new T.LineBasicMaterial({ color: 0xe6f1ff, transparent: true, opacity: 0.55 }));
      hEdges.renderOrder = 4; B.add(hEdges);
      // bores, drilled one by one
      const bores = PX.map((x) => {
        const g = new T.CylinderGeometry(0.205, 0.205, TOP - 0.25, 28, 1, true); g.translate(0, -(TOP - 0.25) / 2, 0);
        const m = new T.Mesh(g, new T.MeshBasicMaterial({ color: 0x0c0a09, transparent: true, opacity: 0.28, depthWrite: false, side: T.DoubleSide }));
        m.position.set(x, TOP, 0); m.renderOrder = 2; B.add(m); return m;
      });
      // the plug (the turning cylinder): see-through brass with a solid front face and keyway
      const P = new T.Group(); B.add(P);
      const pg = new T.CylinderGeometry(1.0, 1.0, 6.0, 64, 1, true); pg.rotateZ(Math.PI / 2);
      const plugBody = new T.Mesh(pg, new T.MeshStandardMaterial({ color: 0xe0b85a, metalness: 0.7, roughness: 0.25, transparent: true, opacity: 0.32, depthWrite: false, side: T.DoubleSide }));
      plugBody.renderOrder = 1; P.add(plugBody);
      const fs = new T.Shape(); fs.absarc(0, 0, 1.0, 0, Math.PI * 2, false);
      const kw = new T.Path(); kw.moveTo(-0.11, -0.62); kw.lineTo(0.11, -0.62); kw.lineTo(0.11, 0.27); kw.lineTo(-0.11, 0.27); kw.lineTo(-0.11, -0.62); fs.holes.push(kw);
      const fg = new T.ExtrudeGeometry(fs, { depth: 0.12, bevelEnabled: true, bevelThickness: 0.03, bevelSize: 0.03, bevelSegments: 3, curveSegments: 64 });
      fg.rotateY(Math.PI / 2); fg.translate(3.0, 0, 0);
      P.add(mesh(fg, MAT.brass));
      const backFace = mesh(new T.CylinderGeometry(1.0, 1.0, 0.1, 64), MAT.brass); backFace.rotation.z = Math.PI / 2; backFace.position.x = -3.0; P.add(backFace);
      const tail = mesh(new T.BoxGeometry(0.4, 0.5, 0.25), MAT.steel); tail.position.set(-3.25, -0.55, 0); P.add(tail);
      // pins: key pins (bullet shaped) ride on the key, driver pins on top, springs above
      const kpMat = PX.map(() => MAT.steel.clone());
      const kps = PX.map((x, i) => {
        const L = LEN[i];
        const pts = [new T.Vector2(0, 0), new T.Vector2(0.09, 0.015), new T.Vector2(0.16, 0.1), new T.Vector2(0.17, 0.16), new T.Vector2(0.17, L), new T.Vector2(0, L)];
        const m = mesh(new T.LatheGeometry(pts, 32), kpMat[i]); m.position.x = x; P.add(m); return m;
      });
      const dpg = new T.CylinderGeometry(0.17, 0.17, DRV, 32); dpg.translate(0, DRV / 2, 0);
      const dps = PX.map((x) => { const m = mesh(dpg, MAT.steel); m.position.x = x; B.add(m); return m; });
      class Helix extends T.Curve { getPoint(t, o = new T.Vector3()) { const a = t * 9 * Math.PI * 2; return o.set(0.13 * Math.cos(a), t, 0.13 * Math.sin(a)); } }
      const spg = new T.TubeGeometry(new Helix(), 220, 0.024, 6, false);
      const sps = PX.map((x) => { const m = mesh(spg, MAT.chrome); m.position.x = x; B.add(m); return m; });
      // cut flashes
      const flashG = new T.CylinderGeometry(0.3, 0.3, 0.02, 32);
      const flashes = PX.map((x) => { const m = new T.Mesh(flashG, new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false })); m.position.x = x; m.renderOrder = 6; B.add(m); return m; });
      // the edge of the cylinder (shear line)
      const shearMat = new T.MeshBasicMaterial({ color: 0xffd23f, transparent: true, opacity: 0, depthWrite: false });
      const shear = new T.Mesh(new T.BoxGeometry(6.4, 0.035, 0.6), shearMat); shear.position.y = SHEAR; shear.renderOrder = 5; B.add(shear);
      // drill bit
      const drill = new T.Group(); B.add(drill);
      const dbg = new T.CylinderGeometry(0.19, 0.19, 2.4, 24); dbg.translate(0, 1.2, 0);
      drill.add(mesh(dbg, MAT.chrome));
      const dtip = mesh(new T.ConeGeometry(0.19, 0.25, 24), MAT.chrome); dtip.rotation.x = Math.PI; dtip.position.y = -0.12; drill.add(dtip);
      for (let k = 0; k < 9; k++) { const r = mesh(new T.TorusGeometry(0.19, 0.025, 6, 24), MAT.steel); r.rotation.x = Math.PI / 2 + 0.35; r.position.y = 0.2 + k * 0.24; drill.add(r); }
      const chuck = mesh(new T.CylinderGeometry(0.42, 0.42, 0.9, 32), MAT.dark); chuck.position.y = 2.8; drill.add(chuck);
      // keys
      const keyTop = (H) => {
        const pts = [[-2.85, -0.42]];
        H.forEach((h, i) => { pts.push([PX[i] - 0.13, h], [PX[i] + 0.13, h]); });
        pts.push([2.5, 0.24], [3.15, 0.24]);
        return pts;
      };
      const f = (H, u) => {
        const pts = keyTop(H);
        if (u < pts[0][0] || u > pts[pts.length - 1][0]) return -99;
        for (let k = 1; k < pts.length; k++) if (u <= pts[k][0]) { const [x0, y0] = pts[k - 1], [x1, y1] = pts[k]; return y0 + ((u - x0) / (x1 - x0)) * (y1 - y0); }
        return -99;
      };
      const makeKey = (H, mat) => {
        const s = new T.Shape(); s.moveTo(-2.85, -0.58);
        keyTop(H).forEach(([x, y]) => s.lineTo(x, y));
        s.lineTo(3.15, 0.32); s.lineTo(3.55, 0.75);
        s.absarc(4.4, -0.15, 1.05, Math.PI * 0.72, -Math.PI * 0.72, true);
        s.lineTo(3.15, -0.58); s.lineTo(-2.85, -0.58);
        const hh = new T.Path(); hh.absarc(4.85, -0.15, 0.24, 0, Math.PI * 2, true); s.holes.push(hh);
        const g = new T.ExtrudeGeometry(s, { depth: 0.16, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.02, bevelSegments: 2, curveSegments: 40 });
        g.translate(0, 0, -0.08);
        const grp = new T.Group(); grp.add(mesh(g, mat)); P.add(grp); return grp;
      };
      const keyR = makeKey(RIGHT, MAT.brass);
      const keyW = makeKey(WRONG, MAT.steel);
      // hook: your key and the neighbor's, floating in front of the door
      const kY = keyR.clone(true), kN = keyW.clone(true);
      [kY, kN].forEach((k, i) => { k.scale.setScalar(0.25); k.rotation.z = Math.PI / 2; k.position.set(i ? 0.4 : -0.3, 2.67, 3.5); A.add(k); });

      // ---------- word times ----------
      const tSw = S("l04") + 0.15;
      const tDoor = W("l01", "door"), tAway = S("l02") + 0.2;
      const tBolt = W("l02", "bolt"), tBack = W("l02", "slide", 1);
      const tHide = W("l03", "hide"), tCyl = W("l03", "cylinder"), tSd = W("l03", "screwdriver");
      const tDrill = Math.max(W("l04", "drill"), S("l04") + 1.5), tDrop = W("l04", "drop"), tSpr = W("l04", "Springs"), tJam = W("l04", "jammed");
      const tCut = W("l05", "cut"), tKey = W("l05", "key"), tExact = W("l05", "exactly"), tEdge = W("l05", "edge");
      const tW0 = S("l06"), tBlk = W("l06", "blocks"), tR0 = S("l07"), tLine = W("l07", "lines"), tTurn = W("l07", "turns");

      // ---------- camera path ----------
      const VA = (x, y, z) => new T.Vector3(x, y, z);
      const VB = (x, y, z) => new T.Vector3(BX + x, 1.42 + y, z);
      const CAM = [
        [0, VA(0.2, 3.35, 9.8), VA(0.05, 3.25, 3.5), eio],
        [tAway, VA(0.15, 3.32, 9.3), VA(0.05, 3.25, 3.5), eio],
        [tAway + 1.4, VA(3.0, 3.7, 13.8), VA(-0.1, 3.3, 0), eio],
        [tBolt - 0.1, VA(1.6, 3.5, 6.8), VA(-1.15, 3.15, 0), eio],
        [S("l03") + 0.2, VA(1.5, 3.55, 6.4), VA(-1.1, 3.1, 0), eio],
        [tSd - 0.3, VA(1.7, 3.9, 5.6), VA(-0.95, 3.1, 0), eio],
        [tSw - 0.5, VA(1.2, 3.6, 5.0), VA(-1.05, 3.2, 0), eio],
        [tSw, VA(-1.05, 3.2, 0.42), VA(-1.05, 3.2, 0), ei],
        [tSw + 0.0001, VB(3.6, 0.0, 0.0), VB(2.0, 0.0, 0.0), eio],
        [tSw + 1.6, VB(11.0, 5.6, 15.0), VB(0, 1.2, 0), eo],
        [tDrop - 0.2, VB(8.0, 5.2, 16.5), VB(0, 1.4, 0), eio],
        [tJam - 0.2, VB(6.0, 4.0, 17.5), VB(0, 1.3, 0), eio],
        [tKey - 0.4, VB(2.2, 2.3, 23.5), VB(0.6, 1.1, 0), eio],
        [tEdge, VB(1.6, 2.0, 22.0), VB(0.4, 1.0, 0), eio],
        [tW0 + 0.3, VB(2.6, 2.3, 23.0), VB(0.6, 1.0, 0), eio],
        [tTurn - 0.3, VB(7.0, 3.6, 21.0), VB(0.6, 0.9, 0), eio],
        [S("l08") + 0.8, VB(9.5, 4.2, 22.5), VB(1.2, -0.7, 0), eio],
        [END, VB(8.5, 4.0, 23.5), VB(1.2, -0.7, 0), eio],
      ];
      const camAt = (t) => {
        let k = 0; while (k < CAM.length - 1 && t >= CAM[k + 1][0]) k++;
        if (k === CAM.length - 1) return [CAM[k][1], CAM[k][2]];
        const [t0, p0, q0] = CAM[k], [t1, p1, q1, e] = CAM[k + 1];
        const x = e(prog(t, t0, t1 - t0));
        return [p0.clone().lerp(p1, x), q0.clone().lerp(q1, x)];
      };

      // ---------- labels pinned to 3D points ----------
      const LB = {
        yours: [() => kY.localToWorld(VA(4.4, 0.6, 0)), -50, -190],
        nbr: [() => kN.localToWorld(VA(4.4, 0.6, 0)), 50, -190],
        bolt: [() => boltS.getWorldPosition(new T.Vector3()).add(VA(0.1, 0.05, 0.05)), 170, -230],
        cyl: [() => cylA.getWorldPosition(new T.Vector3()), 150, -230],
        hous: [() => B.localToWorld(VA(-2.0, 2.9, 0.4)), 60, -230],
        plug: [() => B.localToWorld(VA(-2.0, -0.75, 0.75)), 70, 240],
        pins: [() => B.localToWorld(VA(PX[1], 1.6, 0)), -230, -260],
        spr: [() => B.localToWorld(VA(PX[3], 2.6, 0)), 120, -220],
        kp: [() => B.localToWorld(VA(PX[1], 0.15, 0.1)), 110, 330],
        dp: [() => B.localToWorld(VA(PX[3], 1.85, 0.1)), -60, -280],
        edge: [() => B.localToWorld(VA(-1.5, SHEAR, 0.3)), 60, 330],
      };
      const proj = (v) => { const p = v.clone().project(camera); return [(p.x + 1) * 540, (1 - p.y) * 960]; };
      const placeLabels = () => {
        for (const id in LB) {
          const [anchor, dx, dy] = LB[id];
          const el = document.getElementById("lb-" + id);
          const [x, y] = proj(anchor());
          el.style.transform = "translate(" + x.toFixed(1) + "px," + y.toFixed(1) + "px)";
          const line = el.children[1], txt = el.children[2];
          line.style.width = Math.hypot(dx, dy).toFixed(1) + "px";
          line.style.transform = "rotate(" + Math.atan2(dy, dx) + "rad)";
          txt.style.left = dx + (dx < 0 ? 10 : -10) + "px"; txt.style.transform = dx < 0 ? "translateX(-100%)" : "none";
          txt.style.top = dy - 26 + "px";
        }
      };

      // ---------- the frame at time t ----------
      const renderAt = (t) => {
        const inA = t < tSw;
        A.visible = inA; B.visible = !inA;
        const [cp, ct] = camAt(t);
        camera.position.copy(cp); camera.lookAt(ct); camera.updateMatrixWorld();
        const base = inA ? VA(0, 0, 0) : VB(0, -1.42, 0);
        key.position.copy(base).add(VA(5, 12, 9)); key.target.position.copy(base); key.target.updateMatrixWorld();

        if (inA) {
          // the two keys turn slowly in the light, the neighbor's shakes, then both fly off
          const away = ei(prog(t, tAway, 0.9));
          [kY, kN].forEach((k, i) => {
            k.visible = away < 1;
            k.rotation.y = 0.45 * Math.sin(t * 1.3 + i * 1.4);
            const sh = i && t > tDoor && t < tDoor + 0.6 ? 0.05 * Math.sin((t - tDoor) * 60) * (1 - (t - tDoor) / 0.6) : 0;
            k.position.set((i ? 0.4 : -0.3) + sh + (i ? 1 : -1) * away * 2.5, 2.67 + away * 3.5, 3.5);
          });
          // step 1: bolt in, then anyone slides it back
          const e = eio(prog(t, tBolt, 0.45)) - eio(prog(t, tBack + 0.05, 0.45));
          boltS.position.x = -1.0 - 0.55 * e;
          // step 2: hide it inside, turn it with a cylinder
          const h = eio(prog(t, tHide, 0.6));
          MAT.wood.opacity = 1 - 0.68 * h; MAT.woodPanel.opacity = 1 - 0.68 * h; MAT.jamb.opacity = 1 - 0.55 * h;
          sb.visible = h < 1; sb.scale.setScalar(Math.max(0.001, 1 - h));
          boltI.visible = h > 0;
          const c = back(prog(t, tCyl, 0.45));
          cylA.visible = t >= tCyl; cylA.scale.setScalar(Math.max(0.001, c));
          // a screwdriver turns it too
          const s = eo(prog(t, tSd - 0.45, 0.7)), r = eio(prog(t, tSd + 0.45, 0.9));
          sd.visible = t > tSd - 0.45; sd.position.set(-1.05, 3.2, 0.24 + (1 - s) * 4.5); sd.rotation.z = (r * Math.PI) / 2;
          cylA.rotation.z = (r * Math.PI) / 2;
          boltI.position.x = -1.62 + 0.62 * r;
        } else {
          // drilling the bores, one by one
          const dd = (t - tDrill) / 0.34;
          drill.visible = dd > -0.6 && dd < 5.2;
          const i = clamp(Math.floor(dd), 0, 4), ph = clamp(dd - i, 0, 1);
          const depth = dd < 0 ? 0 : dd >= 5 ? 0 : ph < 0.5 ? ph * 2 : 2 - ph * 2;
          drill.position.set(PX[i] + (ph > 0.5 && i < 4 && dd < 5 ? (ph - 0.5) * 2 : 0), TOP + 2.2 - depth * (TOP + 2.2 - 0.25) + (dd < 0 ? -dd * 3 : 0) + (dd > 5 ? (dd - 5) * 3 : 0), 0);
          drill.rotation.y = t * 30;
          bores.forEach((b, k) => { const g = clamp(dd - k, 0, 0.5) * 2; b.visible = g > 0; b.scale.y = Math.max(0.001, g); });
          // pins drop in, springs press them down
          const press = eio(prog(t, tSpr + 0.35, 0.4));
          const rest = -0.1 + (REST + 0.1) * press;
          // which key is in, how far
          const outR = eio(prog(t, tW0 - 0.15, 0.5)), inW = eo(prog(t, tW0 + 0.25, 0.7)), outW = eio(prog(t, tR0, 0.35)), inR2 = eo(prog(t, tR0 + 0.3, 0.55));
          const inR = eo(prog(t, tKey, tExact + 0.35 - tKey));
          const offR = t < tR0 ? 6.6 * (1 - inR) + 6.6 * outR : 6.6 * (1 - inR2);
          const offW = Math.min(6.6, 6.6 * (1 - inW) + 6.6 * outW);
          keyR.visible = offR < 6.5; keyR.position.x = offR;
          keyW.visible = offW < 6.5 && t > tW0; keyW.position.x = offW;
          const activeH = keyW.visible ? WRONG : RIGHT, activeOff = keyW.visible ? offW : offR;
          PX.forEach((x, k) => {
            const drop = 1 - back(prog(t, tDrop + k * 0.1, 0.5));
            const vis = t >= tDrop + k * 0.1;
            const ride = (keyR.visible || keyW.visible) ? f(activeH, x - activeOff) : -99;
            const bottom = Math.max(rest, ride) + drop * 4.2;
            kps[k].visible = vis; dps[k].visible = vis;
            kps[k].position.y = bottom; dps[k].position.y = bottom + LEN[k];
            // the cut: lower part becomes a brass key pin
            const cutK = t >= tCut + k * 0.09;
            kpMat[k].color.set(cutK ? 0xd8ab4a : 0xd3d8de);
            kpMat[k].emissive.set(0x000000);
            const fl = prog(t, tCut + k * 0.09, 0.5);
            flashes[k].position.y = bottom + LEN[k]; flashes[k].material.opacity = fl > 0 && fl < 1 ? 1 - fl : 0; flashes[k].scale.setScalar(1 + fl * 1.2);
            // springs grow down from the top of the bore and stay on the driver pin
            const sg = eo(prog(t, tSpr + k * 0.06, 0.35));
            const dTop = bottom + LEN[k] + DRV, len = Math.max(0.05, (TOP - dTop) * sg);
            sps[k].visible = sg > 0; sps[k].position.y = TOP - len; sps[k].scale.y = len;
          });
          // the wrong pin glows red while it blocks
          if (t > tW0 + 0.6 && t < tR0) { const g = 0.5 + 0.5 * Math.sin((t - tBlk) * 18); kpMat[2].emissive.setRGB(0.55 * g, 0.02, 0.02); }
          // the edge of the cylinder lights up
          const sv = eio(prog(t, tEdge - 0.3, 0.4));
          const ok = prog(t, tLine, 0.3);
          shearMat.opacity = sv * 0.95; shearMat.color.setRGB(1 - 0.63 * ok, 0.82 + 0.06 * ok, 0.25 + 0.29 * ok);
          // turning: jammed wiggles, then the real turn
          let rot = 0;
          const wig = (t0) => { const u = t - t0; return u > 0 && u < 0.9 ? 0.07 * Math.sin(u * Math.PI * 2 * 5) * (1 - u / 0.9) : 0; };
          rot += wig(tJam) + wig(tBlk);
          rot -= (Math.PI / 2) * eio(prog(t, tTurn, 0.8));
          P.rotation.x = rot;
        }
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      show("yours", 0.25, tAway);
      show("nbr", 0.45, tAway);
      pill("#v-p0", tDoor, tAway + 0.2);
      show("bolt", tBolt + 0.2, tHide);
      show("cyl", tCyl + 0.2, tSw - 0.6);
      show("hous", W("l04", "housing"), tDrop - 0.1);
      show("plug", W("l04", "cylinder"), tDrop - 0.1);
      show("pins", tDrop + 0.5, tSpr);
      show("spr", tSpr + 0.4, tJam);
      show("kp", tCut + 0.6, tKey + 0.2);
      show("dp", tCut + 0.8, tKey + 0.2);
      show("edge", tEdge, tW0);
      pill("#v-p1", W("l02", "anyone"), S("l03"));
      pill("#v-p2", tSd + 0.9, tSw - 0.4);
      pill("#v-p3", tJam, S("l05"));
      pill("#v-p4", tBlk, tR0);
      pill("#v-p5", tTurn + 0.2, S("l08") + 0.2);
      pop("#v-title", W("l08", "pin") - 0.1);
      fade("#v-yale", W("l08", "lock.") + 0.2);
      pop("#v-part2", W("l08", "Follow"));
      tl.to(["#v-title", "#v-yale", "#v-part2"], { opacity: 0, duration: 0.25 }, TIMING.duration - 0.2);

      // drive three.js from the seek time
      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("pin-lock", body, ["v-bg", "v-lbls"], js)
print("ok")
