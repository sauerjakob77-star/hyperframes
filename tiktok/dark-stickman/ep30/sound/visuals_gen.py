"""Dark Stickman 30 "The Pile" (WORKER vs BOSS), 24 s.
"WHERE DOES YOUR MONEY GO?" A worker cranks a coin machine under a street lamp. Every coin flies up onto the
boss's gold pile or drops into the red COSTS hole; counters THEIR PILE / COSTS / YOURS ($0). The boss:
"KEEP CRANKING." The worker sinks to his knees, gets up, stops: "AND ME?" From then on he keeps a coin now and
then (boss: "HEY! THAT'S MINE."), turns gold and steps onto his own small stack.
End: "YOUR WORK BUILDS THEIR PILE." / "KEEP A COIN. BUILD YOURS."
"""
import os
from common import HEAD, JS_PRE, JS_POST
LOGO = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'brand', 'logo.js')).read()

DUR = 24.0
HERE = os.path.dirname(os.path.abspath(__file__))

body = '''
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-c" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat"></div>
'''

js = r'''
      tl.set(["#v-bg", "#v-ov"], { opacity: 1 }, 0);
      const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
      const prog = (t, a, d) => clamp((t - a) / d, 0, 1);
      const lerp = (a, b, u) => a + (b - a) * u;
      const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
      const eo = (x) => 1 - Math.pow(1 - x, 3);
      const bko = (x) => { const c1 = 1.9, c3 = c1 + 1; return x <= 0 ? 0 : 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
      const cv = document.getElementById("v-c"), g = cv.getContext("2d");
      const FONT = "'JetBrains Mono', monospace";
      const SEG = 8.0;
      const FLOOR = 1240, LX = 285, RX = 795, MID = 540;
      const WHITE = "#f4f4f2";

      // ---------------- drawing helpers ----------------
      const txt = (s, x, y, size, col, o) => {
        o = o || {}; g.save(); g.globalAlpha = o.a == null ? 1 : o.a; g.font = (o.w || 800) + " " + size + "px " + FONT;
        g.letterSpacing = (o.ls == null ? 4 : o.ls) + "px"; g.textAlign = o.al || "center"; g.textBaseline = "middle";
        if (o.glow) { g.shadowColor = col; g.shadowBlur = o.glow; }
        if (o.box) { const w = g.measureText(s).width + 28; g.fillStyle = o.box; g.beginPath(); g.roundRect(x - w / 2, y - size * 0.75, w, size * 1.5, 10); g.fill(); }
        g.fillStyle = col; g.fillText(s, x, y); g.restore();
      };
      const spot = (x, a, w) => {
        w = w || 250;
        // a ceiling lamp and its cone of light
        g.save(); g.globalAlpha = a;
        const grd = g.createLinearGradient(0, 560, 0, FLOOR + 40);
        grd.addColorStop(0, "rgba(255,250,235,0.20)"); grd.addColorStop(1, "rgba(255,250,235,0.04)");
        g.fillStyle = grd; g.beginPath(); g.moveTo(x - 36, 572); g.lineTo(x + 36, 572); g.lineTo(x + w, FLOOR + 30); g.lineTo(x - w, FLOOR + 30); g.closePath(); g.fill();
        const pool = g.createRadialGradient(x, FLOOR + 10, 10, x, FLOOR + 10, w + 10); pool.addColorStop(0, "rgba(255,250,235,0.22)"); pool.addColorStop(1, "rgba(255,250,235,0)");
        g.fillStyle = pool; g.beginPath(); g.ellipse(x, FLOOR + 12, w + 10, 34, 0, 0, 7); g.fill();
        g.fillStyle = "#2a2c31"; g.fillRect(x - 3, 470, 6, 80);
        g.beginPath(); g.moveTo(x - 46, 574); g.quadraticCurveTo(x, 520, x + 46, 574); g.closePath(); g.fillStyle = "#3a3d44"; g.fill();
        g.shadowColor = "#fff6d8"; g.shadowBlur = 30; g.fillStyle = "#fff6d8"; g.beginPath(); g.ellipse(x, 574, 30, 7, 0, 0, 7); g.fill();
        g.restore();
      };
      const floorLine = () => { g.save(); const grd = g.createLinearGradient(0, 0, 1080, 0); grd.addColorStop(0, "rgba(255,255,255,0)"); grd.addColorStop(0.5, "rgba(255,255,255,0.35)"); grd.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = grd; g.fillRect(0, FLOOR, 1080, 3); g.restore(); };
      const divider = () => { g.save(); const grd = g.createLinearGradient(0, 600, 0, FLOOR); grd.addColorStop(0, "rgba(255,255,255,0)"); grd.addColorStop(1, "rgba(255,255,255,0.12)"); g.fillStyle = grd; g.fillRect(MID - 1, 600, 2, FLOOR - 600); g.restore(); };

      // ---------------- the stick figure ----------------
      // angles in radians from straight down; positive swings toward the way he faces (f = +1 right, -1 left)
      const LEN = { th: 72, sh: 72, to: 112, ua: 58, fa: 56, hr: 30 };
      const fig = (F) => {
        const s = F.s || 1, f = F.f || 1, L_ = (k) => LEN[k] * s;
        const dir = (a) => [f * Math.sin(a), Math.cos(a)];
        const leg = (p) => { const [a, b] = p; const d1 = dir(a), d2 = dir(a + b); return { k: [d1[0] * L_("th"), d1[1] * L_("th")], ft: [d1[0] * L_("th") + d2[0] * L_("sh"), d1[1] * L_("th") + d2[1] * L_("sh")] }; };
        const lA = leg(F.lL || [0.05, -0.05]), lB = leg(F.lR || [-0.05, -0.05]);
        const hip = [F.x, F.hipY != null ? F.hipY : (F.floor || FLOOR) - Math.max(lA.ft[1], lB.ft[1]) - 9 * s];
        const lean = F.lean || 0;
        const up = [f * Math.sin(lean), -Math.cos(lean)];
        const sho = [hip[0] + up[0] * L_("to"), hip[1] + up[1] * L_("to")];
        const na = lean + (F.neck || 0); const nu = [f * Math.sin(na), -Math.cos(na)];
        const head = [sho[0] + nu[0] * (L_("hr") + 10 * s), sho[1] + nu[1] * (L_("hr") + 10 * s)];
        const arm = (p) => { const [a, b] = p; const d1 = dir(a + lean), d2 = dir(a + lean + b); const e = [sho[0] + d1[0] * L_("ua"), sho[1] + d1[1] * L_("ua")]; return { e, h: [e[0] + d2[0] * L_("fa"), e[1] + d2[1] * L_("fa")] }; };
        const aA = arm(F.aL || [0.15, 0.2]), aB = arm(F.aR || [-0.1, 0.2]);
        g.save(); g.globalAlpha = F.a == null ? 1 : F.a;
        g.strokeStyle = F.col || WHITE; g.fillStyle = F.col || WHITE; g.lineCap = "round"; g.lineJoin = "round"; g.lineWidth = 17 * s;
        g.shadowColor = F.glowCol || "rgba(255,255,255,0.55)"; g.shadowBlur = 22;
        const pl = (pts) => { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); g.stroke(); };
        pl([hip, [hip[0] + lB.k[0], hip[1] + lB.k[1]], [hip[0] + lB.ft[0], hip[1] + lB.ft[1]]]);
        pl([sho, aB.e, aB.h]);
        pl([hip, sho]);
        pl([hip, [hip[0] + lA.k[0], hip[1] + lA.k[1]], [hip[0] + lA.ft[0], hip[1] + lA.ft[1]]]);
        pl([sho, aA.e, aA.h]);
        g.beginPath(); g.arc(head[0], head[1], L_("hr"), 0, 7); g.fill();
        g.restore();
        return { hip, sho, head, hL: aA.h, hR: aB.h, fL: [hip[0] + lA.ft[0], hip[1] + lA.ft[1]] };
      };
      const walk = (ph, amp) => { const c = Math.sin(ph); return { lL: [0.45 * c * amp, -0.15 - 0.45 * Math.max(0, -c) * amp], lR: [-0.45 * c * amp, -0.15 - 0.45 * Math.max(0, c) * amp], aL: [-0.4 * c * amp, 0.35], aR: [0.4 * c * amp, 0.35] }; };
      const sitLegs = { lL: [1.5, -1.45], lR: [1.4, -1.5] };

      // ---------------- shared bits for this episode ----------------
      const GOLD = "#ffc94a", RED = "#ff3b3b";
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const sstep = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
      const showFor = (t, t0, t1) => sstep((t - t0) / 0.15) * (1 - sstep((t - t1 + 0.2) / 0.2));
      const mixA = (a, b, m) => [lerp(a[0], b[0], m), lerp(a[1], b[1], m)];
      const blend = (A, B, m) => Object.assign({}, m < 0.5 ? A : B, { x: lerp(A.x, B.x, m), lean: lerp(A.lean || 0, B.lean || 0, m), neck: lerp(A.neck || 0, B.neck || 0, m), hipY: lerp(A.hipY, B.hipY, m), lL: mixA(A.lL, B.lL, m), lR: mixA(A.lR, B.lR, m), aL: mixA(A.aL, B.aL, m), aR: mixA(A.aR, B.aR, m) });
      const ik2 = (a, b, r1, r2, f, bend) => {
        const vx = b[0] - a[0], vy = b[1] - a[1], d = clamp(Math.hypot(vx, vy), 1, r1 + r2 - 0.5), phi = Math.atan2(f * vx, vy);
        const al = Math.acos(clamp((r1 * r1 + d * d - r2 * r2) / (2 * r1 * d), -1, 1)), A1 = phi + bend * al;
        const e = [a[0] + f * Math.sin(A1) * r1, a[1] + Math.cos(A1) * r1], A2 = Math.atan2(f * (b[0] - e[0]), b[1] - e[1]);
        return [A1, A2 - A1];
      };

      // ---------------- the yard ----------------
      const FLR = 1450, WS = 0.62;                                 // floor, figure scale
      const MX0 = 360, MX1 = 460, MY = 1290;                       // the machine
      const WHEEL = [360, 1372], WR = 30, OUT = [440, 1278];
      const PX0 = 600, PX1 = 900, PCX = 750;                       // their pile
      const HOLE = [140, FLR], STACK_X = 222;                      // costs, and the worker's own stack
      const WX = 292;                                              // the worker at the crank
      const grounded = (F, fl) => { if (F.hipY != null) return F; const s = F.s, fy = (p) => (Math.cos(p[0]) * LEN.th + Math.cos(p[0] + p[1]) * LEN.sh) * s; return Object.assign({}, F, { hipY: (fl == null ? FLR : fl) - Math.max(fy(F.lL), fy(F.lR)) - 9 * s }); };
      const std = (x, o, fl) => grounded(Object.assign({ x, f: 1, s: WS, lean: 0.03, neck: 0, lL: [0.05, -0.05], lR: [-0.05, -0.05], aL: [0.12, 0.15], aR: [-0.1, 0.15] }, o || {}), fl);
      const shoOf = (P) => [P.x + P.f * Math.sin(P.lean) * LEN.to * P.s, P.hipY - Math.cos(P.lean) * LEN.to * P.s];
      const armTo = (P, h, bend) => { const a = ik2(shoOf(P), h, LEN.ua * P.s, LEN.fa * P.s, P.f, bend); a[0] -= P.lean; return a; };

      // ---------------- the coins ----------------
      // phase 1: crank, crank, crank. phase 2 (after "AND ME?"): he keeps one now and then
      const COINS = [];
      { let k = 0; for (let t = 1.0; t < 13.0; t += 0.75) { if (t > 8.5 && t < 10.1) continue; COINS.push({ t, to: ["boss", "boss", "cost"][k % 3] }); k++; }
        const P2 = ["you", "boss", "cost", "you", "boss", "you"]; for (let i = 0; i < P2.length; i++) COINS.push({ t: 14.1 + 0.95 * i, to: P2[i] }); }
      const FLY = 0.62;
      const landed = (t, who) => COINS.filter((c) => c.to === who && t >= c.t + FLY).length;
      const pileH = (t) => 230 + 9 * landed(t, "boss");
      const stackH = (t) => 13 * landed(t, "you");
      const crankAng = (t) => {
        // one turn per coin; still while he is down, and from 13.0 to 14.1, and after 19.8
        const seg = (a, b) => clamp(t - a, 0, b - a);
        return (seg(0.25, 8.5) + seg(10.1, 13.0)) * Math.PI * 2 / 0.75 + seg(14.1, 19.8) * Math.PI * 2 / 0.95;
      };

      // ---------------- the worker ----------------
      const KNEE0 = 8.6, KNEE1 = 10.0, ASK = 13.0, KEEP = 14.1, STEP = 20.0;
      const worker = (t) => {
        const a = crankAng(t), h = [WHEEL[0] + WR * Math.cos(a) - 6, WHEEL[1] + WR * Math.sin(a)];
        const tired = sstep((t - 4) / 4) * (t < KEEP ? 1 : 0.2);
        const crank = (lean) => { const P = std(WX + 3 * Math.cos(a), { lean: lean + 0.04 * Math.sin(a), neck: 0.1 + 0.25 * tired }); P.aR = armTo(P, h, 1); P.aL = armTo(P, [h[0] - 4, h[1] + 4], 1); return P; };
        if (t < KNEE0) return crank(0.18 + 0.15 * tired);
        const knee = grounded({ x: WX - 6, f: 1, s: WS, lean: 0.55, neck: 0.5, lL: [1.57, -1.57], lR: [0, -1.57], aL: [0.6, 0.4], aR: [0.4, 0.3] });
        if (t < KNEE1) { if (t < KNEE0 + 0.3) return blend(crank(0.33), knee, sstep((t - KNEE0) / 0.3)); if (t < KNEE1 - 0.4) return knee; return blend(knee, crank(0.3), sstep((t - KNEE1 + 0.4) / 0.4)); }
        if (t < ASK) return crank(0.3);
        // stops, looks at his empty hands
        const look = std(WX, { lean: 0.08, neck: 0.55, aL: [1.1, 0.9], aR: [0.9, 1.0] });
        if (t < KEEP - 0.3) return blend(crank(0.3), look, sstep((t - ASK) / 0.35));
        if (t < KEEP) return blend(look, crank(0.08), sstep((t - KEEP + 0.3) / 0.3));
        if (t < STEP) return crank(0.08);
        // steps onto his own stack and stands tall
        const top = FLR - stackH(t);
        const on = std(STACK_X + 4, { lean: -0.02, neck: -0.12, aL: [0.15, 0.1], aR: [-0.12, 0.1] }, top);
        const m = sstep((t - STEP) / 0.6);
        if (m < 1) { const P = blend(crank(0.08), on, m); P.hipY -= 28 * Math.sin(Math.PI * m); return P; }
        return on;
      };
      // ---------------- the boss ----------------
      const boss = (t) => {
        const top = FLR - pileH(t);
        const P = std(PCX, { f: -1, lean: -0.06, neck: t > 15.0 ? 0.35 : -0.1 }, top);
        P.aL = armTo(P, [PCX - 2, P.hipY - 6], -1); P.aR = armTo(P, [PCX + 14, P.hipY - 6], 1);
        // flips a coin when one lands on his pile
        for (const c of COINS) if (c.to === "boss") { const d = t - c.t - FLY; if (d > 0 && d < 0.5) P.aR = [lerp(0.2, 2.6, Math.sin(Math.PI * d / 0.5)), 0.6]; }
        return P;
      };

      // ---------------- drawing bits ----------------
      const coinAt = (x, y, spin, a, glow) => { if (a <= 0) return; g.save(); g.globalAlpha = a; g.fillStyle = GOLD; g.strokeStyle = "#a87a1c"; g.lineWidth = 2; g.shadowColor = "rgba(255,201,74," + (glow || 0.7) + ")"; g.shadowBlur = 14; g.beginPath(); g.ellipse(x, y, 11 * Math.max(0.15, Math.abs(Math.cos(spin))), 11, 0, 0, 7); g.fill(); g.stroke(); g.restore(); };
      const dest = (c, t) => {
        if (c.to === "boss") return [PCX + 30 * (hash(c.t * 7) - 0.5), FLR - pileH(c.t + FLY) - 4];
        if (c.to === "cost") return [HOLE[0], HOLE[1] + 6];
        return [STACK_X, FLR - stackH(c.t) - 7];
      };
      const flyingCoins = (t) => {
        for (const c of COINS) {
          const d = (t - c.t) / FLY; if (d < 0 || d > 1) continue;
          const [x1, y1] = dest(c, t), x = lerp(OUT[0], x1, d), y = lerp(OUT[1], y1, d) - (c.to === "you" ? 120 : 230) * Math.sin(Math.PI * d);
          coinAt(x, y, t * 14 + c.t, c.to === "cost" && d > 0.85 ? 1 - (d - 0.85) / 0.15 : 1);
        }
      };
      const machine = (t) => {
        g.save(); g.fillStyle = "#24262c"; g.strokeStyle = "#5f636d"; g.lineWidth = 3;
        g.beginPath(); g.roundRect(MX0, MY, MX1 - MX0, FLR - MY, 10); g.fill(); g.stroke();
        g.beginPath(); g.roundRect(OUT[0] - 16, OUT[1] - 26, 32, 28, 4); g.fill(); g.stroke();
        g.fillStyle = "#3a3d45"; g.fillRect(MX0 + 18, MY + 22, 64, 8);
        // the crank wheel
        const a = crankAng(t);
        g.strokeStyle = "#9aa0aa"; g.lineWidth = 4; g.beginPath(); g.arc(WHEEL[0], WHEEL[1], WR, 0, 7); g.stroke();
        g.beginPath(); for (let k = 0; k < 4; k++) { const b = a + k * Math.PI / 2; g.moveTo(WHEEL[0], WHEEL[1]); g.lineTo(WHEEL[0] + WR * Math.cos(b), WHEEL[1] + WR * Math.sin(b)); } g.stroke();
        g.fillStyle = "#c9ccd3"; g.beginPath(); g.arc(WHEEL[0] + WR * Math.cos(a), WHEEL[1] + WR * Math.sin(a), 6, 0, 7); g.fill();
        g.restore();
      };
      const pile = (t) => {
        const H = pileH(t), BH = 15, rows = Math.floor(H / BH);
        g.save(); g.shadowColor = "rgba(255,190,80,0.35)"; g.shadowBlur = 20;
        for (let r = 0; r < rows; r++) {
          const y = FLR - (r + 1) * BH, w = lerp(PX1 - PX0, 46, r / Math.max(1, rows - 1)), x0 = PCX - w / 2, bw = 38, off = (r % 2) * bw / 2;
          for (let x = x0 - off; x < x0 + w; x += bw) { const xa = Math.max(x, x0), xb = Math.min(x + bw - 2, x0 + w); if (xb - xa < 4) continue; const k = hash(r * 31 + Math.floor(x)); g.fillStyle = k > 0.5 ? "#c99a3e" : "#b78a34"; g.fillRect(xa, y + 1, xb - xa, BH - 2); }
        }
        g.restore();
      };
      const myStack = (t) => {
        const n = landed(t, "you"); if (n === 0) return;
        g.save(); g.shadowColor = "rgba(255,201,74,0.9)"; g.shadowBlur = 18;
        for (let i = 0; i < n; i++) { g.fillStyle = i % 2 ? "#ffd56a" : GOLD; g.beginPath(); g.roundRect(STACK_X - 26, FLR - 13 * (i + 1), 52, 12, 5); g.fill(); }
        g.restore();
      };
      const hole = (t) => {
        const pulse = COINS.some((c) => c.to === "cost" && t > c.t + FLY - 0.05 && t < c.t + FLY + 0.3) ? 1 : 0;
        g.save(); g.fillStyle = "#000"; g.beginPath(); g.ellipse(HOLE[0], HOLE[1], 62, 13, 0, 0, 7); g.fill();
        g.strokeStyle = RED; g.lineWidth = 4; g.shadowColor = RED; g.shadowBlur = 14 + 20 * pulse; g.beginPath(); g.ellipse(HOLE[0], HOLE[1], 62, 13, 0, 0, 7); g.stroke(); g.restore();
        txt("COSTS", HOLE[0], FLR + 38, 20, RED, { ls: 5, glow: 6 });
      };
      const bubble = (s, x, y, a, size) => {
        if (a <= 0) return; size = size || 22; const k = 0.7 + 0.3 * eo(clamp(a, 0, 1));
        g.save(); g.font = "800 " + size + "px " + FONT; g.letterSpacing = "2px"; const w = g.measureText(s).width + size * 1.4; g.restore();
        g.save(); g.globalAlpha = a; g.translate(x, y); g.scale(k, k); g.fillStyle = "#f4f5f7"; g.shadowColor = "rgba(255,255,255,0.4)"; g.shadowBlur = 10;
        g.beginPath(); g.roundRect(-w / 2, -size * 1.15, w, size * 2.3, size * 0.7); g.fill(); g.beginPath(); g.moveTo(-8, size * 1.05); g.lineTo(8, size * 1.05); g.lineTo(-4, size * 1.9); g.closePath(); g.fill(); g.restore();
        g.save(); g.translate(x, y); g.scale(k, k); txt(s, 0, 0, size, "#0b0c10", { ls: 2, a }); g.restore();
      };
      const money = (n) => "$" + (n * 100).toLocaleString("en-US");
      const counter = (label, val, x, col, pop, a) => { txt(label, x, 262, 20, "#8a8f99", { ls: 5, a }); g.save(); g.translate(x, 318); const k = 1 + 0.3 * pop; g.scale(k, k); txt(val, 0, 0, 44, col, { ls: 3, a, glow: col === WHITE ? 0 : 12 }); g.restore(); };
      const popOf = (t, who) => { let p = 0; for (const c of COINS) if (c.to === who) { const d = t - c.t - FLY; if (d >= 0 && d < 0.3) p = 1 - d / 0.3; } return p; };

      const scene = (t) => {
        g.fillStyle = "#040405"; g.fillRect(0, 0, 1080, 1920);
        g.save(); g.translate(540, FLR); g.scale(1.2, 1.2); g.translate(-505, -FLR);
        // street lamp
        const cone = g.createLinearGradient(0, 600, 0, FLR); cone.addColorStop(0, "rgba(255,245,225,0.10)"); cone.addColorStop(1, "rgba(255,245,225,0.03)");
        g.fillStyle = cone; g.beginPath(); g.moveTo(520, 600); g.lineTo(560, 600); g.lineTo(980, FLR); g.lineTo(100, FLR); g.closePath(); g.fill();
        const bulb = g.createRadialGradient(540, 598, 2, 540, 598, 60); bulb.addColorStop(0, "rgba(255,250,235,0.95)"); bulb.addColorStop(1, "rgba(255,250,235,0)"); g.fillStyle = bulb; g.beginPath(); g.arc(540, 598, 60, 0, 7); g.fill();
        // floor + reflection band
        const fg = g.createLinearGradient(0, 0, 1080, 0); fg.addColorStop(0, "rgba(255,255,255,0)"); fg.addColorStop(0.5, "rgba(255,255,255,0.4)"); fg.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = fg; g.fillRect(0, FLR, 1080, 3);
        // a warm glow around him once he keeps coins
        const mine = landed(t, "you");
        if (mine > 0) { const a = Math.min(1, mine / 3) * (t > STEP ? 1.3 : 1), rg = g.createRadialGradient(STACK_X + 30, FLR - 120, 10, STACK_X + 30, FLR - 120, 260); rg.addColorStop(0, "rgba(255,201,74," + 0.22 * a + ")"); rg.addColorStop(1, "rgba(255,201,74,0)"); g.fillStyle = rg; g.beginPath(); g.arc(STACK_X + 30, FLR - 120, 260, 0, 7); g.fill(); }

        hole(t); pile(t); machine(t); myStack(t);
        const Fb = fig(Object.assign({ col: "#a7adb8", glowCol: "rgba(200,205,215,0.25)" }, boss(t)));
        const gold = Math.min(1, mine / 3);
        const Fw = fig(Object.assign({ col: gold > 0 ? "rgb(255," + Math.round(lerp(255, 214, gold)) + "," + Math.round(lerp(255, 120, gold)) + ")" : "#eef0f4", glowCol: "rgba(255," + Math.round(lerp(255, 201, gold)) + "," + Math.round(lerp(255, 74, gold)) + "," + (0.5 + 0.35 * gold) + ")" }, worker(t)));
        flyingCoins(t);
        txt("BOSS", Fb.head[0], Fb.head[1] - 52, 20, "#a7adb8", { ls: 5 });
        txt("WORKER", Fw.head[0], Fw.head[1] - 52, 20, gold > 0.5 ? GOLD : "#e9ebf0", { ls: 5, glow: gold * 8 });
        bubble("AND ME?", Fw.head[0] + 40, Fw.head[1] - 110, showFor(t, ASK + 0.3, KEEP));
        bubble("HEY! THAT'S MINE.", Fb.head[0] - 90, Fb.head[1] - 110, showFor(t, 14.9, 16.6));
        bubble("KEEP CRANKING.", Fb.head[0] - 80, Fb.head[1] - 110, showFor(t, 5.0, 6.6));
        g.restore();

        // ---- top: the hook, then the three counters ----
        const hA = 1 - sstep((t - 3.4) / 0.3);
        txt("WHERE DOES", 540, 120, 56, WHITE, { ls: 6, a: hA, glow: 6 });
        txt("YOUR MONEY GO?", 540, 190, 56, GOLD, { ls: 6, a: hA, glow: 12 });
        const cA = sstep((t - 0.6) / 0.4) * (1 - sstep((t - 20.1) / 0.3) * 0);
        counter("THEIR PILE", money(124 + landed(t, "boss")), 210, WHITE, popOf(t, "boss"), cA);
        counter("COSTS", money(landed(t, "cost")), 540, RED, popOf(t, "cost"), cA);
        const you = landed(t, "you");
        counter("YOURS", money(you), 870, you ? GOLD : "#8a8f99", popOf(t, "you") + (t > ASK && t < KEEP ? 0.25 * Math.abs(Math.sin(t * 9)) : 0), cA);
        // ---- the ending ----
        const e1 = sstep((t - 20.4) / 0.35), e2 = sstep((t - 21.5) / 0.35);
        txt("YOUR WORK BUILDS", 540, 1600, 44, WHITE, { ls: 5, a: e1, glow: 6 });
        txt("THEIR PILE.", 540, 1656, 44, WHITE, { ls: 5, a: e1, glow: 6 });
        txt("KEEP A COIN. BUILD YOURS.", 540, 1740, 40, GOLD, { ls: 5, a: e2, glow: 12 });
      };

      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        scene(t);
        drawLogo(g, 1, MID, 1000, 0.7, 0.5); // QUICK WHY watermark, centred
      };
      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => renderAt(tl.time()));
      renderAt(0);
'''

pre = JS_PRE.replace("/*TIMING*/{}/*END*/", '/*TIMING*/{"duration":%s,"lines":[]}/*END*/' % DUR) + f"      const DURX = {DUR};\n"
root = ('  <div id="root" data-composition-id="visuals" data-width="1080" data-height="1920" data-layout-allow-overlap data-layout-allow-overflow>\n'
        + body + '\n  </div>\n\n')
init = '      ["v-bg", "v-ov"].forEach((b) => tl.set("#" + b, { opacity: 0 }, 0));\n'
open(os.path.join(HERE, "..", "compositions", "visuals.html"), "w").write(HEAD + root + pre + init + LOGO + js + JS_POST)
print("ok")
