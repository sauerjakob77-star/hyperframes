"""Dark Stickman 27 "The Ice Bath" (EGO VS OBSESSION), 24 s.
Five stick figures sit in ice baths, a stopwatch runs. MOTIVATION bails first ("NOPE."), TALENT gives up
("I'M DONE."), DISCIPLINE (gold) hits his GOAL 3:00 and leaves on purpose. "ONLY 2 LEFT." EGO goes RED MODE
(the water boils), OBSESSION goes BLUE MODE (the water freezes). A spark between them; Obsession freezes,
the watch stops at 10:01, EGO 2 - 1. End: "OBSESSION WENT BLUE." / "EGO SAW RED." / "ROUND 4?"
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
      const GOLD = "#ffc94a", RED = "#ff4a3d", BLUE = "#4fa8ff", ICE = "#bfe3ff";
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const sstep = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
      const showFor = (t, t0, t1) => sstep((t - t0) / 0.15) * (1 - sstep((t - t1 + 0.2) / 0.2));
      const mixCol = (a, b, m) => { const p = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)); const A = p(a), B = p(b); return "rgb(" + A.map((v, i) => Math.round(lerp(v, B[i], clamp(m, 0, 1)))).join(",") + ")"; };
      const ik2 = (a, b, r1, r2, f, bend) => {
        const vx = b[0] - a[0], vy = b[1] - a[1], d = clamp(Math.hypot(vx, vy), 1, r1 + r2 - 0.5), phi = Math.atan2(f * vx, vy);
        const al = Math.acos(clamp((r1 * r1 + d * d - r2 * r2) / (2 * r1 * d), -1, 1)), A1 = phi + bend * al;
        const e = [a[0] + f * Math.sin(A1) * r1, a[1] + Math.cos(A1) * r1], A2 = Math.atan2(f * (b[0] - e[0]), b[1] - e[1]);
        return [A1, A2 - A1];
      };
      const armTo = (P, h, bend) => { const s = P.s, f = P.f, lean = P.lean, sho = [P.x + f * Math.sin(lean) * LEN.to * s, P.hipY - Math.cos(lean) * LEN.to * s]; const a = ik2(sho, h, LEN.ua * s, LEN.fa * s, f, bend); a[0] -= lean; return a; };

      // ---------------- the bath house ----------------
      const TX = [140, 340, 540, 740, 940];               // MOTIVATION, TALENT, EGO, OBSESSION, DISCIPLINE
      const NAMES = ["MOTIVATION", "TALENT", "EGO", "OBSESSION", "DISCIPLINE"];
      const RIM = 1230, BOT = 1415, FLR = 1436, FS = 0.85, HW = 86;
      const SIT = RIM + 30, STAND_IN = RIM - 22, STAND = FLR - (LEN.th + LEN.sh) * FS - 9 * FS;

      // virtual stopwatch (seconds in the bath) against film time
      const CLK = [[0, 0], [1.0, 10], [2.8, 30], [3.75, 41], [5.6, 153], [6.6, 180], [8.3, 215], [9.4, 255], [10.6, 292], [13.0, 386], [18.4, 601]];
      const clock = (t) => { if (t >= CLK[CLK.length - 1][0]) return CLK[CLK.length - 1][1]; for (let i = 1; i < CLK.length; i++) if (t < CLK[i][0]) return lerp(CLK[i - 1][1], CLK[i][1], (t - CLK[i - 1][0]) / (CLK[i][0] - CLK[i - 1][0])); return 0; };
      const mmss = (v) => { v = Math.floor(v); return Math.floor(v / 60) + ":" + String(v % 60).padStart(2, "0"); };

      // key moments
      const M_UP = 3.35, M_HOP = 3.6;                    // motivation bails
      const T_UP = 5.25, T_HOP = 5.6;                    // talent gives up
      const D_GOAL = 6.6, D_UP = 7.0, D_HOP = 7.6;       // discipline hits 3:00 and leaves on purpose
      const RED_T = 10.6, BLUE_T = 13.0, FREEZE = 17.2, WIN = 18.6;

      // camera: [t, cx, cy, zoom]
      const CAM = [[0, 540, 1250, 1.0], [1.1, 540, 1250, 1.0], [2.1, 640, 1185, 1.6], [2.85, 640, 1185, 1.6], [3.3, 540, 1250, 1.0], [4.1, 540, 1250, 1.0], [4.6, 400, 1225, 1.3], [5.9, 420, 1228, 1.3], [6.3, 780, 1220, 1.3], [8.0, 800, 1220, 1.3], [8.8, 640, 1195, 1.55], [17.0, 640, 1190, 1.75], [18.2, 640, 1190, 1.75], [19.4, 640, 1215, 1.45], [24, 640, 1215, 1.45]];
      const cam = (t) => { for (let i = 1; i < CAM.length; i++) if (t < CAM[i][0]) { const a = CAM[i - 1], b = CAM[i], m = eio(clamp((t - a[0]) / (b[0] - a[0]), 0, 1)); return [lerp(a[1], b[1], m), lerp(a[2], b[2], m), lerp(a[3], b[3], m)]; } const l = CAM[CAM.length - 1]; return [l[1], l[2], l[3]]; };

      // ---------------- poses ----------------
      const sitLegsTub = { lL: [1.45, -1.6], lR: [1.3, -1.5] };
      const shiver = (t, x, k) => k * Math.sin(t * 61 + x) * (0.6 + 0.4 * Math.sin(t * 7.3 + x));
      // sitting in the tub, both hands on the rim
      const sitP = (x, t, k, o) => {
        o = o || {};
        const P = Object.assign({ x: x + 2.5 * shiver(t, x, k), f: 1, s: FS, hipY: SIT + (o.drop || 0), lean: (o.lean || 0) + 0.03 * shiver(t, x + 3, k), neck: (o.neck || 0) + 0.05 * shiver(t, x + 7, k) }, sitLegsTub);
        const wide = o.wide || 0;
        P.aL = armTo(P, [x + 64 + wide, RIM - 4], 1);
        P.aR = armTo(P, [x - 64 - wide, RIM - 4], -1);
        return P;
      };
      // climbing out: stand in the tub, hop over the rim, walk away (dir -1 left, +1 right)
      const leave = (x, t, tUp, tHop, dir, calm) => {
        const upLen = calm ? 0.55 : 0.25, hopLen = calm ? 0.6 : 0.42, spd = calm ? 190 : 330;
        if (t < tUp) return { P: sitP(x, t, calm ? 0 : 1), out: false };
        if (t < tHop) {
          const m = sstep((t - tUp) / upLen);
          return { P: { x, f: dir, s: FS, hipY: lerp(SIT, STAND_IN, m), lean: 0.05 * (1 - m), neck: 0, lL: [lerp(1.45, 0.05, m), lerp(-1.6, -0.05, m)], lR: [lerp(1.3, -0.05, m), lerp(-1.5, -0.05, m)], aL: [lerp(-0.6, 0.15, m), 0.2], aR: [lerp(0.6, -0.1, m), 0.2] }, out: false };
        }
        const xl = x + dir * (HW + 52);
        if (t < tHop + hopLen) {
          const m = (t - tHop) / hopLen, e = sstep(m), tuck = Math.sin(Math.PI * m);
          return { P: { x: lerp(x, xl, e), f: dir, s: FS, hipY: lerp(STAND_IN, STAND, e) - (calm ? 55 : 80) * tuck, lean: 0.2 * tuck, neck: 0, lL: [0.05 + 1.2 * tuck, -0.05 - 1.6 * tuck], lR: [-0.05 + 0.7 * tuck, -0.05 - 1.2 * tuck], aL: [0.15 + 1.6 * tuck, 0.3], aR: [-0.1 + 1.2 * tuck, 0.3] }, out: true };
        }
        const d = t - tHop - hopLen, W_ = walk(d * (calm ? 9 : 14), calm ? 0.7 : 1.1);
        return { P: Object.assign({ x: xl + dir * spd * d, f: dir, s: FS, hipY: STAND, lean: calm ? 0.04 : 0.15, neck: 0 }, W_), out: true };
      };

      // ---------------- drawing bits ----------------
      const water = (x, t, mode, heat, ice) => {
        // water surface inside the rim (drawn before the figure)
        g.save();
        let col = mixCol("#2f7fe0", "#e0402e", heat); if (ice > 0) col = mixCol("#2f7fe0", "#9fd4ff", ice);
        g.fillStyle = col; g.shadowColor = heat > 0 ? "rgba(255,70,40,0.8)" : "rgba(70,150,255,0.7)"; g.shadowBlur = 18;
        g.beginPath(); g.ellipse(x, RIM + 3, HW - 6, 11, 0, 0, 7); g.fill();
        g.restore();
      };
      const waterFront = (x, t, heat, ice, k) => {
        g.save();
        let col = mixCol("#2f7fe0", "#e0402e", heat); if (ice > 0) col = mixCol("#2f7fe0", "#cfeaff", ice);
        g.globalAlpha = 0.72 + 0.25 * ice; g.fillStyle = col;
        g.beginPath(); g.ellipse(x, RIM + 3, HW - 6, 11, 0, 0, Math.PI); g.lineTo(x - HW + 6, RIM + 3); g.ellipse(x, RIM + 1, HW - 6, 5, 0, Math.PI, 0, true); g.fill();
        g.globalAlpha = 1;
        // ice cubes floating (they melt away in red water)
        const cubes = 6 * (1 - heat);
        for (let i = 0; i < 6; i++) {
          if (i >= cubes) break;
          const u = (i + 0.5) / 6, cx = x - (HW - 18) + u * (HW - 18) * 2, cy = RIM + 3 + 7 * Math.sin(Math.PI * u) + 1.5 * Math.sin(t * 2 + i), sz = 9 + 4 * hash(i + k);
          g.save(); g.translate(cx, cy); g.rotate(0.4 * (hash(i * 3 + k) - 0.5) + 0.05 * Math.sin(t * 1.7 + i)); g.fillStyle = "rgba(225,240,255,0.92)"; g.shadowColor = "rgba(200,230,255,0.8)"; g.shadowBlur = 8; g.fillRect(-sz / 2, -sz / 2, sz, sz * 0.8); g.restore();
        }
        // boiling: bubbles
        if (heat > 0.05) for (let i = 0; i < 7; i++) {
          const ph = (t * 1.6 + hash(i + 11)) % 1, bx = x + (hash(i + 21) - 0.5) * 2 * (HW - 20), by = RIM + 4 + 6 * hash(i + 5);
          g.save(); g.globalAlpha = heat * Math.sin(Math.PI * ph); g.strokeStyle = "#ffd0c0"; g.lineWidth = 2; g.beginPath(); g.arc(bx, by - 3 * ph, 2 + 4 * ph, 0, 7); g.stroke(); g.restore();
        }
        // frozen solid: cracks across the top
        if (ice > 0.05) { g.save(); g.globalAlpha = ice; g.strokeStyle = "rgba(255,255,255,0.85)"; g.lineWidth = 1.6; g.beginPath(); for (let i = 0; i < 5; i++) { const a = x - 60 + 30 * i, b = RIM - 3 + 10 * hash(i + 40); g.moveTo(a, b); g.lineTo(a + 14, b + 6); g.lineTo(a + 24, b + 2); } g.stroke(); g.restore(); }
        g.restore();
      };
      const tubBody = (x, a, ice, heatGlow) => {
        g.save(); g.globalAlpha = a;
        g.fillStyle = "#050507"; g.strokeStyle = "#eef0f4"; g.lineWidth = 7; g.lineJoin = "round"; g.lineCap = "round";
        g.shadowColor = heatGlow > 0 ? "rgba(255,70,40," + 0.8 * heatGlow + ")" : "rgba(255,255,255,0.45)"; g.shadowBlur = 16;
        g.beginPath(); g.moveTo(x - HW, RIM); g.ellipse(x, RIM, HW, 14, 0, Math.PI, 0, true); g.lineTo(x + HW - 14, BOT); g.quadraticCurveTo(x, BOT + 8, x - HW + 14, BOT); g.closePath(); g.fill(); g.stroke();
        // back half of the rim
        g.beginPath(); g.ellipse(x, RIM, HW, 14, 0, Math.PI, 0); g.stroke();
        // feet
        g.lineWidth = 6; g.beginPath(); g.moveTo(x - HW + 22, BOT + 2); g.lineTo(x - HW + 16, FLR - 2); g.moveTo(x + HW - 22, BOT + 2); g.lineTo(x + HW - 16, FLR - 2); g.stroke();
        // icicles
        if (ice > 0.02) { g.fillStyle = ICE; g.shadowColor = "rgba(150,210,255,0.9)"; g.shadowBlur = 10; for (let i = 0; i < 11; i++) { const u = (i + 0.5) / 11, ang = Math.PI - u * Math.PI, ix = x + Math.cos(ang) * HW, iy = RIM + Math.sin(ang) * 14, len = ice * (10 + 22 * hash(i + 60)); g.beginPath(); g.moveTo(ix - 4.5, iy); g.lineTo(ix + 4.5, iy); g.lineTo(ix, iy + len); g.closePath(); g.fill(); } }
        g.restore();
      };
      const label = (s, x, y, col, a, glow) => { if (a <= 0.01) return; txt(s, x, y, 19, col, { ls: 4, a, glow: glow || 0 }); };
      const puff = (hx, hy, t, seed, a) => { const ph = (t * 0.55 + hash(seed)) % 1; if (ph > 0.6 || a <= 0) return; const m = ph / 0.6; g.save(); g.globalAlpha = a * 0.35 * Math.sin(Math.PI * m); g.fillStyle = "#dfe6f0"; for (let i = 0; i < 3; i++) { g.beginPath(); g.arc(hx + 30 + 26 * m + 9 * i, hy + 8 - 26 * m - 4 * i, 6 + 10 * m, 0, 7); g.fill(); } g.restore(); };
      const steam = (x, t, a) => { if (a <= 0) return; g.save(); for (let i = 0; i < 6; i++) { const ph = (t * 0.6 + hash(i + 70)) % 1, sx = x + (hash(i + 80) - 0.5) * 140 + 10 * Math.sin(t * 2 + i); g.globalAlpha = a * 0.22 * Math.sin(Math.PI * ph); g.fillStyle = "#ffd6cc"; g.beginPath(); g.arc(sx, RIM - 10 - 120 * ph, 10 + 16 * ph, 0, 7); g.fill(); } g.restore(); };
      const burst = (x, y, t, t0, col) => {
        const d = t - t0; if (d < 0 || d > 1.6) return;
        const a = 1 - sstep(d / 1.6);
        g.save(); g.strokeStyle = col; g.shadowColor = col; g.shadowBlur = 24; g.lineCap = "round";
        for (let i = 0; i < 18; i++) { const ang = i / 18 * Math.PI * 2 + d * 0.4, r0 = 60 + 40 * d, r1 = r0 + 140 + 260 * sstep(d / 0.5); g.globalAlpha = a * (0.35 + 0.35 * hash(i)); g.lineWidth = 3 + 4 * hash(i + 9); g.beginPath(); g.moveTo(x + Math.cos(ang) * r0, y + Math.sin(ang) * r0); g.lineTo(x + Math.cos(ang) * r1, y + Math.sin(ang) * r1); g.stroke(); }
        g.globalAlpha = a; g.lineWidth = 6; g.beginPath(); g.arc(x, y, 60 + 520 * eo(clamp(d / 1.1, 0, 1)), 0, 7); g.stroke();
        g.restore();
      };
      const aura = (x, y, r, rgb, a) => { if (a <= 0) return; const rg = g.createRadialGradient(x, y, 10, x, y, r); rg.addColorStop(0, "rgba(" + rgb + "," + a + ")"); rg.addColorStop(1, "rgba(" + rgb + ",0)"); g.fillStyle = rg; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); };
      const sparkle = (x, y, t, a, n) => { if (a <= 0) return; g.save(); g.strokeStyle = "#e8f4ff"; g.shadowColor = "rgba(150,210,255,0.9)"; g.shadowBlur = 10; g.lineWidth = 2.5; for (let i = 0; i < n; i++) { const ph = (t * 0.7 + hash(i + 90)) % 1, sx = x + (hash(i + 100) - 0.5) * 300, sy = y + (hash(i + 110) - 0.5) * 260, s = 7 * Math.sin(Math.PI * ph); g.globalAlpha = a * Math.sin(Math.PI * ph); g.beginPath(); g.moveTo(sx - s, sy); g.lineTo(sx + s, sy); g.moveTo(sx, sy - s); g.lineTo(sx, sy + s); g.stroke(); } g.restore(); };
      const bolt = (A, B, t, p, a) => {
        if (a <= 0) return;
        const M = [lerp(A[0], B[0], p), lerp(A[1], B[1], p) - 6];
        const seg = (P0, P1, col, seed) => { g.strokeStyle = col; g.shadowColor = col; g.beginPath(); g.moveTo(P0[0], P0[1]); const n = 6, fr = Math.floor(t * 18); for (let i = 1; i < n; i++) { const u = i / n; g.lineTo(lerp(P0[0], P1[0], u), lerp(P0[1], P1[1], u) + 16 * (hash(fr * 7 + i + seed) - 0.5)); } g.lineTo(P1[0], P1[1]); g.stroke(); };
        g.save(); g.globalAlpha = a; g.lineWidth = 4; g.shadowBlur = 16; g.lineCap = "round"; g.lineJoin = "round";
        seg(A, M, RED, 1); seg(M, B, BLUE, 50);
        aura(M[0], M[1], 60, "255,255,255", 0.5 * a);
        g.fillStyle = "#ffffff"; g.shadowColor = "#fff"; g.shadowBlur = 20; g.beginPath(); g.arc(M[0], M[1], 7 + 2 * Math.sin(t * 40), 0, 7); g.fill();
        g.restore();
      };
      const chip = (s, x, y, col, a, size, fill) => {
        if (a <= 0) return;
        g.save(); g.font = "800 " + size + "px " + FONT; g.letterSpacing = "3px"; const w = g.measureText(s).width + 34; g.restore();
        g.save(); g.globalAlpha = a; g.strokeStyle = col; g.lineWidth = 3; g.shadowColor = col; g.shadowBlur = 10; if (fill) { g.fillStyle = fill; g.beginPath(); g.roundRect(x - w / 2, y - size * 0.95, w, size * 1.9, 10); g.fill(); } g.beginPath(); g.roundRect(x - w / 2, y - size * 0.95, w, size * 1.9, 10); g.stroke(); g.restore();
        txt(s, x, y, size, col, { ls: 3, a });
      };

      // ---------------- the scene ----------------
      const scene = (t) => {
        g.fillStyle = "#040405"; g.fillRect(0, 0, 1080, 1920);
        const redA = sstep((t - RED_T) / 0.4), blueA = sstep((t - BLUE_T) / 0.4), frz = sstep((t - FREEZE) / 1.2);
        // room tint
        const rg = g.createRadialGradient(540, 1150, 150, 540, 1150, 1100); rg.addColorStop(0, "rgba(30,34,44,0.55)"); rg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = rg; g.fillRect(0, 0, 1080, 1920);

        const [cx, cy, z] = cam(t);
        g.save(); g.translate(540, 1340); g.scale(z, z); g.translate(-cx, -cy);
        // floor
        const fg = g.createLinearGradient(-200, 0, 1280, 0); fg.addColorStop(0, "rgba(255,255,255,0)"); fg.addColorStop(0.5, "rgba(255,255,255,0.4)"); fg.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = fg; g.fillRect(-200, FLR, 1480, 3);

        // glows behind the two finalists
        aura(TX[2], RIM - 120, 330, "255,60,40", 0.32 * redA);
        aura(TX[3], RIM - 120, 330, "70,150,255", 0.32 * blueA * (1 - 0.75 * frz));
        // discipline: warm gold light while he is in the bath
        const dGone = sstep((t - D_HOP - 0.6) / 0.8);
        aura(TX[4], RIM - 110, 220, "255,201,74", 0.18 * (1 - dGone));

        // state per bather
        const heat = [0, 0, sstep((t - RED_T) / 1.2), 0, 0];
        const ice = [0, 0, 0, sstep((t - BLUE_T) / 1.6) * (0.75 + 0.25 * frz), 0];
        const egoK = t < RED_T ? 0.4 + 1.3 * sstep((t - 9.3) / 1.0) : 0.1;
        const obsK = t < BLUE_T ? (t > 11.6 ? 0.4 + 1.3 * sstep((t - 11.8) / 1.0) : 0.4) : t < FREEZE ? 0.15 + 0.9 * sstep((t - 15.6) / 1.4) : 0;
        const egoP = sitP(TX[2], t, egoK, t < RED_T ? { lean: 0.12 * sstep((t - 9.3) / 0.6), neck: 0.35 * sstep((t - 9.3) / 0.6), drop: 8 * sstep((t - 9.3) / 0.6) } : { neck: -0.05 });
        const obsP = sitP(TX[3], t, obsK, t < BLUE_T ? { lean: 0.12 * sstep((t - 11.8) / 0.6), neck: 0.35 * sstep((t - 11.8) / 0.6), drop: 8 * sstep((t - 11.8) / 0.6) } : t < FREEZE ? { wide: 18, neck: 0.1 * sstep((t - 15.6) / 1.4) } : { wide: 18 * (1 - frz), lean: 0.1 * frz, neck: 0.1 + 0.35 * frz, drop: 6 * frz });
        const mot = leave(TX[0], t, M_UP, M_HOP, -1, false);
        const tal = leave(TX[1], t, T_UP, T_HOP, -1, false);
        if (t < T_UP && t > 3.9) { tal.P = sitP(TX[1], t, 0.4 + 1.6 * sstep((t - 4.2) / 0.8)); }
        const dis = leave(TX[4], t, D_UP, D_HOP, 1, true);
        if (t < D_UP) dis.P = sitP(TX[4], t, 0, { neck: -0.05 });
        if (t < M_UP) mot.P = sitP(TX[0], t, 0.5 + 1.2 * sstep((t - 2.9) / 0.4));

        const look = [
          { P: mot.P, out: mot.out, col: "#eef0f4", glow: "rgba(255,255,255,0.45)" },
          { P: tal.P, out: tal.out, col: "#eef0f4", glow: "rgba(255,255,255,0.45)" },
          { P: egoP, out: false, col: mixCol("#eef0f4", "#ff5a4a", redA), glow: redA > 0.5 ? "rgba(255,60,40,0.95)" : "rgba(255,255,255,0.45)" },
          { P: obsP, out: false, col: frz > 0 ? mixCol("#5ab0ff", "#8e98a6", frz) : mixCol("#eef0f4", "#5ab0ff", blueA), glow: frz > 0.5 ? "rgba(150,170,200,0.25)" : blueA > 0.5 ? "rgba(70,150,255,0.95)" : "rgba(255,255,255,0.45)" },
          { P: dis.P, out: dis.out, col: "#ffffff", glow: "rgba(255,201,74,0.85)" },
        ];
        const heads = [];
        for (let i = 0; i < 5; i++) {
          const x = TX[i], gone = i === 0 ? sstep((t - M_HOP - 0.4) / 0.6) : i === 1 ? sstep((t - T_HOP - 0.4) / 0.6) : i === 4 ? dGone : 0;
          water(x, t, 0, heat[i], ice[i]);
          if (!look[i].out) heads[i] = fig(Object.assign({ col: look[i].col, glowCol: look[i].glow }, look[i].P)).head;
          waterFront(x, t, heat[i], ice[i], i * 13);
          tubBody(x, 1 - 0.55 * gone, ice[i], heat[i]);
        }
        for (let i = 0; i < 5; i++) if (look[i].out) heads[i] = fig(Object.assign({ col: look[i].col, glowCol: look[i].glow }, look[i].P)).head;

        // breath in the cold
        for (let i = 0; i < 5; i++) { const h = heads[i]; if (!h) continue; let a = 1; if (i === 2) a = 1 - redA; if (i === 3) a = 1 - blueA * (1 - frz); if (look[i].out) a *= 0.6; puff(h[0], h[1], t, i * 5, a); }
        steam(TX[2], t, heat[2]);
        // the two modes
        burst(heads[2][0], heads[2][1] + 40, t, RED_T, RED);
        burst(heads[3][0], heads[3][1] + 40, t, BLUE_T, BLUE);
        sparkle(TX[3], RIM - 110, t, blueA * (1 - frz * 0.6), 9);
        // the face-off: spark between the two heads, ego slowly pushes it over
        const boltA = showFor(t, 1.35, 2.9) * 0.9 + sstep((t - 14.2) / 0.4) * (1 - sstep((t - FREEZE - 0.3) / 0.5));
        const push = 0.5 + 0.14 * sstep((t - 14.5) / 3.0);
        bolt([heads[2][0] + 34, heads[2][1]], [heads[3][0] - 34, heads[3][1]], t, push, boltA);

        // name labels over the heads
        const lab = (i, col, a, glow) => { const h = heads[i]; label(NAMES[i], h[0], h[1] - 62, col, a, glow); };
        lab(0, "#aeb3bd", 1 - sstep((t - M_HOP) / 0.3));
        lab(1, "#aeb3bd", 1 - sstep((t - T_HOP) / 0.3));
        lab(2, redA > 0 ? mixCol("#aeb3bd", "#ff5a4a", redA) : "#aeb3bd", 1, redA * 10);
        lab(3, frz > 0 ? mixCol("#5ab0ff", "#7c8592", frz) : mixCol("#aeb3bd", "#5ab0ff", blueA), 1, blueA * 10 * (1 - frz));
        lab(4, GOLD, 1 - sstep((t - D_HOP - 0.2) / 0.3), 8);
        // little reactions
        txt("NOPE.", heads[0][0], heads[0][1] - 96, 24, WHITE, { ls: 3, a: showFor(t, M_UP, M_HOP + 0.8) });
        txt("I'M DONE.", heads[1][0], heads[1][1] - 96, 24, WHITE, { ls: 3, a: showFor(t, T_UP - 0.2, T_HOP + 0.9) });
        g.restore();

        // ---------------- screen-space overlays ----------------
        const endA = sstep((t - 19.2) / 0.4);
        const tA = 1 - endA;
        txt("EGO VS OBSESSION", 540, 118, 54, WHITE, { ls: 6, a: tA, glow: 6 });
        txt("THE ICE BATH.", 540, 186, 40, "#8fc8ff", { ls: 8, a: tA, glow: 10 });
        // stopwatch
        const run = t < WIN, cl = clock(t), red = redA > 0.5;
        const tc = red ? RED : WHITE;
        chip(mmss(cl), 540, 300, tc, 1, 36, red ? "rgba(255,60,40,0.1)" : null);
        // score
        const sc = t >= WIN ? 2 : 1, pp = t >= WIN ? 1 + 0.4 * (1 - sstep((t - WIN) / 0.35)) : 1;
        g.save(); g.translate(540, 380);
        txt("EGO", -150, 0, 30, "#ff6a5c", { ls: 4, glow: 6 });
        g.save(); g.scale(pp, pp); txt(sc + " - 1", 0, 0, 34, WHITE, { ls: 4 }); g.restore();
        txt("OBSESSION", 200, 0, 30, frz > 0.5 ? "#8e98a6" : "#6fb6ff", { ls: 4, glow: 6 });
        g.restore();
        chip("LAST ROUND.", 540, 470, RED, showFor(t, 1.4, 3.0), 24, "rgba(255,60,40,0.12)");
        const gA = showFor(t, 6.0, 8.3), hit = t >= D_GOAL;
        chip(hit ? "DISCIPLINE: GOAL 3:00 \u2713" : "DISCIPLINE: GOAL 3:00", 540, 470, hit ? GOLD : "#c9ccd3", gA, 22, hit ? "rgba(255,201,74,0.12)" : null);
        if (gA > 0) { const pr = clamp(clock(t) / 180, 0, 1); g.save(); g.globalAlpha = gA; g.fillStyle = "rgba(255,255,255,0.15)"; g.fillRect(400, 515, 280, 5); g.fillStyle = GOLD; g.shadowColor = GOLD; g.shadowBlur = 10; g.fillRect(400, 515, 280 * pr, 5); g.restore(); }
        txt("RED MODE.", 540, 560, 64, RED, { ls: 8, a: showFor(t, RED_T + 0.05, RED_T + 2.0), glow: 18 });
        txt("BLUE MODE.", 540, 560, 64, BLUE, { ls: 8, a: showFor(t, BLUE_T + 0.05, BLUE_T + 2.0), glow: 18 });
        txt("FROZEN.", 540, 560, 52, "#9aa6b4", { ls: 8, a: showFor(t, FREEZE + 0.9, 19.3) });
        txt("ONLY 2 LEFT.", 540, 560, 50, WHITE, { ls: 6, a: showFor(t, 8.4, 9.9), glow: 8 });
        // the ending
        if (endA > 0) {
          const l1 = sstep((t - 19.3) / 0.35), l2 = sstep((t - 20.4) / 0.35);
          g.save(); g.font = "800 58px " + FONT; g.letterSpacing = "5px"; const w1 = g.measureText("OBSESSION WENT BLUE.").width, wa = g.measureText("OBSESSION WENT ").width, w2 = g.measureText("EGO SAW RED.").width, wb = g.measureText("EGO SAW ").width; g.restore();
          txt("OBSESSION WENT ", 540 - w1 / 2, 130, 58, WHITE, { ls: 5, al: "left", a: l1, glow: 6 });
          txt("BLUE.", 540 - w1 / 2 + wa, 130, 58, BLUE, { ls: 5, al: "left", a: l1, glow: 14 });
          txt("EGO SAW ", 540 - w2 / 2, 205, 58, WHITE, { ls: 5, al: "left", a: l2, glow: 6 });
          txt("RED.", 540 - w2 / 2 + wb, 205, 58, RED, { ls: 5, al: "left", a: l2, glow: 14 });
          txt("ROUND 4?", 540, 1760, 34, "#c9ccd3", { ls: 10, a: sstep((t - 21.6) / 0.4) });
        }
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
