// Tiny deterministic animation engine: keyframe tracks, eases, springs, seeded noise.
// Everything is a pure function of time t (seconds).

const c1 = 1.70158;
export const EASE = {
  lin: (x) => x,
  io: (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
  sine: (x) => -(Math.cos(Math.PI * x) - 1) / 2,
  out: (x) => 1 - Math.pow(1 - x, 3),
  out5: (x) => 1 - Math.pow(1 - x, 5),
  in: (x) => x * x * x,
  in2: (x) => x * x,
  back: (x) => 1 + (c1 + 1) * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2),
  backBig: (x) => 1 + 3.6 * Math.pow(x - 1, 3) + 2.6 * Math.pow(x - 1, 2),
  inBack: (x) => (c1 + 1) * x * x * x - c1 * x * x,
  step: (x) => (x < 1 ? 0 : 1),
};

// keys: [[t, value, ease?], ...] sorted by t. The ease belongs to the segment ENDING at that key.
export function evalKeys(keys, t) {
  if (!keys || keys.length === 0) return undefined;
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    const k1 = keys[i];
    if (t < k1[0]) {
      const k0 = keys[i - 1];
      const span = k1[0] - k0[0];
      const p = span <= 0 ? 1 : (t - k0[0]) / span;
      const e = EASE[k1[2] || "io"](p);
      return k0[1] + (k1[1] - k0[1]) * e;
    }
  }
  return keys[keys.length - 1][1];
}

// Evaluate every channel of an anim object {param: keys} over defaults.
export function evalPose(anim, defaults, t) {
  const p = Object.assign({}, defaults);
  if (anim) {
    for (const k in anim) {
      const v = evalKeys(anim[k], t);
      if (v !== undefined) p[k] = v;
    }
  }
  return p;
}

// Damped spring that follows a target function; integrated from t0 so it is a pure function of t.
export function spring(target, t, { t0 = 0, k = 140, c = 9, dt = 1 / 240 } = {}) {
  let x = target(t0);
  let v = 0;
  const steps = Math.max(0, Math.floor((t - t0) / dt));
  let tt = t0;
  for (let i = 0; i < steps; i++) {
    tt += dt;
    const a = k * (target(tt) - x) - c * v;
    v += a * dt;
    x += v * dt;
  }
  return x;
}

// Smooth bump: 0 outside [a, d], ramps up over [a, b], holds, ramps down over [c, d].
export function bump(t, a, b, c, d) {
  if (t <= a || t >= d) return 0;
  if (t < b) return EASE.sine((t - a) / (b - a));
  if (t <= c) return 1;
  return 1 - EASE.sine((t - c) / (d - c));
}

export function mulberry32(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) | 0;
    let r = Math.imul(s ^ (s >>> 15), 1 | s);
    r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
    return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
  };
}

// Blink curve: list of blink start times, each blink ~0.16 s.
export function blinkAt(t, times, dur = 0.16) {
  let b = 0;
  for (const s of times) {
    if (t >= s && t <= s + dur) {
      const x = (t - s) / dur;
      b = Math.max(b, Math.sin(Math.PI * x));
    }
  }
  return b;
}

export const lerp = (a, b, x) => a + (b - a) * x;
export const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
