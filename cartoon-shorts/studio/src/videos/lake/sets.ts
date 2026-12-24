// The places of the story. Only one is visible at a time, so all of them sit at the origin.
//   lake: calm / whirlpool, rig, barges, shore   fall: the drained pit with the canal waterfall
//   cut: section through lake, ground and mine   deep: the same section after the disaster
//   tub: bathtub with the salt drain             head: the mine's lift at the surface
import * as THREE from "three";
import { Batch, V, boxGeo, house, lam, prop, quad } from "../bridge/build";
import { ctex, grassHD, rng, stoneHD } from "../bridge/paint";
import { NOINK } from "../bridge/ink";
import {
  barge,
  beam,
  buildRig,
  col,
  cyl,
  at,
  duck,
  headframe,
  lifeboat,
  pizza,
  tree,
  tug,
  wood,
  Rig,
} from "./models";
import { SwirlDisc, waterMat, WaterMat } from "./water";

export type SetName = "lake" | "fall" | "cut" | "deep" | "tub" | "head";
export const SHORE = 88; // lake radius
export const GROUND = 1.2;

const grass = () => lam("grassHD", () => ({ map: grassHD() }));
const mud = () =>
  lam("mud", () => ({
    map: ctex("mudT", 512, 512, (g, r) => {
      g.fillStyle = "#b98a5c";
      g.fillRect(0, 0, 512, 512);
      for (let i = 0; i < 60; i++) {
        g.strokeStyle = r() < 0.5 ? "rgba(90,55,35,.45)" : "rgba(240,205,150,.4)";
        g.lineWidth = 3;
        g.lineCap = "round";
        const x = r() * 512,
          y = r() * 512;
        g.beginPath();
        g.moveTo(x, y);
        g.quadraticCurveTo(x + 18, y - 9, x + 30 + r() * 30, y);
        g.stroke();
      }
    }),
  }));
const flat = (x0: number, x1: number, z0: number, z1: number, y: number, tile: number) =>
  quad(V(x0, y, z1), V(x1, y, z1), V(x1, y, z0), V(x0, y, z0), (x1 - x0) / tile, (z1 - z0) / tile);
/** ring strip between two radius/height pairs, world-space uv */
const ring = (r0: number, y0: number, r1: number, y1: number, tile: number, wob = 0, n = 96) => {
  const p: number[] = [],
    uv: number[] = [],
    idx: number[] = [];
  for (let k = 0; k <= n; k++) {
    const a = (k / n) * Math.PI * 2,
      w = wob * (Math.sin(a * 5 + 1) + 0.6 * Math.sin(a * 9 + 2));
    for (const [r, y] of [
      [r0 + w, y0],
      [r1 + (r1 > 400 ? 0 : w), y1],
    ]) {
      const x = r * Math.cos(a),
        z = r * Math.sin(a);
      p.push(x, y, z);
      uv.push(x / tile, z / tile);
    }
    if (k < n) {
      const i = k * 2;
      idx.push(i, i + 2, i + 1, i + 1, i + 2, i + 3);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3));
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  if (g.attributes.normal.getY(0) < 0) {
    g.setIndex(idx.map((_, i) => idx[i % 3 === 1 ? i + 1 : i % 3 === 2 ? i - 1 : i]));
    g.computeVertexNormals();
  }
  return g;
};
/** trees and houses scattered around a clearing, leaving the camera sector around +z open near the water */
const scenery = (b: Batch, r0: number, r1: number, n: number, y: number, seed: number) => {
  const r = rng(seed),
    names = ["tree_oak", "tree_fat", "tree-high-round", "tree_cone", "tree_default"];
  for (let i = 0; i < n; i++) {
    const a = r() * Math.PI * 2,
      d = r0 + (r1 - r0) * r() ** 1.3,
      x = d * Math.sin(a),
      z = d * Math.cos(a),
      h = 7 + r() * 6;
    if (z > 0 && Math.abs(x) < 26 && z < 150) continue;
    prop(b, {}, names[Math.floor(r() * 5)], x, y, z, h, r() * 6);
  }
  for (let i = 0; i < 26; i++) {
    const a = r() * Math.PI * 2,
      d = r0 + 1 + r() * 14,
      x = d * Math.sin(a),
      z = d * Math.cos(a);
    if (z > 0 && Math.abs(x) < 16) continue;
    prop(b, {}, "plant_bushLarge", x, y, z, 1.6 + r() * 1.4, r() * 6);
  }
};

// ---------------- riders: everything that circles in the whirlpool ----------------
export type Rider = {
  o: THREE.Object3D;
  r: number;
  th: number;
  gone: number;
  kind: "barge" | "tug" | "tree";
};
export type Lake = {
  g: THREE.Group;
  water: SwirlDisc;
  rig: Rig;
  rigRoot: THREE.Group;
  riders: Rider[];
  pizza: THREE.Group;
  boat: THREE.Group;
  duck: THREE.Group;
  ring: THREE.Group;
  popped: THREE.Object3D[];
  hats: THREE.Object3D[];
};
export const HOLE_R = 9;
export const swimRing = () => {
  const g = new THREE.Group(),
    t = new THREE.Mesh(
      new THREE.TorusGeometry(0.6, 0.17, 12, 32).rotateX(Math.PI / 2),
      col("#f8c928"),
    );
  t.castShadow = true;
  g.add(t);
  const d = duck();
  d.scale.setScalar(0.24);
  d.position.set(0.62, 0.0, 0.42);
  d.rotation.y = -0.9;
  g.add(d);
  return g;
};
const buildLake = (wm: WaterMat): Lake => {
  const g = new THREE.Group(),
    b = new Batch();
  b.add(ring(SHORE - 4, -2.2, SHORE + 3, GROUND - 0.15, 9, 1.6), mud());
  b.add(ring(SHORE + 3, GROUND - 0.15, SHORE + 4.5, GROUND, 6, 1.6), grass());
  b.add(ring(SHORE + 4.5, GROUND, 900, GROUND, 6, 1.6), grass());
  scenery(b, SHORE + 9, SHORE + 95, 120, GROUND, 5);
  for (const [x, z, yaw, w, si] of [
    [-52, -104, 0.2, 9, 0],
    [-36, -112, 0, 10, 3],
    [30, -108, -0.1, 9, 2],
    [66, -98, -0.5, 10, 4],
  ] as const)
    house(b, x, z, yaw, w, 7, 6.4, si, GROUND);
  // small jetty on the near shore
  for (let i = 0; i < 8; i++)
    b.add(boxGeo(V(11, 0.75, 76 + i * 1.7), V(13.6, 0.95, 77.5 + i * 1.7), 0, true), wood());
  for (const x of [11.2, 13.4])
    for (const z of [76.5, 82, 88]) b.add(cyl(0.16, 4), wood(), at(x, -0.4, z));
  b.build(g);
  const water = new SwirlDisc(SHORE + 6, wm);
  g.add(water.mesh);
  const rig = buildRig(),
    rigRoot = new THREE.Group();
  rigRoot.add(rig.g);
  g.add(rigRoot);
  const riders: Rider[] = [];
  const add = (o: THREE.Object3D, r: number, th: number, gone: number, kind: Rider["kind"]) => {
    g.add(o);
    riders.push({ o, r, th, gone, kind });
  };
  for (let i = 0; i < 11; i++)
    add(barge(i), 24 + ((i * 7) % 11) * 3.6, i * 2.4, 45.0 + i * 0.13, "barge");
  add(tug(), 21, 5.2, 46.35, "tug");
  for (let i = 0; i < 6; i++)
    add(tree(8 + (i % 3) * 1.5, i), 44 + i * 5, i * 1.05 + 0.4, 47.1 + i * 0.22, "tree");
  const pz = pizza();
  g.add(pz);
  const boat = lifeboat();
  g.add(boat);
  const dk = duck();
  g.add(dk);
  const rg = swimRing();
  g.add(rg);
  const popped = Array.from({ length: 9 }, (_, i) => {
    const o = barge(i);
    g.add(o);
    return o;
  });
  const hats = ["#f4c531", "#ffffff", "#ee7a2c"].map((c) => {
    const h = new THREE.Mesh(new THREE.SphereGeometry(0.34, 18, 10, 0, 7, 0, Math.PI / 2), col(c));
    const brim = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.05, 20), col(c));
    h.add(brim);
    g.add(h);
    return h;
  });
  return { g, water, rig, rigRoot, riders, pizza: pz, boat, duck: dk, ring: rg, popped, hats };
};

// ---------------- the pit and the waterfall ----------------
const PIT = 34,
  PIT_D = 50,
  CANAL = 8;
export type Fall = {
  g: THREE.Group;
  sheet: THREE.Mesh;
  tex: THREE.Texture;
  bottom: SwirlDisc;
  canal: WaterMat;
  boat: THREE.Group;
};
const strataTex = () =>
  ctex("strata", 1024, 1024, (g, r) => {
    const cols = [
      "#a8703f",
      "#c98d52",
      "#b5794a",
      "#dcae72",
      "#a3683e",
      "#c58a5a",
      "#8f5c3c",
      "#b98a66",
      "#d2a679",
      "#94684a",
    ];
    for (let i = 0; i < 10; i++) {
      const y = i * 102.4;
      g.fillStyle = cols[i];
      g.fillRect(0, y, 1024, 104);
      g.strokeStyle = "#3a2530";
      g.lineWidth = 5;
      g.beginPath();
      for (let x = 0; x <= 1024; x += 16) {
        const yy = y + 8 * Math.sin((x / 1024) * Math.PI * 6 + i);
        if (x) g.lineTo(x, yy);
        else g.moveTo(x, yy);
      }
      if (i) g.stroke();
      for (let k = 0; k < 16; k++) {
        const x = r() * 1000,
          yy = y + 20 + r() * 70;
        g.strokeStyle = r() < 0.5 ? "rgba(58,37,48,.5)" : "rgba(255,230,180,.45)";
        g.lineWidth = 4;
        g.beginPath();
        g.moveTo(x, yy);
        g.quadraticCurveTo(x + 20, yy + 6, x + 34 + r() * 30, yy);
        g.stroke();
      }
    }
  });
const buildFall = (): Fall => {
  const g = new THREE.Group(),
    b = new Batch();
  b.add(ring(PIT, 0, 62, 0.02, 9, 0), mud());
  b.add(ring(62, 0.02, 900, 0.02, 6, 0), grass());
  const wallT = strataTex().clone();
  wallT.repeat.set(5, 1);
  wallT.needsUpdate = true;
  b.add(
    new THREE.CylinderGeometry(PIT, PIT * 0.9, PIT_D, 72, 1, true),
    lam("pitWall", () => ({ map: wallT, side: THREE.DoubleSide })),
    at(0, -PIT_D / 2, 0),
  );
  for (const s of [-1, 1]) {
    b.add(
      boxGeo(
        V(s < 0 ? -CANAL - 2.4 : CANAL, -0.6, -600),
        V(s < 0 ? -CANAL : CANAL + 2.4, 1.1, -PIT + 0.6),
        3,
      ),
      lam("bankStone", () => ({ map: stoneHD("copeHD") })),
    );
    for (let i = 0; i < 14; i++)
      prop(
        b,
        {},
        i % 2 ? "tree_oak" : "tree_fat",
        s * (20 + (i % 3) * 7),
        0,
        -52 - i * 15,
        8 + (i % 4),
        i,
      );
  }
  scenery(b, 70, 170, 60, 0.02, 9);
  b.build(g);
  // the canal lies on the ground between two stone banks; uv/world flow comes from the water shader
  const canal = waterMat(0.8),
    strip = new THREE.Mesh(flat(-CANAL, CANAL, -600, -PIT, 0.35, 1), canal.mat);
  strip.receiveShadow = true;
  g.add(strip);
  const tex = ctex("fallT", 512, 512, (c, r) => {
    c.fillStyle = "#4bb4d6";
    c.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 90; i++) {
      const x = r() * 512,
        y = r() * 512,
        h = 60 + r() * 200;
      c.strokeStyle = ["#e9fbff", "#a9e2f0", "#2f8fb8", "#ffffff"][i % 4];
      c.lineWidth = 4 + r() * 9;
      c.lineCap = "round";
      for (const o of [-512, 0, 512]) {
        c.beginPath();
        c.moveTo(x, y + o);
        c.lineTo(x, y + h + o);
        c.stroke();
      }
    }
  }).clone();
  tex.repeat.set(1.4, 3);
  tex.needsUpdate = true;
  const NX = 20,
    NY = 36,
    sg = new THREE.PlaneGeometry(1, 1, NX, NY),
    p = sg.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const u = p.getX(i) + 0.5,
      v = 0.5 - p.getY(i);
    const out = 1.5 + 9 * Math.sqrt(v),
      bulge = Math.sin(u * Math.PI) * 0.8;
    p.setXYZ(
      i,
      (u - 0.5) * 2 * CANAL * (1 + 0.12 * v),
      0.35 - PIT_D * v ** 1.15,
      -PIT + (v === 0 ? 0 : out + bulge) - 1.5,
    );
  }
  sg.computeVertexNormals();
  const sheet = new THREE.Mesh(
    sg,
    new THREE.MeshBasicMaterial({ map: tex, side: THREE.DoubleSide }),
  );
  sheet.layers.set(NOINK); // no ink frame around the falling water
  g.add(sheet);
  const bw = waterMat(0.5),
    bottom = new SwirlDisc(PIT, bw);
  bottom.mesh.position.y = -PIT_D + 3;
  g.add(bottom.mesh);
  const boat = lifeboat("#d8432f");
  g.add(boat);
  return { g, sheet, tex, bottom, canal, boat };
};

// ---------------- section through the ground ----------------
export const CAVE = { x0: -26, x1: 26, y0: -50, y1: -41, d: 22 };
export type Cut = {
  g: THREE.Group;
  rig: Rig;
  bit: THREE.Group;
  jet: THREE.Mesh;
  flood: THREE.Mesh;
  floodM: WaterMat;
  rubble: THREE.Mesh[];
  crack: THREE.Mesh;
  lampGlow: THREE.Mesh[];
  section: THREE.Group;
};
const sectionTex = () =>
  ctex("section", 2048, 1024, (g, r) => {
    // 180 m x 90 m of ground, y = 1 at the top
    const X = 2048,
      m = 1024 / 90;
    const layers: [number, string][] = [
      [0, "#8a5a38"],
      [3, "#b8763f"],
      [9, "#d79a56"],
      [15, "#a9683f"],
      [21, "#c78753"],
      [26, "#e9dfd6"],
    ];
    layers.forEach(([d, c], i) => {
      const y = d * m,
        next = (layers[i + 1]?.[0] ?? 90) * m;
      const edge = (x: number) =>
        i
          ? y +
            10 * Math.sin((x / X) * 12 + i * 2) +
            5 * Math.sin((x / X) * 31 + i) -
            (i === 5 ? 55 * Math.exp(-(((x - X / 2) / 420) ** 2)) : 0)
          : y;
      g.beginPath();
      g.moveTo(0, 1024);
      for (let x = 0; x <= X; x += 16) g.lineTo(x, edge(x));
      g.lineTo(X, 1024);
      g.closePath();
      g.fillStyle = c;
      g.fill();
      if (i) {
        g.strokeStyle = "#3a2530";
        g.lineWidth = 5;
        g.beginPath();
        for (let x = 0; x <= X; x += 16) {
          if (x) g.lineTo(x, edge(x));
          else g.moveTo(x, edge(x));
        }
        g.stroke();
      }
      for (let k = 0; k < (i === 5 ? 150 : 46); k++) {
        const x = r() * X,
          yy = i === 5 ? y + 30 + r() * (1024 - y) : y + 14 + r() * Math.max(4, next - y - 26);
        if (i === 5) {
          g.strokeStyle = r() < 0.5 ? "rgba(150,135,165,.55)" : "rgba(255,255,255,.9)";
          g.lineWidth = 3;
          g.beginPath();
          g.moveTo(x, yy);
          g.lineTo(x + 9, yy - 12);
          g.lineTo(x + 18, yy);
          g.stroke();
        } else {
          g.fillStyle = r() < 0.5 ? "rgba(58,37,48,.35)" : "rgba(255,225,170,.4)";
          g.beginPath();
          g.ellipse(x, yy, 5 + r() * 8, 3 + r() * 4, r(), 0, 7);
          g.fill();
        }
      }
    });
  });
const saltTex = () =>
  ctex("saltW", 1024, 1024, (g, r) => {
    g.fillStyle = "#efe6de";
    g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 9; i++) {
      g.strokeStyle = "rgba(170,150,175,.55)";
      g.lineWidth = 9;
      g.beginPath();
      for (let x = 0; x <= 1024; x += 32) {
        const y = i * 114 + 12 * Math.sin((x / 1024) * Math.PI * 4 + i);
        if (x) g.lineTo(x, y);
        else g.moveTo(x, y);
      }
      g.stroke();
    }
    for (let i = 0; i < 90; i++) {
      const x = r() * 1000,
        y = r() * 1000,
        s = 8 + r() * 16;
      g.fillStyle = r() < 0.5 ? "#ffffff" : "#d9cbd6";
      g.strokeStyle = "rgba(90,70,95,.6)";
      g.lineWidth = 3;
      g.beginPath();
      g.moveTo(x, y);
      g.lineTo(x + s, y - s);
      g.lineTo(x + 2 * s, y);
      g.lineTo(x + s, y + s);
      g.closePath();
      g.fill();
      g.stroke();
    }
  });
const salt = () => lam("saltW", () => ({ map: saltTex() }));
const faceMat = () => lam("sectionF", () => ({ map: sectionTex() }));
const facePlane = (outline: [number, number][], hole?: [number, number][]) => {
  const s = new THREE.Shape(outline.map(([x, y]) => new THREE.Vector2(x, y)));
  if (hole) s.holes.push(new THREE.Path(hole.map(([x, y]) => new THREE.Vector2(x, y))));
  const g = new THREE.ShapeGeometry(s, 24),
    p = g.attributes.position,
    uv: number[] = [];
  for (let i = 0; i < p.count; i++) uv.push((p.getX(i) + 90) / 180, 1 - (GROUND - p.getY(i)) / 90);
  g.setAttribute("uv", new THREE.Float32BufferAttribute(uv, 2));
  return g;
};
const backdrop = (
  w: number,
  y0: number,
  y1: number,
  z: number,
  c0: string,
  c1: string,
  key: string,
) => {
  const t = ctex(key, 16, 256, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, c0);
    gr.addColorStop(1, c1);
    g.fillStyle = gr;
    g.fillRect(0, 0, 16, 256);
  });
  t.wrapT = THREE.ClampToEdgeWrapping;
  const m = new THREE.Mesh(
    new THREE.PlaneGeometry(w, y1 - y0),
    new THREE.MeshBasicMaterial({ map: t, fog: false }),
  );
  m.position.set(0, (y0 + y1) / 2, z);
  m.layers.set(NOINK);
  return m;
};
const LAKE_X = 46;
const shoreTop = (b: Batch) => {
  for (const s of [-1, 1]) {
    b.add(flat(s < 0 ? -400 : LAKE_X, s < 0 ? -LAKE_X : 400, -90, 0, GROUND, 6), grass());
    for (let i = 0; i < 9; i++)
      prop(
        b,
        {},
        ["tree_oak", "tree_fat", "tree_cone"][i % 3],
        s * (52 + (i % 4) * 9),
        GROUND,
        -6 - i * 7,
        8 + (i % 3) * 2,
        i,
      );
  }
  b.add(flat(-400, 400, -500, -90, GROUND, 6), grass());
  b.add(boxGeo(V(-LAKE_X - 1, -3, -91), V(LAKE_X + 1, GROUND, -90)), mud());
  for (let i = 0; i < 22; i++)
    prop(
      b,
      {},
      ["tree_oak", "tree_fat", "tree-high-round"][i % 3],
      -90 + i * 8.6,
      GROUND,
      -98 - (i % 4) * 8,
      9 + (i % 3) * 2,
      i,
    );
};
const buildCut = (wm: WaterMat): Cut => {
  const g = new THREE.Group(),
    b = new Batch(),
    c = CAVE;
  const rr = (dx: number, dy: number): [number, number][] => [
    [c.x0, c.y0],
    [c.x1, c.y0],
    [c.x1, c.y1 - dy],
    [c.x1 - dx, c.y1],
    [c.x0 + dx, c.y1],
    [c.x0, c.y1 - dy],
  ];
  shoreTop(b);
  b.add(
    facePlane(
      [
        [-90, GROUND],
        [-LAKE_X, GROUND],
        [-LAKE_X + 5, -3],
        [LAKE_X - 5, -3],
        [LAKE_X, GROUND],
        [90, GROUND],
        [90, -88],
        [-90, -88],
      ],
      rr(3, 3),
    ),
    faceMat(),
  );
  // cavern: floor, back wall, sides, roof, pillars
  const S = salt(),
    z0 = -c.d;
  b.add(quad(V(c.x0, c.y0, 0), V(c.x1, c.y0, 0), V(c.x1, c.y0, z0), V(c.x0, c.y0, z0), 5, 2.4), S);
  b.add(
    quad(V(c.x0, c.y0, z0), V(c.x1, c.y0, z0), V(c.x1, c.y1, z0), V(c.x0, c.y1, z0), 5, 1.3),
    lam("saltBack", () => ({ map: saltTex(), color: "#b79bb5" })),
  );
  b.add(quad(V(c.x0, c.y1, z0), V(c.x1, c.y1, z0), V(c.x1, c.y1, 0), V(c.x0, c.y1, 0), 5, 2.4), S);
  b.add(
    quad(V(c.x0, c.y0, 0), V(c.x0, c.y0, z0), V(c.x0, c.y1, z0), V(c.x0, c.y1, 0), 2.4, 1.3),
    S,
  );
  b.add(
    quad(V(c.x1, c.y0, z0), V(c.x1, c.y0, 0), V(c.x1, c.y1, 0), V(c.x1, c.y1, z0), 2.4, 1.3),
    S,
  );
  for (const x of [-18, -6.5, 6.5, 18])
    b.add(boxGeo(V(x - 1.7, c.y0, -17), V(x + 1.7, c.y1, -13), 5), S);
  // rails, cart full of salt, lamps
  for (const z of [-7.6, -6.2])
    b.add(boxGeo(V(c.x0, c.y0, z - 0.06), V(c.x1, c.y0 + 0.14, z + 0.06)), col("#4b5563"));
  for (let x = -25; x < 26; x += 1.6)
    b.add(boxGeo(V(x, c.y0, -8), V(x + 0.4, c.y0 + 0.08, -5.8)), wood());
  b.add(boxGeo(V(-5, c.y0 + 0.5, -8), V(-2.2, c.y0 + 1.7, -5.8)), col("#c9483a"));
  b.add(new THREE.SphereGeometry(1, 16, 8).scale(1.3, 0.6, 1), S, at(-3.6, c.y0 + 1.7, -6.9));
  for (const x of [-4.4, -2.8])
    b.add(
      new THREE.CylinderGeometry(0.42, 0.42, 0.2, 14).rotateX(Math.PI / 2),
      col("#3a3f4c"),
      at(x, c.y0 + 0.45, -5.75),
    );
  const lampX = [-19, -9, -2.7, 2.7, 9, 19];
  for (const x of lampX) {
    b.add(beam(V(x, c.y1, -9), V(x, c.y1 - 2.3, -9), 0.07), col("#3a3f4c"));
    b.add(new THREE.ConeGeometry(0.75, 0.6, 16), col("#3f8a66"), at(x, c.y1 - 2.4, -9));
  }
  b.build(g);
  const lampGlow = lampX.map((x) => {
    const m = new THREE.Mesh(
      new THREE.SphereGeometry(0.34, 14, 10),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(3.2, 2.3, 1.1) }),
    );
    m.position.set(x, c.y1 - 2.75, -9);
    g.add(m);
    return m;
  });
  const top = new THREE.Mesh(flat(-LAKE_X, LAKE_X, -90, -0.2, -0.2, 1), wm.mat);
  top.receiveShadow = true;
  g.add(top);
  g.add(backdrop(110, -3.4, -0.2, -0.6, "#5cc0d8", "#2f86b4", "cutWater"));
  const rig = buildRig();
  rig.g.position.z = -7;
  g.add(rig.g);
  // the drill string in front of the section, down to just above the cavern
  const section = new THREE.Group();
  const pipeM = col("#8b94a0");
  const line = new THREE.Mesh(
    new THREE.CylinderGeometry(0.3, 0.3, 1, 12).translate(0, -0.5, 0),
    pipeM,
  );
  line.position.set(0, 3, 0.35);
  line.name = "line";
  line.castShadow = true;
  const tip = new THREE.Mesh(new THREE.ConeGeometry(0.75, 1.5, 8).rotateX(Math.PI), col("#e0a42e"));
  tip.name = "tip";
  tip.position.set(0, 0, 0.35);
  section.add(line, tip);
  g.add(section);
  // the bit that comes through the roof (seen from inside), rubble, water jet, flood
  const bit = new THREE.Group();
  const shaft = new THREE.Mesh(
    new THREE.CylinderGeometry(0.42, 0.42, 8, 14),
    lam("pipeS", () => ({})),
  );
  shaft.position.y = 4.8;
  const cone = new THREE.Mesh(
    new THREE.ConeGeometry(1.15, 1.7, 9).rotateX(Math.PI),
    col("#e0a42e"),
  );
  const collar = new THREE.Mesh(new THREE.CylinderGeometry(1.15, 1.15, 0.6, 9), col("#c98a24"));
  collar.position.y = 1.1;
  bit.add(shaft, cone, collar);
  bit.position.set(0, c.y1, -9);
  g.add(bit);
  const crack = new THREE.Mesh(
    new THREE.CircleGeometry(2.4, 9).rotateX(Math.PI / 2),
    col("#4a3a52"),
  );
  crack.position.set(0, c.y1 - 0.03, -9);
  g.add(crack);
  const jetT = ctex("fallT", 1, 1, () => {}).clone();
  jetT.repeat.set(1, 1.4);
  jetT.needsUpdate = true;
  const jet = new THREE.Mesh(
    new THREE.CylinderGeometry(1, 1.35, c.y1 - c.y0, 22, 1, true),
    new THREE.MeshBasicMaterial({ map: jetT, side: THREE.DoubleSide }),
  );
  jet.position.set(0, (c.y0 + c.y1) / 2, -9);
  g.add(jet);
  const rubble = Array.from({ length: 12 }, (_, i) => {
    const m = new THREE.Mesh(new THREE.DodecahedronGeometry(0.3 + 0.12 * (i % 4)), salt());
    m.castShadow = true;
    g.add(m);
    return m;
  });
  const floodM = waterMat(0.35);
  const flood = new THREE.Mesh(flat(c.x0, c.x1, z0, 30, 0, 1), floodM.mat);
  g.add(flood);
  return { g, rig, bit, jet, flood, floodM, rubble, crack, lampGlow, section };
};
export type Deep = { g: THREE.Group; rig: Rig; boat: THREE.Group };
const buildDeep = (wm: WaterMat): Deep => {
  const g = new THREE.Group(),
    b = new Batch();
  shoreTop(b);
  b.add(
    facePlane([
      [-90, GROUND],
      [-LAKE_X, GROUND],
      [-LAKE_X + 6, -5],
      [-26, -13],
      [-18, -30],
      [-15, -56],
      [-9, -61],
      [9, -61],
      [15, -56],
      [18, -30],
      [26, -13],
      [LAKE_X - 6, -5],
      [LAKE_X, GROUND],
      [90, GROUND],
      [90, -88],
      [-90, -88],
    ]),
    faceMat(),
  );
  // side shelves give the hole some depth behind the section
  b.add(boxGeo(V(-20, -66, -20), V(20, -60.6, 0), 5, true), salt());
  b.build(g);
  const top = new THREE.Mesh(flat(-LAKE_X, LAKE_X, -90, -0.2, -0.2, 1), wm.mat);
  top.receiveShadow = true;
  g.add(top);
  g.add(backdrop(120, -68, -0.2, -21, "#58bcd6", "#12385f", "deepWater"));
  const rig = buildRig();
  rig.g.scale.setScalar(0.62);
  rig.g.position.set(3, -57, -10);
  rig.g.rotation.set(0.1, 0.5, 0.5);
  g.add(rig.g);
  const t = tug();
  t.position.set(-9, -58.5, -8);
  t.rotation.set(0.2, 0.4, -0.25);
  g.add(t);
  const boat = lifeboat();
  g.add(boat);
  return { g, rig, boat };
};

// ---------------- bathtub ----------------
export type Tub = {
  g: THREE.Group;
  water: SwirlDisc;
  duck: THREE.Group;
  plug: THREE.Group;
  hole: THREE.Mesh;
  crystals: THREE.Mesh[];
  collar: THREE.Mesh;
};
const buildTub = (): Tub => {
  const g = new THREE.Group(),
    b = new Batch();
  const tile = (key: string, a: string, c: string) =>
    lam(key, () => ({
      map: ctex(key, 256, 256, (k) => {
        for (let i = 0; i < 4; i++) {
          k.fillStyle = i === 0 || i === 3 ? a : c;
          k.fillRect((i % 2) * 128, (i >> 1) * 128, 128, 128);
        }
        k.strokeStyle = "#4a5670";
        k.lineWidth = 5;
        k.strokeRect(0, 0, 256, 256);
        k.beginPath();
        k.moveTo(128, 0);
        k.lineTo(128, 256);
        k.moveTo(0, 128);
        k.lineTo(256, 128);
        k.stroke();
      }),
    }));
  b.add(flat(-14, 14, -5, 14, 0, 2.2), tile("tileF", "#f6efe2", "#8fc3c9"));
  b.add(
    quad(V(-14, 0, -4), V(14, 0, -4), V(14, 5, -4), V(-14, 5, -4), 12, 2.2),
    tile("tileW", "#bfe3e4", "#d9f0ee"),
  );
  b.add(quad(V(-14, 5, -4), V(14, 5, -4), V(14, 14, -4), V(-14, 14, -4)), col("#f3d9a4"));
  b.add(boxGeo(V(-14, 4.9, -4), V(14, 5.2, -3.8)), col("#e8875a"));
  b.add(boxGeo(V(-5.6, 6.2, -4), V(-2.2, 10.4, -3.8)), col("#f6efe2"));
  b.add(boxGeo(V(-5.3, 6.5, -3.8), V(-2.5, 10.1, -3.75)), col("#6fb4e0"));
  // tub body: turned profile stretched along x
  const pts = [
    [0, 0.35],
    [1.6, 0.4],
    [2.1, 0.8],
    [2.35, 2.5],
    [2.62, 2.62],
    [2.62, 2.78],
    [2.3, 2.8],
    [2.1, 2.55],
    [1.86, 1.0],
    [1.5, 0.75],
    [0, 0.72],
  ].map(([x, y]) => new THREE.Vector2(x, y));
  const lathe = new THREE.LatheGeometry(pts, 48);
  lathe.scale(1.55, 1, 1);
  b.add(
    lathe,
    lam("enamel", () => ({ color: "#f7f3ea", side: THREE.DoubleSide })),
  );
  for (const x of [-2.2, 2.2])
    for (const z of [-1.1, 1.1])
      b.add(new THREE.SphereGeometry(0.34, 14, 10), col("#d9a441"), at(x, 0.3, z));
  // tap on the wall side
  b.add(beam(V(3.3, 2.8, -1.4), V(3.3, 4, -1.4), 0.24), col("#d9a441"));
  b.add(beam(V(3.3, 3.9, -1.4), V(2.5, 3.9, -0.9), 0.24), col("#d9a441"));
  b.build(g);
  const wm = waterMat(0.055),
    water = new SwirlDisc(2.02, wm);
  water.mesh.receiveShadow = false;
  g.add(water.mesh);
  const dk = duck();
  dk.scale.setScalar(0.38);
  g.add(dk);
  const plug = new THREE.Group();
  const chain = new THREE.Mesh(cyl(0.022, 1.15, 8), col("#8b94a0"));
  chain.position.y = 0.68;
  plug.add(chain);
  const pl = new THREE.Mesh(cyl(0.3, 0.22, 18, 0.36), col("#3a3f4c"));
  plug.add(pl);
  g.add(plug);
  const hole = new THREE.Mesh(
    new THREE.CircleGeometry(1, 40).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({ color: "#0c0a16" }),
  );
  g.add(hole);
  const collar = new THREE.Mesh(
    new THREE.TorusGeometry(1, 0.13, 10, 48).rotateX(Math.PI / 2),
    salt(),
  );
  g.add(collar);
  const crystals = Array.from({ length: 34 }, (_, i) => {
    const m = new THREE.Mesh(new THREE.BoxGeometry(0.17, 0.17, 0.17), salt());
    m.rotation.set(i, i * 2.1, i * 0.7);
    m.castShadow = true;
    g.add(m);
    return m;
  });
  return { g, water, duck: dk, plug, hole, crystals, collar };
};

export type Head = { g: THREE.Group; wheel: THREE.Group };
const buildHead = (): Head => {
  const g = new THREE.Group(),
    b = new Batch();
  b.add(flat(-500, 500, -500, 500, 0, 6), grass());
  b.add(flat(-9, 9, -8, 60, 0.02, 9), mud());
  scenery(b, 30, 120, 70, 0, 13);
  b.build(g);
  const h = headframe();
  g.add(h.g);
  return { g, wheel: h.wheel };
};

export type Sets = {
  lake: Lake;
  fall: Fall;
  cut: Cut;
  deep: Deep;
  tub: Tub;
  head: Head;
  wm: WaterMat;
};
export const buildSets = (): Sets => {
  const wm = waterMat(1);
  return {
    wm,
    lake: buildLake(wm),
    fall: buildFall(),
    cut: buildCut(wm),
    deep: buildDeep(wm),
    tub: buildTub(),
    head: buildHead(),
  };
};
