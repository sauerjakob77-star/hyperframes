from common import write

PILL = "background: rgba(16, 12, 10, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("longer", "LONGER", "#ffa040"), ("shorter", "SHORTER", "#6ec8ff"),
    ("axle", "SOLID AXLE"), ("rim", "RIM", "#ffd23f"), ("slide", "SLIDES OUT", "#ffd23f"),
    ("big", "BIGGER CIRCLE", "#5ee08a"), ("small", "SMALLER CIRCLE", "#6ec8ff"),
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
{pill(0, "✗ no steering wheel", True, 60)}{pill(1, "✓ rolls fine")}{pill(2, "✗ skids &amp; screeches", True)}{pill(3, "✓ can't fall off")}{pill(4, "✗ grinds along the rail", True, 50)}{pill(5, "✓ turns by itself")}
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE<br /><span class="yellow">TRAIN WHEEL</span></span></div>
    <div id="v-pat" class="center mono" style="top: 815px; font-size: 30px; color: #cdbfb2; opacity: 0"><span style="{PILL}">real cone: about 1 in 20</span></div>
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
      let seed = 11;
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
      scene.fog = new T.Fog(0x1c2028, 9, 26);
      const camera = new T.PerspectiveCamera(45, 1080 / 1920, 0.05, 120);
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
      key.castShadow = true; key.shadow.mapSize.set(2048, 2048);
      key.shadow.camera.left = -4; key.shadow.camera.right = 4; key.shadow.camera.top = 4; key.shadow.camera.bottom = -4; key.shadow.camera.far = 30; key.shadow.bias = -0.0005;
      scene.add(key, key.target);
      scene.add(new T.HemisphereLight(0xe6edf8, 0x1a1d24, 0.7));
      const glow = new T.PointLight(0xff8a2a, 0, 0.8, 2); scene.add(glow);

      const std = (o) => new T.MeshStandardMaterial(o);
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      // wheel face: steel disc with holes and one yellow stripe, so the spin is visible
      const discTex = canvasTex(256, 256, (g, w, h) => {
        const c = w / 2;
        g.fillStyle = "#7d838c"; g.beginPath(); g.arc(c, c, c, 0, Math.PI * 2); g.fill();
        g.fillStyle = "#5f656e"; g.beginPath(); g.arc(c, c, c * 0.8, 0, Math.PI * 2); g.fill();
        g.fillStyle = "#1d2026";
        for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2 + Math.PI / 6; g.beginPath(); g.arc(c + Math.cos(a) * c * 0.5, c + Math.sin(a) * c * 0.5, c * 0.13, 0, Math.PI * 2); g.fill(); }
        g.fillStyle = "#f2c230"; g.fillRect(c - 7, c - c * 0.98, 14, c * 0.8);
        g.fillStyle = "#3a3f47"; g.beginPath(); g.arc(c, c, c * 0.2, 0, Math.PI * 2); g.fill();
      });
      const MAT = {
        steel: std({ color: 0x9aa0a8, metalness: 0.85, roughness: 0.3, side: T.DoubleSide }),
        disc: std({ map: discTex, metalness: 0.5, roughness: 0.45 }),
        axle: std({ color: 0x4a4f58, metalness: 0.7, roughness: 0.35 }),
        rail: std({ color: 0xa7adb5, metalness: 0.85, roughness: 0.3 }),
        railDark: std({ color: 0x5b4a3f, metalness: 0.3, roughness: 0.7 }),
        sleeper: std({ color: 0x6b665f, roughness: 0.9 }),
        ballast: std({ color: 0x3e3b37, roughness: 1 }),
        ground: std({ color: 0x22211f, roughness: 1 }),
        body: std({ color: 0xb8352b, roughness: 0.55, metalness: 0.15 }),
        roof: std({ color: 0x5a1f1a, roughness: 0.6 }),
        frame: std({ color: 0x1d1f24, roughness: 0.6, metalness: 0.4 }),
        hlO: new T.MeshBasicMaterial({ color: 0xffa040, transparent: true, opacity: 0, depthWrite: false, toneMapped: false }),
        hlI: new T.MeshBasicMaterial({ color: 0x6ec8ff, transparent: true, opacity: 0, depthWrite: false, toneMapped: false }),
        hot: new T.MeshBasicMaterial({ color: 0xff7a1a, transparent: true, opacity: 0, depthWrite: false, toneMapped: false }),
        ringB: new T.MeshBasicMaterial({ color: 0x5ee08a, transparent: true, opacity: 0, depthWrite: false, toneMapped: false }),
        ringS: new T.MeshBasicMaterial({ color: 0x6ec8ff, transparent: true, opacity: 0, depthWrite: false, toneMapped: false }),
        spark: new T.MeshBasicMaterial({ color: 0xffc060, transparent: true, opacity: 1, depthWrite: false, toneMapped: false, blending: T.AdditiveBlending }),
      };
      const mesh = (geo, mat, cast = true) => { const m = new T.Mesh(geo, mat); m.castShadow = cast; m.receiveShadow = true; return m; };
      const V = (x, y, z) => new T.Vector3(x, y, z);
      const UP = V(0, 1, 0);

      // ---------- track: straight along +x, then a left curve (centre at z = -R) ----------
      const S0 = 10, R = 4, G = 1.0, RT = 0.2, SEND = S0 + R * Math.PI * 1.5;
      const frame = (s) => {
        if (s < S0) return { p: V(s - S0, 0, 0), T: V(1, 0, 0), O: V(0, 0, 1) };
        const th = (s - S0) / R;
        return { p: V(R * Math.sin(th), 0, -R + R * Math.cos(th)), T: V(Math.cos(th), 0, -Math.sin(th)), O: V(Math.sin(th), 0, Math.cos(th)) };
      };
      const ground = mesh(new T.PlaneGeometry(90, 90), MAT.ground, false); ground.rotation.x = -Math.PI / 2; ground.position.y = -0.06; scene.add(ground);
      const M4 = new T.Matrix4(), Q = new T.Quaternion(), SC = V(1, 1, 1);
      const strip = (geo, mat, n, place, cast = true) => {
        const im = new T.InstancedMesh(geo, mat, n); im.castShadow = cast; im.receiveShadow = true;
        for (let i = 0; i < n; i++) { const [pos, f, len] = place(i); M4.makeBasis(f.T, UP, f.O); Q.setFromRotationMatrix(M4); SC.set(len, 1, 1); M4.compose(pos, Q, SC); im.setMatrixAt(i, M4); }
        scene.add(im); return im;
      };
      const DS = 0.25, SB = -12, NSEG = Math.ceil((SEND - SB) / DS);
      const segAt = (i, side, off) => {
        const s = SB + (i + 0.5) * DS, f = frame(s);
        const k = s < S0 ? 1 : 1 + (side * G) / 2 / R;
        return [f.p.clone().add(f.O.clone().multiplyScalar((side * G) / 2)).add(V(0, off, 0)), f, DS * k + 0.012];
      };
      [1, -1].forEach((side) => {
        strip(new T.BoxGeometry(1, 0.05, 0.07), MAT.rail, NSEG, (i) => segAt(i, side, RT - 0.025));
        strip(new T.BoxGeometry(1, 0.07, 0.025), MAT.railDark, NSEG, (i) => segAt(i, side, RT - 0.085));
        strip(new T.BoxGeometry(1, 0.02, 0.13), MAT.railDark, NSEG, (i) => segAt(i, side, 0.07));
      });
      const NSL = Math.floor((SEND - SB) / 0.6);
      strip(new T.BoxGeometry(0.22, 0.06, 1.7), MAT.sleeper, NSL, (i) => { const f = frame(SB + i * 0.6 + 0.3); return [f.p.clone().add(V(0, 0.03, 0)), f, 1]; });
      strip(new T.BoxGeometry(1, 0.06, 2.6), MAT.ballast, NSEG, (i) => { const f = frame(SB + (i + 0.5) * DS); return [f.p.clone().add(V(0, -0.03, 0)), f, DS * 1.45]; }, false);
      // highlight ribbons on the curve (outer orange, inner blue), first quarter of the curve
      const NHL = Math.ceil((R * Math.PI) / 2 / DS);
      const hlSeg = (i, side) => { const [p, f, l] = segAt(Math.round((S0 - SB) / DS) + i, side, RT + 0.004); return [p, f, l]; };
      strip(new T.BoxGeometry(1, 0.008, 0.085), MAT.hlO, NHL, (i) => hlSeg(i, 1), false).renderOrder = 5;
      strip(new T.BoxGeometry(1, 0.008, 0.085), MAT.hlI, NHL, (i) => hlSeg(i, -1), false).renderOrder = 5;

      // ---------- wheelset: wheels are a lathe profile (flange f, cone c), spinning together on one axle ----------
      const R0 = 0.36, WD = 0.24, FH = 0.07, FT = 0.045, KC = 0.6, GAP = WD / 2 - 0.035, DC = 0.055;
      const geoCache = {};
      const wheelGeo = (f, c) => {
        const fq = Math.round(f * 40) / 40, cq = Math.round(c * 40) / 40, key = fq + "_" + cq;
        if (geoCache[key]) return geoCache[key];
        const r = (a) => R0 + KC * cq * a, h = WD / 2;
        const pts = [V(0.07, -h, 0), V(r(-h) - 0.012, -h, 0), V(r(-h), -h + 0.012, 0), V(r(h), h, 0),
          V(r(h) + FH * fq * 0.7, h + 0.008, 0), V(r(h) + FH * fq, h + FT * 0.45, 0), V(r(h) + FH * fq * 0.8, h + FT, 0), V(0.07, h + FT, 0)];
        const g = new T.LatheGeometry(pts.map((p) => new T.Vector2(p.x, p.y)), 72);
        geoCache[key] = g; return g;
      };
      const discG = new T.CircleGeometry(1, 48);
      const makeWS = () => {
        const grp = new T.Group(); grp.matrixAutoUpdate = false; scene.add(grp);
        const spin = new T.Group(); grp.add(spin);
        const axle = mesh(new T.CylinderGeometry(0.06, 0.06, G + 0.16, 24), MAT.axle); axle.rotation.x = Math.PI / 2; spin.add(axle);
        const wheels = [1, -1].map((side) => {
          const w = new T.Group(); w.position.z = (side * G) / 2; w.rotation.x = -side * Math.PI / 2; spin.add(w);
          const body = mesh(wheelGeo(0, 0), MAT.steel); w.add(body);
          const disc = mesh(discG, MAT.disc, false); disc.rotation.x = Math.PI / 2; disc.position.y = -WD / 2 - 0.003; w.add(disc);
          const disc2 = mesh(discG, MAT.disc, false); disc2.rotation.x = -Math.PI / 2; disc2.position.y = WD / 2 + FT + 0.003; w.add(disc2);
          return { w, body, disc, disc2 };
        });
        const setProfile = (f, c) => wheels.forEach((o) => {
          o.body.geometry = wheelGeo(f, c);
          const rd = R0 - KC * c * (WD / 2) - 0.014; o.disc.scale.setScalar(rd); o.disc2.scale.setScalar(Math.min(rd, 0.3));
        });
        return { grp, spin, axle, wheels, setProfile };
      };
      // pose: position on the track at s, shifted outward by d, dropped, rolled about the travel axis, yawed
      const poseM = (s, d, drop, roll, yaw, c) => {
        const f = frame(s);
        const rOut = R0 + KC * c * d, rIn = R0 - KC * c * d;
        const tilt = -Math.atan2(rOut - rIn, G) + roll;
        const pos = f.p.clone().add(f.O.clone().multiplyScalar(d)).add(V(0, RT + (rOut + rIn) / 2 - drop, 0));
        const m = new T.Matrix4().makeBasis(f.T, UP, f.O);
        m.multiply(new T.Matrix4().makeRotationY(yaw)).multiply(new T.Matrix4().makeRotationX(tilt));
        m.setPosition(pos);
        return { m, pos, f, rOut, rIn };
      };

      const demo = makeWS();
      const hot = new T.Mesh(new T.TorusGeometry(1, 0.045, 12, 80), MAT.hot); hot.renderOrder = 6; demo.grp.add(hot);
      const ringB = new T.Mesh(new T.TorusGeometry(R0, 0.02, 12, 96), MAT.ringB); ringB.renderOrder = 6; demo.grp.add(ringB);
      const ringS = new T.Mesh(new T.TorusGeometry(R0, 0.02, 12, 96), MAT.ringS); ringS.renderOrder = 6; demo.grp.add(ringS);

      // ---------- wagon (hook + ending): a boxcar on two cone wheelsets ----------
      const wagon = new T.Group(); wagon.matrixAutoUpdate = false; scene.add(wagon);
      const WB = 1.1;
      const uf = mesh(new T.BoxGeometry(3.3, 0.14, 1.2), MAT.frame); uf.position.y = 0.06; wagon.add(uf);
      const bx = mesh(new T.BoxGeometry(3.5, 1.35, 1.5), MAT.body); bx.position.y = 0.82; wagon.add(bx);
      const rf = mesh(new T.BoxGeometry(3.6, 0.1, 1.6), MAT.roof); rf.position.y = 1.54; wagon.add(rf);
      for (let k = 0; k < 7; k++) { [1, -1].forEach((sd) => { const rb = mesh(new T.BoxGeometry(0.05, 1.3, 0.04), MAT.roof); rb.position.set(-1.5 + k * 0.5, 0.82, sd * 0.77); wagon.add(rb); }); }
      const door = mesh(new T.BoxGeometry(0.9, 1.1, 0.03), MAT.roof); door.position.set(0, 0.78, 0.77); wagon.add(door);
      const wws = [makeWS(), makeWS()];
      wws.forEach((o) => o.setProfile(1, 1));
      const dOf = (s) => DC * eio(prog(s, S0 - 0.2, 1.4));
      const WAGON_Y = R0 * 2 + 0.06;
      const placeWagon = (sc) => {
        const pr = poseM(sc - WB, dOf(sc - WB), 0, 0, 0, 1), pf = poseM(sc + WB, dOf(sc + WB), 0, 0, 0, 1);
        [pr, pf].forEach((p, i) => { wws[i].grp.matrix.copy(p.m); wws[i].spin.rotation.z = -(sc - S0) / R0; });
        const Tn = pf.pos.clone().sub(pr.pos).setY(0).normalize(), On = Tn.clone().cross(UP).normalize();
        const m = new T.Matrix4().makeBasis(Tn, UP, On);
        m.setPosition(pr.pos.clone().add(pf.pos).multiplyScalar(0.5).setY(RT + WAGON_Y));
        wagon.matrix.copy(m);
      };

      // ---------- timeline ----------
      const L2 = S("l02"), L3 = S("l03"), L4 = S("l04"), L5 = S("l05"), L6 = S("l06");
      const tSteer = W("l01", "steering");
      const tWheels = W("l02", "wheels"), tAxle = W("l02", "solid"), tFine = W("l02", "fine");
      const tOuter = W("l03", "outer"), tBoth = W("l03", "Both"), tSkid = W("l03", "skid"), tFall = W("l03", "screech") + 0.05;
      const tRim = W("l04", "rim"), tOff = W("l04", "off"), tGrind = W("l04", "grinds");
      const tCones = W("l05", "cones"), tSlides = W("l05", "slides"), tOuter5 = W("l05", "outer"), tBig = W("l05", "bigger"), tTurns = W("l05", "turns");
      const VEL = 1.6;
      const D = (x) => (x <= 0 ? 0 : x < 0.6 ? (x * x) / 1.2 : x - 0.3);
      const tR = W("l02", "straight") - 0.4;
      const s23 = (t) => S0 - 5 + VEL * D(t - tR);
      // the demo wheelset, phase by phase
      const st = (t) => {
        const o = { vis: t >= L2 && t < L6, s: S0 - 5, d: 0, drop: 0, roll: 0, yaw: 0, f: 0, c: 0, wIn: 1, aIn: 1, s0: S0 - 5 };
        if (t < L4) {
          o.s = s23(t);
          o.wIn = eo(prog(t, tWheels - 0.1, 0.5)); o.aIn = eo(prog(t, tAxle - 0.1, 0.45));
          if (t > tBoth + 0.5) o.yaw = 0.03 * Math.sin((t - tBoth) * 41) * prog(t, tBoth + 0.5, 0.3);
          if (t > tFall) {
            const k = prog(t, tFall, 0.55);
            o.s = s23(tFall) + VEL * 0.5 * eo(prog(t, tFall, 0.9));
            o.d = 0.75 * eio(k);
            o.drop = 0.15 * ei(prog(t, tFall + 0.15, 0.3)); o.roll = 0.07 * ei(prog(t, tFall + 0.15, 0.3));
            o.yaw = 0.35 * eo(prog(t, tFall + 0.1, 0.5));
          }
        } else if (t < L5) {
          o.s0 = S0 - 3; o.s = o.s0 + VEL * D(t - (L4 + 0.2));
          o.f = Math.max(0, back(prog(t, tRim - 0.1, 0.5)));
          o.d = GAP * eio(prog(o.s, S0 + 0.1, 0.9));
          if (t > tGrind - 0.1) o.yaw = 0.006 * Math.sin((t - tGrind) * 55);
        } else {
          o.s0 = S0 - 3.2; o.s = o.s0 + VEL * D(t - (L5 + 0.3));
          o.f = 1; o.c = eio(prog(t, tCones - 0.15, 0.6));
          o.d = DC * eio(prog(t, tSlides - 0.1, 0.7));
        }
        return o;
      };
      const wagonS = (t) => (t < L2 ? S0 + 0.8 + VEL * t : S0 + 3 + VEL * (t - L6));

      // ---------- camera: keyframes in the frame of the followed object (x along the track, y up, z outward) ----------
      const CAM = [
        [0, V(8.0, 2.2, 5.2), V(0, 1.45, 0)],
        [L2 - 1e-4, V(6.0, 3.0, 6.4), V(0, 1.3, 0)],
        [L2, V(2.3, 1.2, 2.7), V(0, 0.3, 0)],
        [tWheels + 0.6, V(2.0, 1.0, 2.4), V(0, 0.35, 0)],
        [tR + 0.6, V(1.7, 1.0, 2.6), V(0, 0.35, 0)],
        [tOuter - 0.5, V(1.7, 1.0, 2.6), V(0, 0.35, 0)],
        [tOuter + 0.25, V(1.0, 9.0, 2.2), V(2.0, 0, -2.4)],
        [tBoth - 0.2, V(1.0, 9.0, 2.2), V(2.0, 0, -2.4)],
        [tBoth + 0.55, V(2.0, 0.95, 2.1), V(0, 0.35, 0)],
        [L4 - 1e-4, V(1.9, 1.3, 2.7), V(0, 0.25, 0)],
        [L4, V(1.9, 0.95, 2.4), V(0, 0.35, 0)],
        [tRim + 0.3, V(1.7, 0.9, 2.3), V(0, 0.35, 0.15)],
        [tOff, V(1.8, 1.0, 2.4), V(0, 0.35, 0)],
        [tGrind - 0.2, V(1.5, 0.75, 1.95), V(0, 0.25, 0.35)],
        [L5 - 1e-4, V(1.4, 0.72, 1.85), V(0, 0.25, 0.35)],
        [L5, V(1.9, 0.95, 2.4), V(0, 0.35, 0)],
        [tCones + 0.4, V(1.8, 0.9, 2.4), V(0, 0.35, 0.1)],
        [tSlides - 0.3, V(3.3, 0.8, 0.3), V(0, 0.32, 0)],
        [tOuter5 - 0.1, V(3.3, 0.8, 0.3), V(0, 0.32, 0)],
        [tOuter5 + 0.45, V(2.3, 1.15, 1.5), V(0, 0.38, -0.05)],
        [tTurns - 0.2, V(2.3, 1.15, 1.5), V(0, 0.38, -0.05)],
        [tTurns + 0.35, V(0.8, 3.2, 3.6), V(0.1, 0.3, 0)],
        [L6 - 1e-4, V(-3.0, 3.0, 2.2), V(0.7, 0.3, -0.1)],
        [L6, V(8.5, 3.0, 7.5), V(0, 1.9, 0)],
        [END, V(9.5, 3.0, 8.5), V(0, 2.0, 0)],
      ];
      const camAt = (t) => {
        let k = 0; while (k < CAM.length - 1 && t >= CAM[k + 1][0]) k++;
        if (k === CAM.length - 1) return [CAM[k][1], CAM[k][2]];
        const [t0, p0, q0] = CAM[k], [t1, p1, q1] = CAM[k + 1];
        const a = eio(prog(t, t0, t1 - t0));
        return [p0.clone().lerp(p1, a), q0.clone().lerp(q1, a)];
      };
      const toWorld = (F, f, v) => F.clone().add(f.T.clone().multiplyScalar(v.x)).add(V(0, v.y, 0)).add(f.O.clone().multiplyScalar(v.z));

      // ---------- labels ----------
      const fq = frame(S0 + (R * Math.PI) / 4);
      const LB = {
        longer: [() => fq.p.clone().add(fq.O.clone().multiplyScalar(G / 2)).setY(RT), 50, 220],
        shorter: [() => fq.p.clone().add(fq.O.clone().multiplyScalar(-G / 2)).setY(RT), 50, -240],
        axle: [() => demo.grp.localToWorld(V(0, 0, 0)), -60, -330],
        rim: [() => demo.grp.localToWorld(V(0, R0 + FH, G / 2 - WD / 2 - FT / 2)), 260, 260],
        slide: [() => demo.grp.localToWorld(V(0, -0.04, 0)), -40, 360],
        big: [() => ringB.localToWorld(V(0, R0, 0)), 90, 430],
        small: [() => ringS.localToWorld(V(0, R0, 0)), -40, -330],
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

      // ---------- sparks: emitted from contact points, each spark a pure function of t ----------
      const sparkG = new T.SphereGeometry(0.022, 6, 4);
      const sparks = [];
      for (let i = 0; i < 70; i++) { const m = new T.Mesh(sparkG, MAT.spark); m.renderOrder = 9; m.userData = { o: rnd(), a: rnd(), b: rnd(), c: rnd(), side: i % 2 }; scene.add(m); sparks.push(m); }
      // windows: [t0, t1, contact point in wheelset space for a given state]
      const SPW = [
        [tBoth + 0.55, tFall + 0.15, (o, side) => V(0.04, -R0 + 0.01, side ? G / 2 - o.d : -G / 2 - o.d)],
        [tGrind - 0.1, L5, (o) => V(0.07, -R0 + 0.005, G / 2 - 0.035 - o.d)],
      ];
      const PER = 0.42;
      const updateSparks = (t) => {
        const win = SPW.find((w) => t >= w[0] && t < w[1] + PER);
        sparks.forEach((m) => {
          m.visible = false;
          if (!win) return;
          const u = m.userData, age = (((t - win[0]) + u.o * PER) % PER), tb = t - age;
          if (tb < win[0] || tb > win[1]) return;
          const o = st(tb), P = poseM(o.s, o.d, o.drop, o.roll, o.yaw, o.c);
          const c = win[2](o, u.side).applyMatrix4(P.m);
          const v = P.f.T.clone().multiplyScalar(-0.6 - u.a * 1.4).add(V(0, 0.6 + u.b * 1.3, 0)).add(P.f.O.clone().multiplyScalar((u.c - 0.5) * 1.2));
          m.position.copy(c).add(v.multiplyScalar(age)).add(V(0, -3.5 * age * age, 0));
          m.scale.setScalar(1.6 * (1 - age / PER) + 0.3);
          m.visible = true;
        });
      };

      const renderAt = (t) => {
        const o = st(t);
        // demo wheelset
        demo.grp.visible = o.vis && t >= tWheels - 0.1;
        const P = poseM(o.s, o.d, o.drop, o.roll, o.yaw, o.c);
        demo.grp.matrix.copy(P.m);
        demo.setProfile(o.f, o.c);
        demo.spin.rotation.z = -(o.s - o.s0) / R0;
        demo.spin.position.y = 0.9 * (1 - o.wIn);
        demo.axle.visible = o.aIn > 0.01; demo.axle.scale.y = Math.max(0.001, o.aIn);
        // hot rim glow (grinding)
        const hg = t >= L4 && t < L5 ? prog(t, tGrind - 0.1, 0.5) : 0;
        MAT.hot.opacity = 0.75 * hg * (0.85 + 0.15 * Math.sin(t * 40));
        hot.visible = hg > 0;
        const rTip = R0 + FH * o.f;
        hot.scale.set(rTip, rTip, 0.4); hot.position.set(0, 0, G / 2 - WD / 2 - FT / 2);
        glow.intensity = 1.2 * hg; glow.position.copy(demo.grp.localToWorld(V(0.1, -R0 + 0.05, G / 2 - 0.1)));
        // contact circles (cones)
        const rb = t >= L5 && t < L6 ? back(prog(t, tOuter5 + 0.2, 0.4)) * (1 - prog(t, tTurns + 0.6, 0.4)) : 0;
        const rs = t >= L5 && t < L6 ? back(prog(t, tBig + 0.5, 0.4)) * (1 - prog(t, tTurns + 0.6, 0.4)) : 0;
        MAT.ringB.opacity = clamp(rb, 0, 1); MAT.ringS.opacity = clamp(rs, 0, 1);
        ringB.visible = rb > 0.001; ringS.visible = rs > 0.001;
        ringB.scale.setScalar(Math.max(0.001, P.rOut / R0)); ringB.position.set(0, 0, G / 2 - o.d);
        ringS.scale.setScalar(Math.max(0.001, P.rIn / R0)); ringS.position.set(0, 0, -G / 2 - o.d);
        // rail highlights
        const hl = prog(t, tOuter - 0.1, 0.4) * (1 - prog(t, tBoth + 0.2, 0.4));
        MAT.hlO.opacity = 0.9 * hl; MAT.hlI.opacity = 0.9 * prog(t, tOuter + 0.5, 0.4) * (1 - prog(t, tBoth + 0.2, 0.4));
        // wagon
        const wv = t < L2 || t >= L6;
        wagon.visible = wws[0].grp.visible = wws[1].grp.visible = wv;
        const sc = wagonS(t);
        if (wv) placeWagon(sc);
        updateSparks(t);
        // camera follows the wagon or the demo wheelset
        const fs = wv ? sc : o.s;
        const ff = frame(fs);
        const F = wv ? ff.p.clone() : P.pos.clone().setY(0);
        const [cp, ct] = camAt(t);
        camera.position.copy(toWorld(F, ff, cp)); camera.lookAt(toWorld(F, ff, ct));
        if (t > tBoth + 0.55 && t < tFall + 0.3) camera.position.y += 0.006 * Math.sin(t * 70);
        if (t > tGrind - 0.1 && t < L5) camera.position.y += 0.004 * Math.sin(t * 80);
        camera.updateMatrixWorld();
        key.position.copy(F).add(V(2.5, 7, 4)); key.target.position.copy(F); key.target.updateMatrixWorld();
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      pill("#v-p0", tSteer + 0.1, L2 - 0.1);
      show("axle", tAxle + 0.35, tR + 0.2);
      pill("#v-p1", tFine - 0.1, L3 + 0.3);
      show("longer", tOuter + 0.3, tBoth + 0.2);
      show("shorter", tOuter + 0.7, tBoth + 0.2);
      pill("#v-p2", tSkid, L4 - 0.05);
      show("rim", tRim + 0.35, W("l04", "Now") + 0.6);
      pill("#v-p3", tOff, tGrind - 0.05);
      pill("#v-p4", tGrind + 0.15, L5 - 0.05);
      show("slide", tSlides + 0.2, tOuter5 + 0.1);
      show("big", tOuter5 + 0.6, tTurns + 0.1);
      show("small", tBig + 0.7, tTurns + 0.1);
      pill("#v-p5", tTurns, L6 - 0.35);
      pop("#v-title", W("l06", "train") - 0.1);
      fade("#v-pat", W("l06", "wheel") + 0.4);
      pop("#v-daily", W("l06", "Follow"));
      tl.to(["#v-title", "#v-pat", "#v-daily"], { opacity: 0, duration: 0.25 }, TIMING.duration - 0.2);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("train-wheel", body, ["v-bg", "v-lbls"], js)
print("ok")
