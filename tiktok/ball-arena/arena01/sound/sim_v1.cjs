// Ball arena: a deterministic 2D ball simulation. Shared by the composition (drawing) and by
// sound/events.js (Node, writes the sound cue list), so picture and sound come from the same run.
// Everything is seeded and stepped at a fixed rate: frame f always looks the same.
function createArena() {
  const CX = 540,
    CY = 960,
    R = 435,
    BR = 8.5;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const RING = 96,
    ROD = 7,
    AR = 120,
    ASPAN = 0.95,
    ATH = 7;
  const VMIN = 175,
    VMAX = 720,
    G = 620;
  const TB = 29.0; // the arena breaks open
  const PRE = 0.45,
    EMIT = 0.6; // feeder pull time, emission time
  // [time, count] - every wave spawns a new colour
  const WAVES = [
    [0.9, 2],
    [3.1, 4],
    [5.2, 8],
    [7.2, 14],
    [9.1, 22],
    [11.0, 34],
    [12.8, 52],
    [14.6, 78],
    [16.3, 110],
    [18.0, 150],
    [19.6, 200],
    [21.2, 260],
    [22.8, 330],
    [24.4, 420],
  ];
  const MAXN = 2200;

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261221 >>> 0,
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    wi: 0,
    feeder: -1,
    fx: 0,
    fy: 0,
    emitN: 0,
    emitDone: 0,
    emitT0: -9,
    emitCol: 0,
    lastFeed: -9,
    broken: 0,
  };
  const ev = []; // sound cues: [t, kind, strength]
  const rnd = () => {
    S.rng = (S.rng + 0x6d2b79f5) >>> 0;
    let z = S.rng;
    z = Math.imul(z ^ (z >>> 15), z | 1);
    z ^= z + Math.imul(z ^ (z >>> 7), z | 61);
    return ((z ^ (z >>> 14)) >>> 0) / 4294967296;
  };
  const add = (x, y, vx, vy, c) => {
    if (S.n >= MAXN) return;
    const i = S.n++;
    S.x[i] = x;
    S.y[i] = y;
    S.vx[i] = vx;
    S.vy[i] = vy;
    S.c[i] = c;
    S.a[i] = 1;
    S.born[i] = S.t;
  };
  add(CX - 40, CY - 260, 235, 150, 0);

  const arcX = (side, t) => CX + side * (250 - 62 * Math.sin((2 * Math.PI * t) / 2.8)); // side -1 left, +1 right
  const arcV = (side, t) =>
    side * (((-62 * 2 * Math.PI) / 2.8) * Math.cos((2 * Math.PI * t) / 2.8));
  // the arc is part of a circle centred toward the arena centre, bulging outward: "(" on the left, ")" on the right
  const arcCentre = (side, t) => arcX(side, t) - side * AR;

  // spatial grid
  const CELL = 2 * BR,
    GW = Math.ceil(1080 / CELL) + 2,
    GH = Math.ceil(1920 / CELL) + 2;
  const head = new Int32Array(GW * GH),
    next = new Int32Array(MAXN);

  function hitWall(i, vn) {
    if (vn > 120) ev.push([S.t, "wall", vn]);
  }

  function step() {
    S.k++;
    S.t = S.k * DT;
    const t = S.t;
    // ---- waves: pull one ball into the core, then pour out a new colour
    if (S.wi < WAVES.length) {
      const tw = WAVES[S.wi][0];
      if (S.feeder < 0 && t >= tw - PRE) {
        let best = -1,
          bd = 1e18;
        for (let i = 0; i < S.n; i++)
          if (S.a[i]) {
            const d = (S.x[i] - CX) ** 2 + (S.y[i] - CY) ** 2;
            if (d < bd) {
              bd = d;
              best = i;
            }
          }
        S.feeder = best;
        if (best >= 0) {
          S.fx = S.x[best];
          S.fy = S.y[best];
        }
      }
      if (S.feeder >= 0 && t < tw) {
        const u = Math.min(1, (t - (tw - PRE)) / PRE),
          e = u * u * (3 - 2 * u),
          i = S.feeder;
        S.x[i] = S.fx + (CX - S.fx) * e;
        S.y[i] = S.fy + (CY - S.fy) * e;
        S.vx[i] = 0;
        S.vy[i] = 0;
      }
      if (t >= tw) {
        if (S.feeder >= 0) S.a[S.feeder] = 0;
        S.feeder = -1;
        S.lastFeed = tw;
        S.emitN = WAVES[S.wi][1];
        S.emitDone = 0;
        S.emitT0 = tw;
        S.emitCol = S.wi + 1;
        S.wi++;
        ev.push([tw, "feed", S.wi]);
      }
    }
    // ---- emission from the top and bottom outlets of the core
    if (S.emitDone < S.emitN) {
      const target = Math.floor(S.emitN * Math.min(1, (t - S.emitT0) / EMIT + 1e-9));
      while (S.emitDone < target) {
        const top = S.emitDone % 2 === 0,
          dir = top ? -1 : 1;
        const a = (rnd() - 0.5) * 1.9,
          sp = 300 + 220 * rnd();
        add(
          CX + Math.sin(a) * (RING + BR + 2),
          CY + dir * Math.cos(a) * (RING + BR + 2),
          Math.sin(a) * sp,
          dir * Math.cos(a) * sp,
          S.emitCol,
        );
        S.emitDone++;
        if (S.emitDone % 6 === 1) ev.push([t, "emit", S.emitCol]);
      }
    }
    if (!S.broken && t >= TB) {
      S.broken = 1;
      ev.push([TB, "break", 1]);
      for (let i = 0; i < S.n; i++)
        if (S.a[i]) {
          const dx = S.x[i] - CX,
            dy = S.y[i] - CY,
            d = Math.hypot(dx, dy) + 1e-6;
          S.vx[i] += (dx / d) * (150 + 0.35 * d);
          S.vy[i] += (dy / d) * (150 + 0.35 * d) - 160;
        }
    }
    // ---- move
    for (let i = 0; i < S.n; i++) {
      if (!S.a[i] || i === S.feeder) continue;
      if (S.broken) S.vy[i] += G * DT * Math.min(1, (t - TB) / 1.2);
      else {
        const s = Math.hypot(S.vx[i], S.vy[i]);
        if (s < VMIN) {
          const k = s < 1 ? 0 : 1 + (0.03 * (VMIN - s)) / VMIN;
          if (s < 1) {
            S.vx[i] = VMIN * 0.7;
          } else {
            S.vx[i] *= k;
            S.vy[i] *= k;
          }
        } else if (s > VMAX) {
          S.vx[i] *= VMAX / s;
          S.vy[i] *= VMAX / s;
        }
      }
      S.x[i] += S.vx[i] * DT;
      S.y[i] += S.vy[i] * DT;
    }
    // ---- ball against ball (grid)
    head.fill(-1);
    for (let i = 0; i < S.n; i++) {
      if (!S.a[i]) continue;
      const gx = Math.floor(S.x[i] / CELL) + 1,
        gy = Math.floor(S.y[i] / CELL) + 1;
      if (gx < 0 || gy < 0 || gx >= GW || gy >= GH) continue;
      const h = gy * GW + gx;
      next[i] = head[h];
      head[h] = i;
    }
    let pairHits = 0,
      pairMax = 0;
    const D2 = 2 * BR * (2 * BR);
    for (let i = 0; i < S.n; i++) {
      if (!S.a[i]) continue;
      const gx = Math.floor(S.x[i] / CELL) + 1,
        gy = Math.floor(S.y[i] / CELL) + 1;
      for (let oy = -1; oy <= 1; oy++)
        for (let ox = -1; ox <= 1; ox++) {
          const qx = gx + ox,
            qy = gy + oy;
          if (qx < 0 || qy < 0 || qx >= GW || qy >= GH) continue;
          for (let j = head[qy * GW + qx]; j >= 0; j = next[j]) {
            if (j <= i) continue;
            const dx = S.x[j] - S.x[i],
              dy = S.y[j] - S.y[i],
              d2 = dx * dx + dy * dy;
            if (d2 >= D2 || d2 < 1e-9) continue;
            const d = Math.sqrt(d2),
              nx = dx / d,
              ny = dy / d,
              ov = (2 * BR - d) * 0.5;
            const fi = i === S.feeder ? 0 : 1,
              fj = j === S.feeder ? 0 : 1,
              fs = fi + fj || 1;
            S.x[i] -= (nx * ov * 2 * fi) / fs;
            S.y[i] -= (ny * ov * 2 * fi) / fs;
            S.x[j] += (nx * ov * 2 * fj) / fs;
            S.y[j] += (ny * ov * 2 * fj) / fs;
            const rv = (S.vx[j] - S.vx[i]) * nx + (S.vy[j] - S.vy[i]) * ny;
            if (rv < 0) {
              const imp = -0.95 * rv;
              S.vx[i] -= nx * imp * fi;
              S.vy[i] -= ny * imp * fi;
              S.vx[j] += nx * imp * fj;
              S.vy[j] += ny * imp * fj;
              if (-rv > 140) {
                pairHits++;
                pairMax = Math.max(pairMax, -rv);
              }
            }
          }
        }
    }
    if (pairHits) ev.push([t, "pair", pairMax, pairHits]);
    // ---- machine and wall
    for (let i = 0; i < S.n; i++) {
      if (!S.a[i] || i === S.feeder) continue;
      let x = S.x[i],
        y = S.y[i];
      const solid = !S.broken || t < TB + 0.12;
      // core ring
      if (solid) {
        const dx = x - CX,
          dy = y - CY,
          d = Math.hypot(dx, dy) + 1e-9,
          m = RING + BR;
        if (d < m) {
          const nx = dx / d,
            ny = dy / d,
            vn = S.vx[i] * nx + S.vy[i] * ny;
          x = CX + nx * m;
          y = CY + ny * m;
          if (vn < 0) {
            S.vx[i] -= 2 * vn * nx;
            S.vy[i] -= 2 * vn * ny;
            if (-vn > 150) ev.push([t, "core", -vn]);
          }
        }
      }
      // the rod (horizontal, inside the arena; stays after the break)
      if (solid && Math.abs(x - CX) < R + 10) {
        const dy = y - CY,
          m = ROD + BR;
        if (Math.abs(dy) < m) {
          const sg = dy >= 0 ? 1 : -1;
          y = CY + sg * m;
          if (S.vy[i] * sg < 0) {
            if (Math.abs(S.vy[i]) > 150) ev.push([t, "rod", Math.abs(S.vy[i])]);
            S.vy[i] = -S.vy[i] * (S.broken ? 0.35 : 1);
          }
        }
      }
      // the two moving brackets
      for (const side of solid ? [-1, 1] : []) {
        const ac = arcCentre(side, t),
          dx = x - ac,
          dy = y - CY,
          d = Math.hypot(dx, dy) + 1e-9;
        const ang = Math.atan2(dy, dx),
          mid = side < 0 ? Math.PI : 0;
        let da = ang - mid;
        da = Math.atan2(Math.sin(da), Math.cos(da));
        if (Math.abs(da) <= ASPAN && Math.abs(d - AR) < BR + ATH) {
          const sg = d >= AR ? 1 : -1,
            nx = (sg * dx) / d,
            ny = (sg * dy) / d,
            av = arcV(side, t);
          x = ac + (dx / d) * (AR + sg * (BR + ATH));
          y = CY + (dy / d) * (AR + sg * (BR + ATH));
          const rvx = S.vx[i] - av,
            rvn = rvx * nx + S.vy[i] * ny;
          if (rvn < 0) {
            S.vx[i] -= 2 * rvn * nx;
            S.vy[i] -= 2 * rvn * ny;
            if (-rvn > 150) ev.push([t, "arm", -rvn]);
          }
        } else {
          for (const e of [-ASPAN, ASPAN]) {
            const px = ac + Math.cos(mid + e) * AR,
              py = CY + Math.sin(mid + e) * AR,
              ex = x - px,
              ey = y - py,
              ed = Math.hypot(ex, ey) + 1e-9;
            if (ed < BR + ATH) {
              const nx = ex / ed,
                ny = ey / ed,
                vn = S.vx[i] * nx + S.vy[i] * ny;
              x = px + nx * (BR + ATH);
              y = py + ny * (BR + ATH);
              if (vn < 0) {
                S.vx[i] -= 2 * vn * nx;
                S.vy[i] -= 2 * vn * ny;
              }
            }
          }
        }
      }
      // arena wall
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
          if (vn > 0) {
            S.vx[i] -= 2 * vn * nx;
            S.vy[i] -= 2 * vn * ny;
            hitWall(i, vn);
          }
        }
      } else if (y > 2050 || x < -60 || x > 1140 || y < -400) {
        S.a[i] = 0;
      }
      S.x[i] = x;
      S.y[i] = y;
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
    CX,
    CY,
    R,
    BR,
    RING,
    ROD,
    AR,
    ASPAN,
    TB,
    WAVES,
    FPS,
    arcCentre,
  };
}
if (typeof module !== "undefined") module.exports = { createArena };
