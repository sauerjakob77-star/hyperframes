/* eslint-disable no-unused-vars -- a fragment joined into one script by tools/build.py; helpers are shared across episodes */
// ================= GLOW MONEY look: black, dot grid, soft white glow, pawn pictograms, cards =================
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const lerp = (a, b, u) => a + (b - a) * u;
const sstep = (x) => {
  x = clamp(x, 0, 1);
  return x * x * (3 - 2 * x);
};
const eo = (x) => 1 - Math.pow(1 - clamp(x, 0, 1), 3);
const eio = (x) => {
  x = clamp(x, 0, 1);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
const bko = (x) => {
  x = clamp(x, 0, 1);
  const c1 = 1.7,
    c3 = c1 + 1;
  return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2);
};
const hash = (k) => {
  const s = Math.sin(k * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};
const cv = document.getElementById("v-c"),
  g = cv.getContext("2d");
const SANS = "Inter, 'Helvetica Neue', Arial, sans-serif";
const MID = 540,
  WHITE = "#f5f5f3",
  GREY = "#8d8f94",
  DIM = "#4a4c51",
  GOLD = "#ffc94a",
  BG = "#060607";
// timing of the voice lines
const LN = Object.fromEntries(TIM.map((l) => [l.id, l]));
const S = (id) => LN[id].start,
  E = (id) => LN[id].end;
const W = (id, prefix, n) => {
  const ws = LN[id].words.filter((x) =>
    x.w
      .toLowerCase()
      .replace(/[^a-z0-9]/g, "")
      .startsWith(prefix.toLowerCase()),
  );
  const w = ws[n || 0];
  return w ? w.s : LN[id].start;
};
// in/out envelope: rises over `a` s after t0, falls over `b` s before t1
const io = (t, t0, t1, a, b) =>
  sstep((t - t0) / (a || 0.35)) * (t1 == null ? 1 : 1 - sstep((t - t1 + (b || 0.3)) / (b || 0.3)));
const at = (t, t0, d) => clamp((t - t0) / (d || 0.4), 0, 1);

// ---------- background: near black, faint dot grid, a soft centre light and drifting bokeh ----------
const background = (t) => {
  g.fillStyle = BG;
  g.fillRect(0, 0, 1080, 1920);
  const c = g.createRadialGradient(540, 860, 60, 540, 860, 1050);
  c.addColorStop(0, "rgba(255,255,255,0.075)");
  c.addColorStop(0.55, "rgba(255,255,255,0.025)");
  c.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = c;
  g.fillRect(0, 0, 1080, 1920);
  g.fillStyle = "rgba(255,255,255,0.075)";
  for (let y = 18; y < 1920; y += 40) for (let x = 20; x < 1080; x += 40) g.fillRect(x, y, 2, 2);
  for (let k = 0; k < 7; k++) {
    const x = ((hash(k) * 1300 + t * (6 + 10 * hash(k + 9)) * (k % 2 ? 1 : -1)) % 1300) - 110,
      y = 250 + hash(k + 3) * 1450 + 30 * Math.sin(t * 0.3 + k),
      r = 70 + 120 * hash(k + 5);
    const b = g.createRadialGradient(x, y, 0, x, y, r);
    b.addColorStop(0, "rgba(255,255,255," + (0.025 + 0.025 * hash(k + 7)) + ")");
    b.addColorStop(0.7, "rgba(255,255,255,0.012)");
    b.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = b;
    g.beginPath();
    g.arc(x, y, r, 0, 7);
    g.fill();
  }
};
const vignette = () => {
  const v = g.createRadialGradient(540, 960, 500, 540, 960, 1250);
  v.addColorStop(0, "rgba(0,0,0,0)");
  v.addColorStop(1, "rgba(0,0,0,0.55)");
  g.fillStyle = v;
  g.fillRect(0, 0, 1080, 1920);
};

// ---------- text ----------
const text = (s, x, y, size, o) => {
  o = o || {};
  const a = o.a == null ? 1 : o.a;
  if (a <= 0) return 0;
  g.save();
  g.globalAlpha = a;
  g.font = (o.w || 800) + " " + size + "px " + SANS;
  g.letterSpacing = (o.ls == null ? 0 : o.ls) + "px";
  g.textAlign = o.al || "center";
  g.textBaseline = "middle";
  const col = o.col || WHITE;
  if (o.glow !== 0) {
    g.shadowColor = o.gcol || "rgba(255,255,255,0.55)";
    g.shadowBlur = o.glow || 18;
  }
  g.fillStyle = col;
  g.fillText(s, x, y);
  const w = g.measureText(s).width;
  g.restore();
  return w;
};
const label = (s, x, y, o) =>
  text(
    s.toUpperCase(),
    x,
    y,
    (o && o.size) || 22,
    Object.assign({ w: 700, ls: 5, col: GREY, glow: 0 }, o || {}),
  );
// a white pill with dark small caps, like a tag
const pill = (s, x, y, a, o) => {
  if (a <= 0) return;
  o = o || {};
  const size = o.size || 24,
    k = 0.85 + 0.15 * eo(a);
  g.save();
  g.font = "800 " + size + "px " + SANS;
  g.letterSpacing = "4px";
  const w = g.measureText(s.toUpperCase()).width + size * 1.6;
  g.restore();
  g.save();
  g.globalAlpha = clamp(a, 0, 1);
  g.translate(x, y);
  g.scale(k, k);
  g.shadowColor = "rgba(255,255,255,0.6)";
  g.shadowBlur = 22;
  g.fillStyle = o.fill || WHITE;
  g.beginPath();
  g.roundRect(-w / 2, -size * 0.95, w, size * 1.9, size * 0.95);
  g.fill();
  g.restore();
  g.save();
  g.translate(x, y);
  g.scale(k, k);
  text(s.toUpperCase(), 0, 1, size, {
    w: 800,
    ls: 4,
    col: o.tcol || "#0b0b0d",
    glow: 0,
    a: clamp(a, 0, 1),
  });
  g.restore();
};
// a rounded card with a small label, glowing outline when lit
const card = (x, y, w, h, a, o) => {
  if (a <= 0) return;
  o = o || {};
  const k = 0.92 + 0.08 * eo(a);
  g.save();
  g.globalAlpha = clamp(a, 0, 1);
  g.translate(x, y);
  g.scale(k, k);
  g.fillStyle = o.fill || "rgba(14,14,16,0.92)";
  g.beginPath();
  g.roundRect(-w / 2, -h / 2, w, h, o.r || 34);
  g.fill();
  if (o.lit !== false) {
    g.shadowColor = "rgba(255,255,255,0.75)";
    g.shadowBlur = o.lit === 2 ? 34 : 20;
  }
  g.strokeStyle = o.lit === false ? "rgba(255,255,255,0.28)" : "rgba(255,255,255,0.95)";
  g.lineWidth = o.lw || 4;
  g.beginPath();
  g.roundRect(-w / 2, -h / 2, w, h, o.r || 34);
  g.stroke();
  g.restore();
  if (o.label) {
    g.save();
    g.translate(x, y);
    g.scale(k, k);
    label(o.label, 0, -h / 2 + 44, { a: clamp(a, 0, 1) });
    g.restore();
  }
};
// a glowing white ball with a dark value inside (money)
const ball = (s, x, y, r, a, o) => {
  if (a <= 0 || r <= 0) return;
  o = o || {};
  g.save();
  g.globalAlpha = clamp(a, 0, 1);
  const h = g.createRadialGradient(x, y, r * 0.6, x, y, r * 2.4);
  h.addColorStop(0, "rgba(255,255,255,0.22)");
  h.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = h;
  g.beginPath();
  g.arc(x, y, r * 2.4, 0, 7);
  g.fill();
  g.shadowColor = "rgba(255,255,255,0.9)";
  g.shadowBlur = 40;
  g.fillStyle = o.fill || WHITE;
  g.beginPath();
  g.arc(x, y, r, 0, 7);
  g.fill();
  g.restore();
  if (s) text(s, x, y + 2, o.size || r * 0.36, { col: "#111", glow: 0, a: clamp(a, 0, 1) });
};
// the pawn pictogram: round head over a bell-shaped body, standing on (x, y)
const person = (x, y, s, o) => {
  o = o || {};
  const a = o.a == null ? 1 : o.a;
  if (a <= 0) return;
  const col = o.col || WHITE,
    hw = 46 * s,
    bh = 112 * s,
    hr = 31 * s,
    hy = y - bh - hr - 12 * s;
  g.save();
  g.globalAlpha = clamp(a, 0, 1);
  g.fillStyle = col;
  if (o.glow !== 0) {
    g.shadowColor = o.gcol || "rgba(255,255,255,0.8)";
    g.shadowBlur = (o.glow || 30) * s;
  }
  g.beginPath();
  g.moveTo(x - hw, y);
  g.lineTo(x - hw, y - bh + hw);
  g.arc(x, y - bh + hw, hw, Math.PI, 0);
  g.lineTo(x + hw, y);
  g.closePath();
  g.fill();
  g.beginPath();
  g.arc(x + (o.look || 0) * 4 * s, hy, hr, 0, 7);
  g.fill();
  if (o.cap) {
    g.fillStyle = col;
    g.beginPath();
    g.moveTo(x - 50 * s, hy - 26 * s);
    g.lineTo(x, hy - 44 * s);
    g.lineTo(x + 50 * s, hy - 26 * s);
    g.lineTo(x, hy - 10 * s);
    g.closePath();
    g.fill();
  }
  g.restore();
  return { head: [x, hy], top: hy - hr, hand: [x + hw, y - bh * 0.55] };
};
// a line on the ground, solid or dashed
const ground = (x0, x1, y, a, dashed) => {
  if (a <= 0) return;
  g.save();
  g.globalAlpha = a;
  g.strokeStyle = "rgba(255,255,255,0.55)";
  g.lineWidth = 3;
  if (dashed) g.setLineDash([14, 12]);
  g.beginPath();
  g.moveTo(x0, y);
  g.lineTo(x1, y);
  g.stroke();
  g.restore();
};
const glowLine = (pts, a, o) => {
  if (a <= 0 || pts.length < 2) return;
  o = o || {};
  g.save();
  g.globalAlpha = a;
  g.strokeStyle = o.col || WHITE;
  g.lineWidth = o.lw || 5;
  g.lineCap = "round";
  g.lineJoin = "round";
  g.shadowColor = "rgba(255,255,255,0.9)";
  g.shadowBlur = o.blur == null ? 16 : o.blur;
  if (o.dash) g.setLineDash(o.dash);
  g.beginPath();
  g.moveTo(pts[0][0], pts[0][1]);
  for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]);
  g.stroke();
  g.restore();
};
const dot = (x, y, r, a) => {
  if (a <= 0) return;
  g.save();
  g.globalAlpha = a;
  const h = g.createRadialGradient(x, y, 0, x, y, r * 5);
  h.addColorStop(0, "rgba(255,255,255,0.55)");
  h.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = h;
  g.beginPath();
  g.arc(x, y, r * 5, 0, 7);
  g.fill();
  g.fillStyle = WHITE;
  g.beginPath();
  g.arc(x, y, r, 0, 7);
  g.fill();
  g.restore();
};
// an expanding ring, for an arrival
const ring = (x, y, t, t0, r0, r1, a) => {
  const u = (t - t0) / 0.7;
  if (u < 0 || u > 1) return;
  g.save();
  g.globalAlpha = (a == null ? 1 : a) * (1 - u);
  g.strokeStyle = WHITE;
  g.lineWidth = 4;
  g.shadowColor = WHITE;
  g.shadowBlur = 18;
  g.beginPath();
  g.arc(x, y, lerp(r0, r1, eo(u)), 0, 7);
  g.stroke();
  g.restore();
};
// a cross drawn over something (two strokes)
const cross = (x, y, r, u, a) => {
  if (u <= 0) return;
  const u1 = clamp(u * 2, 0, 1),
    u2 = clamp(u * 2 - 1, 0, 1);
  glowLine(
    [
      [x - r, y - r],
      [x - r + 2 * r * u1, y - r + 2 * r * u1],
    ],
    a,
    { lw: 8 },
  );
  if (u2 > 0)
    glowLine(
      [
        [x + r, y - r],
        [x + r - 2 * r * u2, y - r + 2 * r * u2],
      ],
      a,
      { lw: 8 },
    );
};
const check = (x, y, r, u, a) => {
  if (u <= 0) return;
  const p1 = [x - r, y],
    p2 = [x - r * 0.3, y + r * 0.7],
    p3 = [x + r, y - r * 0.8];
  const u1 = clamp(u * 2, 0, 1),
    u2 = clamp(u * 2 - 1, 0, 1);
  const pts = [p1, [lerp(p1[0], p2[0], u1), lerp(p1[1], p2[1], u1)]];
  if (u2 > 0) pts.push([lerp(p2[0], p3[0], u2), lerp(p2[1], p3[1], u2)]);
  glowLine(pts, a, { lw: 9 });
};
const money = (v) => "$" + Math.round(v).toLocaleString("en-US");
const money2 = (v) =>
  "$" + v.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
// the closing statement: two lines, the second gold
const statement = (t, l1, l2, t1, t2, y) => {
  y = y || 560;
  const a1 = at(t, t1, 0.45),
    a2 = at(t, t2, 0.45);
  const fit = (s) => {
    g.save();
    g.font = "800 66px " + SANS;
    const w = g.measureText(s).width;
    g.restore();
    return Math.min(66, (66 * 960) / w);
  };
  const z = Math.min(fit(l1), fit(l2));
  text(l1, MID, y + 14 * (1 - eo(a1)), z, { a: a1, glow: 22 });
  text(l2, MID, y + z * 1.4 + 14 * (1 - eo(a2)), z, {
    a: a2,
    col: GOLD,
    gcol: "rgba(255,201,74,0.7)",
    glow: 26,
  });
};

// ---------- icons ----------
const outlined = (a, lit, fn) => {
  g.save();
  g.globalAlpha = clamp(a, 0, 1);
  g.lineWidth = 4;
  g.strokeStyle = WHITE;
  g.fillStyle = "rgba(14,14,16,0.95)";
  if (lit !== false) {
    g.shadowColor = "rgba(255,255,255,0.8)";
    g.shadowBlur = 20;
  }
  fn();
  g.restore();
};
const creditCard = (x, y, w, a, o) => {
  if (a <= 0) return;
  o = o || {};
  const h = w * 0.63;
  g.save();
  g.translate(x, y);
  g.rotate(o.rot || 0);
  g.scale(o.k || 1, o.k || 1);
  outlined(a, o.lit, () => {
    g.beginPath();
    g.roundRect(-w / 2, -h / 2, w, h, w * 0.07);
    g.fill();
    g.stroke();
    g.shadowBlur = 0;
    g.fillStyle = WHITE;
    g.globalAlpha *= 0.9;
    g.beginPath();
    g.roundRect(-w * 0.36, -h * 0.14, w * 0.16, h * 0.22, 6);
    g.fill();
    g.globalAlpha *= 0.45;
    for (let k = 0; k < 4; k++) g.fillRect(-w * 0.36 + k * w * 0.16, h * 0.2, w * 0.12, h * 0.06);
    g.globalAlpha /= 0.45;
    g.beginPath();
    g.arc(w * 0.28, -h * 0.26, h * 0.09, 0, 7);
    g.arc(w * 0.36, -h * 0.26, h * 0.09, 0, 7);
    g.fill();
  });
  g.restore();
};
const bill = (x, y, w, a, o) => {
  if (a <= 0) return;
  o = o || {};
  const h = w * 0.48;
  g.save();
  g.translate(x, y);
  g.rotate(o.rot || 0);
  g.scale(o.k || 1, o.k || 1);
  outlined(a, o.lit, () => {
    g.beginPath();
    g.roundRect(-w / 2, -h / 2, w, h, 10);
    g.fill();
    g.stroke();
    g.shadowBlur = 0;
    g.lineWidth = 3;
    g.beginPath();
    g.roundRect(-w / 2 + 12, -h / 2 + 12, w - 24, h - 24, 6);
    g.globalAlpha *= 0.45;
    g.stroke();
    g.globalAlpha /= 0.45;
    g.beginPath();
    g.ellipse(0, 0, h * 0.3, h * 0.3, 0, 0, 7);
    g.stroke();
  });
  text("$", 0, 2, w * 0.17, { a: clamp(a, 0, 1), glow: 0 });
  g.restore();
};
const ticket = (x, y, w, a, o) => {
  if (a <= 0) return;
  o = o || {};
  const h = w * 0.42,
    n = h * 0.16;
  g.save();
  g.translate(x, y);
  g.rotate(o.rot || 0);
  outlined(a, o.lit, () => {
    g.beginPath();
    g.moveTo(-w / 2, -h / 2);
    g.lineTo(w / 2, -h / 2);
    g.lineTo(w / 2, -n);
    g.arc(w / 2, 0, n, -Math.PI / 2, Math.PI / 2, true);
    g.lineTo(w / 2, h / 2);
    g.lineTo(-w / 2, h / 2);
    g.lineTo(-w / 2, n);
    g.arc(-w / 2, 0, n, Math.PI / 2, -Math.PI / 2, true);
    g.closePath();
    g.fill();
    g.stroke();
    g.shadowBlur = 0;
    g.setLineDash([8, 8]);
    g.lineWidth = 3;
    g.globalAlpha *= 0.5;
    g.beginPath();
    g.moveTo(w * 0.22, -h / 2 + 8);
    g.lineTo(w * 0.22, h / 2 - 8);
    g.stroke();
  });
  g.restore();
  label(o.title || "GAME NIGHT", x - w * 0.12, y, {
    a: clamp(a, 0, 1),
    size: w * 0.055,
    col: WHITE,
  });
};
const brain = (x, y, s, a, pulse) => {
  if (a <= 0) return;
  g.save();
  g.globalAlpha = clamp(a, 0, 1);
  g.strokeStyle = WHITE;
  g.lineWidth = 5 * s;
  g.shadowColor = "rgba(255,255,255,0.8)";
  g.shadowBlur = 18 + 30 * (pulse || 0);
  const lobes = [
    [-44, -20, 34],
    [-10, -44, 34],
    [30, -36, 34],
    [52, 2, 30],
    [24, 30, 30],
    [-20, 30, 30],
    [-54, 10, 28],
  ];
  g.fillStyle = "rgba(14,14,16,0.95)";
  g.beginPath();
  for (const [dx, dy, r] of lobes) {
    g.moveTo(x + (dx + r) * s, y + dy * s);
    g.arc(x + dx * s, y + dy * s, r * s, 0, 7);
  }
  g.fill();
  g.stroke();
  g.beginPath();
  g.moveTo(x, y - 70 * s);
  g.bezierCurveTo(x - 14 * s, y - 30 * s, x + 14 * s, y + 10 * s, x, y + 56 * s);
  g.stroke();
  g.restore();
};
// a bar from a baseline, with its value on top
const bar = (x, yb, w, h, a, val, o) => {
  if (a <= 0) return;
  o = o || {};
  g.save();
  g.globalAlpha = clamp(a, 0, 1);
  g.fillStyle = o.lit ? "rgba(255,255,255,0.92)" : "rgba(255,255,255,0.22)";
  if (o.lit) {
    g.shadowColor = "rgba(255,255,255,0.8)";
    g.shadowBlur = 26;
  }
  g.beginPath();
  g.roundRect(x - w / 2, yb - h, w, h, [16, 16, 4, 4]);
  g.fill();
  g.restore();
  if (val)
    text(val, x, yb - h - 40, o.size || 52, {
      a: clamp(a, 0, 1),
      glow: o.lit ? 22 : 0,
      col: o.lit ? WHITE : GREY,
    });
};
