// The film: shots, cameras and staging. Every time is in seconds of the voice-over (words.json).
import * as THREE from "three";
import {
  INK,
  Outfit,
  Expr,
  FrontOpts,
  SideOpts,
  Pen,
  fxPuff,
  fxCreak,
  fxRing,
} from "../bridge/toon";
import { Stage, Who, CamInfo, person, blob, lidAt, hh } from "./cast";
import { Sets, SetName, SHORE, GROUND, CAVE, Rider } from "./sets";
import { DECK } from "./models";
import { funnel } from "./water";
import { untone } from "../bridge/shade";
import type { Light } from "./lights";

export const FPS = 30;
export const TOTAL = 2256; // 75.2 s
export type V3 = [number, number, number];
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
export const smooth = (x: number) => {
  const u = clamp01(x);
  return u * u * (3 - 2 * u);
};
const glide = (u: number) => {
  const x = clamp01(u);
  return x * x * x * (x * (6 * x - 15) + 10);
};
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const ramp = (t: number, a: number, b: number) => clamp01((t - a) / (b - a));
const L = 2 / FPS; // pictures land 2 frames before their word

// ---------------- camera ----------------
export type Cam = { pos: V3; look: V3; fov: number; roll: number };
type P = V3 | ((t: number) => V3);
/** a framing reached at t (glide of dur seconds, or a cut); push = dolly toward the look point per second */
type Key = {
  t: number;
  dur?: number;
  cut?: boolean;
  pos: P;
  look: P;
  fov?: number;
  roll?: number;
  push?: number;
};
const ev = (p: P, t: number): V3 => (typeof p === "function" ? p(t) : p);
const frameOf = (k: Key, t: number): Cam => {
  const look = ev(k.look, t),
    p = ev(k.pos, t),
    s = Math.exp(-(k.push ?? 0.05) * Math.max(0, t - k.t));
  return {
    pos: p.map((v, i) => look[i] + (v - look[i]) * s) as V3,
    look,
    fov: k.fov ?? 40,
    roll: k.roll ?? 0,
  };
};
const KICKS: [number, number][] = [
  [10.52, 1],
  [13.86, 1],
  [14.12, 1.2],
  [14.42, 1.2],
  [21.0, 1],
  [32.62, 2],
  [33.16, 1],
  [44.9, 0.7],
  [46.8, 0.8],
  [55.2, 1.2],
  [66.24, 1.6],
  [67.1, 0.8],
  [67.5, 0.8],
  [67.9, 0.8],
];
const kick = (t: number) => {
  let a = 0;
  for (const [t0, g] of KICKS) {
    const n = Math.floor((t - t0) * FPS + 1e-6);
    if (n >= 0 && n < 7) a += g * (n % 2 ? -1 : 1) * (1 - n / 7) ** 1.5;
  }
  return a;
};
export const camAt = (s: Shot, t: number): Cam => {
  let c = frameOf(s.cam[0], t);
  for (let i = 1; i < s.cam.length; i++) {
    const k = s.cam[i];
    if (t < k.t) break;
    const n = frameOf(k, t),
      u = k.cut ? 1 : glide((t - k.t) / (k.dur ?? 0.8));
    c = {
      pos: c.pos.map((v, j) => lerp(v, n.pos[j], u)) as V3,
      look: c.look.map((v, j) => lerp(v, n.look[j], u)) as V3,
      fov: lerp(c.fov, n.fov, u),
      roll: lerp(c.roll, n.roll, u),
    };
  }
  const a = kick(t);
  if (a) {
    const d = c.look.map((v, i) => v - c.pos[i]),
      len = Math.hypot(...d),
      h = Math.hypot(d[0], d[2]) || 1,
      m = (4 / 640) * Math.tan((c.fov * Math.PI) / 360) * len * a;
    c = {
      ...c,
      look: [c.look[0] - (d[2] / h) * m, c.look[1] + 0.7 * m, c.look[2] + (d[0] / h) * m],
      roll: c.roll + a * 0.005,
    };
  }
  return c;
};

// ---------------- people ----------------
const crew = (jacket: string, cap: string, extra: Partial<Outfit> = {}): Outfit => ({
  jacket,
  pants: "#3b4a63",
  boots: INK,
  hat: "hardhat",
  cap,
  buttons: "#f6ecd2",
  ...extra,
});
const who = (i: number, okey: string, o: Outfit): Who => ({ i, okey, o });
const BOSS = who(2, "boss", crew("#ee7a2c", "#ffffff", { build: "stout", moustache: "#5a3b2a" }));
const RED = who(5, "red", crew("#3f6fb5", "#d8432f", { skin: "#c99067" }));
const YEL = who(8, "yel", crew("#4c8a5a", "#f4c531", { skin: "#f5c9a0" }));
const ORG = who(11, "org", crew("#8c5a9a", "#ee7a2c", { skin: "#ecd0b6", moustache: "#2a201a" }));
const CREW = [BOSS, RED, YEL, ORG];
const MINER = [0, 1, 2, 3].map((k) =>
  who(
    20 + k * 3,
    "miner" + k,
    crew(
      ["#4b6a8a", "#8a5a44", "#5f7a4c", "#6a5a8a"][k],
      ["#f4c531", "#ffffff", "#f4c531", "#ee7a2c"][k],
      {
        lamp: true,
        skin: ["#ffe2c2", "#c99067", "#f5c9a0", "#ecd0b6"][k],
        moustache: k === 1 ? "#2a201a" : undefined,
      },
    ),
  ),
);
const KID = who(40, "kid", {
  jacket: "#e2453c",
  pants: "#3b5b9a",
  boots: "#f4f1ea",
  hat: "hair",
  hair: "#7a4a2a",
  build: "kid",
});
const SWIM = who(41, "swim", {
  jacket: "#3fa7b5",
  pants: "#3b5b9a",
  boots: INK,
  hat: "hair",
  hair: "#3a2a24",
  moustache: "#3a2a24",
  skin: "#f5c9a0",
});

export type Ctx = { t: number; S: Sets; out: Stage; cam: CamInfo };
type Extra = { scale?: number; shadow?: boolean };
const front = (
  c: Ctx,
  w: Who,
  x: number,
  y: number,
  z: number,
  expr: Expr,
  o: FrontOpts & Extra = {},
) => {
  const { scale = 1, shadow = true, ...fo } = o;
  c.out.places.push(
    person(
      c.cam,
      w,
      x,
      y,
      z,
      { side: false, mirror: false },
      { mode: "stand", expr, blink: lidAt(c.t, w.i), ...fo },
      {},
      scale,
    ),
  );
  if (shadow) blob(c.out, x, y, z, scale);
};
const side = (
  c: Ctx,
  w: Who,
  x: number,
  y: number,
  z: number,
  right: boolean,
  expr: Expr,
  o: SideOpts & Extra = {},
) => {
  const { scale = 1, shadow = true, ...so } = o;
  c.out.places.push(
    person(
      c.cam,
      w,
      x,
      y,
      z,
      { side: true, mirror: !right },
      {},
      { mode: "stand", expr, blink: lidAt(c.t, w.i), ...so },
      scale,
    ),
  );
  if (shadow) blob(c.out, x, y, z, scale);
};
/** solid comic star */
const fxBurst = (p: Pen, t: number, c: string) => {
  const e = 1 - (1 - t) ** 3,
    k = 1 - Math.max(0, t - 0.55) / 0.45,
    star = (R: number, r: number): [number, number][] =>
      Array.from({ length: 22 }, (_, i) => {
        const a = (i * Math.PI) / 11,
          d = (i % 2 ? r : R * (0.82 + 0.18 * Math.sin(i * 2.3))) * k;
        return [250 + d * Math.cos(a), 250 + d * Math.sin(a)];
      });
  p.poly(star(100 + 135 * e, 62 + 66 * e), "#ffb52e", 12);
  p.poly(star(60 + 80 * e, 38 + 42 * e), c, 0);
};
/** water splash: rounded plumes with flying drops, 800 x 800, waterline at y = 690 */
const fxSplash = (p: Pen, t: number) => {
  const up = Math.sin(Math.min(1, t * 1.15) * Math.PI) ** 0.8,
    pts: [number, number][] = [],
    N = 72;
  if (up > 0.03) {
    for (let i = 0; i <= N; i++) {
      const u = (i / N) * 2 - 1,
        lobe = Math.abs(Math.sin(u * Math.PI * 2.6 + 0.4)) ** 0.7,
        env = Math.max(0, 1 - u * u) ** 0.6;
      pts.push([
        400 + u * 330 * (0.75 + 0.25 * up),
        690 - (60 + 400 * lobe * (0.55 + 0.45 * Math.cos(u * 2.2))) * env * up,
      ]);
    }
    p.poly(
      [...pts, [400 + 330 * (0.75 + 0.25 * up), 716], [400 - 330 * (0.75 + 0.25 * up), 716]],
      "#f4fcff",
      11,
    );
    const inner = pts.map(
      ([x, y]) => [400 + (x - 400) * 0.72, 690 - (690 - y) * 0.5] as [number, number],
    );
    p.poly([...inner, [640, 702], [160, 702]], "#9fdcf0", 0);
  }
  for (let i = 0; i < 9; i++) {
    const a = Math.PI * (1.12 + (i / 8) * 0.76),
      v = 520 + 170 * Math.sin(i * 2.4) ** 2,
      x = 400 + v * Math.cos(a) * t * 0.9,
      y = 600 + v * Math.sin(a) * t * 1.5 + 620 * t * t,
      r = 30 * (1 - t) + 9;
    if (y < 690 && t > 0.05) p.ell(x, y, r, r, "#f4fcff", 9);
  }
};
const fxMist = (p: Pen, t: number) => {
  const a = Math.min(1, t * 4) * (1 - t) ** 0.7;
  for (const [x, y, r] of [
    [90, 170, 60],
    [150, 130, 78],
    [215, 170, 62],
    [150, 200, 70],
  ])
    p.ell(
      x,
      y,
      r * (0.8 + 0.3 * t),
      r * 0.85 * (0.8 + 0.3 * t),
      `rgba(240,250,255,${(0.9 * a).toFixed(3)})`,
      0,
    );
};
const q30 = (u: number) => Math.round(u * 30) / 30;
const card = (
  c: Ctx,
  key: string,
  cw: number,
  ch: number,
  draw: (p: Pen) => void,
  x: number,
  y: number,
  z: number,
  w: number,
  h: number,
  soft = false,
  extra: { flat?: boolean; rot?: number } = {},
) => c.out.fx.push({ key, cw, ch, draw, x, y, z, w, h, soft, ...extra });
const burst = (
  c: Ctx,
  t0: number,
  x: number,
  y: number,
  z: number,
  s: number,
  col = "#fff3b0",
  len = 0.4,
) => {
  const u = q30((c.t - t0) / len);
  if (u >= 0 && u < 1) card(c, `b${u}${col}`, 500, 500, (p) => fxBurst(p, u, col), x, y, z, s, s);
};
const splash = (c: Ctx, t0: number, x: number, y: number, z: number, s: number, len = 0.9) => {
  const u = q30((c.t - t0) / len);
  if (u >= 0 && u < 1) card(c, `sp${u}`, 800, 800, (p) => fxSplash(p, u), x, y + 0.36 * s, z, s, s);
};
const puff = (c: Ctx, t0: number, x: number, y: number, z: number, s: number, len = 0.8) => {
  const u = q30((c.t - t0) / len);
  if (u >= 0 && u < 1) card(c, `pf${u}`, 300, 300, (p) => fxPuff(p, u), x, y, z, s, s, true);
};
const rings = (c: Ctx, x: number, y: number, z: number, s: number, period = 1.6) => {
  const u = q30(((c.t / period) % 1) * 1.2);
  card(c, `rg${u}`, 600, 600, (p) => fxRing(p, u), x, y, z, s, s, true, { flat: true });
};
const question = (p: Pen) => {
  const arc: [number, number][] = Array.from({ length: 15 }, (_, i) => {
    const a = Math.PI * (1.05 + (i / 14) * 1.3);
    return [150 + 62 * Math.cos(a), 110 + 60 * Math.sin(a)];
  });
  p.line([...arc, [152, 190], [150, 222]], "#ffffff", 34);
  p.ell(150, 280, 21, 21, "#ffffff", 10);
};
const fish = (p: Pen, c: string) => {
  p.poly(
    [
      [60, 100],
      [10, 50],
      [22, 100],
      [10, 150],
    ],
    c,
    9,
  );
  p.ell(150, 100, 100, 58, c, 9);
  p.dot(205, 85, 10, INK);
  p.stroke(
    [
      [222, 118],
      [204, 126],
    ],
    7,
  );
  p.stroke(
    [
      [150, 100],
      [120, 118],
      [104, 96],
    ],
    6,
  );
};

// ---------------- lake state ----------------
type Whirl = { depth: number; w: number; k: number };
const setWater = (c: Ctx, v: Whirl) => {
  const { lake, wm } = c.S;
  lake.water.set(v.depth, v.w);
  wm.u.uSwirl.value = v.k;
  wm.u.uDark.value = Math.max(1, v.depth);
  wm.u.uSpin.value = c.t * 0.9;
};
const hideLake = (c: Ctx) => {
  c.S.wm.u.uFoam.value = 0.8;
  const k = c.S.lake;
  for (const r of k.riders) r.o.visible = false;
  for (const o of [k.pizza, k.boat, k.duck, k.ring, ...k.popped, ...k.hats]) o.visible = false;
  k.rigRoot.visible = true;
  k.rigRoot.position.set(0, 0, 0);
  k.rigRoot.rotation.set(0, 0, 0);
  k.rig.pipe.rotation.y = 0;
};
const ride = (c: Ctx, r: Rider, v: Whirl, i: number) => {
  // circle, then spiral in over the last 3 s before it goes
  const u = clamp01((c.t - (r.gone - 3.2)) / 3.2),
    rr = lerp(r.r, 3, u * u * (0.4 + 0.6 * u));
  const th = r.th + c.t * (0.28 + 5 / (r.r + 8)) + 5.5 * u ** 3;
  const y = funnel(rr, v.depth, v.w),
    sl = Math.atan((funnel(rr + 0.5, v.depth, v.w) - y) / 0.5);
  const nearLens =
    Math.hypot(rr * Math.cos(th) - c.cam.pos.x, rr * Math.sin(th) - c.cam.pos.z) < 24 &&
    r.kind === "tree";
  r.o.visible = c.t < r.gone && !nearLens;
  r.o.position.set(
    rr * Math.cos(th),
    y + 0.15 * Math.sin(c.t * 3 + i) - 7 * ramp(u, 0.93, 1),
    rr * Math.sin(th),
  );
  r.o.rotation.order = "YXZ";
  r.o.rotation.set(
    sl + 0.05 * Math.sin(c.t * 2.6 + i * 2),
    -(th + Math.PI / 2),
    r.kind === "tree" ? 1.25 : 0.9 * u ** 4,
  );
};
const bobY = (t: number, i = 0) => 0.12 * Math.sin(t * 2.2 + i * 1.7);
const CALM: Whirl = { depth: 0, w: 8, k: 0 };
const crewLine = (c: Ctx, z: number, ex: Expr[], o: FrontOpts & Extra = {}) => {
  const xs = [-0.5, 0.42, -1.3, 1.28];
  CREW.forEach((w, i) =>
    front(c, w, xs[i], GROUND, z + (i > 1 ? 0.7 : 0), ex[i % ex.length], { seed: undefined, ...o }),
  );
};

export type Shot = {
  a: number;
  b: number;
  set: SetName;
  light: Light;
  cam: Key[];
  sunAz?: number;
  sunEl?: number;
  lens?: (t: number) => { c: number; at?: V3 };
  stage: (c: Ctx) => void;
};
const F = (s: number) => Math.round(s * FPS);
const tiltAt = (t: number) =>
  0.3 * smooth(ramp(t, 14.7, 17.4)) +
  0.02 * Math.sin(t * 21) * ramp(t, 13.8, 14.6) * (1 - ramp(t, 16, 17));

const RAW: Shot[] = [
  {
    // 1 hook: the whirlpool, the pizza, the whole lake
    a: 0,
    b: 3.56,
    set: "lake",
    light: "day",
    cam: [
      { t: 0, pos: [10, 24, 50], look: [0, -1, 2], fov: 42, roll: 0.05, push: 0.12 },
      { t: 1.3, dur: 1.1, pos: [34, 58, 104], look: [0, -2, 6], fov: 44, roll: -0.05, push: 0.08 },
    ],
    stage: (c) => {
      hideLake(c);
      const v = { depth: 20, w: 11, k: 1 },
        k = c.S.lake;
      setWater(c, v);
      k.rigRoot.visible = false;
      k.riders.forEach((r, i) => ride(c, { ...r, gone: 99 }, v, i));
      const u = ramp(c.t, 0.35, 1.75);
      k.pizza.visible = u < 1;
      k.pizza.position.set(0, lerp(9, -14, u ** 2.4), 0);
      k.pizza.scale.setScalar(5.4 * (1 - 0.5 * u ** 3));
      k.pizza.rotation.set(0.55 * (1 - u) + 0.15, c.t * 3.2, 0);
    },
  },
  {
    // 2 calm lake, the crew, the swimmer
    a: 3.56,
    b: 9.42,
    set: "lake",
    light: "day",
    cam: [
      { t: 3.56, pos: [44, 24, 88], look: [0, 10, 0], fov: 42, push: 0.07 },
      { t: 4.95, dur: 1.0, pos: [5.5, 8.6, 21], look: [0.2, 6.4, 0], fov: 40, push: 0.06 },
      {
        t: 7.35,
        dur: 0.75,
        pos: [11.5, 2.1, 25.5],
        look: [9.4, 1.0, 17],
        fov: 34,
        roll: 0.04,
        push: 0.05,
      },
    ],
    lens: (t) => (t > 5.3 ? { c: t > 7.7 ? 10 : 6 } : { c: 0 }),
    stage: (c) => {
      hideLake(c);
      setWater(c, CALM);
      const k = c.S.lake;
      k.rig.pipe.rotation.y = c.t * 9;
      onDeck(c, ["smile", "neutral", "whistle", "smile_closed"]);
      swimmer(c, 9.4, 17, c.t > 8.3 ? "grin" : "smile_closed");
    },
  },
  {
    // 3 the drill gets stuck, they pull
    a: 9.42,
    b: 13.34,
    set: "lake",
    light: "day",
    cam: [
      { t: 9.42, pos: [1.2, 6.1, 11.2], look: [0, 5.45, 0.2], fov: 40, push: 0.05 },
      {
        t: 11.2,
        dur: 0.5,
        pos: [-0.8, 5.7, 9.4],
        look: [0, 5.2, 0.4],
        fov: 38,
        roll: -0.05,
        push: 0.05,
      },
      {
        t: 12.1,
        dur: 0.4,
        pos: [0.4, 5.5, 7.9],
        look: [0, 5.2, 0.4],
        fov: 38,
        roll: 0.05,
        push: 0.08,
      },
    ],
    lens: () => ({ c: 10 }),
    stage: (c) => {
      hideLake(c);
      setWater(c, CALM);
      const k = c.S.lake,
        stop = 10.52,
        stuck = c.t > stop;
      k.rig.pipe.rotation.y = stuck
        ? stop * 9 + 0.12 * Math.sin(c.t * 60) * Math.exp(-(c.t - stop) * 5)
        : c.t * 9;
      if (c.t < 11.3) {
        side(c, RED, -1.35, DECK, 1.0, true, stuck ? "shock" : "neutral");
        side(c, YEL, 1.35, DECK, 1.0, false, stuck ? "shock" : "neutral");
        front(c, BOSS, 0.75, DECK, -1.2, stuck ? "nervous" : "smile", { look: -1 });
        burst(c, stop, 0, DECK + 0.9, 1, 2.4);
      } else {
        const pull = 0.55 + 0.45 * Math.sin((c.t - 11.3) * 7.5),
          hard = c.t > 12.2;
        side(c, RED, -1.0 - 0.18 * pull, DECK, 0.55, true, hard ? "pained" : "stern", {
          mode: "push",
          pose: pull,
        });
        side(c, YEL, 1.0 + 0.18 * pull, DECK, 0.55, false, hard ? "pained" : "stern", {
          mode: "push",
          pose: pull,
        });
        front(c, BOSS, 0.75, DECK, -1.4, hard ? "shock" : "nervous", { look: -1 });
        if (hard) {
          const u = Math.round(((c.t * 1.6) % 1) * 20) / 20;
          card(c, `ck${u}`, 300, 300, (p) => fxCreak(p, u), 0, DECK + 2.6, 0.6, 1.3, 1.3);
        }
      }
    },
  },
  {
    // 4 loud pops, the rig tilts
    a: 13.34,
    b: 16.76,
    set: "lake",
    light: "day",
    cam: [
      { t: 13.34, pos: [9, 3.4, 22], look: [2, 3.6, 3], fov: 44, push: 0.08 },
      { t: 14.55, dur: 0.7, pos: [16, 2.6, 52], look: [1, 15, 0], fov: 48, roll: 0.07, push: 0.06 },
    ],
    stage: (c) => {
      hideLake(c);
      setWater(c, CALM);
      const k = c.S.lake;
      k.rigRoot.rotation.z = tiltAt(c.t);
      k.rigRoot.position.y = -2.2 * smooth(ramp(c.t, 14.7, 17));
      [
        [13.86, 5, 1.6, 5.6],
        [14.12, -1.6, 2.4, 6.8],
        [14.42, 2.4, 0.9, 6.8],
      ].forEach(([t0, x, y, z]) => {
        burst(c, t0, x, y, z, 4.2);
        splash(c, t0, x, 0, z + 0.3, 4, 0.8);
      });
      if (c.t < 14.7) onDeck(c, ["shock", "shock", "nervous", "shock"]);
      else tiltedCrew(c, tiltAt(c.t));
      rings(c, 0, 0.06, 6, 24);
    },
  },
  {
    // 5 the lifeboat races for the shore
    a: 16.76,
    b: 18.1,
    set: "lake",
    light: "day",
    cam: [
      {
        t: 16.76,
        pos: (t) => [5.2, 4.6, boatZ(t) + 11],
        look: (t) => [0.2, 2.5, boatZ(t) - 1],
        fov: 46,
        roll: -0.05,
        push: 0.08,
      },
    ],
    stage: (c) => {
      hideLake(c);
      setWater(c, CALM);
      const k = c.S.lake;
      k.rigRoot.rotation.z = tiltAt(c.t);
      k.rigRoot.position.y = -2.2;
      const z = boatZ(c.t),
        y = 0.15 + 0.22 * Math.sin(c.t * 14);
      k.boat.visible = true;
      k.boat.position.set(0, y, z);
      k.boat.rotation.set(0, -Math.PI / 2, 0.16);
      [
        [BOSS, 0, 2.0, "shock"],
        [RED, -0.75, 0.5, "nervous"],
        [YEL, 0.75, 0.4, "shock"],
        [ORG, 0, -1.2, "nervous"],
      ].forEach(([w, x, dz, e]) =>
        front(c, w as Who, x as number, y + 0.95, z + (dz as number), e as Expr, {
          shadow: false,
          wave: w === YEL ? Math.sin(c.t * 16) : undefined,
        }),
      );
      for (let i = 0; i < 4; i++) {
        const t0 = 16.7 + i * 0.36;
        for (const s of [-1, 1])
          splash(c, t0 + (s > 0 ? 0.15 : 0), s * 2.2, -0.2, z - 1.5 - i * 0.6, 3, 0.5);
      }
    },
  },
  {
    // 6 they look back: the tower vanishes
    a: 18.1,
    b: 23.02,
    set: "lake",
    light: "day",
    cam: [
      { t: 18.1, pos: [0.4, 2.8, 81.5], look: [0, 2.2, 92], fov: 38, push: 0.1 },
      { t: 19.0, cut: true, pos: [-1.2, 3.6, 107], look: [1.0, 9.5, 30], fov: 44, push: 0.025 },
      { t: 21.3, dur: 0.8, pos: [-0.9, 3.5, 104.5], look: [0.6, 5.6, 30], fov: 40, push: 0.03 },
    ],
    lens: (t) => ({ c: t < 19 ? 9 : 0 }),
    stage: (c) => {
      hideLake(c);
      const k = c.S.lake,
        s = ramp(c.t, 19.1, 22.5),
        y = -2.2 - 46 * s ** 1.5;
      setWater(c, { depth: 1.6 * smooth(s * 2), w: 12, k: 0.55 * smooth(s * 2) });
      k.rigRoot.rotation.z = 0.3 + 0.12 * s;
      k.rigRoot.position.set(-y * Math.tan(0.3 + 0.12 * s) * 0.9, y, 0);
      k.boat.visible = true;
      k.boat.position.set(-5.4, 0.3, 84);
      k.boat.rotation.set(0, -Math.PI / 2 + 0.25, 0.1);
      if (c.t < 19) crewLine(c, 92, ["nervous", "nervous", "shock", "nervous"], { look: 1 });
      else {
        [
          [BOSS, -2.3, 95.2],
          [RED, -1.1, 94.6],
          [YEL, -3.1, 94.2],
          [ORG, -1.8, 93.4],
        ].forEach(([w, x, z], i) =>
          side(
            c,
            w as Who,
            x as number,
            GROUND,
            z as number,
            true,
            c.t > 20.2 ? "shock" : i % 2 ? "nervous" : "shock",
          ),
        );
        for (let i = 0; i < 9; i++)
          splash(
            c,
            19.3 + i * 0.4,
            -7 + 14 * hh(i, 1) - 3 * s,
            -0.5,
            4 + 3 * hh(i, 2),
            13 - 6 * s,
            1.0,
          );
      }
    },
  },
  {
    // 7 wait, how?
    a: 23.02,
    b: 25.94,
    set: "lake",
    light: "day",
    cam: [
      { t: 23.02, pos: [0.1, 3.0, 81.8], look: [0.0, 2.75, 92], fov: 38, push: 0.045 },
      {
        t: 24.85,
        dur: 0.6,
        pos: [3.6, 1.9, 77.5],
        look: [4.6, 1.5, 85],
        fov: 38,
        roll: -0.04,
        push: 0.05,
      },
    ],
    lens: () => ({ c: 9 }),
    stage: (c) => {
      hideLake(c);
      setWater(c, CALM);
      c.S.lake.rigRoot.visible = false;
      crewLine(c, 92, ["neutral", "nervous", "neutral", "stern"], {
        headTilt: c.t > 23.6 ? 9 : 0,
        look: 0,
      });
      const u = smooth((c.t - 23.55) / 0.25);
      if (u > 0)
        card(
          c,
          "qm",
          300,
          320,
          question,
          0.0,
          GROUND + 2.55 + 0.06 * Math.sin(c.t * 5),
          92.2,
          0.95 * u,
          1.0 * u,
        );
      swimmer(c, 4.7, 84.6, c.t > 25.2 ? "smile" : "neutral");
    },
  },
  {
    // 8 down through the ground to the salt mine
    a: 25.94,
    b: 31.36,
    set: "cut",
    light: "day",
    sunAz: 150,
    sunEl: 30,
    cam: [
      { t: 25.94, pos: [6, 9, 74], look: [0, 7, 0], fov: 44, push: 0.05 },
      { t: 27.0, dur: 1.75, pos: [0, -36, 66], look: [0, -40, 0], fov: 46, push: 0.04 },
      {
        t: 29.3,
        dur: 1.0,
        pos: [-1.6, -46.6, 9.6],
        look: [-0.4, -46.9, -6],
        fov: 40,
        roll: 0.03,
        push: 0.05,
      },
    ],
    stage: (c) => {
      const k = c.S.cut;
      cutState(c, { drill: lerp(-27, -39.4, ramp(c.t, 26, 31.3)), broken: false, flood: -1 });
      k.rig.pipe.rotation.y = c.t * 9;
      miners(c, c.t > 30.4 ? "smile" : "smile_closed");
    },
  },
  {
    // 9 the drill comes through the roof
    a: 31.36,
    b: 34.24,
    set: "cut",
    light: "mine",
    cam: [
      { t: 31.36, pos: [0.5, -47.9, 6.4], look: [0, -45.4, -9], fov: 46, push: 0.06 },
      {
        t: 33.05,
        dur: 0.5,
        pos: [2.2, -47.6, 7.4],
        look: [0, -46.2, -9],
        fov: 48,
        roll: 0.07,
        push: 0.06,
      },
    ],
    stage: (c) => {
      const hit = 32.64 - L;
      cutState(c, {
        drill: null,
        broken: c.t > hit,
        flood: c.t > 33.4 ? 0.05 + 0.35 * (c.t - 33.4) : -1,
        bit: smooth((c.t - hit) / 0.14),
        jet: smooth((c.t - 33.16 + L) / 0.2),
      });
      miners(c, c.t > hit ? "shock" : c.t > 32.0 ? "nervous" : "neutral", c.t > 31.9);
      burst(c, hit, 0, CAVE.y1 - 0.9, -7.4, 7);
      for (let i = 0; i < 5; i++)
        puff(c, hit + i * 0.05, -2.4 + i * 1.2, CAVE.y1 - 1.2, -7.6, 3.4, 0.9);
      if (c.t > 33.3)
        for (let i = 0; i < 4; i++)
          splash(c, 33.3 + i * 0.28, -0.6 + 0.4 * i, CAVE.y0 - 0.3, -7.2, 4.2, 0.6);
    },
  },
  {
    // 10 the bathtub with the salt drain
    a: 34.24,
    b: 41.72,
    set: "tub",
    light: "day",
    sunAz: 130,
    sunEl: 58,
    cam: [
      { t: 34.24, pos: [1.6, 6.1, 11.6], look: [0, 2.7, 0], fov: 38, push: 0.05 },
      { t: 36.1, dur: 0.85, pos: [0.5, 7.4, 3.2], look: [0, 1.0, 0.05], fov: 40, push: 0.05 },
      {
        t: 38.6,
        dur: 0.7,
        pos: [-0.3, 5.9, 2.2],
        look: [0, 0.9, 0.05],
        fov: 44,
        roll: 0.09,
        push: 0.035,
      },
    ],
    stage: (c) => tub(c),
  },
  {
    // 11 the giant whirlpool swallows barges, tug and land
    a: 41.72,
    b: 48.72,
    set: "lake",
    light: "day",
    cam: [
      { t: 41.72, pos: [-4, 74, 60], look: [0, -4, 0], fov: 44, roll: 0.09, push: 0.09 },
      { t: 44.1, dur: 0.9, pos: [17, 13, 47], look: [0, -3, 2], fov: 46, roll: -0.06, push: 0.05 },
      { t: 46.55, dur: 0.9, pos: [-38, 26, 74], look: [2, -1, 0], fov: 46, roll: 0.05, push: 0.06 },
    ],
    stage: (c) => {
      hideLake(c);
      const g = smooth(ramp(c.t, 41.4, 45)),
        v = { depth: lerp(12, 24, g), w: lerp(9, 13, g), k: 1 },
        k = c.S.lake;
      setWater(c, v);
      k.rigRoot.visible = false;
      k.riders.forEach((r, i) => ride(c, r, v, i));
      for (const r of k.riders) {
        const d = c.t - (r.gone - 0.1);
        if (d >= 0 && d < 0.8)
          splash(c, r.gone - 0.1, 2 * Math.cos(r.th), -v.depth * 0.62, 5, 11, 0.8);
      }
    },
  },
  {
    // 12 then it gets weirder
    a: 48.72,
    b: 50.24,
    set: "lake",
    light: "day",
    cam: [
      { t: 48.72, pos: [0.4, 2.8, 82.4], look: [0.0, 2.35, 92], fov: 38, push: 0.12, roll: 0.03 },
    ],
    lens: () => ({ c: 11 }),
    stage: (c) => {
      hideLake(c);
      setWater(c, CALM);
      c.S.lake.rigRoot.visible = false;
      crewLine(
        c,
        92,
        c.t > 49.2
          ? ["shock", "shock", "nervous", "shock"]
          : ["nervous", "neutral", "nervous", "stern"],
        { look: c.t > 49.2 ? 1 : 0 },
      );
    },
  },
  {
    // 13 the canal runs backwards and falls into the hole
    a: 50.24,
    b: 57.72,
    set: "fall",
    light: "day",
    sunAz: 118,
    sunEl: 44,
    cam: [
      { t: 50.24, pos: [6.6, 5.6, -46], look: [0, 1.6, -62], fov: 44, push: 0.04 },
      {
        t: 53.35,
        dur: 0.95,
        pos: [15, 9, 30],
        look: [0, -7, -34],
        fov: 50,
        roll: -0.05,
        push: 0.03,
      },
      {
        t: 55.15,
        dur: 1.5,
        pos: [6, -38, 27],
        look: [0, -23, -30],
        fov: 56,
        roll: 0.04,
        push: 0.05,
      },
    ],
    stage: (c) => fall(c),
  },
  {
    // 14 and the people in the mine?
    a: 57.72,
    b: 59.36,
    set: "cut",
    light: "mine",
    cam: [
      { t: 57.72, pos: [5, -45.2, 7], look: [-1, -45.6, -12], fov: 48, push: 0.09, roll: -0.03 },
    ],
    stage: (c) => {
      cutState(c, { drill: null, broken: true, flood: 2.5 + 0.7 * (c.t - 57.7), bit: 1, jet: 1 });
      const k = c.S.lake;
      void k;
      floatHats(c, CAVE.y0 + 2.5 + 0.7 * (c.t - 57.7));
      for (let i = 0; i < 6; i++)
        splash(c, 57.6 + i * 0.3, 0, CAVE.y0 + 2.6 + 0.2 * i, -6.8, 5, 0.6);
    },
  },
  {
    // 15 everyone got out
    a: 59.36,
    b: 63.06,
    set: "head",
    light: "golden",
    sunAz: 70,
    sunEl: 20,
    cam: [
      { t: 59.36, pos: [2.6, 2.3, 13.5], look: [0, 3.4, 0], fov: 44, push: 0.05 },
      {
        t: 61.4,
        dur: 0.75,
        pos: [6.9, 2.4, 14.2],
        look: [6.3, 2.2, 3],
        fov: 40,
        roll: 0.04,
        push: 0.05,
      },
    ],
    stage: (c) => {
      c.S.head.wheel.rotation.z = -c.t * 2.2;
      for (let i = 0; i < 17; i++) {
        const row = i % 3,
          x = -3.9 + ((i * 1.31) % 6.2),
          z = 5 - row * 1.7 - (i % 2) * 0.5,
          j = Math.abs(Math.sin(c.t * 5.2 + i * 1.3)),
          up = 0.42 * j * smooth((c.t - 59.5 - 0.05 * i) / 0.2);
        front(
          c,
          { ...MINER[i % 4], i: 20 + i },
          x,
          up,
          z,
          (["laugh", "relief_open", "grin", "relief"] as Expr[])[i % 4],
          { wave: Math.sin(c.t * 11 + i), shadow: false },
        );
        blob(c.out, x, 0.02, z, 1 - 0.4 * up);
      }
      CREW.forEach((w, i) => {
        const j = 0.34 * Math.abs(Math.sin(c.t * 5.6 + i)),
          x = 5.15 + i * 0.86,
          z = 5.4 - (i % 2) * 0.9;
        front(
          c,
          w,
          x,
          c.t > 61.6 ? j : 0,
          z,
          (["relief", "laugh", "grin", "relief_open"] as Expr[])[i],
          { wave: Math.sin(c.t * 10 + i), shadow: false },
        );
        blob(c.out, x, 0.02, z);
      });
    },
  },
  {
    // 16 days later the barges pop back up
    a: 63.06,
    b: 70.04,
    set: "lake",
    light: "day",
    cam: [
      { t: 63.06, pos: [-9, 17, 47], look: [0, -2, 3], fov: 42, push: 0.05 },
      { t: 65.5, dur: 0.75, pos: [6, 5.4, 50], look: [0, 3.2, 8], fov: 44, push: 0.04 },
      { t: 67.0, dur: 0.9, pos: [17, 11, 58], look: [0, 3, 6], fov: 48, roll: -0.05, push: 0.03 },
      {
        t: 68.55,
        dur: 0.7,
        pos: [7, 4, 41],
        look: [1.5, 2.6, 21],
        fov: 42,
        roll: 0.04,
        push: 0.05,
      },
    ],
    stage: (c) => {
      hideLake(c);
      // the last of the whirlpool closes while the swimmer rides it out
      const open = 1 - smooth(ramp(c.t, 62.9, 65.3));
      const v = { depth: 15 * open, w: 9, k: open };
      setWater(c, v);
      {
        const th = 2.6 + 1.8 * (1 - (1 - ramp(c.t, 62.9, 66)) ** 2);
        const x = 15 * Math.cos(th);
        const z = 6 - 15 * Math.sin(th) * 0.9;
        const y = funnel(Math.hypot(x, z), v.depth, v.w);
        swimmer(c, x, z, open > 0.4 ? "shock" : "grin", y, 2);
      }
      const k = c.S.lake;
      k.rigRoot.visible = false;
      k.popped.forEach((o, i) => {
        const t0 = POP(i),
          [x, z] = POPXZ[i],
          d = c.t - t0;
        o.visible = d > 0;
        const v0 = 15 + (i % 3) * 2,
          air = (2 * v0) / 22,
          y =
            d < air
              ? -1 + v0 * d - 11 * d * d
              : bobY(c.t, i) - 1.1 * Math.exp(-(d - air) * 2.6) * Math.sin((d - air) * 9);
        o.position.set(x, y, z);
        o.rotation.order = "YXZ";
        const wob =
          d < air
            ? (1 - d / air) * 0.7
            : 0.14 * Math.exp(-(d - air) * 1.4) * Math.sin((d - air) * 8);
        o.rotation.set(0.04 * Math.sin(c.t * 2 + i), 0.5 + i * 0.9, wob * (i % 2 ? 1 : -1));
        splash(c, t0 - 0.03, x, -0.4, z + 2.5, 13, 0.9);
        splash(c, t0 + air, x, -0.4, z + 3, 8, 0.7);
      });
      if (c.t > 65.3 && c.t < 66.3)
        for (let i = 0; i < 6; i++) {
          const u = (c.t * 1.4 + i / 6) % 1;
          card(
            c,
            `bub${i % 2}`,
            100,
            100,
            (p) => p.ell(50, 50, 36, 36, "#dff6ff", 8),
            POPXZ[0][0] - 2 + i * 0.8,
            0.1 + 0.4 * u,
            POPXZ[0][1] + 1,
            0.9 * u,
            0.9 * u,
          );
        }
      const dt = c.t - 68.74 + L;
      k.duck.visible = dt > 0;
      if (dt > 0) {
        const y = dt < 0.75 ? -1 + 9 * dt - 10.5 * dt * dt : bobY(c.t);
        k.duck.position.set(1.5, y + 0.4, 24);
        k.duck.scale.setScalar(2.3);
        k.duck.rotation.set(0, -0.75, 0.1 * Math.sin(c.t * 5));
        splash(c, 68.7, 1.5, -0.3, 25.5, 7, 0.8);
      }
    },
  },
  {
    // 17 looking for oil
    a: 70.04,
    b: 71.86,
    set: "lake",
    light: "golden",
    sunAz: 62,
    sunEl: 18,
    cam: [{ t: 70.04, pos: [0.3, 2.8, 82], look: [0.0, 2.3, 92], fov: 37, push: 0.06 }],
    lens: () => ({ c: 9 }),
    stage: (c) => {
      hideLake(c);
      setWater(c, CALM);
      c.S.lake.rigRoot.visible = false;
      crewLine(c, 92, ["neutral", "stern", "neutral", "neutral"], { look: 0 });
    },
  },
  {
    // 18 the deepest lake in Louisiana
    a: 71.86,
    b: TOTAL / FPS,
    set: "deep",
    light: "day",
    sunAz: 150,
    sunEl: 34,
    cam: [
      { t: 71.86, pos: [2, 4.5, 20], look: [0, 1.6, -2], fov: 40, push: 0.06 },
      { t: 72.35, dur: 1.6, pos: [0, -42, 58], look: [0, -40, 0], fov: 46, push: 0.05 },
    ],
    stage: (c) => {
      c.S.wm.u.uSwirl.value = 0;
      c.S.deep.rig.pipe.visible = false;
      const by = 0.1 * Math.sin(c.t * 2.4),
        b = c.S.deep.boat;
      b.position.set(0, by + 0.1, -2.4);
      b.rotation.set(0, 0, 0.03 * Math.sin(c.t * 2));
      CREW.forEach((w, i) =>
        front(c, w, -1.9 + i * 1.15, by + 1.05, -2.4, i === 0 ? "stern" : "neutral", {
          shadow: false,
        }),
      );
      for (let i = 0; i < 7; i++) {
        const dir = i % 2 ? 1 : -1,
          y = -14 - i * 6.2,
          half = y > -30 ? 14 : 10,
          u = ((c.t * (0.1 + 0.02 * (i % 3)) + hh(i, 4)) % 1) * 2 - 1,
          x = dir * u * half,
          cc = ["#ee7a2c", "#f8c928", "#e86e78", "#7fd0a0"][i % 4],
          s = 3.4 + (i % 3) * 0.8;
        card(
          c,
          `fish${cc}`,
          270,
          200,
          (p) => fish(p, cc),
          x,
          y + 0.5 * Math.sin(c.t * 2 + i),
          -4 - i * 0.5,
          dir * s,
          s * 0.74,
        );
      }
      for (let i = 0; i < 12; i++) {
        const u = (c.t * 0.22 + hh(i, 6)) % 1,
          y = lerp(-54, -8, u);
        card(
          c,
          "bubD",
          100,
          100,
          (p) => p.ell(50, 50, 36, 36, "#dff6ff", 8),
          3 + 5 * hh(i, 7) + Math.sin(c.t * 3 + i),
          y,
          -6,
          0.5 + 0.6 * u,
          0.5 + 0.6 * u,
        );
      }
    },
  },
];

// ---------------- helpers used by the shots ----------------
function boatZ(t: number) {
  return 24 + 34 * (t - 16.76);
}
function onDeck(c: Ctx, ex: Expr[]) {
  [
    [RED, -2.1, 2.2],
    [YEL, 2.0, 2.0],
    [BOSS, 3.9, 3.7],
    [ORG, -4.2, 3.6],
  ].forEach(([w, x, z], i) =>
    front(c, w as Who, x as number, DECK, z as number, ex[i], { look: i === 2 ? -1 : 0 }),
  );
}
function tiltedCrew(c: Ctx, a: number) {
  [
    [RED, -2.1],
    [YEL, 2.0],
    [BOSS, 3.9],
    [ORG, -4.2],
  ].forEach(([w, x], i) => {
    const X = x as number,
      y = X * Math.sin(a) + DECK * Math.cos(a) - 2.2 * smooth(ramp(c.t, 14.7, 17));
    front(c, w as Who, X * Math.cos(a) - DECK * Math.sin(a), y, 3.4, "shock", {
      tilt: -14 + 6 * Math.sin(c.t * 9 + i),
      wave: Math.sin(c.t * 14 + i),
      shadow: false,
    });
  });
}
function swimmer(c: Ctx, x: number, z: number, e: Expr, dy = 0, k = 1) {
  const y = -0.72 * k + dy + bobY(c.t);
  front(c, SWIM, x, y, z, e, { shadow: false, scale: k });
  const r = c.S.lake.ring;
  r.visible = true;
  r.scale.setScalar(k);
  r.position.set(x, 0.12 * k + dy + bobY(c.t), z);
  r.rotation.set(0, 0.2 * Math.sin(c.t), 0);
}
type CutS = { drill: number | null; broken: boolean; flood: number; bit?: number; jet?: number };
function cutState(c: Ctx, s: CutS) {
  const k = c.S.cut,
    line = k.section.getObjectByName("line")!,
    tip = k.section.getObjectByName("tip")!;
  c.S.wm.u.uSwirl.value = 0;
  k.section.visible = s.drill !== null;
  if (s.drill !== null) {
    line.scale.y = 3 - s.drill;
    tip.position.y = s.drill;
    tip.rotation.y = c.t * 9;
  }
  k.bit.visible = s.broken;
  k.bit.position.y = CAVE.y1 + 1.2 - 3 * (s.bit ?? 0);
  k.bit.rotation.y = c.t * 14;
  k.crack.visible = s.broken;
  const j = s.jet ?? 0;
  k.jet.visible = j > 0;
  k.jet.scale.set(0.35 + 0.9 * j, 1, 0.35 + 0.9 * j);
  const jm = k.jet.material as THREE.MeshBasicMaterial;
  if (jm.map) jm.map.offset.y = (c.t * 2.4) % 1;
  k.flood.visible = s.flood > 0;
  k.flood.position.y = CAVE.y0 + Math.max(0, s.flood);
  k.floodM.u.wTime.value = c.t * 2;
  k.rubble.forEach((m, i) => {
    const d = c.t - 32.6;
    m.visible = s.broken && d < 1.8;
    const vx = (hh(i, 1) - 0.5) * 7,
      vz = 0.4 + hh(i, 2) * 2.4;
    m.position.set(
      vx * d,
      Math.max(CAVE.y0 + 0.3, CAVE.y1 - 0.5 + 1.5 * d - 11 * d * d),
      -9 + vz * d,
    );
    m.rotation.set(i + d * 5, i + d * 4, 0);
  });
}
function miners(c: Ctx, e: Expr, up = false) {
  const spots: [number, number, number][] = [
    [-2.2, -4.2, 0],
    [-1.25, -5.2, 1],
    [1.35, -4.4, 2],
    [2.3, -5.4, 3],
    [-3.4, -9.8, 2],
    [3.4, -9.4, 0],
    [9.6, -8.4, 1],
    [13.8, -7.4, 3],
    [-12, -6.4, 1],
  ];
  spots.forEach(([x, z, k], i) => {
    const w = { ...MINER[k], i: 20 + i * 3 },
      y = CAVE.y0;
    if (up)
      front(c, w, x, y, z, e, {
        headTilt: x < 0 ? 7 : -7,
        look: x < 0 ? 1 : -1,
        tilt: e === "shock" ? (x < 0 ? -5 : 5) : 0,
      });
    else if (i % 3 === 2)
      front(c, w, x, y, z, e, { prop: ["hammer", 0.5 + 0.5 * Math.sin(c.t * 6 + i)] });
    else front(c, w, x, y, z, i % 2 ? "neutral" : e, { look: i % 2 ? -1 : 1 });
  });
}
const hat = (p: Pen, c: string) => {
  const d: [number, number][] = Array.from({ length: 17 }, (_, i) => {
    const a = Math.PI * (1 + i / 16);
    return [150 + 92 * Math.cos(a), 130 + 88 * Math.sin(a)];
  });
  p.poly(d, c, 10);
  p.ell(150, 134, 122, 16, c, 9);
  p.ell(150, 92, 20, 20, "#fff6c8", 7);
};
function floatHats(c: Ctx, y: number) {
  [
    [-4, -4, "#f4c531"],
    [2.6, -2.4, "#ffffff"],
    [-1.4, -1, "#ee7a2c"],
    [5.4, -6, "#f4c531"],
  ].forEach(([x, z, k], i) =>
    card(
      c,
      `hat${k}`,
      300,
      180,
      (p) => hat(p, k as string),
      (x as number) + 0.3 * Math.sin(c.t + i),
      y + 0.22 + 0.1 * Math.sin(c.t * 3 + i),
      z as number,
      1.15,
      0.69,
      false,
      { rot: 0.16 * Math.sin(c.t * 2.4 + i) },
    ),
  );
}
function tub(c: Ctx) {
  const k = c.S.tub,
    t = c.t,
    pulled = 34.96 - L;
  // kid behind the tub; in the overhead view he would only be a card seen from above
  if (t < 36.55)
    front(c, KID, -0.95, 1.75, -2.7, t > pulled ? "grin" : "smile", {
      wave: t > 34.5 ? 0.6 + 0.5 * smooth((t - pulled) / 0.2) : undefined,
      shadow: false,
      scale: 1.5,
    });
  const drain = ramp(t, pulled, 37),
    depth = 0.95 * smooth(drain),
    level = lerp(2.25, 1.62, smooth(ramp(t, 35, 41)));
  const grow =
      0.17 + 0.62 * smooth(ramp(t, 38.5, 41.3)) + 0.02 * Math.sin(t * 20) * ramp(t, 39, 40),
    salty = t > 36.7;
  const m = k.water.m;
  m.u.uSwirl.value = smooth(drain * 2);
  m.u.uSpin.value = t * 2.6;
  m.u.uDark.value = 4;
  m.u.uCentre.value.set(0, 0);
  k.water.set(depth, 0.5 + grow * 0.6, grow * 0.92, 1.5);
  k.water.mesh.position.y = level;
  k.water.mesh.visible = true;
  const ry = level - depth / (1 + (grow / (0.5 + grow * 0.6)) ** 2) ** 1.1;
  k.hole.visible = drain > 0.3;
  k.hole.position.set(0, ry - 0.12, 0);
  k.hole.scale.setScalar(grow * 1.05);
  const show = salty ? smooth((t - 36.7) / 0.35) : 0;
  k.collar.visible = show > 0;
  k.collar.position.set(0, ry + 0.02, 0);
  k.collar.scale.setScalar(grow * 1.18 * (0.6 + 0.4 * show));
  k.crystals.forEach((x, i) => {
    const a = (i / 34) * Math.PI * 2,
      fall = clamp01((t - 38.7 - ((i * 13) % 34) * 0.08) / 0.7),
      rr = grow * (1.42 + 0.22 * hh(i, 1)) * (1 - 0.75 * fall);
    x.visible = show > 0 && fall < 1;
    x.position.set(
      rr * Math.cos(a + fall * 3),
      ry + 0.14 + 0.05 * hh(i, 2) - 0.7 * fall * fall,
      rr * Math.sin(a + fall * 3),
    );
    x.scale.setScalar((0.7 + 0.9 * hh(i, 3)) * show * (1 - 0.5 * fall) * (0.35 + 0.9 * grow));
  });
  const u = ramp(t, 39.6, 41.1),
    ang = t * 1.5 + 1 + 5 * u * u,
    rad = lerp(t < 36.6 ? 1.3 : lerp(1.3, 1.02, smooth((t - 36.6) / 1.2)), 0.25, u ** 1.5);
  k.duck.visible = u < 1;
  k.duck.position.set(
    rad * Math.cos(ang),
    level - depth / (1 + (rad / (0.5 + grow * 0.6)) ** 2) ** 1.1 + 0.02 - 0.7 * ramp(u, 0.85, 1),
    rad * Math.sin(ang),
  );
  k.duck.rotation.set(0, -(ang + Math.PI / 2), 0.35 * u);
  const pu = smooth((t - pulled) / 0.25);
  k.plug.visible = t < 36.3;
  k.plug.position.set(-0.2, lerp(1.6, 2.7, pu), lerp(0, -1.6, pu));
  k.plug.rotation.z = 0.12 * Math.sin(t * 9) * pu;
  splash(c, pulled, -0.3, 2.1, 0.5, 1.7, 0.6);
}
function fall(c: Ctx) {
  const k = c.S.fall,
    t = c.t,
    back = 52.5 - L;
  k.canal.u.wTime.value = 0;
  // flows away from the lake (-z), stalls, then rushes toward the pit (+z)
  const d = Math.max(0, t - back),
    out = 7 * Math.min(t, back) - (t > back ? 0 : 0),
    flow = -out * 0.35 + (d > 0 ? 0.35 * (5 * d + 5 * d * d) : 0);
  k.canal.u.uFlow.value = -flow;
  k.tex.offset.y = (t * 1.5) % 1;
  k.bottom.set(3, 9);
  k.bottom.m.u.uSwirl.value = 0.9;
  k.bottom.m.u.uSpin.value = t * 1.4;
  k.bottom.m.u.uDark.value = 30;
  const bz =
    t < back ? -60 - 1.6 * (t - 50.2) : -63.7 + 19 * Math.tanh((2.2 * d + 5.2 * d * d) / 19);
  k.boat.visible = bz < -34;
  k.boat.position.set(0.2, 0.45 + 0.1 * Math.sin(t * 5), bz);
  k.boat.rotation.set(0, Math.PI / 2 + 0.06 * Math.sin(t * 3), 0.04 * Math.sin(t * 6));
  if (bz < -36) {
    front(c, BOSS, -0.1, 1.25, bz + 0.6, t < back ? "smile_closed" : "shock", {
      shadow: false,
      wave: t > back ? Math.sin(t * 15) : undefined,
    });
    front(c, YEL, 0.5, 1.25, bz - 1.2, t < back ? "whistle" : "nervous", { shadow: false });
  }
  // tiny onlookers on the rim show the size
  [
    [RED, 13.5],
    [ORG, 15],
    [MINER[0], 17],
  ].forEach(([w, x], i) =>
    front(c, w as Who, x as number, 0.03, -33.5 + i * 0.8, "shock", {
      wave: i === 1 ? Math.sin(t * 9) : undefined,
    }),
  );
  if (t > 53.5)
    for (let i = 0; i < 14; i++) {
      const u = (t * 0.9 + i * 0.37) % 1;
      card(
        c,
        `mist${Math.round(u * 20)}`,
        300,
        300,
        (p) => fxMist(p, Math.round(u * 20) / 20),
        -12 + i * 1.9,
        -46 + 6 * u,
        -16 + 3 * Math.sin(i),
        15 + 9 * u,
        13 + 8 * u,
        true,
      );
    }
}
const POP = (i: number) => (i === 0 ? 66.28 - L : 67.1 + (i - 1) * 0.17);
const POPXZ: [number, number][] = [
  [0, 10],
  [-15, 4],
  [14, 0],
  [-6, -14],
  [9, -22],
  [-20, -20],
  [21, -14],
  [-15, 24],
  [13, 16],
];

// ---------------- cover pictures: staged for a still, after the end of the film ----------------
const COVER_T = 100;
export const COVER_FRAMES = (COVER_T + 4) * FPS;
const COVERS: Shot[] = [
  {
    // A: the pizza above the hole
    a: COVER_T,
    b: COVER_T + 1,
    set: "lake",
    light: "day",
    cam: [{ t: COVER_T, pos: [0, 36, 44], look: [0, 2, 1], fov: 42, push: 0 }],
    stage: (c) => {
      hideLake(c);
      setWater(c, { depth: 22, w: 11, k: 1 });
      const k = c.S.lake;
      k.rigRoot.visible = false;
      k.pizza.visible = true;
      k.pizza.position.set(0, 7, 6);
      k.pizza.scale.setScalar(6);
      k.pizza.rotation.set(0.35, 0.4, 0);
    },
  },
  {
    // B: the foreman and the vanishing tower
    a: COVER_T + 1,
    b: COVER_T + 2,
    set: "lake",
    light: "day",
    cam: [{ t: COVER_T + 1, pos: [0, 3.1, 101], look: [0, 3.7, 90], fov: 42, push: 0 }],
    lens: () => ({ c: 0 }),
    stage: (c) => {
      hideLake(c);
      setWater(c, CALM);
      const k = c.S.lake;
      k.rigRoot.position.set(4, -8, -4);
      k.rigRoot.rotation.z = 0.36;
      front(c, BOSS, -0.55, GROUND, 95.6, "shock", { scale: 1.15 });
      splash(c, COVER_T + 1.1, 1.5, -0.5, 4, 22);
    },
  },
  {
    // C: the swimmer has not noticed yet
    a: COVER_T + 2,
    b: COVER_T + 3,
    set: "lake",
    light: "day",
    cam: [{ t: COVER_T + 2, pos: [1, 23, 45], look: [0, -3.5, 6], fov: 42, push: 0 }],
    stage: (c) => {
      hideLake(c);
      const v = { depth: 22, w: 10, k: 1 };
      setWater(c, v);
      c.S.lake.rigRoot.visible = false;
      swimmer(c, -2.4, 20, "grin", funnel(20.1, v.depth, v.w) - 0.3, 4.6);
    },
  },
  {
    // D: two colours, one red boat at the edge of the drain
    a: COVER_T + 3,
    b: COVER_T + 4,
    set: "lake",
    light: "day",
    cam: [{ t: COVER_T + 3, pos: [0, 58, 40], look: [0, -2, 0.5], fov: 42, push: 0 }],
    stage: (c) => {
      hideLake(c);
      const v = { depth: 26, w: 11, k: 0.85 };
      setWater(c, v);
      const k = c.S.lake;
      k.rigRoot.visible = false;
      const flat = {
        wNearC: "#12679a",
        wMidC: "#12679a",
        wFarC: "#12679a",
        wCrest: "#1c7bb0",
        wTrough: "#0d5483",
        wGlint: "#12679a",
      };
      for (const [n, h] of Object.entries(flat)) untone(h, c.S.wm.u[n].value);
      const tug = k.riders.find((r) => r.kind === "tug");
      if (!tug) return;
      ride(c, { ...tug, r: 15.5, th: 2.3 - c.t * (0.28 + 5 / 23), gone: 999 }, v, 0);
      tug.o.scale.setScalar(1.05);
      c.S.wm.u.uFoam.value = 0;
      c.S.wm.u.uDark.value = 15;
    },
  },
];

export const SHOTS = [...RAW, ...COVERS].map((s, i) => ({
  ...s,
  id: i + 1,
  fa: F(s.a),
  fb: F(s.b),
}));
export type ShotR = (typeof SHOTS)[number];
/** white flash after the hook; short crossfades where the place changes */
export const FLASH_AT = SHOTS[1].fa;
const FADE: Record<number, number> = {
  8: 6,
  10: 6,
  11: 6,
  13: 6,
  14: 6,
  15: 8,
  16: 8,
  17: 6,
  18: 6,
};
export const layersAt = (f: number): { id: number; alpha: number }[] => {
  for (const s of SHOTS) {
    const x = FADE[s.id];
    if (x && f >= s.fa - x / 2 && f < s.fa + x / 2)
      return [
        { id: s.id - 1, alpha: 1 },
        { id: s.id, alpha: (f - (s.fa - x / 2) + 1) / (x + 1) },
      ];
  }
  return [
    { id: (SHOTS.find((s) => f >= s.fa && f < s.fb) ?? SHOTS[SHOTS.length - 1]).id, alpha: 1 },
  ];
};
export { SHORE };
