// Split Orbit 12 "The Press": a deterministic 2D ball simulation, shared by the composition (drawing)
// and sound/events.cjs (writes the sound cue list).
// A box with a press head that rides a rail at the top: it slides over, slams down, rises again.
// The first slams just miss the single ball (it rolls away, hops in the shock wave); then it hits.
// Every ball the press squashes is crushed flat and gone, and twice as many come back in (next colour)
// through the inlet pipe high on the left wall.
// The press speeds up as the box fills; when the box is packed up to the press (100 %) it bursts.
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
    VMAX = 950;
  const HW = 300, // box half width
    TOPY = -290,
    FY = 290, // floor
    PW = opts.PW || 230, // press head width
    PH = 56, // press head height
    REST = TOPY + 22 + PH; // press head bottom when raised
  const HUB = 0;
  const CD = opts.CD || 0.5;
  const FULL = opts.FULL || 2750;
  const TB = opts.TB || 1e9;
  const MAXN = 3600;
  const IY0 = REST + 10, IY1 = REST + 170; // the inlet's mouth on the left wall
  const GEN = [46, 54, 32, 21, 13, 7, 0, 80, 70];

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261222 >>> 0,
    hx: (opts.HX0 !== undefined ? opts.HX0 : 0), // press head centre x
    hy: REST, // press head bottom y
    hvx: 0,
    hvy: 0,
    ph: 0, // 0 slide, 1 drop, 2 hold, 3 rise, 4 parked
    p0: opts.T0 !== undefined ? opts.T0 : 0.15, // phase start time (the press waits this long before its first move)
    sx: 0, // slide start x
    tx: 0, // slide target x
    stopY: FY,
    slam: 0, // slams so far
    sweep: 0,
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    gen: new Int8Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    cool: new Float64Array(MAXN),
    die: new Float64Array(MAXN),
    free: new Int32Array(MAXN),
    nf: 0,
    q: new Int8Array(16384), // inlet queue: the colours (generations) still to come in
    qh: 0,
    qt: 0,
    lastIn: -9,
    prs: new Float64Array(MAXN),
    px: new Float64Array(64),
    py: new Float64Array(64),
    pt: new Float64Array(64).fill(-9),
    pc: new Int16Array(64),
    pk: 0,
    alive: 0,
    nb: 0,
    broken: 0,
    finalT: -1,
    landT: -9,
    hits: 0,
    shown: 0, // the gauge never drops back while crushed balls are on their way in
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
  add(opts.X0 !== undefined ? opts.X0 : -210, FY - BR, opts.V0 !== undefined ? opts.V0 : 210, 0, 0); // the first ball, rolling along the floor
  ev.push([0, "start"]);
  const ease = (u) => (u < 0.5 ? 2 * u * u : 1 - 2 * (1 - u) * (1 - u));
  const fill = () => Math.min(1, S.alive / FULL);
  // where the press aims: the first slams just miss the ball, then it follows the pile
  // the press always runs the same route along the rail: four stations, left to right and back
  const lim = HW - PW / 2;
  const ROUTE = [-1, -1 / 3, 1 / 3, 1, 1 / 3, -1 / 3].map((k) => k * lim);
  function pickTarget() {
    return ROUTE[S.slam % ROUTE.length];
  }
  S.tx = ROUTE[0];
  S.sx = S.hx;
  function pressStep(t) {
    // the same rhythm every time
    const slideT = 0.26,
      holdT = 0.1,
      riseT = 0.24,
      acc = 11000;
    const u = t - S.p0;
    const ox = S.hx, oy = S.hy;
    if (S.ph === 0) {
      const k = Math.min(1, u / slideT);
      S.hx = S.sx + (S.tx - S.sx) * ease(k);
      if (k >= 1) {
        S.ph = 1;
        S.p0 = t;
        S.stopY = FY; // it always goes all the way down
        S.hits = 0;
        if (S.finalT >= 0) { S.ph = 3; S.p0 = t; S.stopY = S.hy; }
      }
    } else if (S.ph === 1) {
      S.hy = Math.min(S.stopY, REST + 0.5 * acc * u * u);
      // everything the head reaches on its way down is crushed flat; twice as many wait at the inlet
      for (let i = 0; i < S.n; i++) {
        if (S.a[i] !== 1 || Math.abs(S.x[i] - S.hx) > PW / 2 + BR * 0.4 || S.y[i] - BR > S.hy - 1 || S.y[i] < S.hy - PH - BR) continue;
        if (S.alive + (S.qt - S.qh) >= FULL + 120) break;
        const g2 = S.gen[i] + 1;
        S.a[i] = 3;
        S.die[i] = t;
        S.alive--;
        S.q[S.qt++ % 16384] = g2;
        S.q[S.qt++ % 16384] = g2;
        S.hits++;
        const q = S.pk++ % 64;
        S.px[q] = S.x[i];
        S.py[q] = S.y[i];
        S.pt[q] = t;
        S.pc[q] = S.c[i];
        ev.push([t, "crush", S.nb + (S.qt - S.qh), g2]);
      }
      if (S.hy >= S.stopY) {
        S.ph = 2;
        S.p0 = t;
        S.landT = t;
        S.slam++;
        ev.push([t, "slam", acc * u, S.hits > 0 ? 1 : 0, S.slam]);
        // the shock wave: nearby balls hop away from the press
        for (let i = 0; i < S.n; i++) {
          if (S.a[i] !== 1) continue;
          const dx = S.x[i] - S.hx, ex = Math.abs(dx) - PW / 2;
          if (ex > 0 && ex < 170 && Math.abs(S.y[i] - S.hy) < 60) {
            const k = 1 - ex / 170;
            S.vx[i] += Math.sign(dx) * (S.alive < 2 ? 90 : 120) * k;
            S.vy[i] -= (S.alive < 2 ? 330 : 60) * k;
          }
        }
      }
    } else if (S.ph === 2) {
      if (u >= holdT) { S.ph = 3; S.p0 = t; S.stopY = S.hy; }
    } else if (S.ph === 3) {
      const k = Math.min(1, u / riseT);
      S.hy = S.stopY + (REST - S.stopY) * ease(k);
      if (k >= 1) {
        S.p0 = t;
        S.sx = S.hx;
        if (S.finalT >= 0) S.ph = 4;
        else { S.ph = 0; S.tx = pickTarget(); }
      }
    }
    S.hvx = (S.hx - ox) / DT;
    S.hvy = (S.hy - oy) / DT;
  }
  const CELL = 2 * BR,
    OFF = 1000,
    GWd = Math.ceil((2 * OFF) / CELL) + 2,
    GH = Math.ceil((2 * OFF) / CELL) + 2;
  const head = new Int32Array(GWd * GH),
    next = new Int32Array(MAXN);

  function step() {
    S.k++;
    S.t = S.k * DT;
    const t = S.t;
    if (!S.broken) pressStep(t);
    for (let i = 0; i < S.n; i++) if (S.a[i] === 3 && t - S.die[i] > 0.2) { S.a[i] = 0; S.free[S.nf++] = i; }
    // the inlet: queued balls shoot in, several lanes at once
    if (!S.broken && S.qt > S.qh) {
      const backlog = S.qt - S.qh, tries = Math.min(24, 1 + Math.floor(backlog / 12));
      let shot = 0;
      for (let k = 0; k < tries && S.qt > S.qh; k++) {
        const y0 = IY0 + BR + (IY1 - IY0 - 2 * BR) * rnd(), x0 = -HW + BR + 1 + 40 * rnd() * fill();
        let ok = true;
        for (let i = 0; i < S.n && ok; i++) if (S.a[i] === 1 && Math.abs(S.x[i] - x0) < 1.5 * BR && Math.abs(S.y[i] - y0) < 1.5 * BR) ok = false;
        if (!ok) continue;
        const g2 = S.q[S.qh++ % 16384];
        const j = add(x0, y0, (S.alive < 60 ? 70 : 520) + (S.alive < 60 ? 70 : 200) * rnd() + Math.min(300, backlog), -40 + 80 * rnd(), g2);
        if (j < 0) break;
        shot++;
      }
      if (shot && t - S.lastIn > 0.06) { S.lastIn = t; ev.push([t, "in", shot, backlog]); }
    }
    if (!S.broken && t >= TB) {
      S.broken = 1;
      ev.push([TB, "break", 1]);
      for (let i = 0; i < S.n; i++)
        if (S.a[i] === 1) {
          const dx = S.x[i],
            dy = S.y[i] - 120,
            d = Math.hypot(dx, dy) + 1e-6;
          S.vx[i] += (dx / d) * (160 + 0.55 * d);
          S.vy[i] += (dy / d) * (160 + 0.55 * d) - 200;
        }
    }
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      S.vy[i] += G * DT;
      const damp = S.broken ? 0.9995 : 0.9993 - 0.004 * fill();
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
    // the press head, the walls, the floor; a ball the press squashes against the floor or the pile splits
    const solid = !S.broken;
    const born = [];
    const hl = S.hx - PW / 2, hr = S.hx + PW / 2, ht = S.hy - PH;
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (solid) {
        let touched = 0;
        const qx = Math.max(hl, Math.min(hr, x)), qy = Math.max(ht, Math.min(S.hy, y));
        let dx = x - qx, dy = y - qy, d = Math.hypot(dx, dy);
        if (d < BR) {
          let nx, ny;
          if (d < 1e-6) { nx = 0; ny = 1; y = S.hy + BR; x = x; }
          else { nx = dx / d; ny = dy / d; x = qx + nx * BR; y = qy + ny * BR; }
          const vr = (S.vx[i] - S.hvx) * nx + (S.vy[i] - S.hvy) * ny;
          if (vr < 0) {
            S.vx[i] -= 1.25 * vr * nx;
            S.vy[i] -= 1.25 * vr * ny;
          }
          touched = ny > 0.3 ? 1 : 0;
        }
        let atWall = 0;
        if (x < -HW + BR) { x = -HW + BR; if (S.vx[i] < 0) { if (-S.vx[i] > 220) ev.push([t, "wall", -S.vx[i]]); S.vx[i] *= -0.85; } }
        if (x > HW - BR) { x = HW - BR; if (S.vx[i] > 0) { if (S.vx[i] > 220) ev.push([t, "wall", S.vx[i]]); S.vx[i] *= -0.85; } }
        if (y > FY - BR - 1.5) atWall = 1;
        if (y > FY - BR) { y = FY - BR; if (S.vy[i] > 0) { if (S.vy[i] > 260) ev.push([t, "wall", S.vy[i]]); S.vy[i] *= -0.3; } }
        if (y >= FY - BR - 0.5 && S.nb > 1) S.vx[i] *= 0.965; // floor friction: balls on the floor roll out and stop
        if (y < TOPY + BR) { y = TOPY + BR; if (S.vy[i] < 0) S.vy[i] *= -0.5; }
        if (false && touched && S.ph >= 1 && S.ph <= 2 && (atWall || S.prs[i] > 0.4 * BR) && S.finalT < 0 && t - S.cool[i] > CD && born.length < 10) {
          S.cool[i] = t;
          const g2 = S.gen[i] + 1;
          const ang = -Math.PI * rnd(),
            sp = 90 + 90 * rnd();
          const j = add(x + Math.cos(ang) * 3, y + Math.sin(ang) * 3, Math.cos(ang) * sp, Math.sin(ang) * sp, g2);
          S.vx[i] = -Math.cos(ang) * sp;
          S.vy[i] = 0;
          if (j >= 0) {
            S.cool[j] = t;
            born.push(j);
            const q = S.pk++ % 64;
            S.px[q] = x;
            S.py[q] = y;
            S.pt[q] = t;
            S.pc[q] = S.c[i];
            ev.push([t, "crush", S.nb, g2]);
          }
        }
      } else if (CY + y > 2050 || Math.abs(x) > 700 || CY + y < -400) S.a[i] = 0;
      S.x[i] = x;
      S.y[i] = y;
    }
    let c = 0;
    for (let i = 0; i < S.n; i++) if (S.a[i] === 1) c++;
    S.alive = c;
    if (c > S.shown) S.shown = c;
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
  return { S, ev, stepFrame, snapshot, restore, IY0, IY1, CX, CY, HW, TOPY, FY, PW, PH, REST, HUB, BR, TB, FPS, FULL, GEN };
}
if (typeof module !== "undefined") module.exports = { createArena };
