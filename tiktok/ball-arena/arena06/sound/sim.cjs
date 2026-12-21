// Split Orbit 06 "Pop Bumpers": a deterministic 2D ball simulation, shared by the composition (drawing)
// and sound/events.cjs (Node, writes the sound cue list).
// Six round bumpers stand in a ring around one big bumper in the middle. A ball that hits a bumper is
// kicked away and splits in two (it has to touch the outer wall before it can split again). Every hit
// charges the bumper and it grows; a full bumper bursts and throws out a ring of balls in a new colour.
// The middle bumper charges from every hit in the arena; when it is full it bursts gold and the arena breaks.
function createArena(opts) {
  opts = opts || {};
  const CX = 540,
    CY = 960,
    R = 435,
    BR = 8.5;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const NB = 7,
    RING = 215;
  const BX = [CX],
    BY = [CY];
  for (let k = 0; k < 6; k++) {
    const a = -Math.PI / 2 + (k * Math.PI) / 3;
    BX.push(CX + Math.cos(a) * RING);
    BY.push(CY + Math.sin(a) * RING);
  }
  const QOUT = (lv) => 4 + 9 * lv; // hits an outer bumper needs to burst, by its level
  const FULL = opts.FULL || 2250; // balls that pack the arena: the middle bumper shows alive / FULL
  const radius = (k, q) => (k === 0 ? 36 + 34 * q : 24 + 16 * q);
  const TB = opts.TB || 1e9;
  const VMIN = 150,
    VMAX = 650,
    KICK = 430,
    G = 620;
  const MAXN = 2400,
    CAP = FULL;
  const GOLD = 14;

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261226 >>> 0,
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    ready: new Uint8Array(MAXN),
    lastB: new Int8Array(MAXN),
    ch: new Float64Array(NB),
    lv: new Int16Array(NB),
    hitT: new Float64Array(NB).fill(-9),
    boomT: new Float64Array(NB).fill(-9),
    bcol: new Int16Array(NB),
    wi: 0,
    alive: 0,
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
  const add = (x, y, vx, vy, c) => {
    let i = -1;
    if (S.n < MAXN) i = S.n++;
    else {
      for (let j = 0; j < MAXN; j++)
        if (!S.a[j]) {
          i = j;
          break;
        }
    }
    if (i < 0) return -1;
    S.x[i] = x;
    S.y[i] = y;
    S.vx[i] = vx;
    S.vy[i] = vy;
    S.c[i] = c;
    S.a[i] = 1;
    S.born[i] = S.t;
    S.ready[i] = 0;
    S.lastB[i] = -1;
    S.alive++;
    return i;
  };
  const frac = (k) =>
    k === 0 ? Math.min(1, S.alive / FULL) : Math.min(1, S.ch[k] / QOUT(S.lv[k]));
  for (let k = 0; k < NB; k++) S.bcol[k] = k === 0 ? GOLD : 0;

  add(CX, CY - 400, 0, 380, 0); // the first ball, dropped onto the middle bumper

  function burst(k, t) {
    S.wi = (S.wi % 13) + 1;
    const col = S.wi,
      m = 8 + 6 * S.lv[k];
    S.lv[k]++;
    S.ch[k] = 0;
    S.boomT[k] = t;
    S.bcol[k] = col;
    ev.push([t, "burst", k, m, col]);
    const rr = radius(k, 0) + BR + 3;
    for (let q = 0; q < m && S.alive < CAP; q++) {
      const an = ((q + 0.5 * rnd()) / m) * Math.PI * 2,
        sp = 380 + 120 * rnd();
      add(
        BX[k] + Math.cos(an) * (rr + 2 * BR * (q % 2)),
        BY[k] + Math.sin(an) * (rr + 2 * BR * (q % 2)),
        Math.cos(an) * sp,
        Math.sin(an) * sp,
        col,
      );
    }
    // the burst pushes the neighbours away
    for (let i = 0; i < S.n; i++)
      if (S.a[i] === 1 && S.born[i] < t) {
        const dx = S.x[i] - BX[k],
          dy = S.y[i] - BY[k],
          d = Math.hypot(dx, dy) + 1e-6;
        if (d < 150) {
          const f = 220 * (1 - d / 150);
          S.vx[i] += (dx / d) * f;
          S.vy[i] += (dy / d) * f;
        }
      }
  }

  const CELL = 2 * BR,
    GWd = Math.ceil(1080 / CELL) + 2,
    GH = Math.ceil(1920 / CELL) + 2;
  const head = new Int32Array(GWd * GH),
    next = new Int32Array(MAXN);

  function step() {
    S.k++;
    S.t = S.k * DT;
    const t = S.t;
    if (!S.broken && t >= TB) {
      S.broken = 1;
      ev.push([TB, "break", 1]);
      for (let i = 0; i < S.n; i++)
        if (S.a[i] === 1) {
          const dx = S.x[i] - CX,
            dy = S.y[i] - CY,
            d = Math.hypot(dx, dy) + 1e-6;
          S.vx[i] += (dx / d) * (150 + 0.35 * d);
          S.vy[i] += (dy / d) * (150 + 0.35 * d) - 160;
        }
    }
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      if (S.broken) S.vy[i] += G * DT * Math.min(1, (t - TB) / 1.2);
      else {
        const s = Math.hypot(S.vx[i], S.vy[i]);
        if (s < VMIN) {
          if (s < 1) S.vx[i] = VMIN * 0.7;
          else {
            const q = 1 + (0.03 * (VMIN - s)) / VMIN;
            S.vx[i] *= q;
            S.vy[i] *= q;
          }
        } else if (s > VMAX) {
          const q = 1 - (0.02 * (s - VMAX)) / VMAX;
          S.vx[i] *= q;
          S.vy[i] *= q;
        }
      }
      S.x[i] += S.vx[i] * DT;
      S.y[i] += S.vy[i] * DT;
    }
    // ball against ball
    head.fill(-1);
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      const gx = Math.floor(S.x[i] / CELL) + 1,
        gy = Math.floor(S.y[i] / CELL) + 1;
      if (gx < 0 || gy < 0 || gx >= GWd || gy >= GH) continue;
      const h = gy * GWd + gx;
      next[i] = head[h];
      head[h] = i;
    }
    let pairHits = 0,
      pairMax = 0;
    const D2 = 2 * BR * (2 * BR);
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      const gx = Math.floor(S.x[i] / CELL) + 1,
        gy = Math.floor(S.y[i] / CELL) + 1;
      for (let oy = -1; oy <= 1; oy++)
        for (let ox = -1; ox <= 1; ox++) {
          const qx = gx + ox,
            qy = gy + oy;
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
              const imp = -0.95 * rv;
              S.vx[i] -= nx * imp;
              S.vy[i] -= ny * imp;
              S.vx[j] += nx * imp;
              S.vy[j] += ny * imp;
              if (-rv > 140) {
                pairHits++;
                pairMax = Math.max(pairMax, -rv);
              }
            }
          }
        }
    }
    if (pairHits) ev.push([t, "pair", pairMax, pairHits]);
    // bumpers and wall
    const solid = !S.broken || t < TB + 0.12;
    const born = [];
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (solid)
        for (let k = 0; k < NB; k++) {
          const rb = radius(k, frac(k)),
            dx = x - BX[k],
            dy = y - BY[k],
            d = Math.hypot(dx, dy) + 1e-9;
          if (d < rb + BR) {
            const nx = dx / d,
              ny = dy / d;
            x = BX[k] + nx * (rb + BR);
            y = BY[k] + ny * (rb + BR);
            const vn = S.vx[i] * nx + S.vy[i] * ny;
            if (vn < 0) {
              S.vx[i] -= 2 * vn * nx;
              S.vy[i] -= 2 * vn * ny;
              const s = Math.hypot(S.vx[i], S.vy[i]);
              if (s < KICK) {
                S.vx[i] *= KICK / s;
                S.vy[i] *= KICK / s;
              } // the bumper kicks
              if (!S.broken) {
                S.hitT[k] = t;
                S.ch[k]++;
                if (k !== 0) S.ch[0] += 1;
                ev.push([t, "ping", k, -vn]);
                if (S.ready[i] && S.alive < CAP) {
                  // the split: a twin leaves at an angle, in the bumper's colour
                  S.ready[i] = 0;
                  const an = Math.atan2(S.vy[i], S.vx[i]),
                    sp = Math.hypot(S.vx[i], S.vy[i]),
                    side = rnd() < 0.5 ? -1 : 1,
                    b = an + side * (0.45 + 0.3 * rnd());
                  born.push([
                    x + nx * 2 * BR,
                    y + ny * 2 * BR,
                    Math.cos(b) * sp,
                    Math.sin(b) * sp,
                    S.bcol[k],
                  ]);
                  ev.push([t, "split", k]);
                }
                if (k !== 0 && S.ch[k] >= QOUT(S.lv[k])) burst(k, t);
              }
            }
          }
        }
      if (!S.broken) {
        const dx = x - CX,
          dy = y - CY,
          d = Math.hypot(dx, dy) + 1e-9,
          m = R - BR;
        if (d > m) {
          const nx = dx / d,
            ny = dy / d,
            vn = S.vx[i] * nx + S.vy[i] * ny;
          x = CX + nx * m;
          y = CY + ny * m;
          S.ready[i] = 1;
          if (vn > 0) {
            S.vx[i] -= 2 * vn * nx;
            S.vy[i] -= 2 * vn * ny;
            if (vn > 120) ev.push([t, "wall", vn]);
          }
        }
      } else if (y > 2050 || x < -60 || x > 1140 || y < -400) {
        S.a[i] = 0;
        S.alive--;
      }
      S.x[i] = x;
      S.y[i] = y;
    }
    for (const b of born) {
      const j = add(b[0], b[1], b[2], b[3], b[4]);
      if (j < 0) break;
    }
    if (!S.broken && S.alive >= FULL && S.finalT < 0) {
      S.finalT = t;
      S.boomT[0] = t;
      ev.push([t, "final"]);
    } // packed: the middle bursts gold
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
  return {
    S,
    ev,
    stepFrame,
    snapshot,
    restore,
    frac,
    radius,
    BX,
    BY,
    NB,
    CX,
    CY,
    R,
    BR,
    TB,
    FPS,
    GOLD,
    FULL,
  };
}
if (typeof module !== "undefined") module.exports = { createArena };
