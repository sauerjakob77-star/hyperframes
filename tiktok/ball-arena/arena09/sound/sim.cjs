// Split Orbit 09 "Escape the Rings": a deterministic 2D ball simulation, shared by the composition (drawing)
// and sound/events.cjs (Node, writes the sound cue list).
// One white ball floats in the middle of five turning colour rings, each with one gap. A ball that slips out
// through a gap takes on that ring's colour and makes a twin; balls can drift back in and out again, so the
// count grows until the whole arena is packed, in rainbow bands. At 100 % it breaks.
// Coordinates: origin at the arena centre, y down; angles grow clockwise on screen.
function createArena(opts) {
  opts = opts || {};
  const CX = 540,
    CY = 960,
    R = 435,
    BR = 7.5;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const NPASS = opts.NPASS || 4;
  const G = 800,
    VMAX = 900;
  const HUB = 54; // the centre hub carries the % badge; balls bounce off it
  // the rings: radius, turn speed (rad/s), colour index (NH steps around the hue circle), name
  const RINGS = opts.RINGS || [
    [100, 1.15, 0, "RED"],
    [168, -0.9, 7, "ORANGE"],
    [236, 0.7, 13, "YELLOW"],
    [304, -0.55, 32, "GREEN"],
    [372, 0.42, 55, "BLUE"],
  ];
  const RT = 4, // ring half-thickness
    GAP = opts.GAP || 110; // gap length along the ring (px)
  const V0 = opts.V0 || 500, // cruising speed while the arena is empty
    CD = opts.CD || 0.15; // a ball may double at most once per CD seconds
  const FULL = opts.FULL || 1800;
  const TB = opts.TB || 1e9;
  const MAXN = 2200;
  const NH = 90;
  const WHITE = NH;

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261229 >>> 0,
    rot: new Float64Array(RINGS.length).map((_, q) => q * 1.3 + 2.2),
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    zone: new Int8Array(MAXN),
    cool: new Float64Array(MAXN),
    eT: new Float64Array(RINGS.length).fill(-9),
    alive: 0,
    nb: 0,
    broken: 0,
    finalT: -1,
  };
  const ev = [];
  const rnd = () => {
    S.rng = (S.rng + 0x6d2b79f5) >>> 0;
    let z = S.rng;
    z = Math.imul(z ^ (z >>> 15), z | 1);
    z ^= z + Math.imul(z ^ (z >>> 7), z | 61);
    return ((z ^ (z >>> 14)) >>> 0) / 4294967296;
  };
  const zoneOf = (d) => {
    let z = 0;
    for (let q = 0; q < RINGS.length; q++) if (d > RINGS[q][0]) z = q + 1;
    return z;
  };
  const add = (x, y, vx, vy, c) => {
    if (S.n >= MAXN) return -1;
    const i = S.n++;
    S.x[i] = x;
    S.y[i] = y;
    S.vx[i] = vx;
    S.vy[i] = vy;
    S.c[i] = c;
    S.nb++;
    S.a[i] = 1;
    S.born[i] = S.t;
    S.zone[i] = zoneOf(Math.hypot(x, y));
    S.cool[i] = S.t - 9;
    return i;
  };
  add(0, -66, 250, 70, WHITE); // the first ball, right above the hub
  ev.push([0, "start"]);
  // where is the gap of ring q now (its centre angle)
  const gapAt = (q) => S.rot[q];

  const CELL = 2 * BR,
    OFF = 700,
    GWd = Math.ceil((2 * OFF) / CELL) + 2,
    GH = Math.ceil((2 * OFF) / CELL) + 2;
  const head = new Int32Array(GWd * GH),
    next = new Int32Array(MAXN);

  function step() {
    S.k++;
    S.t = S.k * DT;
    const t = S.t;
    if (!S.broken) for (let q = 0; q < RINGS.length; q++) S.rot[q] += RINGS[q][1] * DT;
    if (!S.broken && t >= TB) {
      S.broken = 1;
      ev.push([TB, "break", 1]);
      for (let i = 0; i < S.n; i++)
        if (S.a[i] === 1) {
          const d = Math.hypot(S.x[i], S.y[i]) + 1e-6;
          S.vx[i] += (S.x[i] / d) * (160 + 0.5 * d);
          S.vy[i] += (S.y[i] / d) * (160 + 0.5 * d) - 200;
        }
    }
    // no gravity inside: every ball keeps cruising; the cruise slows as the arena fills
    const fill = Math.min(1, S.alive / FULL);
    const Vt = V0 * (1 - (opts.SLOW || 0.3) * fill);
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      if (S.broken) S.vy[i] += G * DT;
      else {
        const s = Math.hypot(S.vx[i], S.vy[i]) + 1e-9,
          k = 1 + (Vt / s - 1) * 0.03;
        S.vx[i] *= k;
        S.vy[i] *= k;
        if (s < 1) {
          S.vx[i] += (rnd() - 0.5) * 20;
          S.vy[i] += (rnd() - 0.5) * 20;
        }
      }
      const s = Math.hypot(S.vx[i], S.vy[i]);
      if (s > VMAX) {
        S.vx[i] *= VMAX / s;
        S.vy[i] *= VMAX / s;
      }
      S.x[i] += S.vx[i] * DT;
      S.y[i] += S.vy[i] * DT;
    }
    // ball against ball
    let pairHits = 0,
      pairMax = 0;
    const D2 = 2 * BR * (2 * BR);
    for (let pass = 0; pass < NPASS; pass++) {
      head.fill(-1);
      for (let i = 0; i < S.n; i++) {
        if (S.a[i] !== 1) continue;
        const cx = Math.floor((S.x[i] + OFF) / CELL) + 1,
          cy = Math.floor((S.y[i] + OFF) / CELL) + 1;
        if (cx < 0 || cy < 0 || cx >= GWd || cy >= GH) continue;
        const h = cy * GWd + cx;
        next[i] = head[h];
        head[h] = i;
      }
      for (let i = 0; i < S.n; i++) {
        if (S.a[i] !== 1) continue;
        const cx = Math.floor((S.x[i] + OFF) / CELL) + 1,
          cy = Math.floor((S.y[i] + OFF) / CELL) + 1;
        for (let oy = -1; oy <= 1; oy++)
          for (let ox = -1; ox <= 1; ox++) {
            const qx = cx + ox,
              qy = cy + oy;
            if (qx < 0 || qy < 0 || qx >= GWd || qy >= GH) continue;
            for (let j = head[qy * GWd + qx]; j >= 0; j = next[j]) {
              if (j <= i) continue;
              const dx = S.x[j] - S.x[i],
                dy = S.y[j] - S.y[i],
                d2 = dx * dx + dy * dy;
              if (d2 >= D2 || d2 < 1e-9) continue;
              const d = Math.sqrt(d2),
                nx = dx / d,
                ny = dy / d,
                ov = (2 * BR - d) * 0.5;
              S.x[i] -= nx * ov;
              S.y[i] -= ny * ov;
              S.x[j] += nx * ov;
              S.y[j] += ny * ov;
              const rv = (S.vx[j] - S.vx[i]) * nx + (S.vy[j] - S.vy[i]) * ny;
              if (rv < 0) {
                const imp = -0.9 * rv;
                S.vx[i] -= nx * imp;
                S.vy[i] -= ny * imp;
                S.vx[j] += nx * imp;
                S.vy[j] += ny * imp;
                if (pass === 0 && -rv > 150) {
                  pairHits++;
                  pairMax = Math.max(pairMax, -rv);
                }
              }
            }
          }
      }
    }
    if (pairHits) ev.push([t, "pair", pairMax, pairHits]);
    // hub, rings (with their gaps), round wall; a ball that gets out through a gap doubles
    const born = [];
    let ringHit = 0;
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (!S.broken) {
        let d = Math.hypot(x, y) + 1e-9;
        // the hub
        if (d < HUB + BR) {
          const nx = x / d,
            ny = y / d,
            vn = S.vx[i] * nx + S.vy[i] * ny;
          x = nx * (HUB + BR);
          y = ny * (HUB + BR);
          if (vn < 0) {
            S.vx[i] -= 2 * vn * nx;
            S.vy[i] -= 2 * vn * ny;
          }
          d = HUB + BR;
        }
        // the rings
        const an = Math.atan2(y, x);
        for (let q = 0; q < RINGS.length; q++) {
          const rq = RINGS[q][0];
          if (Math.abs(d - rq) >= BR + RT) continue;
          const ga = Math.atan2(Math.sin(an - gapAt(q)), Math.cos(an - gapAt(q))),
            hw = GAP / 2 / rq;
          if (Math.abs(ga) < hw) {
            // inside the gap: only the two rounded ends of the ring can be hit
            for (const sgn of [-1, 1]) {
              const ea = gapAt(q) + sgn * hw,
                ex = Math.cos(ea) * rq,
                ey = Math.sin(ea) * rq,
                qx = x - ex,
                qy = y - ey,
                dd = Math.hypot(qx, qy) + 1e-9;
              if (dd < BR + RT) {
                const nx = qx / dd,
                  ny = qy / dd,
                  vn = S.vx[i] * nx + S.vy[i] * ny;
                x = ex + nx * (BR + RT);
                y = ey + ny * (BR + RT);
                if (vn < 0) {
                  S.vx[i] -= 2 * vn * nx;
                  S.vy[i] -= 2 * vn * ny;
                }
              }
            }
            continue;
          }
          const side = d < rq ? -1 : 1,
            nx = (x / d) * side,
            ny = (y / d) * side,
            m = rq + side * (BR + RT),
            vn = S.vx[i] * nx + S.vy[i] * ny;
          x = (x / d) * m;
          y = (y / d) * m;
          d = m;
          if (vn < 0) {
            S.vx[i] -= 2 * vn * nx;
            S.vy[i] -= 2 * vn * ny;
            if (-vn > 200) ringHit = Math.max(ringHit, -vn);
          }
        }
        // the wall
        d = Math.hypot(x, y) + 1e-9;
        const mw = R - BR;
        if (d > mw) {
          const nx = x / d,
            ny = y / d,
            vn = S.vx[i] * nx + S.vy[i] * ny;
          x = nx * mw;
          y = ny * mw;
          d = mw;
          if (vn > 0) {
            S.vx[i] -= 2 * vn * nx;
            S.vy[i] -= 2 * vn * ny;
            if (vn > 220) ev.push([t, "wall", vn]);
          }
        }
        // escaped through a gap?
        const z = zoneOf(d);
        if (z !== S.zone[i]) {
          const q = Math.max(z, S.zone[i]) - 1; // the ring it just slipped through, either way
          S.c[i] = RINGS[q][2];
          if (S.finalT < 0 && t - S.cool[i] > CD && born.length < 4) {
            S.cool[i] = t;
            const sp = Math.hypot(S.vx[i], S.vy[i]) + 1e-9,
              rot = 0.5 + 0.4 * rnd(),
              cr = Math.cos(rot),
              sr = Math.sin(rot);
            const j = add(x - (S.vx[i] / sp) * 3, y - (S.vy[i] / sp) * 3, S.vx[i] * cr - S.vy[i] * sr, S.vx[i] * sr + S.vy[i] * cr, RINGS[q][2]);
            if (j >= 0) {
              S.cool[j] = t;
              born.push(j);
              S.eT[q] = t;
              ev.push([t, "esc", q, S.nb]);
            }
            const ca = Math.cos(-rot / 2),
              sa = Math.sin(-rot / 2),
              vx = S.vx[i],
              vy = S.vy[i];
            S.vx[i] = vx * ca - vy * sa;
            S.vy[i] = vx * sa + vy * ca;
          }
        }
        S.zone[i] = z;
      } else if (CY + y > 2050 || Math.abs(x) > 700 || CY + y < -400) S.a[i] = 0;
      S.x[i] = x;
      S.y[i] = y;
    }
    if (ringHit) ev.push([t, "ring", ringHit]);
    // 100 %: the arena is packed
    let c = 0;
    for (let i = 0; i < S.n; i++) if (S.a[i] === 1) c++;
    S.alive = c;
    if (!S.broken && S.finalT < 0 && c >= FULL) {
      S.finalT = t;
      ev.push([t, "final"]);
    }
  }
  function stepFrame() {
    for (let s = 0; s < SUB; s++) step();
  }
  function snapshot() {
    return {
      s: Object.fromEntries(Object.entries(S).map(([k, v]) => [k, v && v.slice ? v.slice() : v])),
      e: ev.length,
    };
  }
  function restore(sn) {
    for (const k in sn.s) S[k] = sn.s[k] && sn.s[k].slice ? sn.s[k].slice() : sn.s[k];
    ev.length = sn.e;
  }
  return { S, ev, stepFrame, snapshot, restore, CX, CY, R, BR, HUB, RINGS, RT, GAP, NH, WHITE, TB, FPS, FULL };
}
if (typeof module !== "undefined") module.exports = { createArena };
