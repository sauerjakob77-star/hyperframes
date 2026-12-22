// Split Orbit 10 "Planet Gear": a deterministic 2D ball simulation, shared by the composition (drawing)
// and sound/events.cjs (writes the sound cue list).
// A planet gear rolls around inside a big ring gear. One ball falls in; a ball that gets caught between the
// planet's teeth and the ring's teeth is crushed and splits in two. Slow at first, then the gear chews
// through a growing pile until the arena is packed (100 %), and the ring breaks.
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
    VMAX = 950;
  // the gears: ring pitch radius / teeth, planet pitch radius / teeth (same tooth size), tooth depth
  const RR = 400,
    NR = 48,
    RP = (RR * 16) / 48,
    NP = 16,
    TD = 24,
    RO = RR - RP; // the planet's centre runs on this circle
  const R = RR + TD / 2 + 6; // outer edge of the ring gear body (for drawing and the break)
  const OM = opts.OM || 2.3; // planet orbit speed (rad/s); it spins at -2 x OM about its own centre
  const HUB = 50; // the centre hub carries the % badge
  const CD = opts.CD || 1.2; // a ball can be crushed again only after CD seconds
  const FULL = opts.FULL || 2650;
  const TB = opts.TB || 1e9;
  const MAXN = 3000;
  const sq = (u) => Math.tanh(2.6 * Math.cos(u)) / Math.tanh(2.6); // rounded square wave: +1 gap, -1 tooth
  // the ring's inner surface: tooth tips at RR - TD/2, valleys at RR + TD/2
  const ringR = (th) => RR + (TD / 2) * sq(NR * th);
  // the planet's surface (local angle phi from its centre, spin psi); its teeth sit in the ring's gaps
  const planR = (phi, psi) => RP - (TD / 2) * sq(NP * (phi - psi));

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261230 >>> 0,
    al: opts.AL0 !== undefined ? opts.AL0 : -1.65, // planet orbit angle
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    cool: new Float64Array(MAXN),
    prs: new Float64Array(MAXN),
    // the last crushes, for the bubble rings drawn where a ball split
    px: new Float64Array(64),
    py: new Float64Array(64),
    pt: new Float64Array(64).fill(-9),
    pc: new Int16Array(64),
    pk: 0,
    om: 0,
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
  const add = (x, y, vx, vy) => {
    if (S.n >= MAXN) return -1;
    const i = S.n++;
    S.x[i] = x;
    S.y[i] = y;
    S.vx[i] = vx;
    S.vy[i] = vy;
    S.c[i] = Math.floor(rnd() * 90);
    S.nb++;
    S.a[i] = 1;
    S.born[i] = S.t;
    S.cool[i] = S.t - 9;
    return i;
  };
  add(opts.X0 !== undefined ? opts.X0 : -60, -200, 0, 0); // the first ball, dropped in
  ev.push([0, "start"]);
  const planet = () => {
    const pcx = Math.cos(S.al) * RO,
      pcy = Math.sin(S.al) * RO;
    return { pcx, pcy, psi: -2 * S.al };
  };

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
    // at 100 % the planet winds down and stops, so the packed balls close up behind it
    const om = S.finalT < 0 ? OM : OM * Math.max(0, 1 - (t - S.finalT) / 0.9);
    S.om = om;
    if (!S.broken) S.al += om * DT;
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
    // gravity fades as the arena fills, so at 100 % the balls fill the whole ring instead of one heap
    const gNow = S.broken ? G : G * Math.pow(1 - Math.min(1, S.alive / FULL), 1.2);
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      S.vy[i] += gNow * DT;
      const damp = S.broken ? 0.9995 : 0.9995 - 0.006 * Math.min(1, S.alive / FULL); // a full arena settles instead of sloshing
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
    // planet gear, hub, ring gear; a ball the planet presses into the ring (or into a packed pile) is crushed
    const solid = !S.broken || t < TB + 0.05;
    const P = planet(),
      spin = -2 * S.om,
      ovx = -Math.sin(S.al) * RO * S.om,
      ovy = Math.cos(S.al) * RO * S.om;
    const born = [];
    let gearHit = 0;
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (solid) {
        let touched = 0;
        // the planet
        let qx = x - P.pcx,
          qy = y - P.pcy,
          dp = Math.hypot(qx, qy) + 1e-9;
        if (dp < RP + TD / 2 + BR) {
          const phi = Math.atan2(qy, qx),
            lim = planR(phi, P.psi) + BR;
          if (dp < lim) {
            const nx = qx / dp,
              ny = qy / dp;
            x = P.pcx + nx * lim;
            y = P.pcy + ny * lim;
            const wx = ovx - spin * (y - P.pcy),
              wy = ovy + spin * (x - P.pcx);
            const vr = (S.vx[i] - wx) * nx + (S.vy[i] - wy) * ny;
            if (vr < 0) {
              S.vx[i] -= 1.15 * vr * nx;
              S.vy[i] -= 1.15 * vr * ny;
              if (-vr > 260) gearHit = Math.max(gearHit, -vr);
            }
            touched = 1;
          }
        }
        // the centre hub
        let d = Math.hypot(x, y) + 1e-9;
        if (d < HUB + BR) {
          const nx = x / d,
            ny = y / d,
            vn = S.vx[i] * nx + S.vy[i] * ny;
          x = nx * (HUB + BR);
          y = ny * (HUB + BR);
          if (vn < 0) {
            S.vx[i] -= 1.4 * vn * nx;
            S.vy[i] -= 1.4 * vn * ny;
          }
          d = HUB + BR;
        }
        // the ring
        const th = Math.atan2(y, x),
          lim = ringR(th) - BR;
        let atWall = 0;
        if (d > lim - 1.5) atWall = 1;
        if (d > lim) {
          const nx = x / d,
            ny = y / d,
            vn = S.vx[i] * nx + S.vy[i] * ny;
          x = nx * lim;
          y = ny * lim;
          if (vn > 0) {
            S.vx[i] -= 1.35 * vn * nx;
            S.vy[i] -= 1.35 * vn * ny;
            if (vn > 260) ev.push([t, "wall", vn]);
          }
        }
        // crushed: squeezed between the planet and the ring, or between the planet and a packed pile
        if (!S.broken && touched && (atWall || S.prs[i] > 0.45 * BR) && S.finalT < 0 && t - S.cool[i] > CD && born.length < 6) {
          S.cool[i] = t;
          const ang = rnd() * Math.PI * 2,
            sp = 120 + 120 * rnd();
          // the two halves squirt out sideways
          const j = add(x + Math.cos(ang) * 3, y + Math.sin(ang) * 3, S.vx[i] * 0.5 + Math.cos(ang) * sp, S.vy[i] * 0.5 + Math.sin(ang) * sp);
          S.vx[i] = S.vx[i] * 0.5 - Math.cos(ang) * sp;
          S.vy[i] = S.vy[i] * 0.5 - Math.sin(ang) * sp;
          if (j >= 0) {
            S.cool[j] = t;
            born.push(j);
            const k = S.pk++ % 64;
            S.px[k] = x;
            S.py[k] = y;
            S.pt[k] = t;
            S.pc[k] = S.c[i];
            ev.push([t, "crush", S.nb, atWall]);
          }
        }
      } else if (CY + y > 2050 || Math.abs(x) > 700 || CY + y < -400) S.a[i] = 0;
      S.x[i] = x;
      S.y[i] = y;
    }
    if (gearHit) ev.push([t, "gear", gearHit]);
    // 100 %: the arena is packed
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
  return { S, ev, stepFrame, snapshot, restore, planet, ringR, planR, CX, CY, R, RR, NR, RP, NP, TD, RO, OM, HUB, BR, TB, FPS, FULL };
}
if (typeof module !== "undefined") module.exports = { createArena };
