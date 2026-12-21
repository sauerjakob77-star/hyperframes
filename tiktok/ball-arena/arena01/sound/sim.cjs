// Ball arena: a deterministic 2D ball simulation. Shared by the composition (drawing) and by
// sound/events.cjs (Node, writes the sound cue list), so picture and sound come from the same run.
// The machine: two half-shells slide together on a rod every P seconds, close into a ring around
// the balls in the middle, press them (BOOM) and twice as many balls of a new colour shoot out at
// the top and bottom of the arena, flying back towards the middle for the next catch.
function createArena() {
  const CX = 540,
    CY = 960,
    R = 435,
    BR = 8.5;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const RH = 100,
    ATH = 6,
    RS = 90,
    ROD = 6; // shell arc radius, arc half-thickness, solid radius
  const OPEN = 300,
    PGAP = 42,
    PPRESS = 5; // open offset, chamber half-gap, gap when pressed
  const P = 2.0,
    T0 = -0.55; // cycle length, cycle phase
  const C_CLOSE0 = 0.55,
    C_SHUT = 1.05,
    C_BOOM = 1.35,
    C_OPEN0 = 1.45,
    C_OPEN1 = 1.9;
  const TB = 29.6; // the arena breaks open
  const LASTBOOM = TB - 1.4;
  const VMIN = 150,
    VMAX = 700,
    G = 620;
  const MAXN = 2300,
    CAPN = 1950;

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
    cyc: -99,
    trapN: 0,
    lastBoom: -9,
    boomN: 0,
    emitN: 0,
    emitDone: 0,
    emitT0: -9,
    emitDur: 0.4,
    emitCol: 0,
    broken: 0,
  };
  const ev = []; // sound cues: [t, kind, strength, extra]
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
    if (i < 0) return;
    S.x[i] = x;
    S.y[i] = y;
    S.vx[i] = vx;
    S.vy[i] = vy;
    S.c[i] = c;
    S.a[i] = 1;
    S.born[i] = S.t;
  };
  add(CX + 4, CY - 6, 24, 15, 0);

  const eio = (u) => (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2);

  // machine pose at time t: off = distance of each shell's centre from CX, p = chamber half-gap
  function mach(t) {
    const k = Math.floor((t - T0) / P),
      u = t - T0 - k * P,
      active = T0 + k * P + C_BOOM <= LASTBOOM;
    let off = OPEN,
      p = PGAP;
    if (active) {
      if (u >= C_CLOSE0 && u < C_SHUT) off = OPEN * (1 - eio((u - C_CLOSE0) / (C_SHUT - C_CLOSE0)));
      else if (u >= C_SHUT && u < C_OPEN0) off = 0;
      else if (u >= C_OPEN0 && u < C_OPEN1) off = OPEN * eio((u - C_OPEN0) / (C_OPEN1 - C_OPEN0));
      if (u >= C_SHUT && u < C_BOOM) {
        const q = (u - C_SHUT) / (C_BOOM - C_SHUT);
        p = PGAP - (PGAP - PPRESS) * q * q;
      } else if (u >= C_BOOM && u < C_OPEN0) p = PPRESS;
      else if (u >= C_OPEN0 && u < C_OPEN0 + 0.2)
        p = PPRESS + (PGAP - PPRESS) * eio((u - C_OPEN0) / 0.2);
    }
    return { off, p, k, u, active };
  }

  // spatial grid
  const CELL = 2 * BR,
    GW = Math.ceil(1080 / CELL) + 2,
    GH = Math.ceil(1920 / CELL) + 2;
  const head = new Int32Array(GW * GH),
    next = new Int32Array(MAXN);

  function boom(t) {
    let n = 0;
    for (let i = 0; i < S.n; i++)
      if (S.a[i] === 2) {
        S.a[i] = 0;
        n++;
      }
    if (n === 0) {
      ev.push([t, "empty", 0]);
      return;
    }
    let alive = 0;
    for (let i = 0; i < S.n; i++) if (S.a[i] === 1) alive++;
    const m = Math.max(
      2,
      Math.min(Math.round(n * (2 + 0.32 * Math.max(0, S.wi - 3))), CAPN - alive, 480),
    );
    S.wi++;
    S.lastBoom = t;
    S.boomN = n;
    S.emitN = m;
    S.emitDone = 0;
    S.emitT0 = t;
    S.emitDur = Math.min(0.55, 0.06 + m / 900);
    S.emitCol = S.wi;
    ev.push([t, "boom", n, m]);
  }

  function step() {
    S.k++;
    S.t = S.k * DT;
    const t = S.t;
    const M = mach(t),
      M0 = mach(t - DT),
      vOff = (M.off - M0.off) / DT,
      vP = (M.p - M0.p) / DT;
    // ---- the catch: when the ring shuts, everything inside it is trapped
    if (M.active && M.u >= C_SHUT && M.k !== S.cyc) {
      S.cyc = M.k;
      let n = 0;
      for (let i = 0; i < S.n; i++)
        if (
          S.a[i] === 1 &&
          Math.abs(S.x[i] - CX) < PGAP &&
          Math.hypot(S.x[i] - CX, S.y[i] - CY) < RH - ATH
        ) {
          S.a[i] = 2;
          n++;
        }
      S.trapN = n;
      ev.push([t, "shut", n]);
    }
    if (M.active && M.u >= C_BOOM && S.cyc === M.k && S.trapN >= 0) {
      boom(t);
      S.trapN = -1;
    }
    if (M.active && Math.abs(M.u - C_OPEN0) < DT * 0.5) ev.push([t, "open", 0]);
    // ---- new balls shoot out at the top and bottom, aimed back at the middle
    if (S.emitDone < S.emitN) {
      const target = Math.floor(S.emitN * Math.min(1, (t - S.emitT0) / S.emitDur + 1e-9));
      const spread = Math.min(1, S.emitN / 40);
      while (S.emitDone < target) {
        const top = S.emitDone % 2 === 0,
          dir = top ? 1 : -1;
        const sx = CX + (rnd() - 0.5) * 2 * 150 * spread,
          sy = CY - dir * (R - BR - 8 - 30 * spread * rnd());
        let ang = Math.atan2(CY - sy, CX - sx) + (rnd() - 0.5) * 0.9 * spread;
        const sp = 245 + 60 * rnd() * spread;
        add(sx, sy, Math.cos(ang) * sp, Math.sin(ang) * sp, S.emitCol);
        S.emitDone++;
        if (S.emitDone % 4 === 1) ev.push([t, "emit", S.emitCol]);
      }
    }
    if (!S.broken && t >= TB) {
      S.broken = 1;
      ev.push([TB, "break", 1]);
      for (let i = 0; i < S.n; i++)
        if (S.a[i]) {
          S.a[i] = 1;
          const dx = S.x[i] - CX,
            dy = S.y[i] - CY,
            d = Math.hypot(dx, dy) + 1e-6;
          S.vx[i] += (dx / d) * (150 + 0.35 * d);
          S.vy[i] += (dy / d) * (150 + 0.35 * d) - 160;
        }
    }
    // ---- move
    for (let i = 0; i < S.n; i++) {
      if (!S.a[i]) continue;
      if (S.a[i] === 2) {
        // trapped: squeezed towards the seam while it presses
        S.x[i] += (CX - S.x[i]) * Math.min(1, ((6 * DT * (PGAP - M.p)) / PGAP) * 4);
        S.vx[i] *= 0.9;
        S.vy[i] *= 0.9;
        S.y[i] += S.vy[i] * DT;
        continue;
      }
      if (S.broken) S.vy[i] += G * DT * Math.min(1, (t - TB) / 1.2);
      else if (S.wi > 0) {
        const s = Math.hypot(S.vx[i], S.vy[i]);
        if (s < VMIN) {
          if (s < 1) S.vx[i] = VMIN * 0.7;
          else {
            const k = 1 + (0.03 * (VMIN - s)) / VMIN;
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
      if (S.a[i] !== 1) continue;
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
      if (S.a[i] !== 1) continue;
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
    // ---- machine and wall
    const solid = !S.broken || t < TB + 0.12;
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      if (solid)
        for (const side of [-1, 1]) {
          const hx = CX + side * M.off,
            pv = side * vOff; // shell centre and its x-velocity
          // local frame: lx points away from the middle
          let lx = (x - hx) * side,
            ly = y - CY;
          let lvx = S.vx[i] * side - side * pv,
            lvy = S.vy[i];
          // thin arc: radius RH, on the outer side (|angle| <= 90 deg)
          const d = Math.hypot(lx, ly) + 1e-9;
          if (lx >= 0 && Math.abs(d - RH) < BR + ATH) {
            const sg = d >= RH ? 1 : -1,
              nx = (sg * lx) / d,
              ny = (sg * ly) / d;
            lx = (lx / d) * (RH + sg * (BR + ATH));
            ly = (ly / d) * (RH + sg * (BR + ATH));
            const vn = lvx * nx + lvy * ny;
            if (vn < 0) {
              lvx -= 2 * vn * nx;
              lvy -= 2 * vn * ny;
              if (-vn > 150) ev.push([t, "shell", -vn]);
            }
          } else if (lx < 0) {
            // the arc's tips
            for (const ty of [-RH, RH]) {
              const ex = lx,
                ey = ly - ty,
                ed = Math.hypot(ex, ey) + 1e-9;
              if (ed < BR + ATH) {
                const nx = ex / ed,
                  ny = ey / ed,
                  vn = lvx * nx + lvy * ny;
                lx = nx * (BR + ATH);
                ly = ty + ny * (BR + ATH);
                if (vn < 0) {
                  lvx -= 2 * vn * nx;
                  lvy -= 2 * vn * ny;
                }
              }
            }
          }
          // solid half-moon: lx >= p, inside radius RS
          {
            const dd = Math.hypot(lx, ly) + 1e-9,
              sPlate = M.p - lx,
              sDisc = dd - RS,
              sd = Math.max(sPlate, sDisc);
            if (sd < BR) {
              let nx, ny;
              if (sPlate > sDisc) {
                nx = -1;
                ny = 0;
              } else {
                nx = lx / dd;
                ny = ly / dd;
              }
              const push = BR - sd;
              lx += nx * push;
              ly += ny * push;
              const vn = lvx * nx + lvy * ny;
              if (vn < 0) {
                lvx -= 2 * vn * nx;
                lvy -= 2 * vn * ny;
                if (-vn > 150) ev.push([t, "plate", -vn]);
              }
              if (sPlate > sDisc && M.p < PGAP - 0.5) lvx -= Math.max(0, -vP) * 0; // pressing is handled on trapped balls
            }
          }
          x = hx + side * lx;
          y = CY + ly;
          S.vx[i] = side * lvx + pv;
          S.vy[i] = lvy;
        }
      // the rod, outside the shells
      if (solid && Math.abs(x - CX) > M.off + RH + ATH && Math.abs(x - CX) < R) {
        const dy = y - CY,
          m = ROD + BR;
        if (Math.abs(dy) < m) {
          const sg = dy >= 0 ? 1 : -1;
          y = CY + sg * m;
          if (S.vy[i] * sg < 0) {
            if (Math.abs(S.vy[i]) > 150) ev.push([t, "rod", Math.abs(S.vy[i])]);
            S.vy[i] = -S.vy[i];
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
            if (vn > 120) ev.push([t, "wall", vn]);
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
    mach,
    CX,
    CY,
    R,
    BR,
    RH,
    ATH,
    RS,
    ROD,
    PGAP,
    OPEN,
    P,
    T0,
    C_BOOM,
    C_SHUT,
    TB,
    FPS,
  };
}
if (typeof module !== "undefined") module.exports = { createArena };
