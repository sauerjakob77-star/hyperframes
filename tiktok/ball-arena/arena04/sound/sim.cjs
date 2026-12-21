// Split Orbit 04 "Orbit Gates": a deterministic 2D ball simulation, shared by the composition (drawing)
// and sound/events.cjs (Node, writes the sound cue list).
// Three rings with one gap each turn against each other around a core. A ball that slips through all
// three gaps into the core makes it burst, and a bigger wave in a new colour shoots in from six ports on
// the rim. The fuller the arena, the sooner the next ball gets through. In the end only a gold ball can
// set off the core, and that burst breaks the arena.
function createArena(opts) {
  opts = opts || {};
  const CX = 540,
    CY = 960,
    R = 435,
    BR = 8.5;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const RC = 52,
    WT = 6; // core radius, ring half-thickness
  const RINGS = [
    // radius, gap half-angle, turn speed, start angle
    { r: 330, gap: 0.3, w: 0.85, a0: -Math.PI / 2 },
    { r: 228, gap: 0.36, w: -1.25, a0: Math.PI / 2 + 0.4 },
    { r: 132, gap: 0.5, w: 1.75, a0: -Math.PI / 2 - 0.9 },
  ];
  const NP = 6; // ports on the rim
  const WAVES = [5, 8, 12, 18, 28, 40, 56, 76, 100, 130, 166, 208, 256, 330, 0];
  const FULL = opts.FULL || 2500; // 100 %: the arena is packed
  const TB = opts.TB || 1e9;
  const VMIN = 140,
    VMAX = 650,
    G = 620,
    GC = 450;
  const MAXN = 2800;
  const PA = [];
  for (let k = 0; k < NP; k++) PA.push(-Math.PI / 2 + (k * Math.PI * 2) / NP);
  const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
  // the gaps start wide and close in wave by wave
  const gapOf = (k) => RINGS[k].gap + (1.05 - RINGS[k].gap) * Math.pow(0.85, Math.max(0, S.wi));
  // a bounce off a curved wall scatters a little, so balls do not orbit forever at one radius
  const scatter = (i, amt) => {
    const a = (rnd() - 0.5) * amt,
      c = Math.cos(a),
      sn = Math.sin(a),
      vx = S.vx[i],
      vy = S.vy[i];
    S.vx[i] = vx * c - vy * sn;
    S.vy[i] = vx * sn + vy * c;
  };

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261224 >>> 0,
    ang: new Float64Array(RINGS.map((q) => q.a0)),
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    die: new Float64Array(MAXN),
    lay: new Int8Array(MAXN),
    wi: -1,
    queue: 0,
    qper: 0,
    lastBoom: -9,
    lastSpawn: -9,
    nextSpawn: 0.15,
    broken: 0,
    finalT: -1,
    passT: new Float64Array(3).fill(-9),
  };
  const ev = [];
  const rnd = () => {
    S.rng = (S.rng + 0x6d2b79f5) >>> 0;
    let z = S.rng;
    z = Math.imul(z ^ (z >>> 15), z | 1);
    z ^= z + Math.imul(z ^ (z >>> 7), z | 61);
    return ((z ^ (z >>> 14)) >>> 0) / 4294967296;
  };
  const layer = (r) => (r > RINGS[0].r ? 0 : r > RINGS[1].r ? 1 : r > RINGS[2].r ? 2 : 3);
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
    S.lay[i] = layer(Math.hypot(x - CX, y - CY));
    return i;
  };
  const HOLD = (w) => 0.35 + 0.05 * w; // the core stays shut this long after a burst
  const finalWave = () => S.wi === WAVES.length - 1;
  const coreOpen = (t) =>
    !finalWave() && t - S.lastBoom > HOLD(Math.max(0, S.wi)) && S.queue === 0 && S.nextSpawn === 0;
  const aliveCount = () => {
    let c = 0;
    for (let i = 0; i < S.n; i++) if (S.a[i] === 1) c++;
    return c;
  };

  function spawn(t) {
    S.wi++;
    // the gold wave tops the arena up to exactly 100 %
    const m = finalWave() ? Math.max(0, FULL - aliveCount()) : WAVES[S.wi];
    S.queue = m;
    S.qper = finalWave() ? Math.max(1, Math.ceil(m / 240)) : Math.max(1, Math.ceil(m / NP / 36));
    S.lastSpawn = t;
    ev.push([t, "spawn", S.wi, m]);
  }
  function emit() {
    if (finalWave()) {
      // the gold wells up out of the core and fills the rings from the inside
      for (let q = 0; q < S.qper && S.queue > 0; q++) {
        const a = rnd() * Math.PI * 2,
          rr = RC + BR + 1 + rnd() * 4,
          sp = 220 + 160 * rnd();
        if (
          add(
            CX + Math.cos(a) * rr,
            CY + Math.sin(a) * rr,
            Math.cos(a) * sp,
            Math.sin(a) * sp,
            S.wi,
          ) >= 0
        )
          S.queue--;
        else S.queue = 0;
      }
      return;
    }
    // the wave streams in through the ports, aimed roughly at the middle
    for (let p = 0; p < NP && S.queue > 0; p++)
      for (let q = 0; q < S.qper && S.queue > 0; q++) {
        const a = PA[p],
          u = (rnd() - 0.5) * 2,
          ta = a + (u * 18) / R,
          rr = R - BR - 2 - rnd() * 6;
        const sp = 320 + 140 * rnd(),
          dir = a + Math.PI + u * 0.3;
        if (
          add(
            CX + Math.cos(ta) * rr,
            CY + Math.sin(ta) * rr,
            Math.cos(dir) * sp,
            Math.sin(dir) * sp,
            S.wi,
          ) >= 0
        )
          S.queue--;
        else S.queue = 0;
      }
  }
  function boom(t, i) {
    S.lastBoom = t;
    S.a[i] = 3;
    S.die[i] = t;
    ev.push([t, "boom", S.wi, S.c[i]]);
    // the burst shoves everything inside the inner ring back out
    for (let j = 0; j < S.n; j++)
      if (S.a[j] === 1) {
        const dx = S.x[j] - CX,
          dy = S.y[j] - CY,
          d = Math.hypot(dx, dy) + 1e-6;
        if (d < RINGS[2].r) {
          S.vx[j] += (dx / d) * 260;
          S.vy[j] += (dy / d) * 260;
        }
      }
    S.nextSpawn = t + 0.1;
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
    const spd = 1 + 0.012 * Math.min(t, 30);
    if (!S.broken) for (let k = 0; k < 3; k++) S.ang[k] += RINGS[k].w * spd * DT;
    if (!S.broken && S.nextSpawn > 0 && t >= S.nextSpawn) {
      S.nextSpawn = 0;
      spawn(t);
    }
    if (S.queue > 0 && !S.broken && true) {
      emit();
      if (finalWave() && S.queue === 0 && S.finalT < 0) {
        S.finalT = t;
        ev.push([t, "final"]);
      }
    }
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
      const st = S.a[i];
      if (!st) continue;
      if (st === 3) {
        const u = t - S.die[i];
        S.x[i] += (CX - S.x[i]) * Math.min(1, 14 * DT);
        S.y[i] += (CY - S.y[i]) * Math.min(1, 14 * DT);
        if (u > 0.2) S.a[i] = 0;
        continue;
      }
      if (S.broken) S.vy[i] += G * DT * Math.min(1, (t - TB) / 1.2);
      else {
        {
          const dx = CX - S.x[i],
            dy = CY - S.y[i],
            d = Math.hypot(dx, dy) + 1e-6;
          S.vx[i] += (dx / d) * GC * DT;
          S.vy[i] += (dy / d) * GC * DT;
        } // the core pulls
        const s = Math.hypot(S.vx[i], S.vy[i]);
        if (s < VMIN) {
          if (s < 1) S.vx[i] = VMIN * 0.7;
          else {
            const q = 1 + (0.03 * (VMIN - s)) / VMIN;
            S.vx[i] *= q;
            S.vy[i] *= q;
          }
        } else if (s > VMAX) {
          S.vx[i] *= VMAX / s;
          S.vy[i] *= VMAX / s;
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
    // rings, core and wall
    const solid = !S.broken || t < TB + 0.12;
    let open = coreOpen(t);
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i],
        dx = x - CX,
        dy = y - CY,
        r = Math.hypot(dx, dy) + 1e-9;
      if (!S.broken && r < RC + BR) {
        if (open) {
          boom(t, i);
          open = false;
          continue;
        }
        const ux = dx / r,
          uy = dy / r;
        x = CX + ux * (RC + BR);
        y = CY + uy * (RC + BR);
        const vn = S.vx[i] * ux + S.vy[i] * uy;
        if (vn < 0) {
          S.vx[i] -= 2 * vn * ux;
          S.vy[i] -= 2 * vn * uy;
        }
        dx = x - CX;
        dy = y - CY;
        r = RC + BR;
      }
      if (solid)
        for (let k = 0; k < 3; k++) {
          const Rk = RINGS[k].r;
          if (Math.abs(r - Rk) > BR + WT + 2) continue;
          const ga = S.ang[k],
            da = wrap(Math.atan2(dy, dx) - ga),
            gh = gapOf(k);
          if (Math.abs(da) > gh) {
            // solid part of the ring: push off radially
            if (Math.abs(r - Rk) < BR + WT) {
              const sg = r > Rk ? 1 : -1,
                ux = dx / r,
                uy = dy / r,
                nr = Rk + sg * (BR + WT);
              x = CX + ux * nr;
              y = CY + uy * nr;
              const vn = (S.vx[i] * ux + S.vy[i] * uy) * sg;
              if (vn < 0) {
                S.vx[i] -= 2 * vn * ux * sg;
                S.vy[i] -= 2 * vn * uy * sg;
                scatter(i, 0.7);
                if (-vn > 150) ev.push([t, "ring", -vn, k]);
              }
              dx = x - CX;
              dy = y - CY;
              r = nr;
            }
          } else {
            // inside the gap: only the two ends can be hit
            for (const s of [-1, 1]) {
              const ea = ga + s * gh,
                ex = CX + Math.cos(ea) * Rk,
                ey = CY + Math.sin(ea) * Rk;
              const qx = x - ex,
                qy = y - ey,
                d = Math.hypot(qx, qy) + 1e-9;
              if (d < BR + WT) {
                const nx = qx / d,
                  ny = qy / d,
                  ww = RINGS[k].w * spd,
                  evx = -Math.sin(ea) * Rk * ww,
                  evy = Math.cos(ea) * Rk * ww;
                x = ex + nx * (BR + WT);
                y = ey + ny * (BR + WT);
                const vr = (S.vx[i] - evx) * nx + (S.vy[i] - evy) * ny;
                if (vr < 0) {
                  S.vx[i] -= 2 * vr * nx;
                  S.vy[i] -= 2 * vr * ny;
                  if (-vr > 150) ev.push([t, "ring", -vr, k]);
                }
                dx = x - CX;
                dy = y - CY;
                r = Math.hypot(dx, dy) + 1e-9;
              }
            }
          }
        }
      // a ball that just slipped inward through a gap
      if (!S.broken) {
        const L = layer(r);
        if (L > S.lay[i] && L <= 3 && L >= 1) {
          const k = L - 1;
          if (t - S.passT[k] > 0.04) ev.push([t, "pass", k, S.c[i]]);
          S.passT[k] = t;
        }
        S.lay[i] = L;
      }
      if (!S.broken) {
        dx = x - CX;
        dy = y - CY;
        const d = Math.hypot(dx, dy) + 1e-9,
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
            scatter(i, 0.7);
            if (vn > 120) ev.push([t, "wall", vn]);
          }
        }
      } else if (y > 2050 || x < -60 || x > 1140 || y < -400) S.a[i] = 0;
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
    coreOpen,
    gapOf,
    CX,
    CY,
    R,
    BR,
    RC,
    WT,
    RINGS,
    PA,
    NP,
    TB,
    FPS,
    WAVES,
    FULL,
  };
}
if (typeof module !== "undefined") module.exports = { createArena };
