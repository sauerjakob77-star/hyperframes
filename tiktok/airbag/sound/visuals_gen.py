from common import write

PILL = "background: rgba(16, 12, 10, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("fold", "FOLDED BAG"), ("pump", "PUMP"), ("charge", "CHEMICAL CHARGE", "#ffb347"),
    ("holes", "HOLES", "#ffd23f"), ("gas", "gas escapes", "#bfe3ff"),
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
                  background: rgba(16, 12, 10, 0.82); padding: 4px 16px; border-radius: 12px; }}
    </style>
    <div id="v-bg" class="beat" style="background: radial-gradient(ellipse at 50% 40%, #3b4250 0%, #1c2028 55%, #0a0b0e 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
    <div id="v-hud" class="mono" style="position: absolute; right: 60px; top: 540px; font-size: 52px; font-weight: 800; color: #ffffff; opacity: 0"><span style="{PILL}">⏱ <span id="v-ms">0.000</span> s</span></div>
    <div id="v-slow" class="mono" style="position: absolute; left: 60px; top: 552px; font-size: 30px; color: #ffd23f; opacity: 0"><span style="{PILL}">slow motion</span></div>
{pill(0, "✗ in your way", True, 60)}{pill(1, "✗ way too slow", True, 60)}{pill(2, "✓ full in 0.03 s")}{pill(3, "✗ hits like a wall", True)}{pill(4, "✓ catches you softly")}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">AIRBAG</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #cdbfb2; opacity: 0"><span style="{PILL}">first patented 1953</span></div>
    <div id="v-daily" class="center big" style="top: 885px; font-size: 40px; color: #ffd23f; opacity: 0"><span style="{PILL}">a new one every day 📅</span></div>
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
      let seed = 9;
      const rnd = () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let r = Math.imul(seed ^ (seed >>> 15), 1 | seed); r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r; return ((r ^ (r >>> 14)) >>> 0) / 4294967296; };

      const canvas = document.getElementById("v-gl");
      const renderer = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
      renderer.setPixelRatio(1);
      renderer.setSize(1080, 1920, false);
      renderer.outputColorSpace = T.SRGBColorSpace;
      renderer.toneMapping = T.ACESFilmicToneMapping;
      renderer.toneMappingExposure = 1.15;
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = T.PCFShadowMap;
      const scene = new T.Scene();
      const camera = new T.PerspectiveCamera(34, 1080 / 1920, 0.02, 100);
      const pmrem = new T.PMREMGenerator(renderer);
      const envScene = new T.Scene();
      envScene.add(new T.Mesh(new T.BoxGeometry(20, 20, 20), new T.MeshBasicMaterial({ color: 0x5a6070, side: T.BackSide })));
      const softbox = (w, h, x, y, z, rx, ry, k) => {
        const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(k, k, k * 0.97), side: T.DoubleSide }));
        m.position.set(x, y, z); m.rotation.set(rx, ry, 0); envScene.add(m);
      };
      softbox(9, 4, 0, 9.5, 1, Math.PI / 2, 0, 8);
      softbox(4, 7, -9.5, 3, 2, 0, Math.PI / 2, 4);
      softbox(6, 3, 0, 2, 9.5, 0, Math.PI, 4);
      scene.environment = pmrem.fromScene(envScene, 0.04).texture;
      const key = new T.DirectionalLight(0xfff2e2, 2.3);
      key.position.set(1.5, 4, 3); key.castShadow = true; key.shadow.mapSize.set(1024, 1024);
      key.shadow.camera.left = -2; key.shadow.camera.right = 2; key.shadow.camera.top = 3; key.shadow.camera.bottom = -1; key.shadow.bias = -0.0005;
      scene.add(key, key.target);
      scene.add(new T.HemisphereLight(0xe6edf8, 0x1a1d24, 0.7));
      const glow = new T.PointLight(0xff8a2a, 0, 2.5, 1.5); scene.add(glow);

      const std = (o) => new T.MeshStandardMaterial(o);
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      // crash test dummy head: yellow with the black/yellow target on the side facing the camera
      const headTex = canvasTex(512, 256, (g, w, h) => {
        g.fillStyle = "#f2c230"; g.fillRect(0, 0, w, h);
        const cx = w * 0.25, cy = h * 0.5, r = 46;
        [[0, 0.5, "#111"], [0.5, 1, "#f2c230"], [1, 1.5, "#111"], [1.5, 2, "#f2c230"]].forEach(([a, b, c]) => { g.fillStyle = c; g.beginPath(); g.moveTo(cx, cy); g.arc(cx, cy, r, a * Math.PI, b * Math.PI); g.fill(); });
        g.strokeStyle = "#111"; g.lineWidth = 5; g.beginPath(); g.arc(cx, cy, r, 0, Math.PI * 2); g.stroke();
      });
      const MAT = {
        dummy: std({ color: 0xf2c230, roughness: 0.45, metalness: 0.05 }),
        head: std({ map: headTex, roughness: 0.4 }),
        joint: std({ color: 0x1b1c20, roughness: 0.5, metalness: 0.4 }),
        seat: std({ color: 0x2b2f38, roughness: 0.85 }),
        dash: std({ color: 0x23262d, roughness: 0.7 }),
        wheel: std({ color: 0x18191c, roughness: 0.5 }),
        hub: std({ color: 0x2c2f36, roughness: 0.45, metalness: 0.3 }),
        chrome: std({ color: 0xd9dee5, metalness: 1, roughness: 0.2 }),
        glass: std({ color: 0xa9c4dd, roughness: 0.05, transparent: true, opacity: 0.18, depthWrite: false, side: T.DoubleSide }),
        bag: std({ color: 0xf1f0ea, roughness: 0.85, side: T.DoubleSide }),
        pillow: std({ color: 0xd9644a, roughness: 0.9 }),
        floor: std({ color: 0x15171c, roughness: 0.9 }),
        hole: new T.MeshBasicMaterial({ color: 0x14161b }),
        puff: new T.MeshBasicMaterial({ color: 0xe8f2ff, transparent: true, opacity: 0.5, depthWrite: false }),
        cone: new T.MeshBasicMaterial({ color: 0xffe27a, transparent: true, opacity: 0.18, depthWrite: false, side: T.DoubleSide }),
        fire: new T.MeshBasicMaterial({ color: 0xffa040, transparent: true, opacity: 0, depthWrite: false }),
        red: new T.MeshBasicMaterial({ color: 0xff3b30, transparent: true, opacity: 0, depthWrite: false }),
      };
      const mesh = (geo, mat, cast = true) => { const m = new T.Mesh(geo, mat); m.castShadow = cast; m.receiveShadow = true; return m; };
      const V = (x, y, z) => new T.Vector3(x, y, z);
      const segG = new T.CylinderGeometry(1, 1, 1, 16);
      const seg = (mat, r) => { const m = mesh(segG, mat); m.userData.r = r; return m; };
      const setSeg = (m, a, b) => {
        const d = b.clone().sub(a), L = d.length();
        m.position.copy(a).add(b).multiplyScalar(0.5);
        m.scale.set(m.userData.r, Math.max(0.0001, L), m.userData.r);
        m.quaternion.setFromUnitVectors(V(0, 1, 0), d.normalize());
      };

      // ---------- car interior (side cutaway, car faces +x) ----------
      const floor = mesh(new T.PlaneGeometry(30, 30), MAT.floor, false); floor.rotation.x = -Math.PI / 2; floor.position.y = 0.1; scene.add(floor);
      const cushion = mesh(new T.BoxGeometry(0.55, 0.14, 0.5), MAT.seat); cushion.position.set(-0.1, 0.46, 0); scene.add(cushion);
      const backrest = mesh(new T.BoxGeometry(0.13, 0.75, 0.5), MAT.seat); backrest.position.set(-0.36, 0.88, 0); backrest.rotation.z = 0.2; scene.add(backrest);
      const headrest = mesh(new T.BoxGeometry(0.1, 0.18, 0.28), MAT.seat); headrest.position.set(-0.49, 1.38, 0); headrest.rotation.z = 0.2; scene.add(headrest);
      const dash = mesh(new T.BoxGeometry(0.7, 0.28, 1.4), MAT.dash); dash.position.set(1.05, 0.92, 0); scene.add(dash);
      const glass = mesh(new T.PlaneGeometry(0.9, 1.4), MAT.glass, false); glass.position.set(1.05, 1.38, 0); glass.rotation.set(0, Math.PI / 2, 0); glass.rotation.z = 0; scene.add(glass);
      glass.rotation.set(0, 0, 0); glass.lookAt(V(2, 2.3, 0)); glass.position.set(1.1, 1.42, 0);
      // steering wheel, tilted towards the driver
      const HUB = V(0.52, 1.0, 0), TILT = -0.45;
      const NRM = V(-Math.cos(TILT), -Math.sin(TILT), 0);  // points from the hub to the driver
      const WG = new T.Group(); WG.position.copy(HUB); WG.rotation.z = TILT; scene.add(WG);
      const ring = mesh(new T.TorusGeometry(0.19, 0.022, 14, 64), MAT.wheel); ring.rotation.y = Math.PI / 2; WG.add(ring);
      const hub = mesh(new T.CylinderGeometry(0.075, 0.085, 0.07, 32), MAT.hub); hub.rotation.z = Math.PI / 2; hub.position.x = -0.01; WG.add(hub);
      [0, 1, 2].forEach((k) => { const a = (k / 3) * Math.PI * 2 + Math.PI / 2; const s = seg(MAT.wheel, 0.014); WG.add(s); setSeg(s, V(0, 0, 0), V(0, Math.sin(a) * 0.19, Math.cos(a) * 0.19)); });
      const column = seg(MAT.hub, 0.035); scene.add(column); setSeg(column, HUB, V(0.85, 0.86, 0));
      // chemical charge in the hub (shown cut open)
      const charge = mesh(new T.CylinderGeometry(0.035, 0.035, 0.06, 20), MAT.chrome); charge.rotation.z = Math.PI / 2; charge.position.x = -0.03; WG.add(charge);
      const fire = new T.Mesh(new T.SphereGeometry(0.08, 20, 14), MAT.fire); fire.position.x = -0.06; fire.renderOrder = 9; WG.add(fire);
      // the bag: a slightly lumpy fabric ellipsoid growing out of the hub along -x (towards the driver)
      const bagG = new T.SphereGeometry(1, 64, 40);
      { const p = bagG.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); const k = 1 + 0.035 * Math.sin(6 * Math.atan2(z, y) + 3 * x) * Math.cos(5 * y + 2 * z); p.setXYZ(i, x * k, y * k, z * k); } bagG.computeVertexNormals(); }
      const BAG = new T.Group(); WG.add(BAG);
      const bag = mesh(bagG, MAT.bag); BAG.add(bag);
      const holes = [1, -1].map((s) => { const h = new T.Mesh(new T.CircleGeometry(0.13, 24), MAT.hole); h.position.set(0.35, 0.05, s * 1.03); h.lookAt(V(0.35, 0.05, s * 3)); bag.add(h); return h; });
      const RX = 0.19, RY = 0.3, RZ = 0.3;
      // pillow (step 1) and pump (step 2)
      const pillow = mesh(new T.SphereGeometry(1, 32, 20), MAT.pillow); pillow.scale.set(0.09, 0.2, 0.24); pillow.position.x = -0.09; WG.add(pillow);
      const pump = new T.Group(); pump.position.set(0.78, 0.12, 0.8); scene.add(pump);
      const barrel = mesh(new T.CylinderGeometry(0.045, 0.045, 0.6, 24), MAT.chrome); barrel.position.y = 0.3; pump.add(barrel);
      const rod = mesh(new T.CylinderGeometry(0.012, 0.012, 0.4, 12), MAT.chrome); pump.add(rod);
      const handle = mesh(new T.BoxGeometry(0.3, 0.04, 0.05), MAT.wheel); pump.add(handle);
      const hose = seg(MAT.wheel, 0.012); scene.add(hose);
      // view cone (step 1)
      const coneG = new T.ConeGeometry(0.16, 1, 32, 1, true); coneG.translate(0, -0.5, 0);
      const cone = new T.Mesh(coneG, MAT.cone); cone.renderOrder = 7; scene.add(cone);

      // ---------- dummy: torso pivots forward at the hip ----------
      const HIP = V(-0.2, 0.58, 0);
      const D = new T.Group(); D.position.copy(HIP); scene.add(D);
      const torso = mesh(new T.CapsuleGeometry(0.15, 0.32, 8, 24), MAT.dummy); torso.position.set(-0.03, 0.3, 0); torso.rotation.z = 0.12; D.add(torso);
      const neck = mesh(new T.CylinderGeometry(0.04, 0.045, 0.12, 16), MAT.joint); neck.position.set(-0.07, 0.56, 0); D.add(neck);
      const head = mesh(new T.SphereGeometry(0.13, 40, 28), MAT.head); head.position.set(-0.08, 0.68, 0); head.rotation.y = 0; D.add(head);
      const pelvis = mesh(new T.CapsuleGeometry(0.13, 0.12, 6, 16), MAT.dummy); pelvis.rotation.x = Math.PI / 2; scene.add(pelvis); pelvis.position.set(-0.17, 0.6, 0);
      const legs = [0.1, -0.1].map((z) => { const th = seg(MAT.dummy, 0.07), sh = seg(MAT.dummy, 0.055); scene.add(th, sh); setSeg(th, V(-0.15, 0.6, z), V(0.3, 0.62, z)); setSeg(sh, V(0.3, 0.62, z), V(0.42, 0.18, z)); return th; });
      const arms = [-0.19].map((z) => { const up = seg(MAT.dummy, 0.05), lo = seg(MAT.dummy, 0.045); scene.add(up, lo); return [up, lo, z]; });
      const headWorld = () => head.getWorldPosition(new T.Vector3());

      // ---------- timeline ----------
      const tPillow = W("l02", "pillow"), tWay = W("l02", "But");
      const tFold = W("l03", "fold"), tCrashA = W("l03", "crash") , tPump = W("l03", "pump"), tSlow = W("l03", "slow");
      const tBlast = W("l04", "blast"), tFull = W("l04", "thirty") + 0.35, tHitB = W("l04", "hits");
      const tHoles = W("l05", "holes"), tHitC = W("l05", "head"), tSoft = W("l05", "softly"), tYou = W("l06", "You");
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05");
      // phi: forward lean of the torso (rad). 0.45 = head meets a full bag, 0.9 = head on the wheel
      const st = (t) => {
        let phi = 0, bag = 0, cx = 1, sq = 1, holes = false, vis = true;
        let ms = null, gas = 0;
        if (t < L2) {
          // hook: the finished airbag, in slow motion
          bag = eo(prog(t, 0.04, 0.55)); ms = 0.03 * prog(t, 0.04, 0.55);
          const a = eio(prog(t, 0.75, 0.9)), b = eio(prog(t, 1.75, 0.9));
          phi = 0.62 * a - 0.32 * b; holes = true;
          cx = 1 - 0.45 * clamp((phi - 0.45) / 0.17, 0, 1) - 0.25 * b; gas = prog(t, 1.0, 1.4);
        } else if (t < L3) {
          bag = 0; vis = false;
        } else if (t < L4) {
          // folded, then a crash with a pump: far too slow
          bag = 0.06; vis = true;
          const c = prog(t, tCrashA, tSlow + 0.4 - tCrashA);
          phi = 0.9 * ei(c) * (t < tSlow + 0.45 ? 1 : 1);
          bag = 0.06 + 0.12 * prog(t, tPump, 2.5);
          ms = t > tCrashA ? 0.1 * c : null;
          if (t > tSlow + 0.6) phi = 0.9 - 0.9 * eio(prog(t, tSlow + 0.6, 0.6));
        } else if (t < L5) {
          // chemical blast: full in 30 ms, but hard as a wall
          bag = t < tBlast ? 0.06 : 0.06 + 0.94 * eo(prog(t, tBlast, tFull - tBlast));
          ms = t > tBlast ? 0.03 * prog(t, tBlast, tFull - tBlast) : null;
          if (t > tFull + 0.6) ms = null;
          const a = ei(prog(t, tHitB - 0.35, 0.35));
          const rb = eo(prog(t, tHitB, 0.35)), set = eio(prog(t, tHitB + 0.5, 0.8));
          phi = t < tHitB ? 0.45 * a : 0.45 - 0.5 * rb + 0.05 * set;
          if (t > tHitB && t < tHitB + 0.25) sq = 1 + 0.06 * Math.sin((t - tHitB) * 60);
        } else {
          // holes: it gives way and lets the gas out
          bag = 1; holes = t > tHoles;
          const a = eo(prog(t, tHitC - 0.2, 1.4)), b = eio(prog(t, tSoft + 0.5, 1.0));
          phi = 0.64 * a - 0.3 * b;
          const press = clamp((phi - 0.45) / 0.19, 0, 1);
          gas = prog(t, tHitC + 0.2, 1.8);
          cx = 1 - 0.48 * Math.max(press, gas > 0 ? 0.45 * gas : 0) - 0.2 * b;
        }
        return { phi, bag, cx, sq, holes, vis, ms, gas };
      };

      // ---------- camera ----------
      const A1 = [V(0.2, 1.32, 3.7), V(0.15, 1.02, 0)], DT = [V(0.62, 1.16, 1.8), V(0.45, 1.0, 0)];
      const CAM = [
        [0, V(0.22, 1.3, 3.4), V(0.15, 1.04, 0), eio],
        [L2 - 0.0001, A1[0], A1[1], eio],
        [L2, V(0.9, 1.5, 3.9), V(0.2, 0.95, 0), eio],
        [L2 + 1.0, V(0.4, 1.3, 3.2), V(0.22, 1.0, 0), eo],
        [tWay, V(0.35, 1.38, 3.1), V(0.3, 1.05, 0), eio],
        [tFold + 0.3, DT[0], DT[1], eio],
        [tCrashA, A1[0], A1[1], eio],
        [tPump + 0.3, V(1.0, 1.2, 3.5), V(0.45, 0.88, 0), eio],
        [tSlow + 0.5, A1[0], A1[1], eio],
        [L4 + 0.3, DT[0], DT[1], eio],
        [tFull, A1[0], A1[1], eio],
        [tHitB + 0.4, V(0.05, 1.3, 3.7), V(0.0, 1.04, 0), eio],
        [L5 + 0.4, V(0.62, 1.2, 2.1), V(0.38, 1.05, 0), eio],
        [tHitC, A1[0], A1[1], eio],
        [tSoft + 0.4, V(0.2, 1.3, 3.55), V(0.14, 1.03, 0), eio],
        [tYou + 0.9, V(0.6, 1.2, 4.4), V(0.15, 0.95, 0), eio],
        [END, V(0.55, 1.2, 4.6), V(0.15, 0.95, 0), eio],
      ];
      const camAt = (t) => {
        let k = 0; while (k < CAM.length - 1 && t >= CAM[k + 1][0]) k++;
        if (k === CAM.length - 1) return [CAM[k][1], CAM[k][2]];
        const [t0, p0, q0] = CAM[k], [t1, p1, q1, e] = CAM[k + 1];
        const a = e(prog(t, t0, t1 - t0));
        return [p0.clone().lerp(p1, a), q0.clone().lerp(q1, a)];
      };

      // ---------- labels ----------
      const LB = {
        fold: [() => WG.localToWorld(V(-0.03, 0.04, 0.08)), -120, -260],
        pump: [() => pump.localToWorld(V(0, 0.5, 0)), -80, -250],
        charge: [() => WG.localToWorld(V(-0.03, 0.0, 0.05)), -110, 260],
        holes: [() => bag.localToWorld(V(0.35, 0.05, 0.95)), -90, 260],
        gas: [() => bag.localToWorld(V(0.35, 0.05, 1.3)), -40, -300],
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

      const puffs = [];
      for (let i = 0; i < 18; i++) { const m = new T.Mesh(new T.SphereGeometry(0.03, 12, 8), MAT.puff); m.userData.o = rnd(); m.userData.v = V((rnd() - 0.5) * 0.4, (rnd() - 0.3) * 0.3, 0.5 + rnd() * 0.5); m.renderOrder = 8; scene.add(m); puffs.push(m); }
      const impact = new T.Mesh(new T.SphereGeometry(0.2, 20, 14), MAT.red); impact.renderOrder = 9; scene.add(impact);
      const msEl = document.getElementById("v-ms");

      const renderAt = (t) => {
        const s = st(t);
        D.rotation.z = -s.phi;
        D.updateMatrixWorld(true);
        // arms: shoulder -> elbow -> hand on the wheel rim
        arms.forEach(([up, lo, z]) => {
          const sh = D.localToWorld(V(0.0, 0.48, z * 0.9));
          const hand = WG.localToWorld(V(0, 0.1, Math.sign(z) * 0.17));
          const mid = sh.clone().lerp(hand, 0.5).add(V(-0.02, -0.12, 0));
          setSeg(up, sh, mid); setSeg(lo, mid, hand);
        });
        // bag
        const k = Math.max(0.001, s.bag);
        BAG.visible = s.vis && t >= L3 - 0.0001 || t < L2;
        if (t >= L2 && t < L3) BAG.visible = false;
        const rx = RX * k * s.cx * s.sq, ry = RY * k * (1 + 0.1 * (1 - s.cx)) / s.sq, rz = RZ * k * (1 + 0.1 * (1 - s.cx)) / s.sq;
        bag.scale.set(rx, ry, rz); bag.position.set(-rx - 0.03, 0.02 * k, 0);
        holes.forEach((h) => (h.visible = s.holes && s.bag > 0.5));
        const hp = back(prog(t, tHoles, 0.4)); if (t > L5 && t < tHoles + 0.4) holes.forEach((h) => h.scale.setScalar(Math.max(0.001, hp))); else holes.forEach((h) => h.scale.setScalar(1));
        // pillow, pump, cone
        const pl = back(prog(t, tPillow, 0.45)) * (1 - eio(prog(t, tFold, 0.5)));
        pillow.visible = t >= tPillow && pl > 0.01 && t < L4; pillow.scale.set(0.09 * pl, 0.2 * pl, 0.24 * pl);
        const pv = t > tPump - 0.2 && t < L4;
        pump.visible = hose.visible = pv;
        const stroke = 0.5 + 0.5 * Math.sin((t - tPump) * 7);
        rod.position.y = 0.55 + 0.25 * stroke; handle.position.y = 0.75 + 0.25 * stroke;
        setSeg(hose, pump.localToWorld(V(0, 0.05, 0)), WG.localToWorld(V(0.02, -0.05, 0)));
        const cv = t > tWay - 0.1 && t < L3;
        cone.visible = cv;
        if (cv) { const eye = headWorld().add(V(0.08, 0.02, 0)); const tgt = V(1.4, 1.38, 0); const d = tgt.clone().sub(eye); cone.position.copy(eye); cone.scale.set(1, d.length(), 1); cone.quaternion.setFromUnitVectors(V(0, -1, 0), d.normalize()); MAT.cone.color.set(t > tWay + 0.4 ? 0xff5a4a : 0xffe27a); }
        // blast fire + glow
        const f = t > tBlast && t < tBlast + 0.5 ? 1 - (t - tBlast) / 0.5 : t < 0.5 && t > 0.1 ? 1 - (t - 0.1) / 0.4 : 0;
        MAT.fire.opacity = 0.85 * f; fire.scale.setScalar(0.6 + 1.6 * (1 - f)); glow.intensity = 6 * f; glow.position.copy(WG.localToWorld(V(-0.1, 0, 0)));
        // red impact flash on the hard bag
        const ri = t > tHitB && t < tHitB + 0.4 ? 1 - (t - tHitB) / 0.4 : 0;
        MAT.red.opacity = 0.55 * ri; impact.position.copy(headWorld().add(V(0.12, -0.03, 0))); impact.scale.setScalar(0.5 + (1 - ri));
        // gas puffs out of the holes
        const ho = bag.localToWorld(V(0.35, 0.05, 0.95));
        puffs.forEach((p) => {
          const u = s.gas > 0 ? (s.gas * 1.6 + p.userData.o) % 1 : 0;
          p.visible = s.gas > 0 && s.gas < 1 && s.holes;
          p.position.copy(ho).add(p.userData.v.clone().multiplyScalar(u * 0.5));
          p.scale.setScalar(0.6 + 2.2 * u); p.material.opacity = 0.5;
        });
        MAT.puff.opacity = 0.45;
        if (s.ms !== null) msEl.textContent = s.ms.toFixed(3);
        const [cp, ct] = camAt(t);
        camera.position.copy(cp); camera.lookAt(ct);
        if (t > tHitB && t < tHitB + 0.3) camera.position.x += 0.02 * Math.sin((t - tHitB) * 80) * (1 - (t - tHitB) / 0.3);
        camera.updateMatrixWorld();
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      const hud = (a, b) => { tl.fromTo("#v-hud", { opacity: 0 }, { opacity: 1, duration: 0.15 }, a); tl.to("#v-hud", { opacity: 0, duration: 0.2 }, b); };
      const slow = (a, b) => { tl.fromTo("#v-slow", { opacity: 0 }, { opacity: 1, duration: 0.15 }, a); tl.to("#v-slow", { opacity: 0, duration: 0.2 }, b); };
      hud(0, L2 - 0.15); slow(0, L2 - 0.15);
      pill("#v-p0", tWay + 0.4, L3);
      show("fold", tFold + 0.4, tCrashA);
      hud(tCrashA, L4 - 0.1); slow(tCrashA, L4 - 0.1);
      show("pump", tPump + 0.1, tSlow + 0.3);
      pill("#v-p1", tSlow, L4);
      show("charge", L4 + 0.5, tBlast);
      hud(tBlast - 0.05, tFull + 0.7); slow(tBlast - 0.05, tFull + 0.7);
      pill("#v-p2", tFull, tHitB - 0.2);
      pill("#v-p3", tHitB + 0.15, L5);
      show("holes", tHoles + 0.35, tHitC);
      slow(tHitC - 0.2, tSoft);
      show("gas", tHitC + 0.4, tSoft + 0.4);
      pill("#v-p4", tSoft, tYou + 0.1);
      pop("#v-title", W("l06", "airbag") - 0.1);
      fade("#v-pat", W("l06", "airbag") + 0.4);
      pop("#v-daily", W("l06", "Follow"));
      tl.to(["#v-title", "#v-pat", "#v-daily"], { opacity: 0, duration: 0.25 }, TIMING.duration - 0.2);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("airbag", body, ["v-bg", "v-lbls"], js)
print("ok")
