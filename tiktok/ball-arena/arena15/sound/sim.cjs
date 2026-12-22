// Split Orbit 15 "Paddle Wheel": a deterministic 2D ball simulation, shared by the composition
// (drawing) and sound/events.cjs (writes the sound cue list).
// A round arena with a slowly turning paddle wheel inside. The paddles scoop balls up and tip them out
// at the top; a ball that lands hard, or that a paddle tip hits, splits in two (next colour).
// Gravity fades as it fills, so at 100 % the balls fill the whole wheel; then the rim bursts.
// Coordinates: origin at the arena centre, y down; angles grow clockwise on screen.
function createArena(opts) {
  opts = opts || {};
  const CX = 540,
    CY = 960,
    BR = 7.5;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const NPASS = 4;
  const G = 800,
    VMAX = 1100;
  const R = 380, // inner rim
    HUB = 48, // hub (carries the % badge)
    NS = 8, // spokes
    SL = R - 14, // spoke length: balls on the rim cannot slip past the tips
    SRAD = 5, // spoke half thickness
    LIP = 34, // paddle lip at the tip, pointing forward
    OM = opts.OM || 1.3; // wheel speed (rad/s), clockwise
  const CD = opts.CD || 1.6;
  const VS = opts.VS || 170; // landing this hard splits a ball
  const VP = opts.VP || 110; // a paddle hitting a ball this hard splits it
  const EN = opts.EN || 150, EC0 = opts.EC0 || 0.35, EV0 = opts.EV0 || 0.5;
  const FULL = opts.FULL || 2800; // only for the gauge: events.cjs sets it to the count when it is packed
  const PF = 2800; // physics: how full it feels
  const TB = opts.TB || 1e9;
  const MAXN = 3800;
  const GEN = [46, 54, 32, 21, 13, 7, 0, 80, 70];

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261225 >>> 0,
    al: opts.AL0 !== undefined ? opts.AL0 : 0.25, // wheel angle
    om: OM,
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
    hit: new Float64Array(MAXN), // hardest ball-ball impact this step
    free: new Int32Array(MAXN),
    nf: 0,
    px: new Float64Array(64),
    py: new Float64Array(64),
    pt: new Float64Array(64).fill(-9),
    pc: new Int16Array(64),
    pk: 0,
    alive: 0,
    nb: 0,
    broken: 0,
    finalT: -1,
    stopT: -1,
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
  // packed check: every cell of a 20 px grid inside the wheel holds a ball
  const CELLS = [];
  for (let gy = -R; gy < R; gy += 20) for (let gx = -R; gx < R; gx += 20) { const d = Math.hypot(gx + 10, gy + 10); if (d < R - 16 && d > HUB + 16) CELLS.push(((gy + R) / 20) * 40 + (gx + R) / 20); }
  const occ = new Uint8Array(40 * 40);
  // the wheel's parts as capsules (x0, y0, x1, y1, radius), rebuilt each step
  const SEG = new Float64Array(NS * 2 * 4);
  function wheel() {
    for (let s = 0; s < NS; s++) {
      const a = S.al + (s * 2 * Math.PI) / NS, ca = Math.cos(a), sa = Math.sin(a);
      const tx = ca * SL, ty = sa * SL;
      let o = s * 8;
      SEG[o] = ca * HUB; SEG[o + 1] = sa * HUB; SEG[o + 2] = tx; SEG[o + 3] = ty;
      // the lip leans forward (clockwise) and a little inward
      const fx = -sa, fy = ca;
      SEG[o + 4] = tx; SEG[o + 5] = ty; SEG[o + 6] = tx + fx * LIP - ca * 16; SEG[o + 7] = ty + fy * LIP - sa * 16;
    }
  }
  wheel();
  add(opts.X0 !== undefined ? opts.X0 : 40, opts.Y0 !== undefined ? opts.Y0 : -R + 60, 0, 0, 0);
  ev.push([0, "start"]);

  const CELL = 2 * BR,
    OFF = 1000,
    GWd = Math.ceil((2 * OFF) / CELL) + 2,
    GH = Math.ceil((2 * OFF) / CELL) + 2;
  const head = new Int32Array(GWd * GH),
    next = new Int32Array(MAXN);

  function split(i, t, why) {
    S.cool[i] = t;
    const g2 = S.gen[i] + 1;
    const ang = rnd() * Math.PI * 2, sp = 90 + 110 * rnd();
    const j = add(S.x[i] + Math.cos(ang) * 3, S.y[i] + Math.sin(ang) * 3, S.vx[i] * 0.4 + Math.cos(ang) * sp, S.vy[i] * 0.4 + Math.sin(ang) * sp, g2);
    if (j < 0) return;
    S.vx[i] = S.vx[i] * 0.4 - Math.cos(ang) * sp;
    S.vy[i] = S.vy[i] * 0.4 - Math.sin(ang) * sp;
    S.cool[j] = t + (rnd() - 0.5) * 0.4;
    const q = S.pk++ % 64;
    S.px[q] = S.x[i];
    S.py[q] = S.y[i];
    S.pt[q] = t;
    S.pc[q] = S.c[i];
    ev.push([t, "split", S.nb, g2, why]);
  }

  function step() {
    S.k++;
    S.t = S.k * DT;
    const t = S.t;
    const f = fill();
    if (S.stopT < 0 && S.alive >= PF * 0.95) { S.stopT = t; ev.push([t, "stop"]); } // nearly full: the wheel winds down, the balls close the gaps
    const om = S.stopT < 0 ? OM : OM * Math.max(0, 1 - (t - S.stopT) / 1.0);
    S.om = om;
    if (!S.broken) {
      const a0 = S.al;
      S.al += om * DT;
      // a paddle passes the top: it tips its load out
      const st = (2 * Math.PI) / NS, top = -Math.PI / 2;
      if (Math.floor((a0 - top) / st) !== Math.floor((S.al - top) / st)) ev.push([t, "tip"]);
      wheel();
    }
    if (!S.broken && t >= TB) {
      S.broken = 1;
      ev.push([TB, "break", 1]);
      for (let i = 0; i < S.n; i++)
        if (S.a[i] === 1) {
          const d = Math.hypot(S.x[i], S.y[i]) + 1e-6;
          S.vx[i] += (S.x[i] / d) * (160 + 0.5 * d);
          S.vy[i] += (S.y[i] / d) * (160 + 0.5 * d) - 220;
        }
    }
    for (let i = 0; i < S.n; i++) if (S.a[i] === 3 && t - S.die[i] > 0.25) { S.a[i] = 0; S.free[S.nf++] = i; }
    const gNow = S.broken ? G : G * Math.pow(1 - f, 1.2);
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      S.vy[i] += gNow * DT;
      const damp = S.broken ? 0.9995 : 0.9995 - 0.006 * f;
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
      S.hit[i] = 0;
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
                if (pass === 0 && -rv > S.hit[i]) S.hit[i] = -rv;
                if (pass === 0 && -rv > S.hit[j]) S.hit[j] = -rv;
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
    // the rim, the hub, the wheel
    const solid = !S.broken;
    const eR = 0.55 - 0.3 * f;
    // a quick start: while there are few balls they split fast and on softer hits, so the first seconds are busy
    const early = Math.min(1, S.alive / EN), cdNow = CD * (EC0 + (1 - EC0) * early), easyNow = EV0 + (1 - EV0) * early;
    let nsplit = 0;
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (solid) {
        let imp = 0, hitP = 0;
        const d = Math.hypot(x, y) + 1e-9;
        if (d > R - BR) {
          const nx = x / d, ny = y / d, vn = S.vx[i] * nx + S.vy[i] * ny;
          x = nx * (R - BR); y = ny * (R - BR);
          if (vn > 0) { S.vx[i] -= (1 + eR) * vn * nx; S.vy[i] -= (1 + eR) * vn * ny; imp = vn; }
        }
        // the wheel parts move with it: v = om x r
        if (d < SL + LIP + BR + 8) {
          for (let s = 0; s < NS * 2; s++) {
            const o = s * 4, ax = SEG[o], ay = SEG[o + 1], bx = SEG[o + 2], by = SEG[o + 3];
            const ex = bx - ax, ey = by - ay, L2 = ex * ex + ey * ey;
            let u = ((x - ax) * ex + (y - ay) * ey) / L2; u = u < 0 ? 0 : u > 1 ? 1 : u;
            const qx = ax + ex * u, qy = ay + ey * u, dx = x - qx, dy = y - qy, dd = Math.hypot(dx, dy);
            const rr = BR + SRAD;
            if (dd >= rr || dd < 1e-9) continue;
            const nx = dx / dd, ny = dy / dd;
            x = qx + nx * rr; y = qy + ny * rr;
            const wx = -om * qy, wy = om * qx;
            const rvn = (S.vx[i] - wx) * nx + (S.vy[i] - wy) * ny;
            if (rvn < 0) {
              S.vx[i] -= 1.3 * rvn * nx;
              S.vy[i] -= 1.3 * rvn * ny;
              if (-rvn > hitP) hitP = -rvn;
            }
          }
          if (d < HUB + BR) { const nx = x / d, ny = y / d; x = nx * (HUB + BR); y = ny * (HUB + BR); const vn = S.vx[i] * nx + S.vy[i] * ny; if (vn < 0) { S.vx[i] -= 1.3 * vn * nx; S.vy[i] -= 1.3 * vn * ny; } }
        }
        if (imp > 240) ev.push([t, "wall", imp]);
        S.x[i] = x;
        S.y[i] = y;
        const ease = (1 - 0.65 * f) * easyNow; // softer hits count once it is crowded and gravity has faded
        const hard = imp > VS * ease || hitP > VP * ease || S.hit[i] > VS * ease;
        if (hard && S.finalT < 0 && t - S.cool[i] > cdNow && S.alive + nsplit < MAXN - 200 && nsplit < 10) {
          nsplit++;
          split(i, t, hitP > VP * ease ? 1 : 0);
        }
        continue;
      } else if (CY + y > 2050 || Math.abs(x) > 700 || CY + y < -400) S.a[i] = 0;
      S.x[i] = x;
      S.y[i] = y;
    }
    let c = 0;
    for (let i = 0; i < S.n; i++) if (S.a[i] === 1) c++;
    S.alive = c;
    let packed = 0;
    if (!S.broken && S.finalT < 0 && c > 1500 && S.k % 4 === 0) {
      occ.fill(0);
      for (let i = 0; i < S.n; i++) if (S.a[i] === 1) { const gx = Math.floor((S.x[i] + R) / 20), gy = Math.floor((S.y[i] + R) / 20); if (gx >= 0 && gy >= 0 && gx < 40 && gy < 40) occ[gy * 40 + gx] = 1; }
      packed = 1;
      for (const q of CELLS) {
        if (occ[q]) continue;
        // a cell the wheel itself covers cannot hold a ball
        const cx = (q % 40) * 20 - R + 10, cy = Math.floor(q / 40) * 20 - R + 10;
        let near = 0;
        for (let sg = 0; sg < NS * 2 && !near; sg++) {
          const o = sg * 4, ax = SEG[o], ay = SEG[o + 1], ex = SEG[o + 2] - ax, ey = SEG[o + 3] - ay;
          let u = ((cx - ax) * ex + (cy - ay) * ey) / (ex * ex + ey * ey); u = u < 0 ? 0 : u > 1 ? 1 : u;
          if (Math.hypot(cx - ax - ex * u, cy - ay - ey * u) < SRAD + BR + 6) near = 1;
        }
        if (!near) { packed = 0; break; }
      }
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
  return { S, ev, stepFrame, snapshot, restore, SEG, CX, CY, R, HUB, NS, SL, SRAD, LIP, BR, TB, FPS, FULL, GEN };
}
if (typeof module !== "undefined") module.exports = { createArena };
