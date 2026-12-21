"""Dark Stickman 26 "The Juice" (stacked split screen: YELLS above, BREATHES FIRST below), 24 s.
"BREATHE BEFORE YOU YELL." A kid trips and spills a cup of juice. Above, the parent storms over, yells
"WHAT IS WRONG WITH YOU?!" / "LOOK AT THIS MESS!" and walks off; the kid is left alone: "...SORRY."
Below, the parent counts three breaths (BREATHS 00 -> 03), kneels: "ACCIDENTS HAPPEN." / "LET'S CLEAN IT.",
they wipe it up together and hug. End line: "IT WAS JUST JUICE."
Run: python3 visuals_gen.py"""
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
      const mixA = (a, b, m) => [lerp(a[0], b[0], m), lerp(a[1], b[1], m)];
      const blend = (A, B, m) => Object.assign({}, m < 0.5 ? A : B, { x: lerp(A.x, B.x, m), lean: lerp(A.lean || 0, B.lean || 0, m), neck: lerp(A.neck || 0, B.neck || 0, m), hipY: lerp(A.hipY, B.hipY, m), lL: mixA(A.lL, B.lL, m), lR: mixA(A.lR, B.lR, m), aL: mixA(A.aL, B.aL, m), aR: mixA(A.aR, B.aR, m) });

      // ---------------- the two panels ----------------
      const FL = 560;                          // floor in panel space
      const OY = [260, 1060];                  // panel origins: top YELLS, bottom BREATHES FIRST
      const KS = 0.38, PS = 0.62;              // kid / parent scale
      const PUD = 520;                         // where the juice lands
      // put the feet on the floor
      const grounded = (F) => { if (F.hipY != null) return F; const s = F.s, fy = (p) => (Math.cos(p[0]) * LEN.th + Math.cos(p[0] + p[1]) * LEN.sh) * s; return Object.assign({}, F, { hipY: FL - Math.max(fy(F.lL), fy(F.lR)) - 9 * s }); };
      const std = (x, f, s, o) => grounded(Object.assign({ x, f, s, lean: 0.03, neck: 0, lL: [0.05, -0.05], lR: [-0.05, -0.05], aL: [0.12, 0.15], aR: [-0.1, 0.15] }, o || {}));
      const walking = (x, f, s, ph, amp, o) => grounded(Object.assign({ x, f, s, lean: 0.06, neck: 0 }, walk(ph, amp), o || {}));
      const ik2 = (a, b, r1, r2, f, bend) => {
        const vx = b[0] - a[0], vy = b[1] - a[1], d = clamp(Math.hypot(vx, vy), 1, r1 + r2 - 0.5), phi = Math.atan2(f * vx, vy);
        const al = Math.acos(clamp((r1 * r1 + d * d - r2 * r2) / (2 * r1 * d), -1, 1)), A1 = phi + bend * al;
        const e = [a[0] + f * Math.sin(A1) * r1, a[1] + Math.cos(A1) * r1], A2 = Math.atan2(f * (b[0] - e[0]), b[1] - e[1]);
        return [A1, A2 - A1];
      };
      // put a hand on a world point
      const armTo = (P, h, bend) => { const s = P.s, f = P.f, lean = P.lean, sho = [P.x + f * Math.sin(lean) * LEN.to * s, P.hipY - Math.cos(lean) * LEN.to * s]; const a = ik2(sho, h, LEN.ua * s, LEN.fa * s, f, bend); a[0] -= lean; return a; };
      // on both knees, bent over the floor, one hand scrubbing in small circles, the other flat on the floor
      const scrub = (x, f, s, lean, cx, r, w, tt, still) => { const P = grounded({ x, f, s, lean, neck: 0.3, lL: [0, -1.57], lR: [0.05, -1.57] }); P.aR = armTo(P, [cx + r * Math.cos(tt * w), FL - 4 - 3 * Math.max(0, Math.sin(tt * w))], -1); P.aL = armTo(P, still, -1); return P; };
      const kneel = (x, f, s, o) => grounded(Object.assign({ x, f, s, lean: 0.25, neck: 0.1, lL: [1.57, -1.57], lR: [0, -1.57], aL: [0.4, 0.3], aR: [0.2, 0.3] }, o || {}));

      // ---------------- the kid (same in both panels until the spill) ----------------
      const K_TRIP = 1.4, K_DOWN = 1.75, K_UP = 2.35;
      const kidBase = (t) => {
        const xw = 150 + 160 * Math.min(t, K_TRIP);
        if (t < K_TRIP) return walking(xw, 1, KS, t * 11, 0.9, { aR: [1.35, -0.9], lean: 0.05 });
        const down = kneel(xw + 18, 1, KS, { lean: 0.75, neck: -0.2, aL: [0.55, 0.15], aR: [0.65, 0.1] });
        if (t < K_DOWN) { const m = sstep((t - K_TRIP) / (K_DOWN - K_TRIP)); return blend(walking(xw, 1, KS, K_TRIP * 11, 0.9, { aR: [2.2, 0], aL: [1.8, 0.1], lean: 0.5 }), down, m); }
        const st = std(xw + 18, 1, KS, { neck: 0.15 });
        if (t < K_UP) return down;
        return blend(down, st, sstep((t - K_UP) / 0.4));
      };
      const cupAt = (t) => {
        if (t < K_TRIP) { const x = 150 + 160 * t; return { x: x + 26, y: FL - 74, r: 0 }; }
        const m = clamp((t - K_TRIP) / 0.55, 0, 1), x0 = 150 + 160 * K_TRIP + 26;
        if (m < 1) return { x: lerp(x0, PUD + 22, m), y: lerp(FL - 74, FL - 7, m) - 70 * Math.sin(Math.PI * m) * (1 - m * 0.3), r: m * 5.2 };
        return { x: PUD + 22, y: FL - 7, r: Math.PI / 2 };
      };
      const SPILL = K_TRIP + 0.55;

      // ---------------- top: the parent yells ----------------
      const T_SEE = 3.1, T_GO = 3.3, T_AT = 4.2, T_POINT = 6.2, T_TURN = 8.0;
      const topParent = (t) => {
        const x0 = 800;
        if (t < T_SEE) return std(x0, -1, PS, { neck: 0.05 * Math.sin(t * 1.5) });
        if (t < T_GO) return std(x0, -1, PS, { neck: -0.15, lean: -0.05 });
        const xa = 620;
        if (t < T_AT) { const m = (t - T_GO) / (T_AT - T_GO), x = lerp(x0, xa, m); return walking(x, -1, PS, t * 13, 1.1, { lean: 0.28, neck: -0.1 }); }
        const jit = 2.5 * Math.sin(t * 47);
        const yell = std(xa + jit, -1, PS, { lean: 0.22, neck: -0.18, lL: [0.25, -0.1], lR: [-0.2, -0.05], aR: [1.75, -0.1 + 0.15 * Math.sin(t * 11)], aL: [0.45, 1.6] });
        const mess = std(xa + jit, -1, PS, { lean: 0.35, neck: 0.25, lL: [0.25, -0.1], lR: [-0.2, -0.05], aR: [0.95 + 0.1 * Math.sin(t * 9), 0.05], aL: [0.3, 1.5] });
        if (t < T_POINT) return blend(walking(xa, -1, PS, T_AT * 13, 1.1, { lean: 0.28 }), yell, sstep((t - T_AT) / 0.25));
        if (t < T_TURN) return blend(yell, mess, sstep((t - T_POINT) / 0.3));
        const x = xa + 270 * Math.max(0, t - T_TURN - 0.1);
        return walking(x, 1, PS, t * 12, 1.0, { lean: 0.15, neck: 0.05, aL: [0.05, 0.4] });
      };
      const topKid = (t) => {
        const B = kidBase(t);
        if (t < 4.4) return B;
        const sad = std(B.x, 1, KS, { lean: 0.12, neck: 0.75, aL: [-0.15, 0.25], aR: [0.25, 0.3] });
        const flinch = std(B.x - 6, 1, KS, { lean: -0.12, neck: 0.4, aL: [-0.25, 0.3], aR: [0.05, 0.3] });
        if (t < 5.0) return blend(B, flinch, sstep((t - 4.4) / 0.2));
        return blend(flinch, sad, sstep((t - 5.0) / 1.0));
      };

      // ---------------- bottom: the parent breathes first ----------------
      const B_SEE = 3.1, BR = [3.5, 4.8, 6.1], BR_LEN = 1.3, B_WALK = 7.5, B_AT = 9.0, B_KNEEL = 9.0;
      const breath = (t) => { let b = 0; for (const s0 of BR) { const u = (t - s0) / BR_LEN; if (u > 0 && u < 1) b = Math.sin(Math.PI * u); } return b; };
      const botParent = (t) => {
        const x0 = 800, xa = 640;
        if (t < B_SEE) return std(x0, -1, PS, { neck: 0.05 * Math.sin(t * 1.5) });
        if (t < B_WALK) { const b = breath(t); return std(x0, -1, PS, { lean: -0.04 - 0.07 * b, neck: 0.25 - 0.35 * b, aL: [0.12 + 0.25 * b, 0.15], aR: [-0.1 - 0.25 * b, 0.15] }); }
        if (t < B_AT) { const m = (t - B_WALK) / (B_AT - B_WALK), x = lerp(x0, xa, m); return walking(x, -1, PS, t * 8, 0.6, { lean: 0.04 }); }
        const kn = kneel(xa, -1, PS, { lean: 0.12, neck: 0.15, aR: [1.25, 0.25], aL: [0.2, 0.25] });
        if (t < 9.6) return blend(walking(xa, -1, PS, B_AT * 8, 0.6, { lean: 0.04 }), kn, sstep((t - B_KNEEL) / 0.6));
        // wiping the floor together
        const wipe = (tt) => scrub(600, -1, PS, 1.25, PUD + 25 - 30 * sstep((tt - 12.6) / 3.8), 22, 5.2, tt, [PUD + 62, FL - 4]);
        if (t < 12.4) return kn;
        if (t < 16.4) return blend(kn, wipe(t), sstep((t - 12.4) / 0.4));
        if (t < 16.9) return grounded(Object.assign(blend(wipe(16.4), kn, sstep((t - 16.4) / 0.5)), { hipY: null }));
        // the hug
        const hug = kneel(xa - 10, -1, PS, { lean: 0.32, neck: 0.25, aR: [1.15, 0.55], aL: [1.05, 0.65] });
        return blend(kn, hug, sstep((t - 16.9) / 0.6));
      };
      const botKid = (t) => {
        const B = kidBase(t);
        if (t < 4.4) return B;
        const wait = std(B.x, 1, KS, { lean: 0.05, neck: 0.35, aL: [-0.1, 0.3], aR: [0.15, 0.3] });
        if (t < 9.4) return blend(B, wait, sstep((t - 4.4) / 0.8));
        const look = std(B.x, 1, KS, { lean: -0.04, neck: -0.25, aL: [-0.1, 0.3], aR: [0.15, 0.3] });
        if (t < 12.6) return blend(wait, look, sstep((t - 9.4) / 0.5));
        const kx = 448;
        const wipe = (tt) => scrub(kx, 1, KS, 1.15, PUD - 28, 12, 6.3, tt + 0.4, [PUD - 44, FL - 3]);
        if (t < 16.5) return blend(look, wipe(t), sstep((t - 12.6) / 0.4));
        const up = std(kx, 1, KS, { neck: -0.1 });
        if (t < 16.8) return blend(wipe(16.5), up, sstep((t - 16.5) / 0.3));
        // runs into the hug
        const hx = 522, hug = std(hx, 1, KS, { lean: 0.18, neck: -0.05, aR: [1.55, 0.35], aL: [1.45, 0.45] });
        if (t < 17.4) { const m = (t - 16.8) / 0.6; return blend(up, walking(lerp(kx, hx, m), 1, KS, t * 11, 0.8), sstep(m / 0.3)); }
        return blend(walking(hx, 1, KS, 17.4 * 11, 0.8), hug, sstep((t - 17.4) / 0.3));
      };

      // ---------------- drawing ----------------
      const say = (s, x, y, col, a, size, jit) => { if (a <= 0) return; const j = jit ? [2 * Math.sin(T_ * 53), 2 * Math.cos(T_ * 41)] : [0, 0]; txt(s, x + j[0], y + j[1], size || 24, col, { ls: 3, a, glow: col === RED ? 12 : 4 }); };
      const showFor = (t, t0, t1) => sstep((t - t0) / 0.15) * (1 - sstep((t - t1 + 0.2) / 0.2));
      let T_ = 0;
      const puddle = (t, shrink, glow) => {
        const g0 = sstep((t - SPILL) / 0.6) * (1 - shrink), w = 115 * g0;
        if (w <= 0.5) return;
        g.save(); g.save(); g.translate(PUD, FL); g.scale(1, 0.4); const rg = g.createRadialGradient(0, 0, 4, 0, 0, w * 1.5); rg.addColorStop(0, "rgba(255,40,40," + 0.35 * glow + ")"); rg.addColorStop(1, "rgba(255,40,40,0)"); g.fillStyle = rg; g.beginPath(); g.arc(0, 0, w * 1.5, 0, 7); g.fill(); g.restore();
        g.fillStyle = "#d81e2a"; g.shadowColor = "rgba(255,40,40,0.8)"; g.shadowBlur = 18; g.beginPath(); g.ellipse(PUD, FL + 1, w * 0.5, 6 * g0 + 1, 0, 0, 7); g.fill(); g.restore();
      };
      const drops = (t) => { const d = t - SPILL; if (d < 0 || d > 0.5) return; g.save(); g.fillStyle = "#ff3b3b"; g.shadowColor = "rgba(255,40,40,0.8)"; g.shadowBlur = 8; for (let i = 0; i < 7; i++) { const vx = (hash(i) - 0.5) * 300, vy = -160 - 160 * hash(i + 3); const x = PUD + 10 + vx * d, y = FL - 6 + vy * d + 900 * d * d; if (y < FL) { g.beginPath(); g.arc(x, y, 3.5, 0, 7); g.fill(); } } g.restore(); };
      const cup = (t, held) => { const c = cupAt(t); g.save(); g.translate(c.x, c.y); g.rotate(c.r); g.fillStyle = "#e0222e"; g.shadowColor = "rgba(255,40,40,0.8)"; g.shadowBlur = 14; g.beginPath(); g.moveTo(-9, -14); g.lineTo(9, -14); g.lineTo(7, 14); g.lineTo(-7, 14); g.closePath(); g.fill(); g.restore(); };
      const counter = (n, gold, pop) => {
        txt("BREATHS", 60, 70, 20, "#8a8f99", { ls: 5, al: "left", w: 700 });
        const k = 1 + 0.35 * pop; g.save(); g.translate(205, 70); g.scale(k, k); txt(String(n).padStart(2, "0"), 0, 0, 40, gold ? GOLD : WHITE, { ls: 4, al: "left", glow: gold ? 12 : 0 }); g.restore();
      };
      const panelFloor = (a) => { const gr = g.createLinearGradient(0, 0, 1080, 0); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.5, "rgba(255,255,255," + 0.45 * a + ")"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, FL, 1080, 2.5); };

      const panelTop = (t) => {
        const shake = t > T_AT && t < T_TURN ? 3 * (hash(Math.floor(t * 30)) - 0.5) : 0;
        g.save(); g.translate(shake, 0);
        panelFloor(1);
        puddle(t, 0, 1); drops(t);
        const P = topParent(t), Kd = topKid(t);
        const kidDim = 1 - 0.5 * sstep((t - 5.0) / 3.0);
        const Fk = fig(Object.assign({ col: kidDim < 0.9 ? "#b9bcc4" : "#eef0f4", glowCol: "rgba(255,255,255," + 0.45 * kidDim + ")", a: 0.45 + 0.55 * kidDim }, Kd));
        const Fp = fig(Object.assign({ col: "#eef0f4", glowCol: "rgba(255,255,255,0.45)" }, P));
        cup(t);
        say("OOPS...", Fk.head[0], Fk.head[1] - 46, "#e9ebf0", showFor(t, 2.6, 4.2), 22);
        say("WHAT IS WRONG", Fp.head[0] - 30, Fp.head[1] - 92, RED, showFor(t, T_AT + 0.1, T_POINT), 30, true);
        say("WITH YOU?!", Fp.head[0] - 30, Fp.head[1] - 56, RED, showFor(t, T_AT + 0.1, T_POINT), 30, true);
        say("LOOK AT", Fp.head[0] - 30, Fp.head[1] - 92, RED, showFor(t, T_POINT + 0.1, T_TURN), 30, true);
        say("THIS MESS!", Fp.head[0] - 30, Fp.head[1] - 56, RED, showFor(t, T_POINT + 0.1, T_TURN), 30, true);
        say("...SORRY.", Fk.head[0], Fk.head[1] - 46, "#9da2ac", showFor(t, 10.2, 13.2), 20);
        g.restore();
        counter(0, false, 0);
        txt("YELLS", 540, FL + 62, 24, "#c9ccd3", { ls: 10, w: 700 });
      };
      const panelBot = (t) => {
        panelFloor(1);
        const clean = sstep((t - 12.9) / 3.6);
        // warm light once they hug
        const hg = sstep((t - 17.4) / 1.0);
        if (hg > 0) { const rg = g.createRadialGradient(600, FL - 90, 10, 600, FL - 90, 330); rg.addColorStop(0, "rgba(255,190,90," + 0.32 * hg + ")"); rg.addColorStop(1, "rgba(255,190,90,0)"); g.fillStyle = rg; g.beginPath(); g.arc(600, FL - 90, 330, 0, 7); g.fill(); }
        puddle(t, clean, 1); drops(t);
        const Kd = botKid(t), P = botParent(t);
        const Fp = fig(Object.assign({ col: "#ffffff", glowCol: "rgba(255,201,74,0.7)" }, P));
        const Fk = fig(Object.assign({ col: "#eef0f4", glowCol: "rgba(255,255,255,0.45)" }, Kd));
        if (t < 16.4) cup(t);
        const ra = sstep((t - 12.7) / 0.3) * (1 - sstep((t - 16.4) / 0.3));
        if (ra > 0) for (const [h, w] of [[Fp.hR, 34], [Fk.hR, 22]]) { g.save(); g.globalAlpha = ra; g.fillStyle = "#cfd3da"; g.shadowColor = "rgba(255,255,255,0.4)"; g.shadowBlur = 8; g.beginPath(); g.roundRect(h[0] - w / 2, FL - 9, w, 8, 3); g.fill(); g.restore(); }
        say("OOPS...", Fk.head[0], Fk.head[1] - 46, "#e9ebf0", showFor(t, 2.6, 4.2), 22);
        const nums = ["1...", "2...", "3..."];
        for (let i = 0; i < 3; i++) say(nums[i], Fp.head[0] + 10, Fp.head[1] - 60 - 14 * sstep((t - BR[i]) / BR_LEN), GOLD, showFor(t, BR[i] + 0.1, BR[i] + BR_LEN), 30);
        say("ACCIDENTS HAPPEN.", Fp.head[0] - 40, Fp.head[1] - 66, WHITE, showFor(t, 9.8, 12.0), 26);
        say("LET'S CLEAN IT.", Fp.head[0] - 40, Fp.head[1] - 66, WHITE, showFor(t, 12.2, 14.4), 26);
        let n = 0, pop = 0; for (let i = 0; i < 3; i++) if (t >= BR[i] + BR_LEN * 0.5) { n = i + 1; pop = 1 - sstep((t - BR[i] - BR_LEN * 0.5) / 0.25); }
        counter(n, n > 0, pop);
        txt("BREATHES FIRST", 540, FL + 62, 24, GOLD, { ls: 10, w: 700, glow: 8 });
      };

      const scene = (t) => {
        T_ = t;
        g.fillStyle = "#040405"; g.fillRect(0, 0, 1080, 1920);
        const rg = g.createRadialGradient(540, 960, 200, 540, 960, 1200); rg.addColorStop(0, "rgba(30,32,40,0.5)"); rg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = rg; g.fillRect(0, 0, 1080, 1920);
        txt("BREATHE BEFORE", 540, 120, 52, WHITE, { ls: 8, glow: 6 });
        txt("YOU YELL.", 540, 186, 52, WHITE, { ls: 8, glow: 6 });
        g.save(); g.translate(0, OY[0]); g.beginPath(); g.rect(0, 20, 1080, 640); g.clip(); panelTop(t); g.restore();
        g.save(); g.translate(0, OY[1]); g.beginPath(); g.rect(0, 20, 1080, 640); g.clip(); panelBot(t); g.restore();
        // the closing line, typed
        if (t > 19.0) { const s = "IT WAS JUST JUICE.", n = Math.min(s.length, Math.floor((t - 19.0) * 14)); const shown = s.slice(0, n);
          g.save(); g.font = "800 44px " + FONT; g.letterSpacing = "6px"; const w = g.measureText(s).width; g.restore();
          txt(shown, 540 - w / 2, 1812, 44, WHITE, { ls: 6, al: "left", glow: 8 });
          if (Math.floor(t * 2.2) % 2 === 0 || n < s.length) { g.save(); g.font = "800 44px " + FONT; g.letterSpacing = "6px"; const cw = g.measureText(shown).width; g.restore(); g.fillStyle = RED; g.fillRect(540 - w / 2 + cw + 6, 1792, 20, 40); } }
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
