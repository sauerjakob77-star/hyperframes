// Split Orbit 13 "Closing Ceiling": a deterministic 2D ball simulation, shared by the composition
// (drawing) and sound/events.cjs (writes the sound cue list).
// A tall box; a ceiling full of spikes slowly comes down. Below it, one ball bounces; every hard hit
// on the floor or a wall splits a ball in two (next colour). A ball that touches the spikes pops.
// A race: is the box packed (100 %) before the ceiling is down? Then it bursts.
// Coordinates: origin at the box centre, y down.
function createArena(opts) {
  opts = opts || {};
  const CX = 540,
    CY = 960,
    BR = 7.5;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const NPASS = 4;
  const G = 900,
    VMAX = 1600;
  const HW = 300,
    TOPY = -440,
    FY = 440,
    SP = 22, // spike length
    C0 = TOPY + 40, // ceiling plate bottom at the start
    C1 = opts.C1 || -40, // ceiling plate bottom when it is all the way down
    TC = opts.TC || 30; // seconds the ceiling takes to come down
  const CD = opts.CD || 2.3;
  const UP0 = opts.UP0 || 600,
    UPV = opts.UPV || 500;
  const FULL = opts.FULL || 2600;
  const TB = opts.TB || 1e9;
  const MAXN = 3300;
  const GEN = [46, 54, 32, 21, 13, 7, 0, 80, 70];

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261223 >>> 0,
    cy: C0, // ceiling plate bottom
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
    free: new Int32Array(MAXN),
    nf: 0,
    px: new Float64Array(64),
    py: new Float64Array(64),
    pt: new Float64Array(64).fill(-9),
    pc: new Int16Array(64),
    pk: 0,
    alive: 0,
    nb: 0,
    popped: 0,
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
  // the first ball starts just under the spikes
  add(opts.X0 !== undefined ? opts.X0 : -60, C0 + SP + BR + (opts.Y0 || 14), opts.V0 !== undefined ? opts.V0 : 130, 0, 0);
  ev.push([0, "start"]);
  const ceilAt = (t) => C0 + (C1 - C0) * Math.min(1, t / TC);
  const fill = () => Math.min(1, S.alive / FULL);

  const CELL = 2 * BR,
    OFF = 1000,
    GWd = Math.ceil((2 * OFF) / CELL) + 2,
    GH = Math.ceil((2 * OFF) / CELL) + 2;
  const head = new Int32Array(GWd * GH),
    next = new Int32Array(MAXN);

  function split(i, t) {
    S.cool[i] = t;
    const g2 = S.gen[i] + 1;
    // the new half jumps up towards the spikes
    const up = UP0 + UPV * rnd(),
      side = (rnd() - 0.5) * 240;
    let vUp = up;
    if (S.nb <= 3) {
      // the first new balls jump just short of the spikes: almost!
      const gap = 4 + 3 * S.nb;
      let ta = 1;
      for (let it = 0; it < 6; it++) {
        const h = S.y[i] - 3 - (ceilAt(t + ta) + SP + BR + gap);
        vUp = Math.sqrt(2 * G * Math.max(1, h));
        ta = vUp / G;
      }
    }
    const j = add(S.x[i], S.y[i] - 3, S.nb <= 3 ? (S.x[i] > 0 ? -60 : 60) : side, -vUp, g2);
    if (j < 0) return;
    S.vy[i] *= 0.5; // the old half loses its bounce
    S.cool[j] = t + (rnd() - 0.5) * 0.4;
    const q = S.pk++ % 64;
    S.px[q] = S.x[i];
    S.py[q] = S.y[i];
    S.pt[q] = t;
    S.pc[q] = S.c[i];
    ev.push([t, "split", S.nb, g2]);
  }

  function step() {
    S.k++;
    S.t = S.k * DT;
    const t = S.t;
    if (!S.broken && S.finalT < 0) S.cy = ceilAt(t);
    if (!S.broken && t >= TB) {
      S.broken = 1;
      ev.push([TB, "break", 1]);
      for (let i = 0; i < S.n; i++)
        if (S.a[i] === 1) {
          const dx = S.x[i],
            dy = S.y[i] - (S.cy + FY) / 2,
            d = Math.hypot(dx, dy) + 1e-6;
          S.vx[i] += (dx / d) * (160 + 0.6 * d);
          S.vy[i] += (dy / d) * (160 + 0.6 * d) - 200;
        }
    }
    for (let i = 0; i < S.n; i++) if (S.a[i] === 3 && t - S.die[i] > 0.25) { S.a[i] = 0; S.free[S.nf++] = i; }
    const f = fill();
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      S.vy[i] += G * DT;
      const damp = S.broken ? 0.9995 : 1 - 0.004 * f;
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
    // walls, floor, the spikes
    const solid = !S.broken;
    const tip = S.cy + SP;
    const eR = 0.85 - 0.3 * f; // bounce: lively at first, dead once it is packed
    let nsplit = 0;
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (solid) {
        let imp = 0;
        if (x < -HW + BR) { x = -HW + BR; if (S.vx[i] < 0) { imp = -S.vx[i]; S.vx[i] *= -eR; } }
        if (x > HW - BR) { x = HW - BR; if (S.vx[i] > 0) { imp = S.vx[i]; S.vx[i] *= -eR; } }
        if (y > FY - BR) { y = FY - BR; if (S.vy[i] > 0) { imp = Math.max(imp, S.vy[i]); S.vy[i] *= -eR; } }
        if (imp > 220) ev.push([t, "wall", imp]);
        // the spikes: a ball that touches them pops
        if (y - BR < tip && S.finalT < 0) {
          S.a[i] = 3;
          S.die[i] = t;
          S.popped++;
          const q = S.pk++ % 64;
          S.px[q] = x;
          S.py[q] = y;
          S.pt[q] = t;
          S.pc[q] = S.c[i];
          ev.push([t, "pop", S.popped]);
          continue;
        }
        if (y - BR < tip) { y = tip + BR; if (S.vy[i] < 0) S.vy[i] *= -0.2; }
        S.x[i] = x;
        S.y[i] = y;
        const touch = x <= -HW + BR + 1 || x >= HW - BR - 1 || y >= FY - BR - 1 || S.prs[i] > 0.4 * BR;
        if (touch && S.finalT < 0 && t - S.cool[i] > CD && S.alive + nsplit < FULL && nsplit < 12) {
          nsplit++;
          split(i, t);
        }
        continue;
      } else if (CY + y > 2050 || Math.abs(x) > 700 || CY + y < -400) S.a[i] = 0;
      S.x[i] = x;
      S.y[i] = y;
    }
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
  return { S, ev, stepFrame, snapshot, restore, ceilAt, CX, CY, HW, TOPY, FY, SP, C0, C1, TC, BR, TB, FPS, FULL, GEN };
}
if (typeof module !== "undefined") module.exports = { createArena };
