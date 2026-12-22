// Split Orbit 08 "Rainbow Sweep": a deterministic 2D ball simulation, shared by the composition (drawing)
// and sound/events.cjs (Node, writes the sound cue list).
// One ball in a round arena with gravity. A long arm turns about the centre and sweeps the balls up the
// left side and over the top; on the way down the right side they fall through a gold gate, and every
// ball that falls through it makes a twin. Every new ball takes the next colour of the rainbow, so the
// arena fills with slow colour streams. At 100 % it is packed and breaks.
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
  const G = opts.G || 800,
    VMAX = 900;
  // gold gates: spokes from the wall inwards; the first is there from the start, the others switch on later
  // four colour gates, all there from the start, in the order a ball meets them going clockwise
  const GATES = opts.GATES || [
    [-0.62 + Math.PI, 0],
    [-0.62 - Math.PI / 2, 0],
    [-0.62, 0],
    [-0.62 + Math.PI / 2, 0],
  ];
  const GNAME = ["RED", "YELLOW", "GREEN", "BLUE"];
  const GHUE = [0, 13, 32, 55]; // colour index of each gate (NH steps around the hue circle)
  const GL = 370; // gate length
  const AW = opts.AW || 1.6, // arm turn speed (rad/s)
    AACC = opts.AACC || 0,
    AL = R - BR - 5, // arm length: it nearly touches the wall
    AT = 7; // arm half-thickness
  const FULL = opts.FULL || 3000;
  const TB = opts.TB || 1e9;
  const MAXN = 3100;
  const NH = 90; // colour steps around the rainbow
  const WHITE = NH; // the first ball is white until it runs through its first gate

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261228 >>> 0,
    arm: 1.2, // just behind the first ball, so it reaches the red gate within a second
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    side: new Int8Array(MAXN),
    cool: new Float64Array(MAXN),
    alive: 0,
    nb: 0,
    lastGate: -9,
    gT: new Float64Array(4).fill(-9),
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
  const add = (x, y, vx, vy) => {
    if (S.n >= MAXN) return -1;
    const i = S.n++;
    S.x[i] = x;
    S.y[i] = y;
    S.vx[i] = vx;
    S.vy[i] = vy;
    S.c[i] = WHITE;
    S.nb++;
    S.a[i] = 1;
    S.born[i] = S.t;
    S.side[i] = 0;
    S.cool[i] = S.t - 9; // a new ball may double at the very next gate
    return i;
  };
  add(0, 300, 40, 0); // the first ball
  ev.push([0, "start"]);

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
    const W = (AW + AACC * Math.min(t, 45)) * (1 - 0.55 * Math.min(1, S.alive / FULL)); // the arm slows as it wades through a full arena
    if (!S.broken) S.arm += W * DT;
    for (let q = 1; q < GATES.length; q++) if (t >= GATES[q][1] && t - DT < GATES[q][1]) ev.push([t, "gateon", q]);
    if (!S.broken && t >= TB) {
      S.broken = 1;
      ev.push([TB, "break", 1]);
      for (let i = 0; i < S.n; i++)
        if (S.a[i] === 1) {
          const d = Math.hypot(S.x[i], S.y[i]) + 1e-6;
          S.vx[i] += (S.x[i] / d) * (160 + 0.45 * d);
          S.vy[i] += (S.y[i] / d) * (160 + 0.45 * d) - 200;
        }
    }
    // gravity fades as the arena fills, so the packed disc floats and swirls instead of crushing
    const gNow = S.broken ? G : G * Math.pow(1 - Math.min(1, S.alive / FULL), 1.5);
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      S.vy[i] += gNow * DT;
      S.vx[i] *= 0.9993;
      S.vy[i] *= 0.9993;
      const s = Math.hypot(S.vx[i], S.vy[i]);
      if (s > VMAX) {
        S.vx[i] *= VMAX / s;
        S.vy[i] *= VMAX / s;
      }
      S.x[i] += S.vx[i] * DT;
      S.y[i] += S.vy[i] * DT;
    }
    // ball against ball, two passes so the piles hold up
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
                const imp = -0.6 * rv;
                S.vx[i] -= nx * imp;
                S.vy[i] -= ny * imp;
                S.vx[j] += nx * imp;
                S.vy[j] += ny * imp;
                if (pass === 0 && -rv > 170) {
                  pairHits++;
                  pairMax = Math.max(pairMax, -rv);
                }
              }
            }
          }
      }
    }
    if (pairHits) ev.push([t, "pair", pairMax, pairHits]);
    // the arm, the chute, the round wall; the gate doubles every ball that runs through it
    const solid = !S.broken || t < TB + 0.1;
    const ca = Math.cos(S.arm),
      sa = Math.sin(S.arm);
    const born = [];
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (solid) {
        // the turning arm: a capsule from the centre out to AL
        const k = Math.max(0, Math.min(AL, x * ca + y * sa)),
          px = ca * k,
          py = sa * k,
          qx = x - px,
          qy = y - py,
          d = Math.hypot(qx, qy) + 1e-9;
        if (d < BR + AT) {
          const nx = qx / d,
            ny = qy / d,
            wx = -W * py,
            wy = W * px;
          x = px + nx * (BR + AT);
          y = py + ny * (BR + AT);
          const vr = (S.vx[i] - wx) * nx + (S.vy[i] - wy) * ny;
          if (vr < 0) {
            S.vx[i] -= 1.3 * vr * nx;
            S.vy[i] -= 1.3 * vr * ny;
            if (-vr > 220) ev.push([t, "arm", -vr]);
          }
        }
      }
      if (!S.broken) {
        const d = Math.hypot(x, y) + 1e-9,
          m = R - BR;
        if (d > m) {
          const nx = x / d,
            ny = y / d,
            vn = S.vx[i] * nx + S.vy[i] * ny;
          x = nx * m;
          y = ny * m;
          if (vn > 0) {
            S.vx[i] -= 1.3 * vn * nx;
            S.vy[i] -= 1.3 * vn * ny;
            if (vn > 240) ev.push([t, "wall", vn]);
          }
        }
        // the gates: a ball that runs through one clockwise makes a twin, at most once a second
        const r2 = Math.hypot(x, y),
          an = Math.atan2(y, x);
        let sd = 0;
        for (let q = 0; q < GATES.length; q++) {
          if (t < GATES[q][1] || r2 < R - GL || r2 > R) continue;
          const da = Math.atan2(Math.sin(an - GATES[q][0]), Math.cos(an - GATES[q][0]));
          if (Math.abs(da) < 0.3) {
            sd = (q + 1) * (da > 0 ? 1 : -1);
            break;
          }
        }
        if (sd > 0 && S.side[i] === -sd) {
          S.c[i] = GHUE[sd - 1]; // every run through a gate takes on its colour
          ev.push([t, "tint", sd - 1]);
        }
        if (sd > 0 && S.side[i] === -sd && S.finalT < 0 && t - S.cool[i] > 1 && born.length < 4) {
          S.cool[i] = t;
          const j = add(x + (rnd() - 0.5) * 4, y + (rnd() - 0.5) * 4, S.vx[i] * 0.9 + (rnd() - 0.5) * 60, S.vy[i] * 0.9);
          if (j >= 0) {
            S.c[j] = GHUE[sd - 1];
            born.push([j, sd]);
            S.lastGate = t;
            S.gT[sd - 1] = t;
            ev.push([t, "gate", S.nb, sd - 1]);
          }
        }
        S.side[i] = sd;
      } else if (CY + y > 2050 || Math.abs(x) > 700 || CY + y < -400) S.a[i] = 0;
      S.x[i] = x;
      S.y[i] = y;
    }
    for (const b of born) S.side[b[0]] = b[1];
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
  return { S, ev, stepFrame, snapshot, restore, CX, CY, R, BR, GATES, GNAME, GHUE, GL, AL, AT, AW, NH, TB, FPS, FULL };
}
if (typeof module !== "undefined") module.exports = { createArena };
