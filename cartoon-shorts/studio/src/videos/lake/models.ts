// Props built from code: drilling rig, barges, tugboat, lifeboat, rubber duck, pizza, mine headframe, trees.
import * as THREE from "three";
import { Batch, V, boxGeo, lam, prop } from "../bridge/build";
import { beamHD, ctex, planksHD } from "../bridge/paint";

export const col = (c: string) => lam("c" + c, () => ({ color: c }));
export const beam = (a: THREE.Vector3, b: THREE.Vector3, th: number) => {
  const m = new THREE.Matrix4().compose(
    a.clone().add(b).multiplyScalar(0.5),
    new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), b.clone().sub(a).normalize()),
    V(1, 1, 1),
  );
  return new THREE.BoxGeometry(th, a.distanceTo(b), th).applyMatrix4(m);
};
const at = (x: number, y: number, z: number, yaw = 0) =>
  new THREE.Matrix4().makeRotationY(yaw).setPosition(x, y, z);
const cyl = (r: number, h: number, n = 16, r2 = r) => new THREE.CylinderGeometry(r2, r, h, n);
const group = (fill: (b: Batch) => void) => {
  const g = new THREE.Group(),
    b = new Batch();
  fill(b);
  b.build(g);
  return g;
};
const planks = () => lam("planksHD", () => ({ map: planksHD() }));
const wood = () => lam("deckSide", () => ({ map: beamHD() }));

export const DECK = 4; // rig deck height over the water
const lattice = (
  b: Batch,
  m: THREE.Material,
  y0: number,
  y1: number,
  w0: number,
  w1: number,
  n: number,
  th: number,
  z0 = 0,
  openFront = false,
) => {
  const c = (k: number, y: number) => {
    const w = w0 + ((w1 - w0) * (y - y0)) / (y1 - y0);
    return V(k === 0 || k === 3 ? -w : w, y, z0 + (k < 2 ? -w : w));
  };
  for (let k = 0; k < 4; k++) b.add(beam(c(k, y0), c(k, y1), th * 1.5), m);
  for (let i = 0; i < n; i++) {
    // panels shrink with height like a real derrick
    const e = (j: number) => y0 + (y1 - y0) * (1 - (1 - j / n) ** 1.25);
    const a = e(i),
      d = e(i + 1);
    for (let k = 0; k < 4; k++) {
      const k2 = (k + 1) % 4;
      b.add(beam(c(k, d), c(k2, d), th), m);
      if (openFront && i === 0 && k === 2) continue;
      b.add(beam(c(k, a), c(k2, d), th * 0.7), m);
      b.add(beam(c(k2, a), c(k, d), th * 0.7), m);
    }
  }
};
const stripeTex = () =>
  ctex("pipeStripe", 64, 128, (g) => {
    g.fillStyle = "#9aa3ad";
    g.fillRect(0, 0, 64, 128);
    g.strokeStyle = "#4b525c";
    g.lineWidth = 16;
    for (let k = -1; k < 2; k++) {
      g.beginPath();
      g.moveTo(-8, k * 128 + 150);
      g.lineTo(72, k * 128 - 10);
      g.stroke();
    }
  });
export type Rig = { g: THREE.Group; pipe: THREE.Group };
export const buildRig = (): Rig => {
  const g = group((b) => {
    const red = col("#d8432f"),
      steel = col("#6d7683"),
      white = col("#efe9da"),
      dark = col("#4b5563");
    for (const x of [-6.5, 6.5])
      for (const z of [-4.8, 4.8]) b.add(cyl(0.55, 14), steel, at(x, DECK - 7, z));
    for (const z of [-4.8, 4.8]) {
      b.add(beam(V(-6.5, 0.6, z), V(6.5, 3.2, z), 0.28), steel);
      b.add(beam(V(6.5, 0.6, z), V(-6.5, 3.2, z), 0.28), steel);
    }
    b.add(boxGeo(V(-8.5, DECK - 0.8, -6.5), V(8.5, DECK - 0.05, 6.5), 0, true), col("#e0a42e"));
    b.add(boxGeo(V(-8.5, DECK - 0.05, -6.5), V(8.5, DECK, 6.5), 2.5), planks());
    lattice(b, red, DECK, 34, 3.1, 0.7, 6, 0.26, -1, true);
    b.add(boxGeo(V(-1.1, 34, -2.1), V(1.1, 35, 0.1), 0, true), white);
    b.add(beam(V(0, 35, -1), V(0, 38, -1), 0.14), steel);
    b.add(boxGeo(V(-0.05, 36.8, -1), V(2.2, 38, -0.95)), col("#f3c63b"));
    // cabin, tanks, crane
    b.add(boxGeo(V(-8, DECK, -6), V(-4, DECK + 3, -2.6)), white);
    b.add(boxGeo(V(-8.2, DECK + 3, -6.2), V(-3.8, DECK + 3.3, -2.4), 0, true), red);
    b.add(boxGeo(V(-6.9, DECK + 1.2, -2.62), V(-5.1, DECK + 2.3, -2.56)), col("#3f7fae"));
    for (const z of [-4.6, -2.4]) b.add(cyl(0.95, 2.4), col("#3f8a66"), at(6.6, DECK + 1.2, z));
    for (const [x0, z0, x1, z1] of [
      [-8.4, 6.4, 8.4, 6.4],
      [-8.4, -6.4, 8.4, -6.4],
      [-8.4, -6.4, -8.4, 6.4],
      [8.4, -6.4, 8.4, 6.4],
    ]) {
      // rail stays below the hips so it never crosses a face
      b.add(beam(V(x0, DECK + 0.75, z0), V(x1, DECK + 0.75, z1), 0.09), col("#f3c63b"));
      const n = Math.round(Math.hypot(x1 - x0, z1 - z0) / 1.7);
      for (let i = 0; i <= n; i++) {
        const x = x0 + ((x1 - x0) * i) / n,
          z = z0 + ((z1 - z0) * i) / n;
        b.add(beam(V(x, DECK, z), V(x, DECK + 0.75, z), 0.08), col("#f3c63b"));
      }
    }
    b.add(cyl(0.7, 0.3, 20), dark, at(0, DECK + 0.15, 0.2));
  });
  const pipe = new THREE.Group();
  const t = stripeTex().clone();
  t.repeat.set(2, 22);
  t.needsUpdate = true;
  const m = new THREE.Mesh(
    new THREE.CylinderGeometry(0.17, 0.17, 24, 14),
    lam("pipeS", () => ({ map: t })),
  );
  m.position.y = DECK + 12;
  m.castShadow = true;
  const nut = new THREE.Mesh(cyl(0.4, 0.45, 6), col("#e0a42e"));
  nut.position.y = DECK + 0.6;
  nut.castShadow = true;
  pipe.add(m, nut);
  pipe.position.z = 0.2;
  g.add(pipe);
  return { g, pipe };
};

const BARGE = ["#b8503c", "#3f6fa8", "#4c8a5a", "#c98a34", "#7a5a94", "#a8443f"];
export const barge = (i: number) =>
  group((b) => {
    const c = col(BARGE[i % 6]);
    b.add(boxGeo(V(-6.5, -1.1, -2.6), V(6.5, 0.9, 2.6), 0, true), c);
    b.add(boxGeo(V(-6.7, 0.9, -2.8), V(6.7, 1.12, 2.8), 0, true), col("#e9dfca"));
    b.add(boxGeo(V(-6.3, 1.12, -2.4), V(6.3, 1.16, 2.4), 2.5), planks());
    if (i % 3 === 0)
      for (const x of [-3.6, 0, 3.6]) b.add(cyl(1.1, 1.9), col("#dfe3e6"), at(x, 2.1, 0));
    else if (i % 3 === 1)
      for (const x of [-3.2, 0.4, 3.8])
        b.add(
          boxGeo(V(x - 1.4, 1.16, -1.5), V(x + 1.4, 3.1, 1.5)),
          col(["#e0a42e", "#c9483a", "#5b8fc0"][(Math.round(x) + 6) % 3]),
        );
    else
      for (const [y, z] of [
        [1.5, -1.1],
        [1.5, -0.35],
        [1.5, 0.4],
        [1.5, 1.15],
        [2.1, -0.7],
        [2.1, 0.05],
        [2.1, 0.8],
      ])
        b.add(
          new THREE.CylinderGeometry(0.36, 0.36, 10, 10).rotateZ(Math.PI / 2),
          col("#8b94a0"),
          at(0, y, z),
        );
  });
const hull = (L: number, W: number, H: number) => {
  // plan shape with a pointed bow (+x), extruded upwards, wider at the top
  const s = new THREE.Shape();
  s.moveTo(-L / 2, -W / 2);
  s.lineTo(L * 0.18, -W / 2);
  s.quadraticCurveTo(L * 0.42, -W * 0.4, L / 2, 0);
  s.quadraticCurveTo(L * 0.42, W * 0.4, L * 0.18, W / 2);
  s.lineTo(-L / 2, W / 2);
  s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: H, bevelEnabled: false, curveSegments: 8 });
  g.rotateX(-Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const k = 0.8 + 0.2 * (p.getY(i) / H);
    p.setX(i, p.getX(i) * k);
    p.setZ(i, p.getZ(i) * k);
  }
  g.computeVertexNormals();
  return g;
};
export const tug = () =>
  group((b) => {
    b.add(hull(11, 4.6, 2.6), col("#2f5f86"), at(0, -1, 0));
    b.add(hull(11.3, 4.8, 0.3), col("#efe9da"), at(0, 1.5, 0));
    b.add(boxGeo(V(-2.6, 1.7, -1.4), V(1.6, 4, 1.4)), col("#efe9da"));
    b.add(boxGeo(V(-2.9, 4, -1.7), V(1.9, 4.3, 1.7), 0, true), col("#d8432f"));
    b.add(boxGeo(V(-1.6, 2.6, 1.4), V(0.8, 3.5, 1.46)), col("#3f7fae"));
    b.add(boxGeo(V(-1.6, 2.6, -1.46), V(0.8, 3.5, -1.4)), col("#3f7fae"));
    b.add(cyl(0.55, 2.2), col("#d8432f"), at(-1.4, 5.3, 0));
    b.add(cyl(0.6, 0.5), col("#2f3440"), at(-1.4, 6.3, 0));
  });
export const lifeboat = (c = "#ee7a2c") =>
  group((b) => {
    b.add(hull(7.4, 2.9, 1.3), col(c), at(0, -0.4, 0));
    b.add(hull(7.7, 3.1, 0.18), col("#f6ecd2"), at(0, 0.85, 0));
    // dark inset reads as the open inside of the boat
    b.add(hull(6.7, 2.45, 0.05), col("#6b4433"), at(0, 1.0, 0));
    for (const x of [-1.8, 0.6])
      b.add(boxGeo(V(x - 0.3, 1.02, -1), V(x + 0.3, 1.16, 1), 0, true), wood());
  });
export const duck = () =>
  group((b) => {
    const y = col("#f8c928"),
      o = col("#ee7a2c"),
      k = col("#241726");
    const ball = new THREE.SphereGeometry(1, 24, 16);
    const put = (
      x: number,
      yy: number,
      z: number,
      sx: number,
      sy: number,
      sz: number,
      m: THREE.Material,
    ) =>
      b.add(
        ball,
        m,
        new THREE.Matrix4().compose(V(x, yy, z), new THREE.Quaternion(), V(sx, sy, sz)),
      );
    put(0, 0.25, 0, 1.25, 0.8, 0.95, y);
    put(-1.05, 0.75, 0, 0.45, 0.4, 0.35, y);
    put(0.7, 1.4, 0, 0.68, 0.66, 0.64, y);
    put(1.45, 1.28, 0, 0.42, 0.16, 0.34, o);
    for (const s of [-1, 1]) {
      put(1.1, 1.62, s * 0.43, 0.13, 0.17, 0.1, k);
      put(-0.15, 0.4, s * 0.85, 0.65, 0.4, 0.2, y);
    }
  });
export const pizza = () => {
  const t = ctex("pizza", 512, 512, (g, r) => {
    g.fillStyle = "#c98037";
    g.fillRect(0, 0, 512, 512);
    const disc = (x: number, y: number, q: number, c: string, ink = 6) => {
      g.beginPath();
      g.arc(x, y, q, 0, 7);
      g.fillStyle = c;
      g.fill();
      if (ink) {
        g.strokeStyle = "#241726";
        g.lineWidth = ink;
        g.stroke();
      }
    };
    disc(256, 256, 214, "#c93f2a", 7);
    disc(256, 256, 196, "#f7cf5a", 0);
    for (let i = 0; i < 9; i++) {
      const a = i * 0.7 + 0.2,
        d = i === 8 ? 0 : 130 + (i % 2) * 20;
      disc(256 + d * Math.cos(a), 256 + d * Math.sin(a), 33, "#d2402c", 6);
    }
    for (let i = 0; i < 14; i++) {
      const a = r() * 6.28,
        d = 40 + r() * 140;
      disc(256 + d * Math.cos(a), 256 + d * Math.sin(a), 9, "#4c8a3a", 4);
    }
    g.strokeStyle = "rgba(110,50,20,.75)";
    g.lineWidth = 6;
    for (let i = 0; i < 4; i++) {
      const a = (i * Math.PI) / 4;
      g.beginPath();
      g.moveTo(256 + 214 * Math.cos(a), 256 + 214 * Math.sin(a));
      g.lineTo(256 - 214 * Math.cos(a), 256 - 214 * Math.sin(a));
      g.stroke();
    }
  });
  const g = new THREE.Group();
  const crust = col("#c98037");
  const m = new THREE.Mesh(new THREE.CylinderGeometry(1, 0.96, 0.12, 40), [
    crust,
    lam("pizzaTop", () => ({ map: t })),
    crust,
  ]);
  const rim = new THREE.Mesh(
    new THREE.TorusGeometry(0.93, 0.09, 10, 40).rotateX(Math.PI / 2),
    crust,
  );
  rim.position.y = 0.06;
  m.castShadow = rim.castShadow = true;
  g.add(m, rim);
  return g;
};
export const tree = (h: number, k = 0) =>
  group((b) =>
    prop(b, {}, ["tree_oak", "tree_fat", "tree-high-round", "tree_cone"][k % 4], 0, 0, 0, h, k),
  );
/** mine headframe with a winding wheel and the lift cage door */
export const headframe = () => {
  const g = group((b) => {
    const red = col("#c9483a"),
      white = col("#efe3c8");
    lattice(b, red, 0, 15, 2.6, 1.3, 4, 0.3, -6);
    b.add(beam(V(-1.3, 15, -6), V(-9, 0, -8), 0.42), red);
    b.add(beam(V(1.3, 15, -6), V(9, 0, -8), 0.42), red);
    b.add(boxGeo(V(-6.5, 0, -16), V(6.5, 7, -8.9)), white);
    b.add(boxGeo(V(-7, 7, -16.5), V(7, 7.6, -8.5), 0, true), col("#5f7f94"));
    b.add(boxGeo(V(-1.7, 0, -3.5), V(1.7, 3.6, -3.35)), col("#3a3f4c"));
    b.add(boxGeo(V(-2, 3.6, -3.7), V(2, 4, -3.2), 0, true), col("#f3c63b"));
    for (const x of [-1.9, 1.9])
      b.add(boxGeo(V(x - 0.14, 0, -3.6), V(x + 0.14, 3.6, -3.25)), col("#f3c63b"));
    b.add(
      cyl(7, 5.5, 28, 0.5),
      lam("saltHeap", () => ({ color: "#f3eee6" })),
      at(19, 2.7, -20),
    );
    b.add(
      cyl(5, 4, 28, 0.4),
      lam("saltHeap", () => ({ color: "#f3eee6" })),
      at(-17, 2, -18),
    );
  });
  const wheel = group((b) => {
    b.add(new THREE.TorusGeometry(1.9, 0.18, 8, 32), col("#3a3f4c"));
    for (let i = 0; i < 4; i++) {
      const a = (i * Math.PI) / 4;
      b.add(
        beam(
          V(-1.9 * Math.cos(a), -1.9 * Math.sin(a), 0),
          V(1.9 * Math.cos(a), 1.9 * Math.sin(a), 0),
          0.13,
        ),
        col("#3a3f4c"),
      );
    }
  });
  wheel.position.set(0, 16.4, -6);
  g.add(wheel);
  return { g, wheel };
};
export { wood, planks, at, cyl, group };
