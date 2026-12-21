/* eslint-disable no-unused-vars -- a fragment joined into one script by tools/build.py; helpers are shared across episodes */
// ================= EX03 "One Percent": 1.01^365 = 37.8, 0.99^365 = 0.03 =================
const GY = 1400;
const cam = (t, t0, t1, z) => {
  const u = clamp((t - t0) / (t1 - t0), 0, 1);
  const s = 1 + (z || 0.04) * u;
  g.translate(540, 960);
  g.scale(s, s);
  g.translate(-540, -960);
};
const power = (base, exp, x, y, size, o) => {
  // "1.01" with a small "365" up and to the right
  o = o || {};
  g.save();
  g.font = "800 " + size + "px " + SANS;
  const w = g.measureText(base).width;
  g.restore();
  text(base, x - size * 0.25, y, size, o);
  text(exp, x - size * 0.25 + w / 2 + size * 0.36, y - size * 0.42, size * 0.42, o);
};
const ups = (d) => Math.pow(1.01, d),
  downs = (d) => Math.pow(0.99, d);
const CX0 = 130,
  CX1 = 950,
  CY0 = 1290;
const cyUp = (v) => CY0 - ((v - 1) / 36.8) * 250,
  cyDn = (v) => CY0 + (1 - v) * 100;
const sceneA = (t, A) => {
  if (A <= 0) return;
  g.save();
  g.globalAlpha = A;
  cam(t, 0, S("l07"), 0.05);
  const big = 1 - at(t, S("l03") - 0.2, 0.4);
  const pop = eo(at(t, 0, 0.5)),
    pulse = 1 + 0.07 * Math.max(0, Math.sin(Math.PI * at(t, W("l02", "works") - 0.1, 0.4)));
  text("1%", 540, 660, 230 * (0.85 + 0.15 * pop) * pulse, { a: big * pop, glow: 40 });
  pill("every day", 540, 830, at(t, W("l01", "every"), 0.3) * big, { size: 26 });
  label("SOUNDS LIKE NOTHING", 540, 470, {
    a: at(t, W("l01", "nothing") - 0.1, 0.3) * big,
    col: WHITE,
  });
  if (big > 0) {
    person(540, GY, 0.9, { a: big });
    ground(160, 920, GY + 2, 0.55 * big);
  }
  // two formula cards
  const ra = at(t, S("l03"), 0.4),
    r38 = at(t, W("l04", "thirty") - 0.1, 0.35);
  card(770, 600, 420, 300, ra, { label: "+1% EVERY DAY", lit: r38 > 0 ? 2 : true });
  power("1.01", "365", 770, 650, 84, { a: ra * (1 - r38), glow: 18 });
  text("37.8×", 770, 650 + 8 * (1 - eo(r38)), 92, { a: r38, glow: 30 });
  label("A YEAR", 770, 730, { a: ra, size: 18 });
  const la = at(t, S("l05"), 0.4),
    r03 = at(t, W("l06", "three") - 0.1, 0.35);
  card(310, 600, 420, 300, la, { label: "−1% EVERY DAY", lit: false });
  power("0.99", "365", 310, 650, 84, { a: la * (1 - r03), glow: 0, col: "#d7d8db" });
  text("0.03×", 310, 650 + 8 * (1 - eo(r03)), 92, { a: r03, glow: 0, col: GREY });
  label("A YEAR", 310, 730, { a: la, size: 18 });
  // the chart under them
  const ca = at(t, S("l03") - 0.1, 0.4);
  if (ca > 0) {
    glowLine(
      [
        [CX0, CY0],
        [CX1 + 20, CY0],
      ],
      0.35 * ca,
      { lw: 2, blur: 0, dash: [10, 10] },
    );
    label("DAY 1", CX0, CY0 + 150, { a: ca, size: 18 });
    label("DAY 365", CX1, CY0 + 150, { a: ca, size: 18 });
    const du = 365 * eio(at(t, S("l03") + 0.3, W("l04", "thirty") + 0.3 - (S("l03") + 0.3))),
      dd = 365 * eio(at(t, S("l05") + 0.2, W("l06", "three") + 0.3 - (S("l05") + 0.2)));
    const pu = [],
      pd = [];
    for (let d = 0; d <= du; d += 3) pu.push([lerp(CX0, CX1, d / 365), cyUp(ups(d))]);
    pu.push([lerp(CX0, CX1, du / 365), cyUp(ups(du))]);
    for (let d = 0; d <= dd; d += 3) pd.push([lerp(CX0, CX1, d / 365), cyDn(downs(d))]);
    pd.push([lerp(CX0, CX1, dd / 365), cyDn(downs(dd))]);
    glowLine(pu, ca, { lw: 6 });
    dot(pu[pu.length - 1][0], pu[pu.length - 1][1], 9, ca);
    if (dd > 0) {
      glowLine(pd, ca * 0.6, { lw: 5, col: GREY, blur: 0 });
      dot(pd[pd.length - 1][0], pd[pd.length - 1][1], 6, ca * 0.6);
    }
  }
  g.restore();
};
const sceneB = (t, A, C) => {
  if (A <= 0) return;
  g.save();
  g.globalAlpha = A;
  cam(t, S("l07"), DUR, 0.04);
  const t1 = S("l07") - 0.3,
    t30 = W("l08", "month") - 0.2,
    t365 = W("l09", "year") - 0.2;
  const k30 = eio(at(t, t30, 0.7)),
    k365 = eio(at(t, t365, 1.1));
  const day = t < t30 ? 1 : t < t365 ? 30 : 365;
  const vu = lerp(lerp(1, ups(30), k30), ups(365), k365),
    vd = lerp(lerp(1, downs(30), k30), downs(365), k365);
  const ca = at(t, t1, 0.4) * (1 - C);
  card(540, 560, 360, 170, ca, { label: "DAY", lit: day === 365 ? 2 : true });
  text(String(day), 540, 590, 70, { a: ca, glow: 20 });
  const xl = 300,
    xr = 780,
    hU = ((vu - 1) / 36.8) * 400,
    sink = (1 - vd) * 110;
  ground(100, 980, GY + 2, 0.55);
  // right: rises on a glowing pillar
  if (hU > 0.5) {
    g.save();
    g.fillStyle = "rgba(255,255,255,0.9)";
    g.shadowColor = "rgba(255,255,255,0.8)";
    g.shadowBlur = 26;
    g.beginPath();
    g.roundRect(xr - 70, GY - hU, 140, hU, [10, 10, 0, 0]);
    g.fill();
    g.restore();
  }
  const worlds = at(t, W("l09", "worlds") - 0.3, 0.6);
  if (worlds > 0) {
    const h = g.createRadialGradient(xr, GY - hU - 120, 10, xr, GY - hU - 120, 380);
    h.addColorStop(0, "rgba(255,255,255," + 0.14 * worlds + ")");
    h.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = h;
    g.fillRect(xr - 400, GY - hU - 500, 800, 800);
  }
  person(xr, GY - hU, 0.72, { glow: 30 + 30 * worlds });
  text(vu.toFixed(vu < 10 ? 2 : 1) + "×", xr, GY - hU - 250, 44, { a: at(t, t30, 0.3), glow: 16 });
  // left: sinks into the ground
  g.save();
  g.beginPath();
  g.rect(0, 0, 1080, GY);
  g.clip();
  person(xl, GY + sink, 0.72, {
    col: vd < 0.9 ? (lerp(1, 0.5, (0.9 - vd) / 0.9) > 0.75 ? WHITE : GREY) : WHITE,
    glow: 30 * vd,
    a: 0.4 + 0.6 * vd,
  });
  g.restore();
  text(vd.toFixed(2) + "×", xl, GY - 260, 44, { a: at(t, t30, 0.3), glow: 0, col: GREY });
  label("−1% A DAY", xl, GY + 48, { a: ca });
  label("+1% A DAY", xr, GY + 48, { a: ca, col: WHITE });
  if (C > 0)
    statement(
      t,
      "SMALL CHOICES AREN'T SMALL.",
      "THEY JUST TAKE TIME TO SHOW UP.",
      S("l10"),
      S("l11"),
      540,
    );
  g.restore();
};
const scene = (t) => {
  const c1 = S("l07") - 0.3,
    f = (c) => sstep((t - c) / 0.4);
  sceneA(t, 1 - f(c1));
  sceneB(t, f(c1), f(S("l10") - 0.3));
};
