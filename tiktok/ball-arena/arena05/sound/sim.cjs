// Split Orbit 05 "Flip Glass": a deterministic 2D ball simulation, shared by the composition (drawing)
// and sound/events.cjs (Node, writes the sound cue list).
// The arena is an hourglass: a bar across the middle with a narrow neck. Balls fall through the neck and
// every ball that makes it through splits into two in the colour of this round. When most of them are
// through, the whole arena flips over and it starts again the other way, with a wider neck. The gold
// round breaks the arena. Physics runs in the arena's own frame; gravity turns as the arena flips.
function createArena(opts) {
  opts = opts || {};
  const CX = 540,
    CY = 960,
    R = 435,
    BR = 8.5;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const WT = 7,
    G = 1100,
    FLIP = 0.95; // bar half-thickness, gravity, flip duration
  const NPH = 9; // rounds; the last one is gold
  const neckOf = (p) => 19 + 4 * p + 1.3 * p * p; // neck half-width grows each round
  const TB = opts.TB || 1e9;
  const MAXN = 2400,
    VMAX = 900;
  const START = 5;
  const AL = 0.5,
    EX = R * Math.cos(AL),
    EY = R * Math.sin(AL); // the slopes meet the round wall here
  const A_EX = EX,
    A_EY = EY;
  const segs = (nw) => [
    [nw, 0, EX, -EY],
    [-nw, 0, -EX, -EY],
    [nw, 0, EX, EY],
    [-nw, 0, -EX, EY],
  ];
  const colOf = (p) => (p >= NPH - 1 ? 14 : p + 1); // palette index of a round (start balls are 0, gold is 14)

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261225 >>> 0,
    th: 0,
    flipT: -9,
    flips: 0,
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    side: new Int8Array(MAXN),
    ph: 0,
    phT: 0.6,
    need: START,
    passed: 0,
    lastPass: -9,
    broken: 0,
    finalT: -1,
    nb: 0,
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
    if (S.n >= MAXN) return -1;
    const i = S.n++;
    S.x[i] = x;
    S.y[i] = y;
    S.vx[i] = vx;
    S.vy[i] = vy;
    S.c[i] = c;
    S.a[i] = 1;
    S.born[i] = S.t;
    S.side[i] = y < 0 ? -1 : 1;
    S.nb++;
    return i;
  };
  const ss = (u) => {
    u = Math.max(0, Math.min(1, u));
    return u * u * (3 - 2 * u);
  };
  // arena angle: flips by pi over FLIP seconds
  const theta = (t) =>
    S.flips * Math.PI - (t - S.flipT < FLIP ? Math.PI * (1 - ss((t - S.flipT) / FLIP)) : 0);
  const down = () => (S.flips % 2 === 0 ? 1 : -1); // which side of the bar is "below" (arena frame, settled)
  const flipping = (t) => t - S.flipT < FLIP + 0.15;

  // the first balls sit in the top half
  for (let q = 0; q < START; q++) add((q - 2) * 34, -250 - 26 * q, 0, 0, 0);
  ev.push([0, "start", START]);

  function flip(t) {
    S.flips++;
    S.flipT = t;
    ev.push([t, "flip", S.ph, S.passed]);
    S.ph++;
    let above = 0;
    for (let i = 0; i < S.n; i++) if (S.a[i] === 1 && S.y[i] * down() < 0) above++; // after the flip, the full half is on top
    S.need = Math.max(2, above);
    S.passed = 0;
    S.phT = t + FLIP;
  }

  const CELL = 2 * BR,
    OFF = 600,
    GWd = Math.ceil((2 * OFF) / CELL) + 2,
    GH = Math.ceil((2 * OFF) / CELL) + 2;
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
          const d = Math.hypot(S.x[i], S.y[i]) + 1e-6;
          S.vx[i] += (S.x[i] / d) * (150 + 0.4 * d);
          S.vy[i] += (S.y[i] / d) * (150 + 0.4 * d) - 160 * down();
        }
    }
    S.th = S.broken ? S.flips * Math.PI : theta(t);
    const gx = G * Math.sin(S.th),
      gy = G * Math.cos(S.th); // world gravity (0, G) seen from the arena frame
    const NW = neckOf(S.ph);
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      S.vx[i] += gx * DT;
      S.vy[i] += gy * DT;
      S.vx[i] *= 0.9995;
      S.vy[i] *= 0.9995;
      const s = Math.hypot(S.vx[i], S.vy[i]);
      if (s > VMAX) {
        S.vx[i] *= VMAX / s;
        S.vy[i] *= VMAX / s;
      }
      S.x[i] += S.vx[i] * DT;
      S.y[i] += S.vy[i] * DT;
    }
    // ball against ball, two passes so piles hold up
    let pairHits = 0,
      pairMax = 0;
    const D2 = 2 * BR * (2 * BR);
    for (let pass = 0; pass < 2; pass++) {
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
                if (pass === 0 && -rv > 160) {
                  pairHits++;
                  pairMax = Math.max(pairMax, -rv);
                }
              }
            }
          }
      }
    }
    if (pairHits) ev.push([t, "pair", pairMax, pairHits]);
    // bar with its neck, the round wall; count the balls that fall through the neck
    const solid = !S.broken || t < TB + 0.12,
      dn = down(),
      counting = !S.broken && !flipping(t) && t >= S.phT;
    const born = [];
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (solid)
        for (const sg of segs(NW)) {
          // the hourglass walls: four slopes into the neck
          const ex = sg[2] - sg[0],
            ey = sg[3] - sg[1],
            ll = ex * ex + ey * ey,
            u = Math.max(0, Math.min(1, ((x - sg[0]) * ex + (y - sg[1]) * ey) / ll));
          const px = sg[0] + ex * u,
            py = sg[1] + ey * u,
            qx = x - px,
            qy = y - py,
            d = Math.hypot(qx, qy) + 1e-9;
          if (d < BR + WT) {
            const nx = qx / d,
              ny = qy / d;
            x = px + nx * (BR + WT);
            y = py + ny * (BR + WT);
            const vn = S.vx[i] * nx + S.vy[i] * ny;
            if (vn < 0) {
              S.vx[i] -= 1.35 * vn * nx;
              S.vy[i] -= 1.35 * vn * ny;
              if (-vn > 220) ev.push([t, "bar", -vn]);
            }
          }
        }
      if (solid) {
        // the wedges are solid: anything that got inside is put back out over the nearer slope
        const ax = Math.abs(x),
          k = A_EY / (A_EX - NW),
          nn = Math.sqrt(1 + k * k),
          lim = (ax - NW) * k;
        const sg = y >= 0 ? 1 : -1,
          sx = x >= 0 ? 1 : -1,
          dist = (sg * y - lim) / nn;
        if (ax > NW && dist < BR + WT - 0.5) {
          const nx = (-k * sx) / nn,
            ny = sg / nn,
            push = BR + WT - dist;
          x += nx * push;
          y += ny * push;
          const vn = S.vx[i] * nx + S.vy[i] * ny;
          if (vn < 0) {
            S.vx[i] -= 1.35 * vn * nx;
            S.vy[i] -= 1.35 * vn * ny;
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
            S.vx[i] -= 1.45 * vn * nx;
            S.vy[i] -= 1.45 * vn * ny;
            if (vn > 220) ev.push([t, "wall", vn]);
          }
        }
      } else {
        const wy = CY + (dn > 0 ? y : -y);
        if (wy > 2050 || Math.abs(x) > 700 || wy < -400) S.a[i] = 0;
      }
      // through the neck from above to below: it splits in two, in this round's colour
      const sd = y < 0 ? -1 : 1;
      if (sd !== S.side[i]) {
        if (counting && sd === dn && Math.abs(x) < NW + BR && S.passed < S.need) {
          S.passed++;
          S.c[i] = colOf(S.ph);
          S.lastPass = t;
          born.push([x, y + dn * 2 * BR, -S.vx[i] + (rnd() - 0.5) * 60, S.vy[i]]);
          S.vx[i] += (rnd() - 0.5) * 60;
          ev.push([t, "split", S.ph, S.passed, S.need]);
        }
        S.side[i] = sd;
      }
      S.x[i] = x;
      S.y[i] = y;
    }
    for (const b of born) {
      const j = add(b[0] + (rnd() - 0.5) * 2 * BR, b[1], b[2], b[3], colOf(S.ph));
      if (j >= 0) S.side[j] = dn;
    }
    const stalled = counting && S.passed > 0 && t - Math.max(S.lastPass, S.phT) > 0.6; // the bottom is full: flip anyway
    if (counting && ((S.passed >= S.need && t - S.lastPass > 0.05) || stalled)) {
      if (S.ph >= NPH - 1) {
        if (S.finalT < 0) {
          S.finalT = t;
          ev.push([t, "final"]);
        }
      } else flip(t);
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
  return {
    S,
    ev,
    stepFrame,
    snapshot,
    restore,
    neckOf,
    down,
    colOf,
    segs,
    EX,
    EY,
    CX,
    CY,
    R,
    BR,
    WT,
    FLIP,
    NPH,
    TB,
    FPS,
  };
}
if (typeof module !== "undefined") module.exports = { createArena };
