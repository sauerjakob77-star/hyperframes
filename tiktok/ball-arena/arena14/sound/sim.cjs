// Split Orbit 14 "Piston Wave": a deterministic 2D ball simulation, shared by the composition
// (drawing) and sound/events.cjs (writes the sound cue list).
// A tall box whose floor is 10 pistons pumping one after another like a wave. A ball that a rising
// piston pushes splits in two (next colour) and both halves are thrown up. Packed (100 %) → it bursts.
// Coordinates: origin at the box centre, y down.
function createArena(opts) {
  opts = opts || {};
  const CX = 540,
    CY = 960,
    BR = 7.5;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const NPASS = 8;
  const G = 900,
    VMAX = 1600;
  const HW = 300,
    TOPY = -250,
    FY = 440,
    CEIL = TOPY + 22; // underside of the top rail
  const NP = 10,
    PWD = (2 * HW) / NP,
    HB = 40, // piston height at the bottom of its stroke
    AMP = opts.AMP || 200, // stroke
    PER = opts.PER || 1.8, // seconds per stroke
    W = (2 * Math.PI) / PER,
    PH = opts.PH || 0.55; // phase lag from one piston to the next: the wave runs left to right
  const CD = opts.CD || 1.8;
  const VS = opts.VS || 110; // a piston rising faster than this splits what it pushes
  const KICK0 = opts.KICK0 || 150,
    KICKV = opts.KICKV || 250;
  const FULL = opts.FULL || 3000; // only for the gauge: events.cjs sets it to the count when it is packed
  const PF = 3000; // physics: how full it feels (bounce, damping, stroke)
  const TB = opts.TB || 1e9;
  const MAXN = 4200;
  const GEN = [46, 54, 32, 21, 13, 7, 0, 80, 70];

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261224 >>> 0,
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    gen: new Int8Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    die: new Float64Array(MAXN),
    cool: new Float64Array(MAXN),
    prs: new Float64Array(MAXN),
    pv: new Float64Array(MAXN), // speed of the piston under the ball this step (0: none)
    free: new Int32Array(MAXN),
    nf: 0,
    ph: new Float64Array(NP), // piston tops
    pvv: new Float64Array(NP), // piston top velocities
    amp: 1,
    sq: -1,
    hf0: 0,
    px: new Float64Array(64),
    py: new Float64Array(64),
    pt: new Float64Array(64).fill(-9),
    pc: new Int16Array(64),
    pk: 0,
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
  const add = (x, y, vx, vy, gen) => {
    let i;
    if (S.nf > 0) i = S.free[--S.nf];
    else if (S.n < MAXN) i = S.n++;
    else return -1;
    S.x[i] = x;
    S.y[i] = y;
    S.vx[i] = vx;
    S.vy[i] = vy;
    S.gen[i] = gen;
    S.c[i] = GEN[gen % GEN.length];
    S.nb++;
    S.a[i] = 1;
    S.born[i] = S.t;
    S.cool[i] = S.t - 9;
    return i;
  };
  const fill = () => Math.min(1, S.alive / PF);
  // piston k: phase, top and top velocity at time t
  const phase = (k, t) => W * t - k * PH;
  // the finale: the wave stops, all pistons rise together and press the pile flat against the ceiling
  const SQN = opts.SQN || 2000, VSQ = opts.VSQ || 45, HMAX = opts.HMAX || 330;
  function pistons(t) {
    for (let k = 0; k < NP; k++) {
      const p = phase(k, t);
      let h = HB + AMP * S.amp * (0.5 - 0.5 * Math.cos(p));
      if (S.sq >= 0) {
        const u = Math.min(1, (t - S.sq) / 1.2), b = u * u * (3 - 2 * u);
        const hf = S.hf0;
        h = h * (1 - b) + hf * b;
      }
      const top = FY - h;
      S.pvv[k] = S.k > 0 ? (top - S.ph[k]) / DT : 0;
      S.ph[k] = top;
    }
  }
  pistons(0);
  add(opts.X0 !== undefined ? opts.X0 : -135, CEIL + 20, opts.V0 || 0, 0, 0);
  ev.push([0, "start"]);

  const CELL = 2 * BR,
    OFF = 1000,
    GWd = Math.ceil((2 * OFF) / CELL) + 2,
    GH = Math.ceil((2 * OFF) / CELL) + 2;
  const head = new Int32Array(GWd * GH),
    next = new Int32Array(MAXN);

  function split(i, t, pv) {
    S.cool[i] = t;
    const g2 = S.gen[i] + 1;
    const up = pv - (KICK0 + KICKV * rnd()),
      sd = 50 + 90 * rnd();
    const j = add(S.x[i] + 2, S.y[i] - 3, sd, up, g2);
    if (j < 0) return;
    S.vx[i] = -sd;
    S.vy[i] = pv - (KICK0 + KICKV * rnd());
    S.cool[j] = t + (rnd() - 0.5) * 0.4;
    const q = S.pk++ % 64;
    S.px[q] = S.x[i];
    S.py[q] = S.y[i];
    S.pt[q] = t;
    S.pc[q] = S.c[i];
    ev.push([t, "split", S.nb, g2, Math.floor((S.x[i] + HW) / PWD)]);
  }

  function step() {
    S.k++;
    S.t = S.k * DT;
    const t = S.t;
    const f = fill();
    if (!S.broken) {
      if (S.sq < 0) S.amp = 1 - 0.5 * f;
      if (S.sq >= 0 && t - S.sq > 0.4) S.hf0 = Math.min(HMAX, S.hf0 + (S.finalT < 0 ? VSQ : 25) * DT); // packed: they keep the pressure on
      if (S.sq < 0 && S.alive >= SQN) {
        S.sq = t;
        S.hf0 = HB + AMP * S.amp * 0.5;
        ev.push([t, "squeeze"]);
      }
      // a stroke begins: piston k leaves the bottom
      for (let k = 0; k < NP; k++) {
        const p0 = phase(k, t - DT), p1 = phase(k, t);
        if (Math.floor(p0 / (2 * Math.PI)) !== Math.floor(p1 / (2 * Math.PI)) && p1 > 0) ev.push([t, "stroke", k]);
      }
      pistons(t);
    }
    if (!S.broken && t >= TB) {
      S.broken = 1;
      ev.push([TB, "break", 1]);
      for (let i = 0; i < S.n; i++)
        if (S.a[i] === 1) {
          const dx = S.x[i],
            dy = S.y[i] - 60,
            d = Math.hypot(dx, dy) + 1e-6;
          S.vx[i] += (dx / d) * (160 + 0.6 * d);
          S.vy[i] += (dy / d) * (160 + 0.6 * d) - 250;
        }
    }
    for (let i = 0; i < S.n; i++) if (S.a[i] === 3 && t - S.die[i] > 0.25) { S.a[i] = 0; S.free[S.nf++] = i; }
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      S.vy[i] += G * DT;
      const damp = S.broken ? 0.9995 : 1 - 0.003 * f;
      S.vx[i] *= damp;
      S.vy[i] *= damp;
      const s = Math.hypot(S.vx[i], S.vy[i]);
      if (s > VMAX) {
        S.vx[i] *= VMAX / s;
        S.vy[i] *= VMAX / s;
      }
      S.x[i] += S.vx[i] * DT;
      S.y[i] += S.vy[i] * DT;
      S.prs[i] = 0;
      S.pv[i] = 0;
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
              if (j <= i || S.a[j] !== 1) continue;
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
              if (pass === 0) {
                S.prs[i] += ov;
                S.prs[j] += ov;
              }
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
    // walls, ceiling, the pistons
    const solid = !S.broken;
    const eR = 0.6 - 0.25 * f;
    let nsplit = 0;
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (solid) {
        let imp = 0;
        if (x < -HW + BR) { x = -HW + BR; if (S.vx[i] < 0) { imp = -S.vx[i]; S.vx[i] *= -eR; } }
        if (x > HW - BR) { x = HW - BR; if (S.vx[i] > 0) { imp = S.vx[i]; S.vx[i] *= -eR; } }
        if (y < CEIL + BR) { y = CEIL + BR; if (S.vy[i] < 0) { imp = Math.max(imp, -S.vy[i]); S.vy[i] *= -eR; } }
        // pistons: each one a box from its top down to the floor
        const k0 = Math.max(0, Math.floor((x - BR + HW) / PWD)),
          k1 = Math.min(NP - 1, Math.floor((x + BR + HW) / PWD));
        for (let k = k0; k <= k1; k++) {
          const x0 = -HW + k * PWD, x1 = x0 + PWD, yt = S.ph[k], vt = S.pvv[k];
          let nx = 0, ny = 0, pen = 0;
          if (x >= x0 && x <= x1) {
            if (y + BR > yt) { nx = 0; ny = -1; pen = y + BR - yt; }
          } else {
            const qx = x < x0 ? x0 : x1, qy = Math.max(yt, y);
            const dx = x - qx, dy = y - qy, d = Math.hypot(dx, dy);
            if (d < BR && d > 1e-6) { nx = dx / d; ny = dy / d; pen = BR - d; }
          }
          if (pen <= 0) continue;
          x += nx * pen;
          y += ny * pen;
          const rvn = S.vx[i] * nx + (S.vy[i] - vt * (ny < 0 ? 1 : 0)) * ny;
          if (rvn < 0) {
            S.vx[i] -= (1 + eR) * rvn * nx;
            S.vy[i] -= (1 + eR) * rvn * ny;
            if (-rvn > 220) imp = Math.max(imp, -rvn);
          }
          if (ny < -0.7) S.pv[i] = Math.min(S.pv[i], vt - 1e-3);
        }
        if (imp > 220) ev.push([t, "wall", imp]);
        S.x[i] = x;
        S.y[i] = y;
        // split: pushed by a rising piston, directly or through the pile above it
        let pv = S.pv[i];
        if (pv === 0 && S.prs[i] > 0.35 * BR) {
          const kk = Math.min(NP - 1, Math.max(0, Math.floor((x + HW) / PWD)));
          if (S.pvv[kk] < -(S.sq >= 0 ? 20 : VS * S.amp)) pv = S.pvv[kk];
        }
        if (pv < -(S.sq >= 0 ? 20 : VS * S.amp) && S.prs[i] < 0.9 * BR && S.finalT < 0 && t - S.cool[i] > CD && S.alive + nsplit < MAXN - 200 && nsplit < 4) {
          nsplit++;
          split(i, t, Math.max(pv, -350));
        }
        continue;
      } else if (CY + y > 2050 || Math.abs(x) > 700 || CY + y < -400) S.a[i] = 0;
      S.x[i] = x;
      S.y[i] = y;
    }
    let c = 0;
    for (let i = 0; i < S.n; i++) if (S.a[i] === 1) c++;
    S.alive = c;
    // packed: balls rest against the ceiling all the way across
    let packed = 0;
    if (!S.broken && S.finalT < 0 && c > 1000 && S.k % 4 === 0) {
      const cov = new Uint8Array(NP);
      for (let i = 0; i < S.n; i++)
        if (S.a[i] === 1 && S.y[i] < CEIL + 3 * BR && Math.abs(S.vy[i]) < 300) cov[Math.min(NP - 1, Math.max(0, Math.floor((S.x[i] + HW) / PWD)))] = 1;
      packed = cov.reduce((a, b) => a + b, 0) === NP;
    }
    if (!S.broken && S.finalT < 0 && (packed || c >= MAXN - 200)) {
      S.finalT = t;
      ev.push([t, "final", c]);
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
  return { S, ev, stepFrame, snapshot, restore, CX, CY, HW, TOPY, FY, NP, PWD, HB, AMP, BR, TB, FPS, FULL, GEN };
}
if (typeof module !== "undefined") module.exports = { createArena };
