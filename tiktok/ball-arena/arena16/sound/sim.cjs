// Split Orbit 16 "Hammer Piano": a deterministic 2D ball simulation, shared by the composition
// (drawing) and sound/events.cjs (writes the sound cue list).
// A box with 8 hammers above a row of piano keys. The hammers strike one after another in a fixed melody;
// every ball a falling hammer hits splits in two (next colour) and both halves jump aside. Each strike is
// a note. When the balls reach the hammers all the way across it is packed (100 %), then it bursts.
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
    TOPY = -330,
    FY = 400,
    NH = 8,
    HWD = (2 * HW) / NH, // hammer pitch
    HH = 40, // hammer head height
    HRB = TOPY + 110; // hammer head underside at rest
  const BEAT = opts.BEAT || 0.3; // one strike per beat
  const DOWN = 0.16,
    HOLD = 0.05,
    UP = 0.32;
  // the melody: which hammer strikes on each beat (repeats)
  const MEL = opts.MEL || [0, 2, 4, 7, 5, 3, 1, 4, 6, 3, 5, 2, 7, 4, 1, 6];
  const CD = opts.CD || 1.2;
  const VS = opts.VS || 250; // a hammer coming down faster than this splits what it hits
  const FULL = opts.FULL || 2200; // only for the gauge: events.cjs sets it to the count when it is packed
  const PF = 2000; // physics: how full it feels
  const TB = opts.TB || 1e9;
  const MAXN = 3600;
  const GEN = [46, 54, 32, 21, 13, 7, 0, 80, 70];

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
    gen: new Int8Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    die: new Float64Array(MAXN),
    cool: new Float64Array(MAXN),
    prs: new Float64Array(MAXN),
    free: new Int32Array(MAXN),
    nf: 0,
    hy: new Float64Array(NH).fill(HRB), // hammer head underside
    hv: new Float64Array(NH), // its velocity
    hs: new Float64Array(NH).fill(-9), // strike start time
    hd: new Float64Array(NH).fill(FY - 20), // strike depth (underside at the bottom of the stroke)
    lastHit: new Float64Array(NH).fill(-9), // when it last split a ball (for the key light)
    beat: -1,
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
  const hx = (h) => -HW + (h + 0.5) * HWD;
  const LAND = new Uint8Array(NH);
  const GX = Math.floor((2 * HW) / 20), GY = Math.floor((FY - HRB) / 20), OCC = new Uint8Array(GX * GY);
  add(opts.X0 !== undefined ? opts.X0 : hx(MEL[1]) + 6, opts.Y0 !== undefined ? opts.Y0 : HRB + 40, 0, 0, 0);
  ev.push([0, "start"]);

  const CELL = 2 * BR,
    OFF = 1000,
    GWd = Math.ceil((2 * OFF) / CELL) + 2,
    GH = Math.ceil((2 * OFF) / CELL) + 2;
  const head = new Int32Array(GWd * GH),
    next = new Int32Array(MAXN);

  function split(i, t, h) {
    S.cool[i] = t;
    const g2 = S.gen[i] + 1;
    const sd = 120 + 160 * rnd(), up = 250 + 300 * rnd();
    const j = add(S.x[i] + 3, S.y[i] - 2, sd, -up, g2);
    if (j < 0) return;
    S.vx[i] = -sd;
    S.vy[i] = -(250 + 300 * rnd());
    S.cool[j] = t + (rnd() - 0.5) * 0.4;
    S.lastHit[h] = t;
    const q = S.pk++ % 64;
    S.px[q] = S.x[i];
    S.py[q] = S.y[i];
    S.pt[q] = t;
    S.pc[q] = S.c[i];
    ev.push([t, "split", S.nb, g2, h]);
  }
  // the top of the settled pile under hammer h
  function colTop(h) {
    const x0 = hx(h) - HWD / 2, x1 = x0 + HWD;
    let top = FY;
    for (let i = 0; i < S.n; i++) if (S.a[i] === 1 && S.x[i] > x0 && S.x[i] < x1 && Math.abs(S.vy[i]) < 160 && S.y[i] < top) top = S.y[i];
    return top;
  }
  function hammers(t) {
    for (let h = 0; h < NH; h++) {
      const u = t - S.hs[h];
      if (u >= DOWN && u - DT < DOWN) LAND[h] = 1;
      let y = HRB;
      if (u >= 0 && u < DOWN) { const q = u / DOWN; y = HRB + (S.hd[h] - HRB) * q * q; }
      else if (u >= DOWN && u < DOWN + HOLD) y = S.hd[h];
      else if (u >= DOWN + HOLD && u < DOWN + HOLD + UP) { const q = (u - DOWN - HOLD) / UP; y = S.hd[h] + (HRB - S.hd[h]) * q * (2 - q); }
      S.hv[h] = (y - S.hy[h]) / DT;
      S.hy[h] = y;
    }
  }

  function step() {
    S.k++;
    S.t = S.k * DT;
    const t = S.t;
    const f = fill();
    const prevHy = S.hy.slice();
    if (!S.broken && S.finalT < 0) {
      const b = Math.floor((t - 0.4) / BEAT);
      if (b > S.beat && t >= 0.4) {
        S.beat = b;
        const h = MEL[b % MEL.length];
        S.hs[h] = t;
        S.hd[h] = Math.min(FY - 2 * BR + 6, Math.max(HRB + 26, colTop(h) - BR + 14)); // it strikes into the top layer
        ev.push([t, "strike", h, b]);
      }
    }
    if (!S.broken) hammers(t);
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
    const gNow = S.broken ? G : G * Math.pow(1 - f, 1.2); // gravity fades as it fills, so the balls fill the box evenly
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      S.vy[i] += gNow * DT;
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
    // walls, floor, the hammers
    const solid = !S.broken;
    const eR = 0.5 - 0.2 * f;
    let nsplit = 0;
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (solid) {
        let imp = 0, hit = -1;
        if (x < -HW + BR) { x = -HW + BR; if (S.vx[i] < 0) { imp = -S.vx[i]; S.vx[i] *= -eR; } }
        if (x > HW - BR) { x = HW - BR; if (S.vx[i] > 0) { imp = S.vx[i]; S.vx[i] *= -eR; } }
        if (y > FY - BR) { y = FY - BR; if (S.vy[i] > 0) { imp = Math.max(imp, S.vy[i]); S.vy[i] *= -eR; } }
        if (y < HRB + BR) { y = HRB + BR; if (S.vy[i] < 0) S.vy[i] *= -eR; } // the resting hammer heads close the top
        // hammers: the head is a box [x-w/2, x+w/2] x [hy-HH, hy]; a falling head sweeps what is below it
        const h = Math.min(NH - 1, Math.max(0, Math.floor((x + HW) / HWD)));
        for (let k = Math.max(0, h - 1); k <= Math.min(NH - 1, h + 1); k++) {
          const x0 = hx(k) - HWD / 2 + 4, x1 = x0 + HWD - 8, yb = S.hy[k], yt = yb - HH, vh = S.hv[k];
          if (x > x0 - BR && x < x1 + BR && y > yt - BR && y < yb + BR) {
            const inX = x >= x0 && x <= x1;
            if (inX && (y > yb - HH / 2 || prevHy[k] < y)) {
              // below (or swept by) the underside
              if (y < yb + BR) { y = yb + BR; if (S.vy[i] < vh) S.vy[i] = vh + 30; if (vh > VS) hit = k; }
            } else if (inX) { y = yt - BR; if (S.vy[i] > 0) S.vy[i] *= -eR; }
            else { const qx = x < x0 ? x0 : x1, dx = x - qx; if (Math.abs(dx) < BR) { x = qx + Math.sign(dx || 1) * BR; S.vx[i] *= -eR; } }
          }
        }
        if (imp > 220) ev.push([t, "wall", imp]);
        S.x[i] = x;
        S.y[i] = y;
        if (hit >= 0 && S.finalT < 0 && t - S.cool[i] > CD && S.alive + nsplit < MAXN - 200 && nsplit < 12) {
          nsplit++;
          split(i, t, hit);
        }
        continue;
      } else if (CY + y > 2050 || Math.abs(x) > 700 || CY + y < -400) S.a[i] = 0;
      S.x[i] = x;
      S.y[i] = y;
    }
    // a hammer lands: the shock runs down its whole column and every ball in it splits
    for (let h = 0; h < NH; h++) {
      if (!LAND[h]) continue;
      LAND[h] = 0;
      if (S.broken || S.finalT >= 0) continue;
      const x0 = hx(h) - HWD / 2, x1 = x0 + HWD, nb0 = S.n;
      let ns = 0;
      ev.push([t, "land", h]);
      for (let i = 0; i < nb0; i++)
        if (S.a[i] === 1 && S.x[i] > x0 && S.x[i] < x1 && S.y[i] > S.hy[h] && t - S.cool[i] > CD && S.born[i] < t && S.prs[i] < 0.6 * BR && S.alive + ns < MAXN - 200) { ns++; split(i, t, h); }
    }
    let c = 0;
    for (let i = 0; i < S.n; i++) if (S.a[i] === 1) c++;
    S.alive = c;
    // packed: balls rest just under the hammers all the way across
    // packed: every 20 px cell of the box under the hammers holds a ball
    let packed = 0;
    if (!S.broken && S.finalT < 0 && c > 800 && S.k % 4 === 0) {
      OCC.fill(0);
      for (let i = 0; i < S.n; i++) if (S.a[i] === 1) { const gx = Math.floor((S.x[i] + HW) / 20), gy = Math.floor((S.y[i] - HRB) / 20); if (gx >= 0 && gy >= 0 && gx < GX && gy < GY) OCC[gy * GX + gx] = 1; }
      packed = OCC.every((v) => v === 1) ? 1 : 0;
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
  return { S, ev, stepFrame, snapshot, restore, hx, CX, CY, HW, TOPY, FY, NH, HWD, HH, HRB, BR, TB, FPS, FULL, GEN, MEL };
}
if (typeof module !== "undefined") module.exports = { createArena };
