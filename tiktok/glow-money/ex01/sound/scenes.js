/* eslint-disable no-unused-vars -- a fragment joined into one script by tools/build.py; helpers are shared across episodes */
// ================= EX01 "The Penny": $1,000,000 now, or a penny doubled for 30 days =================
const GY = 1400; // ground line
const cam = (t, t0, t1, z) => {
  const u = clamp((t - t0) / (t1 - t0), 0, 1);
  const s = 1 + (z || 0.04) * u;
  g.translate(540, 960);
  g.scale(s, s);
  g.translate(-540, -960);
};
// chart geometry
const X0 = 130,
  X1 = 960,
  YB = 1420,
  YT = 450,
  VMAX = 5.5e6;
const val = (d) => 0.01 * Math.pow(2, d - 1);
const cx = (d) => X0 + ((d - 1) / 29) * (X1 - X0),
  cy = (v) => YB - (v / VMAX) * (YB - YT);
const dayAt = (t) => {
  const K = [
    [S("l05") - 0.3, 1],
    [W("l05", "ten") + 0.35, 10],
    [W("l06", "twenty") - 0.6, 10],
    [W("l06", "twenty") + 0.35, 20],
    [S("l08") + 0.2, 20],
    [E("l08"), 24],
    [W("l09", "twenty") + 0.5, 25],
    [W("l10", "twenty") - 0.4, 25],
    [W("l10", "twenty") + 0.6, 28],
    [W("l11", "thirty") - 0.5, 28],
    [W("l11", "thirty") + 0.5, 30],
  ];
  if (t <= K[0][0]) return 1;
  for (let i = 0; i < K.length - 1; i++)
    if (t < K[i + 1][0])
      return lerp(K[i][1], K[i + 1][1], eio((t - K[i][0]) / (K[i + 1][0] - K[i][0])));
  return 30;
};
const sceneA = (t, A) => {
  if (A <= 0) return;
  g.save();
  g.globalAlpha = A;
  cam(t, 0, S("l05"), 0.05);
  const m = eo(at(t, S("l02"), 0.6));
  const bx = lerp(540, 300, m),
    br = lerp(175, 135, m) * eo(at(t, 0, 0.5)) * (1 + 0.06 * Math.sin(Math.PI * at(t, 0, 0.5)));
  const lit = at(t, W("l03", "million"), 0.3);
  ball("$1,000,000", bx, 640, br, 1, { size: br * 0.25 });
  if (lit > 0) ring(bx, 640, t, W("l03", "million"), br, br * 1.6);
  label("RIGHT NOW", bx, 640 + br + 58, { a: at(t, S("l01") + 1.0) });
  // the penny
  const pa = at(t, W("l02", "penny"), 0.35),
    pr = 50 * bko(pa);
  text("OR", 540, 640, 40, {
    a: at(t, S("l02"), 0.3) * (1 - 0.6 * lit),
    col: GREY,
    glow: 0,
    w: 700,
  });
  ball("1¢", 780, 640, pr, 1 - 0.45 * lit, { size: 34 });
  pill("×2 every day", 780, 760, at(t, W("l02", "doubles"), 0.3) * (1 - 0.45 * lit), { size: 22 });
  label("30 DAYS", 780, 830, { a: at(t, W("l02", "thirty"), 0.3) * (1 - 0.45 * lit) });
  // the people: one, then a crowd that goes for the million
  const crowd = at(t, S("l03") - 0.1, 0.4),
    go = eio(at(t, W("l03", "grab"), 0.9));
  person(540, GY, 0.9, { a: 1 - crowd });
  for (let i = 0; i < 6; i++) {
    const x0 = 190 + i * 140,
      x = lerp(x0, 150 + i * 62 + (i > 2 ? 20 : 0), go),
      bob = 10 * Math.abs(Math.sin(go * Math.PI * 3 + i));
    person(x, GY - (go > 0 && go < 1 ? bob : 0), 0.62, {
      a: crowd * (i === 5 ? 0.55 : 1),
      col: i === 5 ? DIM : WHITE,
      glow: i === 5 ? 0 : 20,
    });
  }
  ground(80, 1000, GY + 2, 0.5 * A);
  pill("looks smart", 300, 1190, at(t, W("l04", "smart") - 0.1, 0.3), { size: 22 });
  label("FOR 3 WEEKS", 300, 1110, { a: at(t, W("l04", "three"), 0.3) });
  g.restore();
};
const sceneB = (t, A) => {
  if (A <= 0) return;
  g.save();
  g.globalAlpha = A;
  cam(t, S("l05"), E("l13"), 0.04);
  const d = dayAt(t),
    ax = at(t, S("l05") - 0.4, 0.5);
  // axes and the million line
  glowLine(
    [
      [X0, YT - 30],
      [X0, YB],
      [X0 + (X1 - X0 + 40) * ax, YB],
    ],
    0.55 * ax,
    { lw: 3, blur: 6 },
  );
  for (let k = 5; k <= 30; k += 5)
    label(String(k), cx(k), YB + 40, { a: 0.8 * ax, size: 20, ls: 1 });
  label("DAY", X1 + 10, YB + 82, { a: 0.8 * ax, size: 18, al: "right" });
  const ym = cy(1e6);
  glowLine(
    [
      [X0, ym],
      [X1 + 30, ym],
    ],
    0.5 * ax,
    { lw: 3, dash: [12, 12], blur: 4 },
  );
  pill("$1,000,000", X0 + 140, ym - 48, ax * 0.95, { size: 20 });
  // the curve up to day d
  const pts = [];
  for (let x = 1; x <= d + 1e-6; x += 0.1) pts.push([cx(x), cy(val(x))]);
  pts.push([cx(d), cy(val(d))]);
  glowLine(pts, 1, { lw: 6 });
  const head = [cx(d), cy(val(d))];
  dot(head[0], head[1], 9, ax);
  // crossing the million
  const tc = W("l10", "passes");
  ring(cx(27.86), ym, t, tc, 10, 120);
  if (d >= 27.86) dot(cx(27.86), ym, 6, 0.9);
  // day 20: where people quit
  const q = at(t, S("l07") - 0.1, 0.4) * (1 - 0.5 * at(t, S("l09"), 0.5));
  glowLine(
    [
      [cx(20), YB],
      [cx(20), YB - 300 * eo(q)],
    ],
    q * 0.8,
    { lw: 3, dash: [10, 10], blur: 4 },
  );
  pill("most people quit", cx(20), YB - 340, q, { size: 20 });
  const walk = eio(at(t, W("l07", "quit"), 1.4));
  person(cx(20) - 160 * walk, YB, 0.55, { a: q * (1 - walk), col: DIM, glow: 0 });
  // "feels like nothing": days 1-20 lit as a band
  const nb = at(t, S("l12"), 0.5);
  if (nb > 0) {
    g.save();
    g.globalAlpha = nb * 0.18;
    g.fillStyle = WHITE;
    g.beginPath();
    g.roundRect(cx(1) - 10, YB - 70, cx(20) - cx(1) + 20, 80, 16);
    g.fill();
    g.restore();
    pill(
      "feels like nothing",
      (cx(1) + cx(20)) / 2,
      YB - 130,
      at(t, W("l13", "nothing") - 0.2, 0.3),
      { size: 22 },
    );
  }
  // the day card
  const di = Math.min(30, Math.floor(d + 1e-6)),
    v = val(di),
    big = di >= 28;
  card(330, 610, 470, 280, ax, { label: "DAY " + di, lit: big ? 2 : true });
  const pulse = 1 + 0.08 * (1 - at(t, W("l11", "thirty") + 0.5, 0.5)) * (di === 30 ? 1 : 0);
  text(v < 10000 ? money2(v) : money(v), 330, 640, (v >= 1e6 ? 62 : 72) * pulse, {
    a: ax,
    glow: big ? 30 : 16,
  });
  label("THE PENNY", 330, 715, { a: ax * 0.9, size: 18 });
  g.restore();
};
const sceneC = (t, A) => {
  if (A <= 0) return;
  g.save();
  g.globalAlpha = A;
  cam(t, S("l14"), DUR, 0.03);
  const y = GY,
    xa = 150,
    xb = 930,
    dx = (k) => xa + ((k - 1) / 29) * (xb - xa);
  ground(xa - 40, xb + 40, y + 2, 0.6, true);
  for (let k = 1; k <= 30; k++) {
    const big = k % 5 === 0 || k === 1;
    g.save();
    g.globalAlpha = 0.5;
    g.fillStyle = WHITE;
    g.fillRect(dx(k) - 1.5, y + 10, 3, big ? 22 : 10);
    g.restore();
    if (big) label(String(k), dx(k), y + 58, { size: 18, ls: 1 });
  }
  ball("$5.3M", dx(30), y - 170, 62 + 4 * Math.sin(t * 3), 0.9, { size: 24 });
  const w = eio(at(t, S("l14") - 0.2, E("l14") - S("l14") + 0.4)),
    px = lerp(dx(1), dx(20), w),
    stride = w > 0 && w < 1 ? 8 * Math.abs(Math.sin(t * 9)) : 0;
  const turn = at(t, W("l15", "quit"), 0.3),
    fadeQ = at(t, W("l15", "twenty"), 0.6);
  person(px, y - stride, 0.62, {
    a: 1 - 0.55 * fadeQ,
    col: fadeQ > 0.5 ? GREY : WHITE,
    look: turn > 0.5 ? -1 : 1,
    glow: 22 * (1 - fadeQ),
  });
  if (turn > 0) pill("quit", dx(20), y - 230, turn, { size: 22 });
  statement(t, "MOST PEOPLE DON'T FAIL.", "THEY QUIT ON DAY 20.", S("l14"), S("l15"), 560);
  g.restore();
};
const scene = (t) => {
  const tAB = S("l05") - 0.3,
    tBC = S("l14") - 0.35;
  sceneA(t, 1 - sstep((t - tAB) / 0.4));
  sceneB(t, sstep((t - tAB) / 0.4) * (1 - sstep((t - tBC) / 0.4)));
  sceneC(t, sstep((t - tBC) / 0.4));
};
