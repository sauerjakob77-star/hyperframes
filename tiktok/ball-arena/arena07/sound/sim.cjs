// Split Orbit 07 "The Scale": a deterministic 2D ball simulation, shared by the composition (drawing)
// and sound/events.cjs (Node, writes the sound cue list).
// A big scale stands in the arena: one beam with a bin on each end and a pointed roof over the pivot.
// White balls drop from a nozzle at the top; each one splits in two on its first touch and rolls into the
// left or the right bin. The scale tips towards the heavier side, back and forth, round after round. The
// gold round tops the arena up to 100 %, the heavier side slams down and the arena breaks.
// Coordinates: origin at the arena centre, y down. The beam turns about the pivot P = (0, PY).
function createArena(opts) {
  opts = opts || {};
  const CX = 540,
    CY = 960,
    R = 435,
    BR = 7;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const WT = 6,
    G = 1000,
    VMAX = 950,
    PY = 20;
  const TMAX = 0.2; // largest tilt while it plays
  // the beam's solid parts in its own frame (x along the beam, y down): bins, inner walls, roof
  const XI = 92,
    XO = 340,
    YF = 170,
    YT = -240,
    YI = -60,
    YA = -175;
  const SEGS = [
    [-XO, YF, -XI, YF],
    [XI, YF, XO, YF], // bin floors
    [-XO, YF, -XO, YT],
    [XO, YF, XO, YT], // outer walls
    [-XI, YF, -XI, YI],
    [XI, YF, XI, YI], // inner walls
    [-XI, YI, 0, YA],
    [0, YA, XI, YI], // the roof over the pivot
  ];
  const ROOF = [6, 7];
  // rounds: white balls dropped per round (each splits in two), when the round starts, how much of it
  // should land left; the gold round is last and tops the arena up to FULL
  const DROPS = [1, 2, 4, 8, 16, 32, 64, 128, 300, 0];
  const STARTS = [0.4, 2.7, 4.8, 6.8, 8.7, 10.6, 12.6, 14.8, 17.4, 20.4];
  const LEFT = [1, 0, 0.8, 0.2, 0.72, 0.3, 0.62, 0.38, 0.55, 0.68];
  const NR = DROPS.length;
  const FULL = opts.FULL || 1900;
  const TB = opts.TB || 1e9;
  const MAXN = 2200;
  const colOf = (w) => (w >= NR - 1 ? 14 : w + 1);
  const NZY = -R + 46; // nozzle height

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261227 >>> 0,
    th: 0,
    om: 0,
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    a: new Uint8Array(MAXN),
    fr: new Uint8Array(MAXN),
    hit: new Uint8Array(MAXN),
    inb: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    wi: -1,
    queue: 0,
    qacc: 0,
    qrate: 0,
    nz: 0,
    nzT: 0,
    mL: 0,
    mR: 0,
    lastSplit: -9,
    broken: 0,
    finalT: -1,
    slam: 0,
    wL: 0,
    wR: 0,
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
    S.fr[i] = 0;
    S.hit[i] = 0;
    S.inb[i] = 0;
    S.born[i] = S.t;
    return i;
  };
  const aliveCount = () => {
    let c = 0;
    for (let i = 0; i < S.n; i++) if (S.a[i] === 1) c++;
    return c;
  };
  // world <-> beam frame
  const toLocal = (x, y) => {
    const c = Math.cos(S.th),
      s = Math.sin(S.th),
      dx = x,
      dy = y - PY;
    return [dx * c + dy * s, -dx * s + dy * c];
  };
  const toWorld = (u, v) => {
    const c = Math.cos(S.th),
      s = Math.sin(S.th);
    return [u * c - v * s, PY + u * s + v * c];
  };

  function startRound(t) {
    S.wi++;
    const w = S.wi,
      last = w === NR - 1;
    const m = last ? Math.max(0, Math.ceil((FULL - aliveCount()) / 2)) : DROPS[w];
    S.queue = m;
    S.qacc = 0;
    S.qrate = m <= 1 ? 1e9 : m / Math.min(last ? 2.2 : 1.6, 0.12 + m / 110);
    S.nzT = 120 * (1 - 2 * LEFT[w]); // the nozzle swings to its aim for this round
    ev.push([t, "round", w, m * 2]);
  }
  function drop(t) {
    const x = S.nz + (rnd() - 0.5) * 120,
      i = add(x, NZY, (rnd() - 0.5) * 30, 260 + 60 * rnd(), 0);
    if (i >= 0) {
      S.fr[i] = 1;
      ev.push([t, "drop", x]);
    }
  }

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
    // rounds and the nozzle
    if (!S.broken && S.wi < NR - 1 && t >= STARTS[S.wi + 1]) startRound(t);
    S.nz += (S.nzT - S.nz) * Math.min(1, 3.5 * DT);
    if (S.queue > 0 && !S.broken && Math.abs(S.nz - S.nzT) < 40) {
      S.qacc += S.qrate * DT;
      while (S.qacc >= 1 && S.queue > 0) {
        S.qacc -= 1;
        S.queue--;
        drop(t);
      }
      if (S.queue === 0 && S.wi === NR - 1 && S.finalT < 0) {
        S.finalT = t;
        ev.push([t, "final"]);
      }
    }
    // the scale: tips towards the heavier bin; at the break the heavier side slams down
    let mL = 0,
      mR = 0;
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1 || S.fr[i]) continue;
      const [u, v] = toLocal(S.x[i], S.y[i]);
      if (v > YT - 60 && v < YF + 20) {
        if (u < -XI) mL++;
        else if (u > XI) mR++;
      }
    }
    S.mL = mL;
    S.mR = mR;
    let thT = TMAX * Math.tanh((mR - mL) / (0.07 * (mL + mR) + 5)),
      K = 16,
      C = 3.2;
    if (S.broken) {
      thT = (S.slam || 1) * 0.62;
      K = 140;
      C = 9;
    }
    const om0 = S.om;
    S.om += (K * (thT - S.th) - C * S.om) * DT;
    S.th += S.om * DT;
    if (!S.broken && Math.abs(S.om) > 0.12 && Math.abs(om0) <= 0.12) ev.push([t, "tip", S.om]);
    if (!S.broken && t >= TB) {
      S.broken = 1;
      S.slam = mR >= mL ? 1 : -1;
      S.wL = mL;
      S.wR = mR;
      ev.push([TB, "break", S.slam]);
    }
    // the bins give way: everything bursts out
    if (S.broken === 1 && t >= TB + 0.45) {
      S.broken = 2;
      for (let i = 0; i < S.n; i++)
        if (S.a[i] === 1) {
          const d = Math.hypot(S.x[i], S.y[i]) + 1e-6;
          S.vx[i] += (S.x[i] / d) * (160 + 0.4 * d);
          S.vy[i] += (S.y[i] / d) * (160 + 0.4 * d) - 260;
        }
    }
    // motion
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      S.vy[i] += G * DT;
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
    // ball against ball, two passes so the piles hold up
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
              if (S.fr[i]) S.hit[i] = 1;
              if (S.fr[j]) S.hit[j] = 1;
            }
          }
      }
    }
    if (pairHits) ev.push([t, "pair", pairMax, pairHits]);
    // the scale's walls (they move with the beam), the stand, the round wall
    const solid = !S.broken || t < TB + 0.45;
    const born = [];
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (solid) {
        let [u, v] = toLocal(x, y);
        // the beam's own velocity at this point
        const wx = -S.om * (y - PY),
          wy = S.om * x;
        const c = Math.cos(S.th),
          sn = Math.sin(S.th);
        let lvx = (S.vx[i] - wx) * c + (S.vy[i] - wy) * sn,
          lvy = -(S.vx[i] - wx) * sn + (S.vy[i] - wy) * c,
          moved = false;
        for (let q = 0; q < SEGS.length; q++) {
          const sg = SEGS[q],
            ex = sg[2] - sg[0],
            ey = sg[3] - sg[1],
            ll = ex * ex + ey * ey;
          const k = Math.max(0, Math.min(1, ((u - sg[0]) * ex + (v - sg[1]) * ey) / ll));
          const px = sg[0] + ex * k,
            py = sg[1] + ey * k,
            qx = u - px,
            qy = v - py,
            d = Math.hypot(qx, qy) + 1e-9;
          if (d < BR + WT) {
            const nx = qx / d,
              ny = qy / d;
            u = px + nx * (BR + WT);
            v = py + ny * (BR + WT);
            moved = true;
            const vn = lvx * nx + lvy * ny;
            if (vn < 0) {
              lvx -= 1.3 * vn * nx;
              lvy -= 1.3 * vn * ny;
              lvx *= 0.995;
              lvy *= 0.995;
              if (-vn > 240) ev.push([t, q < 6 ? "bin" : "roof", -vn, u < 0 ? -1 : 1]);
            }
            if (S.fr[i]) S.hit[i] = ROOF.includes(q) ? 2 : 1;
          }
        }
        // the bins are solid containers: a ball inside stays inside until it spills over the top
        const au = Math.abs(u),
          sx = u < 0 ? -1 : 1,
          gap = BR + WT;
        if (S.inb[i] && v < YT - 4) S.inb[i] = 0;
        else if (!S.inb[i] && au > XI + gap - 3 && au < XO - gap + 3 && v > YT && v < YF)
          S.inb[i] = 1;
        if (S.inb[i]) {
          if (au > XO - gap) {
            u = sx * (XO - gap);
            if (lvx * sx > 0) lvx *= -0.3;
            moved = true;
          }
          if (au < XI + gap) {
            u = sx * (XI + gap);
            if (lvx * sx < 0) lvx *= -0.3;
            moved = true;
          }
          if (v > YF - gap) {
            v = YF - gap;
            if (lvy > 0) lvy *= -0.3;
            moved = true;
          }
        }
        // nothing gets into the column under the roof
        if (au < XI + gap && v > YI && v < YF + gap && !S.inb[i]) {
          const roofV = YI - ((XI - Math.min(XI, au)) / XI) * (YI - YA);
          if (v < YI + 30 && au < XI) {
            v = roofV - gap;
          } else {
            u = sx * (XI + gap);
          }
          moved = true;
        }
        if (moved) {
          [x, y] = toWorld(u, v);
          const wx2 = -S.om * (y - PY),
            wy2 = S.om * x;
          S.vx[i] = lvx * c - lvy * sn + wx2;
          S.vy[i] = lvx * sn + lvy * c + wy2;
        }
        // the stand under the pivot
        if (y > PY + 30 && Math.abs(x) < 14 + BR) {
          const sx = x >= 0 ? 1 : -1;
          x = sx * (14 + BR);
          if (S.vx[i] * sx < 0) S.vx[i] *= -0.4;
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
            S.vx[i] -= 1.35 * vn * nx;
            S.vy[i] -= 1.35 * vn * ny;
            if (vn > 240) ev.push([t, "wall", vn]);
          }
        }
      } else if (CY + y > 2050 || Math.abs(x) > 700 || CY + y < -400) S.a[i] = 0;
      S.x[i] = x;
      S.y[i] = y;
      // a white ball splits in two on its first touch: both halves keep rolling the way it was going
      if (S.fr[i] && S.hit[i] && !S.broken) {
        const col = colOf(S.wi),
          sp = Math.hypot(S.vx[i], S.vy[i]),
          a0 = Math.atan2(S.vy[i], S.vx[i]);
        S.fr[i] = 0;
        S.c[i] = col;
        S.lastSplit = t;
        const a1 = a0 + 0.35 + 0.2 * rnd(),
          a2 = a0 - 0.35 - 0.2 * rnd();
        S.vx[i] = Math.cos(a1) * sp * 0.5;
        S.vy[i] = Math.sin(a1) * sp * 0.5;
        born.push([
          x - Math.sin(a0) * 2 * BR,
          y + Math.cos(a0) * 2 * BR,
          Math.cos(a2) * sp * 0.5,
          Math.sin(a2) * sp * 0.5,
          col,
        ]);
        ev.push([t, "split", S.wi, x < 0 ? -1 : 1]);
      }
    }
    for (const b of born) add(b[0], b[1], b[2], b[3], b[4]);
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
    toWorld,
    colOf,
    SEGS,
    CX,
    CY,
    R,
    BR,
    WT,
    PY,
    XI,
    XO,
    YF,
    YT,
    YI,
    YA,
    NZY,
    NR,
    TB,
    FPS,
    FULL,
  };
}
if (typeof module !== "undefined") module.exports = { createArena };
