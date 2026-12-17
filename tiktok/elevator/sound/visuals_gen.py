from common import write

PILL = "background: rgba(16, 12, 10, 0.86); padding: 8px 26px; border-radius: 18px"

def label(i, text, color="#ffffff"):
    return (f'<div id="lb-{i}" class="lbl" style="opacity: 0"><div class="lbl-dot" style="background: {color}"></div>'
            f'<div class="lbl-line" style="background: {color}"></div><div class="lbl-txt" style="color: {color}">{text}</div></div>')

LABELS = [
    ("rope", "ROPE"), ("teeth", "TEETH", "#ffd23f"), ("hooks", "HOOKS", "#ffd23f"),
    ("pull", "rope pulls hooks in"), ("spring", "SPRING", "#7fd0ff"),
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
    <div id="v-bg" class="beat" style="background: radial-gradient(ellipse at 50% 38%, #3d4045 0%, #1f2124 55%, #0b0c0d 100%)"></div>
    <canvas id="v-gl" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-lbls" class="beat">{"".join(label(*l) for l in LABELS)}</div>
{pill(0, "✗ it falls", True, 60)}{pill(1, "✓ it can't fall")}{pill(2, "✗ stuck: can't go down", True)}{pill(3, "✓ moves freely")}{pill(4, "✓ it stops", False, 60)}
    <div id="v-slow" class="mono" style="position: absolute; left: 60px; top: 560px; font-size: 30px; color: #ffd23f; opacity: 0"><span style="{PILL}">⏱ slow motion</span></div>
    <div id="v-title" class="center big" style="top: 600px; font-size: 76px; line-height: 1.05; opacity: 0"><span style="{PILL}; display: inline-block; padding: 18px 34px">THE SAFETY<br /><span class="yellow">ELEVATOR</span></span></div>
    <div id="v-otis" class="center mono" style="top: 815px; font-size: 30px; color: #cdbfb2; opacity: 0"><span style="{PILL}">Elisha Otis · New York, 1854</span></div>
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
      let seed = 5;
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
      scene.fog = new T.Fog(0x1f2124, 20, 55);
      const camera = new T.PerspectiveCamera(34, 1080 / 1920, 0.05, 300);

      const pmrem = new T.PMREMGenerator(renderer);
      const envScene = new T.Scene();
      envScene.add(new T.Mesh(new T.BoxGeometry(20, 20, 20), new T.MeshBasicMaterial({ color: 0x5c6066, side: T.BackSide })));
      const softbox = (w, h, x, y, z, rx, ry, k) => {
        const m = new T.Mesh(new T.PlaneGeometry(w, h), new T.MeshBasicMaterial({ color: new T.Color(k, k * 0.97, k * 0.92), side: T.DoubleSide }));
        m.position.set(x, y, z); m.rotation.set(rx, ry, 0); envScene.add(m);
      };
      softbox(9, 4, 0, 9.5, 1, Math.PI / 2, 0, 9);
      softbox(4, 7, -9.5, 3, 2, 0, Math.PI / 2, 5);
      softbox(4, 7, 9.5, 2, -2, 0, -Math.PI / 2, 1.6);
      softbox(6, 3, 0, 2, 9.5, 0, Math.PI, 4);
      scene.environment = pmrem.fromScene(envScene, 0.04).texture;

      const key = new T.DirectionalLight(0xfff0e0, 2.2);
      key.castShadow = true;
      key.shadow.mapSize.set(1024, 1024);
      key.shadow.camera.left = -6; key.shadow.camera.right = 6; key.shadow.camera.top = 8; key.shadow.camera.bottom = -8;
      key.shadow.camera.near = 1; key.shadow.camera.far = 40;
      key.shadow.bias = -0.0004;
      scene.add(key, key.target);
      scene.add(new T.HemisphereLight(0xe8eef5, 0x1a1c20, 0.6));

      // ---------- textures + materials ----------
      const std = (o) => new T.MeshStandardMaterial(o);
      const canvasTex = (w, h, draw) => { const c = document.createElement("canvas"); c.width = w; c.height = h; draw(c.getContext("2d"), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t; };
      // shaft back wall: concrete with a floor number every 4 units (texture covers 4 units)
      const wallTex = canvasTex(512, 512, (g, w, h) => {
        g.fillStyle = "#6d6a66"; g.fillRect(0, 0, w, h);
        for (let i = 0; i < 2600; i++) { const v = 80 + rnd() * 50; g.fillStyle = "rgba(" + v + "," + v + "," + v + ",0.35)"; g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 3, 2 + rnd() * 3); }
        g.fillStyle = "#4b4844"; g.fillRect(0, h - 26, w, 26);
        g.strokeStyle = "rgba(30,28,26,0.6)"; g.lineWidth = 3; g.strokeRect(150, 70, 212, 400);
      });
      wallTex.wrapS = wallTex.wrapT = T.RepeatWrapping; wallTex.repeat.set(1.4, 12);
      const MAT = {
        rail: std({ color: 0x8a9199, metalness: 1, roughness: 0.32 }),
        teeth: std({ color: 0xc9a54a, metalness: 1, roughness: 0.3 }),
        rope: std({ color: 0xb8bec6, metalness: 1, roughness: 0.35 }),
        wall: std({ map: wallTex, roughness: 0.95 }),
        cabSide: std({ color: 0xa7aeb5, metalness: 0.85, roughness: 0.3 }),
        cabBack: std({ color: 0x6b4a33, roughness: 0.55 }),
        floor: std({ color: 0x2a2826, roughness: 0.7 }),
        roof: std({ color: 0x5a5f66, metalness: 0.6, roughness: 0.45 }),
        beam: std({ color: 0x2d3d63, metalness: 0.5, roughness: 0.4 }),
        hook: std({ color: 0xffc83a, metalness: 0.9, roughness: 0.28, emissive: 0x000000 }),
        spring: std({ color: 0x7fd0ff, metalness: 0.7, roughness: 0.25 }),
        dark: std({ color: 0x15161a, roughness: 0.8 }),
        lamp: new T.MeshBasicMaterial({ color: 0xfff1d6 }),
      };
      const mesh = (geo, mat, cast = true) => { const m = new T.Mesh(geo, mat); m.castShadow = cast; m.receiveShadow = true; return m; };

      // ---------- the shaft ----------
      const back_ = mesh(new T.PlaneGeometry(7, 60), MAT.wall, false); back_.position.set(0, -14, -1.6); scene.add(back_);
      const RX = 1.37, TD = 0.18, PITCH = 0.5;
      [1, -1].forEach((s) => { const r = mesh(new T.BoxGeometry(0.16, 60, 0.3), MAT.rail); r.position.set(s * (RX + 0.08), -14, 0); scene.add(r); });
      // drum at the top
      const drum = mesh(new T.CylinderGeometry(0.55, 0.55, 0.9, 40), MAT.beam); drum.rotation.x = Math.PI / 2; drum.position.set(0, 10.1, 0); scene.add(drum);
      const drumBeam = mesh(new T.BoxGeometry(4, 0.3, 0.5), MAT.dark); drumBeam.position.set(0, 10.95, 0); scene.add(drumBeam);

      // ---------- the cabin (origin = cabin floor centre) ----------
      const CW = 2.1, CH = 2.6, CD = 2.0;
      const CAB = new T.Group(); scene.add(CAB);
      const box = (w, h, d, mat, x, y, z) => { const m = mesh(new T.BoxGeometry(w, h, d), mat); m.position.set(x, y, z); CAB.add(m); return m; };
      box(CW, 0.14, CD, MAT.floor, 0, 0.07, 0);
      box(CW, 0.12, CD, MAT.roof, 0, CH - 0.06, 0);
      box(CW, CH, 0.08, MAT.cabBack, 0, CH / 2, -CD / 2 + 0.04);
      box(0.08, CH, CD, MAT.cabSide, -CW / 2 + 0.04, CH / 2, 0);
      box(0.08, CH, CD, MAT.cabSide, CW / 2 - 0.04, CH / 2, 0);
      box(CW - 0.3, 0.05, 0.08, MAT.cabSide, 0, 1.0, -CD / 2 + 0.16);
      const lamp = mesh(new T.BoxGeometry(1.2, 0.04, 0.4), MAT.lamp, false); lamp.position.set(0, CH - 0.14, 0); CAB.add(lamp);
      const inLight = new T.PointLight(0xffe2b8, 6, 5, 1.6); inLight.position.set(0, CH - 0.5, 0.2); CAB.add(inLight);
      // crosshead beam on the roof
      box(CW + 0.1, 0.16, 0.34, MAT.beam, 0, CH + 0.08, 0);
      const PV = CH + 0.35, PXV = 0.75, ARM_OUT = 0.52, ARM_IN = 0.3;
      [1, -1].forEach((s) => { box(0.12, 0.3, 0.3, MAT.beam, s * PXV, CH + 0.22, 0); });
      // hooks (pawls): rigid bars through a pivot; angle 0 = straight out into the teeth
      const arms = [1, -1].map((s) => {
        const g = new T.Group(); g.position.set(s * PXV, PV, 0); CAB.add(g);
        const bar = mesh(new T.BoxGeometry(ARM_OUT + ARM_IN, 0.09, 0.14), MAT.hook); bar.position.x = (ARM_OUT - ARM_IN) / 2; g.add(bar);
        const tw = new T.Shape([new T.Vector2(0, -0.045), new T.Vector2(0.08, -0.045), new T.Vector2(0, 0.045)]);
        const tip = mesh(new T.ExtrudeGeometry(tw, { depth: 0.14, bevelEnabled: false }), MAT.hook); tip.position.set(ARM_OUT, 0, -0.07); g.add(tip);
        const pin = mesh(new T.CylinderGeometry(0.05, 0.05, 0.3, 16), MAT.dark); pin.rotation.x = Math.PI / 2; g.add(pin);
        return g;
      });
      // rope linkage: a yoke on the rope, two links down to the inner ends of the hooks, a spring below the yoke
      const yoke = mesh(new T.BoxGeometry(0.5, 0.08, 0.16), MAT.beam); CAB.add(yoke);
      const segG = new T.CylinderGeometry(1, 1, 1, 12);
      const seg = (mat, r) => { const m = mesh(segG, mat); m.userData.r = r; return m; };
      const setSeg = (m, a, b) => {
        const d = b.clone().sub(a), L = d.length();
        m.position.copy(a).add(b).multiplyScalar(0.5);
        m.scale.set(m.userData.r, Math.max(0.0001, L), m.userData.r);
        m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), d.normalize());
      };
      const links = [1, -1].map(() => { const m = seg(MAT.beam, 0.025); CAB.add(m); return m; });
      class Helix extends T.Curve { getPoint(t, o = new T.Vector3()) { const a = t * 11 * Math.PI * 2; return o.set(0.09 * Math.cos(a), t, 0.09 * Math.sin(a)); } }
      const spring = mesh(new T.TubeGeometry(new Helix(), 260, 0.018, 6, false), MAT.spring); spring.position.y = CH + 0.16; CAB.add(spring);

      // teeth on both rails: ledges face up, slopes face down (hooks slide up, catch going down)
      const V = (x, y, z) => new T.Vector3(x, y, z);
      // ---------- motion plan (cabin floor height Y) ----------
      const tSnap1 = W("l02", "snaps"), tReset = S("l03"), tTeeth = W("l03", "teeth"), tHooks = W("l03", "hooks");
      const tNow = W("l03", "Now"), tDown = W("l03", "down"), tPull = W("l04", "pull"), tIn = W("l04", "in.");
      const tAs = W("l04", "As"), tTight = W("l04", "tight");
      const tSnap2 = W("l05", "snaps"), tSpring = W("l05", "spring"), tShove = W("l05", "shoves"), tCatch = W("l05", "teeth"), tStops = W("l05", "stops");
      const tYou = W("l06", "You");
      const Y4 = -0.8, CATCH_GAP = 0.42;
      const TY0 = Y4 + PV - CATCH_GAP;               // a ledge sits exactly CATCH_GAP below the hook tip at Y4
      const Y2 = TY0 + Math.ceil((PV - TY0 + 0.0001) / PITCH) * PITCH - PV + PITCH * 0; // hook tip on a ledge, just above Y = 0
      const ledgeBelow = (y) => TY0 + Math.floor((y - TY0) / PITCH) * PITCH;
      const teethG = (() => {
        const pts = [], y0 = TY0 - PITCH * 18, n = 40;
        pts.push(new T.Vector2(0, y0));
        for (let k = 0; k < n; k++) { const y1 = y0 + (k + 1) * PITCH; pts.push(new T.Vector2(-TD, y1), new T.Vector2(0, y1)); }
        const g = new T.ExtrudeGeometry(new T.Shape(pts), { depth: 0.26, bevelEnabled: false }); g.translate(0, 0, -0.13); return g;
      })();
      const teeth = [1, -1].map((s) => { const m = mesh(teethG, MAT.teeth); m.position.x = s * RX; if (s < 0) m.rotation.y = Math.PI; scene.add(m); return m; });

      // rope pieces + frayed wires + sparks
      const ropeUp = seg(MAT.rope, 0.045), ropeLo = seg(MAT.rope, 0.045); scene.add(ropeUp, ropeLo);
      const wires = [];
      for (let i = 0; i < 9; i++) { const m = seg(MAT.rope, 0.016); m.userData.a = rnd() * Math.PI * 2; m.userData.up = i % 2 ? 1 : -1; m.userData.len = 0.3 + rnd() * 0.22; scene.add(m); wires.push(m); }
      const sparkMat = new T.MeshBasicMaterial({ color: 0xffd27a, transparent: true, opacity: 1, depthWrite: false });
      const sparks = [];
      for (let i = 0; i < 26; i++) { const m = new T.Mesh(new T.SphereGeometry(0.022, 8, 6), sparkMat); m.userData.v = V((rnd() - 0.5) * 3, rnd() * 2.5, (rnd() - 0.2) * 2); m.userData.t = rnd(); m.renderOrder = 8; scene.add(m); sparks.push(m); }
      const flash = new T.Mesh(new T.SphereGeometry(0.25, 20, 14), new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, depthWrite: false })); flash.renderOrder = 9; scene.add(flash);

      const cabY = (t) => {
        if (t < tReset) return t < tSnap1 ? 0 : -9 * Math.pow(t - tSnap1, 2);
        let y = -6 * (1 - eo(prog(t, tReset, 0.5)));                  // rises back into place
        y += Y2 * eio(prog(t, tNow, 0.65));                            // ratchets up onto a ledge
        if (t > tDown && t < tDown + 0.8) y -= 0.035 * Math.abs(Math.sin((t - tDown) * 34)) * (1 - (t - tDown) / 0.8); // jams
        y += (Y4 - Y2) * eio(prog(t, tAs, 2.0));                       // rope tight: rides down freely
        const D = (Y4 + PV) - ledgeBelow(Y4 + PV - 0.05);
        y -= D * ei(prog(t, tSnap2 + 0.05, tCatch - tSnap2 - 0.05));    // slow-motion drop onto the ledge
        if (t > tCatch && t < tCatch + 0.5) y += 0.03 * Math.sin((t - tCatch) * 40) * (1 - (t - tCatch) / 0.5);
        return y;
      };
      // hook angle: 0 = out in the teeth, negative = pulled in (tip down)
      const IN = -0.9;
      const hookAngle = (t, Y) => {
        if (t < tPull) {
          // step 2: always out; ratchets while moving up
          const up = t > tNow && t < tNow + 0.66;
          if (!up) return 0;
          const f = ((Y + PV - TY0) % PITCH + PITCH) % PITCH / PITCH;
          return -0.75 * f;
        }
        const pulled = eio(prog(t, tIn - 0.15, 0.4));
        const released = eio(prog(t, tShove, Math.max(0.3, tCatch - tShove - 0.15)));
        return IN * pulled * (1 - released);
      };

      // ---------- camera ----------
      const CAM = [
        [0, V(1.1, 4.3, 7.2), V(0, 3.55, 0), eio],
        [S("l02") - 0.0001, V(0.6, 4.3, 5.2), V(0, 3.75, 0), eio],
        [S("l02"), V(1.2, 4.6, 8.0), V(0, 4.0, 0), eio],
        [S("l02") + 1.0, V(2.4, 5.0, 15.5), V(0, 4.0, 0), eo],
        [tSnap1, V(2.4, 4.8, 15.5), V(0, 3.8, 0), eio],
        [tSnap1 + 0.6, V(2.4, 3.0, 15.5), V(0, 1.2, 0), eo],
        [tReset + 0.3, V(2.2, 4.4, 13), V(0, 2.8, 0), eio],
        [tTeeth + 0.7, V(3.2, 4.6, 7.6), V(0.6, 3.1, 0), eio],
        [tHooks + 0.3, V(1.9, 4.5, 6.2), V(0.6, 3.2, 0), eio],
        [tNow + 0.7, V(2.0, 5.2, 6.4), V(0.7, 3.9, 0), eio],
        [tDown, V(2.1, 5.0, 5.4), V(1.0, 3.8, 0), eio],
        [S("l04") + 0.3, V(0.4, 5.4, 8.2), V(0, 3.9, 0), eio],
        [tAs, V(0.4, 5.3, 8.2), V(0, 3.8, 0), eio],
        [tAs + 2.0, V(0.6, 3.6, 8.6), V(0, 2.2, 0), eio],
        [tSnap2 + 0.4, V(0.9, 3.3, 6.4), V(0.3, 2.0, 0), eio],
        [tStops, V(0.9, 3.1, 6.0), V(0.3, 1.85, 0), eio],
        [tYou + 0.9, V(1.6, 2.9, 12.0), V(0, 2.25, 0), eio],
        [END, V(1.4, 2.85, 12.6), V(0, 2.2, 0), eio],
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
        rope: [() => V(0, CAB.position.y + CH + 3.0, 0), 160, -130],
        teeth: [() => V(RX - 0.1, CAB.position.y + PV + 0.9, 0.13), -140, -200],
        hooks: [() => CAB.localToWorld(V(PXV + 0.3, PV, 0.08)), -60, -260],
        pull: [() => CAB.localToWorld(V(0.45, PV + 0.25, 0.05)), -60, -260],
        spring: [() => CAB.localToWorld(V(-0.08, CH + 0.35, 0.05)), -90, 230],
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
      const DRUM = V(0, 9.55, 0);
      const renderAt = (t) => {
        const Y = cabY(t);
        CAB.position.set(0, Y, 0);
        CAB.visible = Y > -25;
        CAB.updateMatrixWorld(true);
        const [cp, ct] = camAt(t);
        camera.position.copy(cp); camera.lookAt(ct); camera.updateMatrixWorld();
        key.position.set(5, Y + 12, 9); key.target.position.set(0, Y, 0); key.target.updateMatrixWorld();

        // hooks
        const hasHooks = t >= tHooks;
        const hk = back(prog(t, tHooks, 0.45));
        const th = hookAngle(t, Y);
        arms.forEach((g, i) => { g.visible = hasHooks; g.scale.setScalar(Math.max(0.001, hk)); g.rotation.set(0, i ? Math.PI : 0, th); });
        MAT.hook.emissive.setRGB(0, 0, 0);
        // linkage + spring (step 3 on)
        const mech = eo(prog(t, tPull - 0.2, 0.45));
        const innerY = PV - ARM_IN * Math.sin(th);
        const innerX = PXV - ARM_IN * Math.cos(th);
        const yokeY = innerY + 0.42;
        yoke.visible = links[0].visible = links[1].visible = spring.visible = mech > 0;
        yoke.scale.setScalar(Math.max(0.001, mech)); yoke.position.set(0, yokeY, 0);
        links.forEach((l, i) => { const s = i ? -1 : 1; setSeg(l, V(s * 0.22, yokeY, 0), V(s * innerX, innerY, 0)); l.scale.x *= mech; l.scale.z *= mech; });
        spring.scale.set(mech, Math.max(0.01, yokeY - 0.04 - (CH + 0.16)), mech);
        // rope: attaches to the yoke once it exists, otherwise to the crosshead
        const attach = CAB.localToWorld(V(0, mech > 0 ? yokeY + 0.04 : CH + 0.16, 0));
        const snapAt = t < tReset ? tSnap1 : tSnap2;
        const snapped = (t >= tSnap1 && t < tReset) || t >= tSnap2;
        const brk0 = t < tReset ? 4.35 : attach.y + 0.9;
        if (!snapped) {
          setSeg(ropeUp, DRUM, attach); ropeLo.visible = false; ropeUp.visible = true;
        } else {
          const u = t - snapAt;
          const brk = t < tReset ? 4.35 : CAB.localToWorld(V(0, yokeY + 0.94, 0)).y + (cabY(snapAt) - Y);
          const recoil = 3.5 * eo(clamp(u / 0.6, 0, 1));
          ropeUp.visible = brk + 0.05 + recoil < DRUM.y - 0.1; setSeg(ropeUp, DRUM, V(0, brk + 0.05 + recoil, 0));
          ropeLo.visible = true;
          const loTop = t < tReset ? V(0, 4.35 + Y - 0.05, 0) : V(0.02 * Math.sin(u * 9), attach.y + 0.85, 0);
          setSeg(ropeLo, attach, loTop);
        }
        // hook: frayed wires at the break point, popping one by one
        const fray = t < S("l02") ? Math.min(9, 2 + Math.floor(t / 0.4)) : t > tSnap1 - 0.5 && t < tSnap1 ? Math.floor((t - tSnap1 + 0.5) / 0.06) : 0;
        const bp = t < tReset ? V(0, 4.35 + Math.min(0, Y), 0) : V(0, 0, 0);
        wires.forEach((w, i) => {
          w.visible = i < fray;
          const a = w.userData.a, d = V(Math.cos(a) * 0.7, w.userData.up * 0.7, Math.sin(a) * 0.7).normalize();
          setSeg(w, bp, bp.clone().add(d.multiplyScalar(w.userData.len)));
        });
        // sparks: little bursts in the hook, at the first snap and when the hook catches
        const burst = (t0, at, dur) => { const u = t - t0; return u > 0 && u < dur ? [u / dur, at] : null; };
        const b = burst(-0.2, V(0, 4.35, 0), 0.75) || burst(1.0, V(0, 4.35, 0), 0.6) || burst(W("l01", "snaps") - 0.05, V(0, 4.35, 0), 0.7) || burst(tSnap1, V(0, 4.35, 0), 0.7) || burst(tCatch, CAB.localToWorld(V(PXV + ARM_OUT, PV, 0)), 0.9);
        sparks.forEach((s) => {
          if (!b) { s.visible = false; return; }
          const [u, at] = b; s.visible = true;
          const tt = u * 0.6;
          s.position.copy(at).add(s.userData.v.clone().multiplyScalar(tt)).add(V(0, -4 * tt * tt, 0));
          s.scale.setScalar(1 - u);
        });
        const fl = prog(t, tCatch, 0.45);
        flash.position.copy(CAB.localToWorld(V(PXV + ARM_OUT + 0.05, PV, 0))); flash.material.opacity = fl > 0 && fl < 1 ? 0.45 * (1 - fl) : 0; flash.scale.setScalar(0.3 + fl * 0.8);
        if (t > tCatch && t < tCatch + 1.2) MAT.hook.emissive.setRGB(0.25 * (1 - (t - tCatch) / 1.2), 0.15 * (1 - (t - tCatch) / 1.2), 0);
        // teeth grow out of the rails
        const tg = back(prog(t, tTeeth, 0.5));
        teeth.forEach((m) => { m.visible = t >= tTeeth; m.scale.x = Math.max(0.001, tg); });
        renderer.render(scene, camera);
        placeLabels();
      };

      // ---------- overlays ----------
      const pill = (sel, a, b) => { pop(sel, a); tl.to(sel, { opacity: 0, duration: 0.2 }, b); };
      const show = (id, a, b) => { tl.fromTo("#lb-" + id, { opacity: 0 }, { opacity: 1, duration: 0.25 }, a); tl.to("#lb-" + id, { opacity: 0, duration: 0.2 }, b); };
      show("rope", W("l02", "rope"), tSnap1 - 0.1);
      pill("#v-p0", W("l02", "falls"), tReset + 0.2);
      show("teeth", tTeeth + 0.3, tHooks + 0.9);
      show("hooks", tHooks + 0.35, tNow);
      pill("#v-p1", W("l03", "fall."), W("l03", "But"));
      pill("#v-p2", tDown, S("l04"));
      show("pull", tPull + 0.1, tAs + 0.3);
      pill("#v-p3", tTight, S("l05"));
      fade("#v-slow", tSnap2 + 0.2); tl.to("#v-slow", { opacity: 0, duration: 0.2 }, tCatch + 0.4);
      show("spring", tSpring, tCatch);
      pill("#v-p4", tStops, tYou + 0.1);
      pop("#v-title", W("l06", "safety") - 0.1);
      fade("#v-otis", W("l06", "elevator") + 0.2);
      pop("#v-daily", W("l06", "Follow"));
      tl.to(["#v-title", "#v-otis", "#v-daily"], { opacity: 0, duration: 0.25 }, TIMING.duration - 0.2);

      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      renderAt(0);
'''

write("elevator", body, ["v-bg", "v-lbls"], js)
print("ok")
