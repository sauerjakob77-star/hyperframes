// Split Orbit 11 "Pendulum": a deterministic 2D ball simulation, shared by the composition (drawing)
// and sound/events.cjs (writes the sound cue list).
// A fan-shaped arena hangs from a pivot; a long bar swings in it like a pendulum, from wall to wall.
// A ball the bar crushes against a wall, the floor or a packed pile splits in two, and every split
// takes the next colour. Slow at first, then the fan fills up until it is packed (100 %) and bursts.
// Coordinates: origin at the pivot (the fan's apex), y down; the fan opens downwards.
function createArena(opts) {
  opts = opts || {};
  const CX = 540,
    CY = 550, // the pivot on screen
    BR = 7.5;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const NPASS = 4;
  const G = 800,
    VMAX = 950;
  const HA = (30 * Math.PI) / 180, // half the fan's opening angle
    L = 860, // fan radius (pivot to floor)
    BL = L - 20, // bar length: its tip brushes the balls lying on the floor
    AT = 10, // bar half-thickness
    AMP = HA - 0.016, // swing amplitude: the bar's tip just about meets each wall
    WS = opts.WS || (2 * Math.PI) / 2.6; // swing rate (one swing there and back in 2.6 s)
  const ca = Math.cos(HA),
    sa = Math.sin(HA);
  const HUB = 40; // the pivot disc carries the % badge
  const CD = opts.CD || 2.0;
  const FULL = opts.FULL || 2000;
  const TB = opts.TB || 1e9;
  const MAXN = 2400;
  // colour by generation: every split moves one step along this list (hue index of 90 steps)
  const GEN = [46, 54, 32, 21, 13, 7, 0, 80, 70];

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261231 >>> 0,
    th: 0,
    thd: 0,
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    gen: new Int8Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    cool: new Float64Array(MAXN),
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
    if (S.n >= MAXN) return -1;
    const i = S.n++;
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
  add(opts.X0 !== undefined ? opts.X0 : 60, L - 60, 0, 0, 0); // the first ball, near the floor
  ev.push([0, "start"]);
  const PH = opts.PH !== undefined ? opts.PH : -Math.PI / 2; // the bar starts at the left wall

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
    // the bar swings; at 100 % it winds down and stops, so the packed balls settle
    if (!S.broken) {
      if (S.finalT < 0) {
        const thNew = AMP * Math.sin(WS * t + PH);
        S.thd = (thNew - S.th) / DT;
        S.th = thNew;
      } else {
        S.thd *= Math.max(0, 1 - DT / Math.max(DT, 1.0 - (t - S.finalT)));
        const nt = S.th + S.thd * DT;
        if (Math.abs(nt) > AMP) S.thd = 0;
        else S.th = nt;
      }
    }
    if (!S.broken && t >= TB) {
      S.broken = 1;
      ev.push([TB, "break", 1]);
      for (let i = 0; i < S.n; i++)
        if (S.a[i] === 1) {
          const dx = S.x[i],
            dy = S.y[i] - L * 0.6,
            d = Math.hypot(dx, dy) + 1e-6;
          S.vx[i] += (dx / d) * (140 + 0.5 * d);
          S.vy[i] += (dy / d) * (140 + 0.5 * d) - 150;
        }
    }
    const gNow = S.broken ? G : G * Math.pow(1 - Math.min(1, S.alive / FULL), 1.2);
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      S.vy[i] += gNow * DT;
      const damp = S.broken ? 0.9995 : 0.9995 - 0.006 * Math.min(1, S.alive / FULL);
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
          cy = Math.floor((S.y[i] + OFF / 2) / CELL) + 1;
        if (cx < 0 || cy < 0 || cx >= GWd || cy >= GH) continue;
        const h = cy * GWd + cx;
        next[i] = head[h];
        head[h] = i;
      }
      for (let i = 0; i < S.n; i++) {
        if (S.a[i] !== 1) continue;
        const cx = Math.floor((S.x[i] + OFF) / CELL) + 1,
          cy = Math.floor((S.y[i] + OFF / 2) / CELL) + 1;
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
    // the bar, the two walls, the floor; a ball the bar presses against any of them is crushed
    const solid = !S.broken;
    const ux = Math.sin(S.th),
      uy = Math.cos(S.th);
    const born = [];
    let barHit = 0;
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (solid) {
        let touched = 0;
        // the bar (a capsule from the pivot)
        const k = Math.max(0, Math.min(BL, x * ux + y * uy)),
          bx = ux * k,
          by = uy * k,
          qx = x - bx,
          qy = y - by,
          dq = Math.hypot(qx, qy) + 1e-9;
        if (dq < BR + AT) {
          const nx = qx / dq,
            ny = qy / dq;
          x = bx + nx * (BR + AT);
          y = by + ny * (BR + AT);
          const wx = k * S.thd * Math.cos(S.th),
            wy = -k * S.thd * Math.sin(S.th);
          const vr = (S.vx[i] - wx) * nx + (S.vy[i] - wy) * ny;
          if (vr < 0) {
            S.vx[i] -= 1.2 * vr * nx;
            S.vy[i] -= 1.2 * vr * ny;
            if (-vr > 240) barHit = Math.max(barHit, -vr);
          }
          touched = 1;
        }
        // the pivot disc
        let d = Math.hypot(x, y) + 1e-9;
        if (d < HUB + BR) {
          x = (x / d) * (HUB + BR);
          y = (y / d) * (HUB + BR);
        }
        let atWall = 0;
        // right wall, left wall: keep the ball on the inside of each
        for (const sg of [1, -1]) {
          const dw = sg * x * ca - y * sa;
          if (dw > -BR - 1.5) atWall = 1;
          if (dw > -BR) {
            const nx = sg * ca,
              ny = -sa,
              push = dw + BR,
              vn = S.vx[i] * nx + S.vy[i] * ny;
            x -= nx * push;
            y -= ny * push;
            if (vn > 0) {
              S.vx[i] -= 1.35 * vn * nx;
              S.vy[i] -= 1.35 * vn * ny;
              if (vn > 260) ev.push([t, "wall", vn]);
            }
          }
        }
        // the floor (an arc around the pivot)
        d = Math.hypot(x, y) + 1e-9;
        if (d > L - BR - 1.5) atWall = 1;
        if (d > L - BR) {
          const nx = x / d,
            ny = y / d,
            vn = S.vx[i] * nx + S.vy[i] * ny;
          x = nx * (L - BR);
          y = ny * (L - BR);
          if (vn > 0) {
            S.vx[i] -= 1.35 * vn * nx;
            S.vy[i] -= 1.35 * vn * ny;
            if (vn > 260) ev.push([t, "wall", vn]);
          }
        }
        if (touched && (atWall || S.prs[i] > 0.45 * BR) && S.finalT < 0 && t - S.cool[i] > CD && born.length < 6) {
          S.cool[i] = t;
          const g2 = S.gen[i] + 1; // the new half moves one colour on; the old one keeps its colour
          const ang = rnd() * Math.PI * 2,
            sp = 110 + 110 * rnd();
          const j = add(x + Math.cos(ang) * 3, y + Math.sin(ang) * 3, S.vx[i] * 0.5 + Math.cos(ang) * sp, S.vy[i] * 0.5 + Math.sin(ang) * sp, g2);
          S.vx[i] = S.vx[i] * 0.5 - Math.cos(ang) * sp;
          S.vy[i] = S.vy[i] * 0.5 - Math.sin(ang) * sp;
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
    if (barHit) ev.push([t, "bar", barHit]);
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
  return { S, ev, stepFrame, snapshot, restore, CX, CY, HA, L, BL, AT, HUB, BR, TB, FPS, FULL, GEN };
}
if (typeof module !== "undefined") module.exports = { createArena };
