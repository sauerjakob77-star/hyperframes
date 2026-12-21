/* eslint-disable no-unused-vars -- a fragment joined into one script by tools/build.py; helpers are shared across episodes */
// ================= EX02 "The Card": paying by card makes you spend more (Prelec & Simester, MIT, 2001) =================
const GY = 1380;
const cam = (t, t0, t1, z) => {
  const u = clamp((t - t0) / (t1 - t0), 0, 1);
  const s = 1 + (z || 0.04) * u;
  g.translate(540, 960);
  g.scale(s, s);
  g.translate(-540, -960);
};
const LX = [190, 285, 380],
  RX = [700, 795, 890];
const sceneA = (t, A) => {
  // the claim, the brain
  if (A <= 0) return;
  g.save();
  g.globalAlpha = A;
  cam(t, 0, S("l04"), 0.05);
  const cin = eo(at(t, 0, 0.6)),
    swap = eio(at(t, S("l03") + 0.1, 0.6));
  creditCard(540, 620 + 60 * (1 - cin), 430, 1 - swap, {
    rot: -0.08 * (1 - cin) + 0.03 * Math.sin(t * 1.3),
    lit: 2,
  });
  pill("spend more  ↑", 540, 860, at(t, W("l01", "spend"), 0.3) * (1 - swap), { size: 26 });
  // cash flies into the brain
  const fl = eio(at(t, W("l03", "cash"), 0.9));
  bill(
    lerp(540, 540, fl),
    lerp(620, 1150, fl),
    lerp(380, 120, fl),
    swap * (1 - at(t, W("l03", "brain") + 0.15, 0.25)),
    { rot: 0.4 * fl },
  );
  const ba = at(t, W("l03", "brain") - 0.3, 0.35),
    hit = W("l03", "brain") + 0.15;
  brain(540, 1190, 0.95, ba, Math.max(0, 1 - Math.abs(t - hit) / 0.4));
  ring(540, 1190, t, hit, 80, 220);
  // the person, and "careless" crossed out
  person(540, GY, 0.95, { a: at(t, S("l02") - 0.3, 0.4) * (1 - ba) });
  ground(140, 940, GY + 2, at(t, S("l02") - 0.3, 0.4) * (1 - ba) * 0.6);
  const ca = at(t, W("l02", "careless") - 0.2, 0.3) * (1 - at(t, S("l03"), 0.3));
  pill("careless", 540, 1120, ca, { size: 28 });
  cross(540, 1120, 70, at(t, W("l02", "careless") + 0.35, 0.35), ca);
  g.restore();
};
const sceneB = (t, A) => {
  // the study
  if (A <= 0) return;
  g.save();
  g.globalAlpha = A;
  cam(t, S("l04"), E("l10"), 0.04);
  const tB = S("l04") - 0.3,
    bars = at(t, S("l07") - 0.3, 0.4);
  card(540, 540, 560, 200, at(t, tB, 0.4) * (1 - bars), { label: "THE STUDY" });
  text("MIT", 540, 570, 76, { a: at(t, tB + 0.2, 0.4) * (1 - bars) });
  const ta = at(t, W("l04", "tickets") - 0.1, 0.35) * (1 - bars);
  ticket(540, 790, 330, ta, { title: "GAME NIGHT" });
  const sa = at(t, W("l04", "sold"), 0.25) * (1 - bars);
  if (sa > 0) {
    g.save();
    g.translate(640, 760);
    g.rotate(-0.2);
    g.scale(1 + 0.6 * (1 - eo(sa)), 1 + 0.6 * (1 - eo(sa)));
    pill("sold out", 0, 0, sa, { size: 22 });
    g.restore();
  }
  // two groups
  const la = at(t, S("l05") - 0.1, 0.4),
    ra = at(t, S("l06") - 0.1, 0.4);
  for (let i = 0; i < 3; i++) {
    person(LX[i], GY, 0.55, { a: la, glow: 16 });
    person(RX[i], GY, 0.55, { a: ra, glow: 16 });
  }
  ground(120, 960, GY + 2, la * 0.55);
  label("CASH", 285, GY + 48, { a: la, col: WHITE });
  label("CARD", 795, GY + 48, { a: ra, col: WHITE });
  const iconsUp = 1 - 0.0 * bars;
  bill(285, 1120, 170, la * iconsUp, { rot: -0.06 });
  creditCard(795, 1120, 170, ra * iconsUp, { rot: 0.06 });
  // the bids
  const gr = eo(at(t, W("l07", "bid"), 0.9)),
    two = at(t, W("l08", "twice"), 0.35);
  label("AVERAGE BID", 540, 470, { a: bars });
  bar(285, 880, 170, 160 * gr, bars, gr > 0.05 ? "$" + Math.round(28 * gr) : "", {});
  bar(795, 880, 170, 340 * gr, bars, gr > 0.05 ? "$" + Math.round(61 * gr) : "", { lit: true });
  glowLine(
    [
      [150, 882],
      [930, 882],
    ],
    bars * 0.5,
    { lw: 3, blur: 4 },
  );
  text("2×", 540, 700, 110 * (0.8 + 0.2 * bko(two)), { a: two, glow: 34 });
  ring(540, 700, t, W("l08", "twice"), 60, 180);
  // same tickets, same game / how the money left
  const s1 = at(t, W("l09", "tickets") - 0.15, 0.3) * (1 - at(t, S("l10"), 0.3)),
    s2 = at(t, W("l09", "game") - 0.15, 0.3) * (1 - at(t, S("l10"), 0.3));
  pill("same tickets", 540, 1170, s1, { size: 20 });
  pill("same game", 540, 1240, s2, { size: 20 });
  pill("how the money left", 540, 1200, at(t, W("l10", "money") - 0.2, 0.3), { size: 20 });
  g.restore();
};
const sceneC = (t, A) => {
  // how it feels
  if (A <= 0) return;
  g.save();
  g.globalAlpha = A;
  cam(t, S("l11"), E("l12"), 0.04);
  const t0 = S("l11") - 0.3,
    xa = 300,
    xb = 780;
  ground(120, 960, GY + 2, 0.55);
  label("HOW PAYING FEELS", 540, 470, { a: at(t, t0, 0.4) });
  // meters
  const ml = eo(at(t, W("l11", "loss") - 0.2, 0.6));
  for (const [x, f, lit] of [
    [xa, ml, false],
    [xb, 0, true],
  ]) {
    g.save();
    g.globalAlpha = at(t, t0, 0.4);
    g.strokeStyle = "rgba(255,255,255,0.6)";
    g.lineWidth = 3;
    g.beginPath();
    g.roundRect(x - 60, 540, 120, 300, 20);
    g.stroke();
    g.fillStyle = WHITE;
    g.shadowColor = "rgba(255,255,255,0.8)";
    g.shadowBlur = 20;
    if (f > 0) {
      g.beginPath();
      g.roundRect(x - 52, 832 - 284 * f * 0.55, 104, 284 * f * 0.55, 14);
      g.fill();
    }
    g.restore();
  }
  label("PAIN", xa, 880, { a: at(t, t0, 0.4) });
  label("PAIN", xb, 880, { a: at(t, t0, 0.4) });
  text("0", xb, 690, 70, { a: at(t, W("l12", "nothing") - 0.2, 0.3), glow: 20 });
  // left: hands over cash, it flies away
  const give = eio(at(t, W("l11", "cash"), 0.9));
  const pl = person(xa, GY, 0.7, { a: 1 });
  bill(
    lerp(xa + 70, xa + 150, give),
    lerp(1210, 1080, give),
    150,
    1 - at(t, W("l11", "loss") + 0.3, 0.4),
    { rot: 0.2 * give },
  );
  pill("small loss", xa, 1010, at(t, W("l11", "loss") - 0.1, 0.3), { size: 22 });
  // right: taps a card, nothing happens
  person(xb, GY, 0.7, { a: 1 });
  const tap = W("l12", "card");
  creditCard(xb - 80, 1215 - 22 * Math.max(0, Math.sin(Math.PI * at(t, tap - 0.1, 0.3))), 140, 1, {
    rot: -0.1,
  });
  ring(xb - 80, 1215, t, tap + 0.1, 30, 90, 0.7);
  pill("nothing", xb, 1010, at(t, W("l12", "nothing") - 0.1, 0.3), { size: 22 });
  g.restore();
};
const sceneD = (t, A) => {
  // the secret
  if (A <= 0) return;
  g.save();
  g.globalAlpha = A;
  cam(t, S("l13"), E("l14"), 0.03);
  const t0 = S("l13") - 0.3;
  card(540, 560, 620, 170, at(t, t0, 0.4), { label: "THE SECRET?", lit: false });
  text("EARN MORE", 540, 590, 58, { a: at(t, t0 + 0.2, 0.4), col: GREY, glow: 0 });
  cross(540, 580, 70, at(t, W("l13", "earning") + 0.35, 0.4), at(t, t0, 0.4));
  const fa = at(t, S("l14"), 0.4);
  card(540, 790, 620, 170, fa, { label: "THE SECRET", lit: 2 });
  text("FEEL THE COST", 540, 820, 58, { a: fa, glow: 24 });
  check(800, 820, 26, at(t, W("l14", "real") + 0.1, 0.4), fa);
  ground(140, 940, GY + 2, 0.55);
  person(540, GY, 0.9, {});
  bill(650, 1190, 150, at(t, W("l14", "spending"), 0.4), { rot: 0.15 });
  g.restore();
};
const sceneE = (t, A) => {
  // the line
  if (A <= 0) return;
  g.save();
  g.globalAlpha = A;
  cam(t, S("l15"), DUR, 0.03);
  statement(t, "CARDS DON'T MAKE YOU POOR.", "NOT FEELING THE COST DOES.", S("l15"), S("l16"), 560);
  ground(140, 940, GY + 2, 0.55);
  person(540, GY, 0.9, {});
  creditCard(655, 1235, 140, 0.9, { rot: 0.04 * Math.sin(t * 1.5), lit: true });
  g.restore();
};
const scene = (t) => {
  const c1 = S("l04") - 0.3,
    c2 = S("l11") - 0.3,
    c3 = S("l13") - 0.3,
    c4 = S("l15") - 0.3,
    f = (c) => sstep((t - c) / 0.4);
  sceneA(t, 1 - f(c1));
  sceneB(t, f(c1) * (1 - f(c2)));
  sceneC(t, f(c2) * (1 - f(c3)));
  sceneD(t, f(c3) * (1 - f(c4)));
  sceneE(t, f(c4));
};
