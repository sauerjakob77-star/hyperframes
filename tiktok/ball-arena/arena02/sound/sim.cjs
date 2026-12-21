// Split Orbit 02 "Gear Jaws": a deterministic 2D ball simulation, shared by the composition (drawing)
// and sound/events.cjs (Node, writes the sound cue list).
// A swarm of balls drifts across the arena as one body. Eight geared jaws sit on the rim; when the
// swarm runs into one, it snaps shut and crushes what it caught. The rest of the swarm breaks loose,
// and a new, bigger swarm in a new colour pops up in the middle. The last (gold) swarm breaks the arena.
function createArena(opts) {
  opts = opts || {};
  const CX = 540,
    CY = 960,
    R = 435,
    BR = 8.5;
  const FPS = 30,
    SUB = 4,
    DT = 1 / (FPS * SUB);
  const NJ = 8,
    L = 96,
    AT = 5,
    GR = 20,
    THO = 0.62,
    THC = 0.06; // jaws: arm length, arm half-thickness, gear radius, open / closed half-angle
  const T_CLOSE = 0.08,
    T_HOLD = 0.42,
    T_OPEN = 0.5,
    SPAWN_DELAY = 0.55;
  const WAVES = [1, 3, 6, 10, 18, 30, 46, 68, 100, 140, 200, 280, 400, 560, 0]; // the last (gold) wave fills the arena up to FULL
  const FULL = opts.FULL || 2150; // balls that pack the arena: 100 %
  const TB = opts.TB || 1e9; // the arena breaks (set from a first run)
  const VMIN = 130,
    VMAX = 650,
    G = 620,
    K = 70,
    D = 9;
  const MAXN = 2400;
  const JA = [],
    JG = [];
  for (let k = 0; k < NJ; k++) {
    const a = ((k + 0.5) / NJ) * Math.PI * 2;
    JA.push(a);
    JG.push([CX + Math.cos(a) * R, CY + Math.sin(a) * R]);
  }

  const S = {
    n: 0,
    t: 0,
    k: 0,
    rng: 20261222 >>> 0,
    x: new Float64Array(MAXN),
    y: new Float64Array(MAXN),
    vx: new Float64Array(MAXN),
    vy: new Float64Array(MAXN),
    c: new Int16Array(MAXN),
    a: new Uint8Array(MAXN),
    born: new Float64Array(MAXN),
    sw: new Uint8Array(MAXN),
    ox: new Float64Array(MAXN),
    oy: new Float64Array(MAXN),
    die: new Float64Array(MAXN),
    dj: new Int8Array(MAXN),
    snapT: new Float64Array(NJ).fill(-9),
    lastJaw: -1,
    aimJ: 0,
    wi: -1,
    has: 0,
    scx: CX,
    scy: CY,
    svx: 0,
    svy: 0,
    srad: 0,
    nextSpawn: 0.25,
    lastSnap: -9,
    lastSpawn: -9,
    broken: 0,
    finalT: -1,
    gq: 0,
    gper: 0,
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
    S.sw[i] = 0;
    return i;
  };
  // hex offsets, nearest first
  const HEX = [];
  {
    const s = 2 * BR + 0.6;
    for (let q = -16; q <= 16; q++)
      for (let r = -16; r <= 16; r++) {
        const x = s * (q + r / 2),
          y = (s * r * Math.sqrt(3)) / 2;
        HEX.push([x, y, x * x + y * y]);
      }
    HEX.sort((a, b) => a[2] - b[2] || a[1] - b[1] || a[0] - b[0]);
  }

  function jawTheta(k, t) {
    const u = t - S.snapT[k];
    if (u < 0 || u > T_CLOSE + T_HOLD + T_OPEN) return THO;
    if (u < T_CLOSE) return THO + (THC - THO) * (u / T_CLOSE);
    if (u < T_CLOSE + T_HOLD) return THC;
    const q = (u - T_CLOSE - T_HOLD) / T_OPEN;
    return THC + (THO - THC) * q * q * (3 - 2 * q);
  }
  function arms(k, t) {
    // two segments [x0,y0,x1,y1] from the gear inward
    const a = JA[k] + Math.PI,
      th = jawTheta(k, t),
      [gx, gy] = JG[k],
      out = [];
    for (const s of [-1, 1]) {
      const b = a + s * th;
      out.push([
        gx + Math.cos(b) * 12,
        gy + Math.sin(b) * 12,
        gx + Math.cos(b) * L,
        gy + Math.sin(b) * L,
      ]);
    }
    return out;
  }

  const aliveCount = () => {
    let c = 0;
    for (let i = 0; i < S.n; i++) if (S.a[i] === 1) c++;
    return c;
  };
  function spawn(t) {
    S.wi++;
    if (S.wi === WAVES.length - 1) {
      // the gold wave: it pours out of the hub until the arena is full
      S.gq = Math.max(0, FULL - aliveCount());
      S.gper = Math.max(1, Math.ceil(S.gq / 110));
      S.lastSpawn = t;
      ev.push([t, "spawn", S.wi, S.gq]);
      return;
    }
    const m = WAVES[S.wi];
    let j;
    do {
      j = Math.floor(rnd() * NJ);
    } while (j === S.lastJaw);
    const miss = S.wi === 7 || S.wi === 11 ? Math.PI / NJ : 0; // every third swarm first bounces off the wall between two jaws
    const ang = Math.atan2(JG[j][1] - CY, JG[j][0] - CX) + miss + (rnd() - 0.5) * 0.16;
    const sp = 235 - 3 * S.wi + 30 * rnd();
    S.aimJ = j;
    S.has = 1;
    S.scx = CX;
    S.scy = CY;
    S.svx = Math.cos(ang) * sp;
    S.svy = Math.sin(ang) * sp;
    S.srad = 0;
    for (let q = 0; q < m; q++) {
      const o = HEX[q];
      const i = add(CX + o[0], CY + o[1], S.svx, S.svy, S.wi);
      if (i < 0) break;
      S.sw[i] = 1;
      S.ox[i] = o[0];
      S.oy[i] = o[1];
      S.srad = Math.max(S.srad, Math.sqrt(o[2]) + BR);
    }
    S.lastSpawn = t;
    ev.push([t, "spawn", S.wi, m]);
  }
  function snap(k, t) {
    S.snapT[k] = t;
    S.lastJaw = k;
    S.lastSnap = t;
    S.has = 0;
    const [gx, gy] = JG[k],
      a = JA[k] + Math.PI;
    let caught = 0;
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1 || !S.sw[i]) continue;
      S.sw[i] = 0;
      const dx = S.x[i] - gx,
        dy = S.y[i] - gy,
        d = Math.hypot(dx, dy);
      let da = Math.atan2(dy, dx) - a;
      da = Math.atan2(Math.sin(da), Math.cos(da));
      if (d < L + 6 && Math.abs(da) < THO + 0.08) {
        S.a[i] = 3;
        S.die[i] = t;
        S.dj[i] = k;
        caught++;
      }
    }
    ev.push([t, "snap", k, caught]);
    if (S.wi < WAVES.length - 1) S.nextSpawn = t + SPAWN_DELAY;
  }

  const CELL = 2 * BR,
    GW = Math.ceil(1080 / CELL) + 2,
    GH = Math.ceil(1920 / CELL) + 2;
  const head = new Int32Array(GW * GH),
    next = new Int32Array(MAXN);

  function step() {
    S.k++;
    S.t = S.k * DT;
    const t = S.t;
    if (!S.broken && S.nextSpawn > 0 && t >= S.nextSpawn) {
      S.nextSpawn = 0;
      spawn(t);
    }
    if (!S.broken && S.gq > 0) {
      for (let q = 0; q < S.gper && S.gq > 0; q++) {
        const an = rnd() * Math.PI * 2,
          rr = 40 * rnd(),
          sp = 260 + 160 * rnd();
        if (
          add(
            CX + Math.cos(an) * rr,
            CY + Math.sin(an) * rr,
            Math.cos(an) * sp,
            Math.sin(an) * sp,
            S.wi,
          ) < 0
        )
          S.gq = 0;
        else S.gq--;
      }
      if (S.gq === 0 && S.finalT < 0) {
        S.finalT = t;
        ev.push([t, "final", -1]);
      }
    }
    if (!S.broken && t >= TB) {
      S.broken = 1;
      ev.push([TB, "break", 1]);
      S.has = 0;
      for (let i = 0; i < S.n; i++)
        if (S.a[i] === 1) {
          S.sw[i] = 0;
          const dx = S.x[i] - CX,
            dy = S.y[i] - CY,
            d = Math.hypot(dx, dy) + 1e-6;
          S.vx[i] += (dx / d) * (150 + 0.35 * d);
          S.vy[i] += (dy / d) * (150 + 0.35 * d) - 160;
        }
    }
    // the swarm body
    if (S.has) {
      S.scx += S.svx * DT;
      S.scy += S.svy * DT;
      const dx = S.scx - CX,
        dy = S.scy - CY,
        d = Math.hypot(dx, dy) + 1e-9;
      if (d + S.srad > R - 4) {
        const nx = dx / d,
          ny = dy / d,
          vn = S.svx * nx + S.svy * ny;
        if (vn > 0) {
          S.svx -= 2 * vn * nx;
          S.svy -= 2 * vn * ny;
          const sp = Math.hypot(S.svx, S.svy),
            j2 = (S.aimJ + 3) % NJ,
            ax = JG[j2][0] - S.scx,
            ay = JG[j2][1] - S.scy,
            al = Math.hypot(ax, ay);
          S.svx = (ax / al) * sp;
          S.svy = (ay / al) * sp;
          S.aimJ = j2;
          ev.push([t, "bump", S.wi]);
        }
      }
      for (let k = 0; k < NJ && S.has; k++) {
        if (t - S.snapT[k] < T_CLOSE + T_HOLD + T_OPEN) continue;
        const [gx, gy] = JG[k];
        if (Math.hypot(S.scx - gx, S.scy - gy) > S.srad + 80) continue;
        for (let i = 0; i < S.n; i++)
          if (S.a[i] === 1 && S.sw[i] && Math.hypot(S.x[i] - gx, S.y[i] - gy) < 64) {
            snap(k, t);
            break;
          }
      }
    }
    // move
    for (let i = 0; i < S.n; i++) {
      const st = S.a[i];
      if (!st) continue;
      if (st === 3) {
        // crushed: dragged into the jaw, then gone
        const [gx, gy] = JG[S.dj[i]],
          u = t - S.die[i];
        S.x[i] += (gx - S.x[i]) * Math.min(1, 9 * DT);
        S.y[i] += (gy - S.y[i]) * Math.min(1, 9 * DT);
        if (u > 0.22) S.a[i] = 0;
        continue;
      }
      if (S.sw[i]) {
        const tx = S.scx + S.ox[i],
          ty = S.scy + S.oy[i];
        S.vx[i] += (K * (tx - S.x[i]) - D * (S.vx[i] - S.svx)) * DT;
        S.vy[i] += (K * (ty - S.y[i]) - D * (S.vy[i] - S.svy)) * DT;
      } else if (S.broken) S.vy[i] += G * DT * Math.min(1, (t - TB) / 1.2);
      else if (S.wi > 0) {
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
            // a swarm member is heavier than a loose ball: it shoves strays aside
            const wi = S.sw[i] && !S.sw[j] ? 0.25 : S.sw[j] && !S.sw[i] ? 1.75 : 1,
              wj = 2 - wi;
            S.x[i] -= nx * ov * wi;
            S.y[i] -= ny * ov * wi;
            S.x[j] += nx * ov * wj;
            S.y[j] += ny * ov * wj;
            const rv = (S.vx[j] - S.vx[i]) * nx + (S.vy[j] - S.vy[i]) * ny;
            if (rv < 0) {
              const imp = -0.95 * rv;
              S.vx[i] -= nx * imp * wi;
              S.vy[i] -= ny * imp * wi;
              S.vx[j] += nx * imp * wj;
              S.vy[j] += ny * imp * wj;
              if (-rv > 140) {
                pairHits++;
                pairMax = Math.max(pairMax, -rv);
              }
            }
          }
        }
    }
    if (pairHits) ev.push([t, "pair", pairMax, pairHits]);
    // jaws and wall
    const solid = !S.broken || t < TB + 0.12;
    const AR = solid ? [] : null;
    if (solid) for (let k = 0; k < NJ; k++) AR.push(arms(k, t));
    for (let i = 0; i < S.n; i++) {
      if (S.a[i] !== 1) continue;
      let x = S.x[i],
        y = S.y[i];
      const rr = Math.hypot(x - CX, y - CY);
      if (solid && rr > R - L - 30)
        for (let k = 0; k < NJ; k++) {
          const [gx, gy] = JG[k];
          if (Math.abs(x - gx) > L + 20 || Math.abs(y - gy) > L + 20) continue;
          for (const sg of AR[k]) {
            const ex = sg[2] - sg[0],
              ey = sg[3] - sg[1],
              ll = ex * ex + ey * ey,
              u = Math.max(0, Math.min(1, ((x - sg[0]) * ex + (y - sg[1]) * ey) / ll));
            const px = sg[0] + ex * u,
              py = sg[1] + ey * u,
              dx = x - px,
              dy = y - py,
              d = Math.hypot(dx, dy) + 1e-9;
            if (d < BR + AT) {
              const nx = dx / d,
                ny = dy / d;
              x = px + nx * (BR + AT);
              y = py + ny * (BR + AT);
              const vn = S.vx[i] * nx + S.vy[i] * ny;
              if (vn < 0) {
                S.vx[i] -= 2 * vn * nx;
                S.vy[i] -= 2 * vn * ny;
                if (-vn > 160) ev.push([t, "arm", -vn]);
              }
            }
          }
          const dx = x - gx,
            dy = y - gy,
            d = Math.hypot(dx, dy) + 1e-9;
          if (d < BR + GR) {
            const nx = dx / d,
              ny = dy / d;
            x = gx + nx * (BR + GR);
            y = gy + ny * (BR + GR);
            const vn = S.vx[i] * nx + S.vy[i] * ny;
            if (vn < 0) {
              S.vx[i] -= 2 * vn * nx;
              S.vy[i] -= 2 * vn * ny;
            }
          }
        }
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
    arms,
    jawTheta,
    CX,
    CY,
    R,
    BR,
    NJ,
    JA,
    JG,
    L,
    AT,
    GR,
    TB,
    FPS,
    WAVES,
    FULL,
    T_CLOSE,
  };
}
if (typeof module !== "undefined") module.exports = { createArena };
