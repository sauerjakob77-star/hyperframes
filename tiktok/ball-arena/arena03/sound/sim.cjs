// Split Orbit 03 "Spiral Inlet": a deterministic 2D ball simulation, shared by the composition (drawing)
// and sound/events.cjs (Node, writes the sound cue list).
// A spiral wall turns in the middle of the arena like a screw. Its outer end flares into a wide scoop
// that sweeps the ring and shoves balls into the spiral, which carries them inward to the core.
// When the core has swallowed enough balls it bursts, and a bigger wave in a new colour shoots in from
// four gates on the rim. The core swallowing the gold wave breaks the arena.
function createArena(opts) {
  opts = opts || {};
  const CX = 540,
    CY = 960,
    R = 435,
    BR = 8.5;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const RC = 64,
    B = 14,
    TMAX = 3 * Math.PI,
    WT = 4.5; // core radius, spiral pitch per radian, wall turns, wall half-thickness
  const REND = RC + B * TMAX,
    SD = 1.35,
    RTIP = 424; // spiral end radius, scoop angle span, scoop tip radius
  const B2 = (RTIP - REND) / SD;
  const NG = 4,
    GW2 = 30; // gates on the rim and their half-width
  const WAVES = [4, 8, 14, 22, 34, 50, 70, 96, 128, 168, 216, 272, 336, 410, 0]; // the last (gold) wave fills the arena up to FULL
  const QUOTA = [1, 2, 4, 6, 9, 12, 15, 19, 23, 27, 31, 35, 39, 43, 0];
  const FULL = opts.FULL || 2050; // balls that pack the arena: 100 %
  const TB = opts.TB || 1e9;
  const VMIN = 130,
    VMAX = 650,
    G = 620;
  const MAXN = 2400;
  const GA = [];
  for (let k = 0; k < NG; k++) GA.push(-Math.PI / 2 + (k * Math.PI) / 2);

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261223 >>> 0,
    rot: 0,
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    die: new Float64Array(MAXN),
    wi: -1,
    got: 0,
    queue: 0,
    qper: 0,
    lastBoom: -9,
    lastSpawn: -9,
    nextSpawn: 0.2,
    broken: 0,
    finalT: -1,
    eaten: 0,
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
    return i;
  };
  const HOLD = (w) => 0.5 + 0.06 * w; // after a burst the spiral stalls this long while the gates fire
  const ss = (u) => {
    u = Math.max(0, Math.min(1, u));
    return u * u * (3 - 2 * u);
  };
  const spin = (t) => {
    const u = t - S.lastBoom,
      h = HOLD(Math.max(0, S.wi - 1));
    if (u < 0.15) return 1 - ss(u / 0.15);
    if (u < h) return 0;
    return ss((u - h) / 0.4);
  };
  const coreOpen = (t) => t - S.lastBoom > HOLD(Math.max(0, S.wi - 1)) + 0.2;
  const omega = (t) => (3.0 + 0.05 * Math.min(t, 30)) * spin(t); // the spiral speeds up a little as it goes

  // spiral wall in its own frame: r = RC + B*th for th in [0, TMAX], then the scoop r = REND + B2*(th - TMAX) up to TMAX + SD
  function wallR(th) {
    return th <= TMAX ? RC + B * th : REND + B2 * (th - TMAX);
  }
  function spawn(t) {
    S.wi++;
    let m = WAVES[S.wi];
    if (S.wi === WAVES.length - 1) {
      let c = 0;
      for (let i = 0; i < S.n; i++) if (S.a[i] === 1) c++;
      m = Math.max(0, FULL - c); // gold pours in until the arena is packed
    }
    S.queue = m;
    S.qper = Math.max(1, Math.ceil(m / NG / (S.wi === WAVES.length - 1 ? 90 : 40)));
    S.got = 0;
    S.lastSpawn = t;
    ev.push([t, "spawn", S.wi, m]);
  }
  function emit() {
    // the wave streams in through the gates over ~1/3 s
    for (let g = 0; g < NG && S.queue > 0; g++)
      for (let q = 0; q < S.qper && S.queue > 0; q++) {
        const a = GA[g],
          u = (rnd() - 0.5) * 2,
          ta = a + (u * GW2) / R,
          rr = R - BR - 2 - rnd() * 6;
        const sp = 300 + 120 * rnd(),
          dir = a + Math.PI + u * 0.35;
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
  function boom(t) {
    S.lastBoom = t;
    ev.push([t, "boom", S.wi, S.got]);
    if (S.wi === WAVES.length - 1) {
      if (S.finalT < 0) {
        S.finalT = t;
        ev.push([t, "final"]);
      }
      return;
    }
    // the burst shoves the inner balls outward a little
    for (let i = 0; i < S.n; i++)
      if (S.a[i] === 1) {
        const dx = S.x[i] - CX,
          dy = S.y[i] - CY,
          d = Math.hypot(dx, dy) + 1e-6;
        if (d < 200) {
          const k = 140 * (1 - d / 200);
          S.vx[i] += (dx / d) * k;
          S.vy[i] += (dy / d) * k;
        }
      }
    S.nextSpawn = t + 0.12;
  }

  const CELL = 2 * BR,
    GWd = Math.ceil(1080 / CELL) + 2,
    GH = Math.ceil(1920 / CELL) + 2;
  const head = new Int32Array(GWd * GH),
    next = new Int32Array(MAXN);
  const TWO = Math.PI * 2;

  function step() {
    S.k++;
    S.t = S.k * DT;
    const t = S.t,
      w = omega(t);
    if (!S.broken) S.rot += w * DT;
    if (!S.broken && S.nextSpawn > 0 && t >= S.nextSpawn) {
      S.nextSpawn = 0;
      spawn(t);
    }
    if (S.queue > 0 && !S.broken) {
      emit();
      if (S.queue === 0 && S.wi === WAVES.length - 1 && S.finalT < 0) {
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
        S.x[i] += (CX - S.x[i]) * Math.min(1, 12 * DT);
        S.y[i] += (CY - S.y[i]) * Math.min(1, 12 * DT);
        if (u > 0.2) S.a[i] = 0;
        continue;
      }
      if (S.broken) S.vy[i] += G * DT * Math.min(1, (t - TB) / 1.2);
      else {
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
    // spiral, core and wall
    const solid = !S.broken || t < TB + 0.12;
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      let dx = x - CX,
        dy = y - CY,
        r = Math.hypot(dx, dy) + 1e-9;
      if (!S.broken && r < RC - 6 && coreOpen(t) && S.got < QUOTA[S.wi]) {
        // swallowed by the core
        S.a[i] = 3;
        S.die[i] = t;
        S.got++;
        S.eaten++;
        ev.push([t, "eat", S.c[i]]);
        if (S.got >= QUOTA[S.wi]) boom(t);
        continue;
      }
      if (!S.broken && !(coreOpen(t) && S.got < QUOTA[S.wi]) && r < RC + BR) {
        // closed core: solid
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
      if (solid && r < RTIP + BR + WT + 2) {
        let ph = Math.atan2(dy, dx) - S.rot;
        ph = ((ph % TWO) + TWO) % TWO;
        let best = 1e9,
          bk = -1;
        for (let k = 0; k < 3; k++) {
          const th = ph + TWO * k;
          if (th > TMAX + SD) break;
          const wr = wallR(th),
            dd = r - wr;
          if (Math.abs(dd) < Math.abs(best)) {
            best = dd;
            bk = th;
          }
        }
        if (bk >= 0 && Math.abs(best) < BR + WT) {
          const pitch = bk <= TMAX ? B : B2;
          // the wall's normal tilts with its pitch; it moves inward at fixed angle at pitch*omega
          const ux = dx / r,
            uy = dy / r,
            tx = -uy,
            ty = ux,
            tilt = 0; // radial push only: the walls sweep balls inward without dragging them round
          const sgn = best > 0 ? 1 : -1,
            nx = sgn * (ux * Math.cos(tilt) - tx * Math.sin(tilt)),
            ny = sgn * (uy * Math.cos(tilt) - ty * Math.sin(tilt));
          const pen = (BR + WT - Math.abs(best)) * Math.cos(tilt);
          x += nx * pen;
          y += ny * pen;
          const vwx = -ux * pitch * w * Math.cos(tilt),
            vwy = -uy * pitch * w * Math.cos(tilt); // wall velocity, normal part
          const vrel = (S.vx[i] - vwx) * nx + (S.vy[i] - vwy) * ny;
          if (vrel < 0) {
            S.vx[i] -= 1.9 * vrel * nx;
            S.vy[i] -= 1.9 * vrel * ny;
            if (-vrel > 170) ev.push([t, "spiral", -vrel]);
          }
        }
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
    spin,
    coreOpen,
    snapshot,
    restore,
    wallR,
    CX,
    CY,
    R,
    BR,
    RC,
    B,
    TMAX,
    SD,
    REND,
    RTIP,
    WT,
    GA,
    GW2,
    NG,
    TB,
    FPS,
    WAVES,
    FULL,
    QUOTA,
  };
}
if (typeof module !== "undefined") module.exports = { createArena };
