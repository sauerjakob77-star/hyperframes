"""Dark Stickman 28 "The Rocks" (stacked split screen: CLEARS EVERY ROCK above, LETS HIM FALL below), 24 s.
AGE counts 5 -> 18 while parent and kid walk. Above, the parent sweeps every rock out of the way: FALLS 00.
Below, the parent lets the kid trip and get up again and again (FALLS 01 -> 12), the kid glows gold.
At 18 both parents stop at the sign. The top kid trips over the first rock, stays down: "I CAN'T GET UP."
The bottom kid falls (13), gets straight up and walks on. End: "HE NEVER FELL." / "SO HE NEVER LEARNED TO GET UP."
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
      const blend = (A, B, m) => Object.assign({}, m < 0.5 ? A : B, { x: lerp(A.x, B.x, m), s: lerp(A.s, B.s, m), lean: lerp(A.lean || 0, B.lean || 0, m), neck: lerp(A.neck || 0, B.neck || 0, m), hipY: lerp(A.hipY, B.hipY, m), lL: mixA(A.lL, B.lL, m), lR: mixA(A.lR, B.lR, m), aL: mixA(A.aL, B.aL, m), aR: mixA(A.aR, B.aR, m) });

      // ---------------- the two panels ----------------
      const FL = 560;                          // floor in panel space
      const OY = [260, 1060];                  // panel origins: top CLEARS EVERY ROCK, bottom LETS HIM FALL
      const PS = 0.62, V = 150;                // parent scale, walking speed (the world scrolls past)
      const T_STOP = 13.5;                     // age 18: the parents stop at the sign
      const age = (t) => 5 + 13 * clamp((t - 0.3) / (T_STOP - 0.3), 0, 1);
      const kidS = (t) => lerp(0.3, 0.6, (age(t) - 5) / 13);
      const grounded = (F) => { if (F.hipY != null) return F; const s = F.s, fy = (p) => (Math.cos(p[0]) * LEN.th + Math.cos(p[0] + p[1]) * LEN.sh) * s; return Object.assign({}, F, { hipY: FL - Math.max(fy(F.lL), fy(F.lR)) - 9 * s }); };
      const std = (x, f, s, o) => grounded(Object.assign({ x, f, s, lean: 0.03, neck: 0, lL: [0.05, -0.05], lR: [-0.05, -0.05], aL: [0.12, 0.15], aR: [-0.1, 0.15] }, o || {}));
      const walking = (x, f, s, ph, amp, o) => grounded(Object.assign({ x, f, s, lean: 0.06, neck: 0 }, walk(ph, amp), o || {}));
      const kneel = (x, f, s, o) => grounded(Object.assign({ x, f, s, lean: 0.25, neck: 0.1, lL: [1.57, -1.57], lR: [0, -1.57], aL: [0.4, 0.3], aR: [0.2, 0.3] }, o || {}));
      const ik2 = (a, b, r1, r2, f, bend) => {
        const vx = b[0] - a[0], vy = b[1] - a[1], d = clamp(Math.hypot(vx, vy), 1, r1 + r2 - 0.5), phi = Math.atan2(f * vx, vy);
        const al = Math.acos(clamp((r1 * r1 + d * d - r2 * r2) / (2 * r1 * d), -1, 1)), A1 = phi + bend * al;
        const e = [a[0] + f * Math.sin(A1) * r1, a[1] + Math.cos(A1) * r1], A2 = Math.atan2(f * (b[0] - e[0]), b[1] - e[1]);
        return [A1, A2 - A1];
      };
      const shoOf = (P) => [P.x + P.f * Math.sin(P.lean) * LEN.to * P.s, P.hipY - Math.cos(P.lean) * LEN.to * P.s];
      const armTo = (P, h, bend) => { const a = ik2(shoOf(P), h, LEN.ua * P.s, LEN.fa * P.s, P.f, bend); a[0] -= P.lean; return a; };
      // face down on the floor
      const prone = (x, s) => ({ x: x + 45 * s, f: 1, s, hipY: FL - 9 * s, lean: 1.52, neck: -0.3, lL: [-1.47, 0], lR: [-1.52, 0.06], aL: [0.08, 0.1], aR: [-0.3, 0.5] });
      // half up on the hands, then gives up
      const pushup = (x, s, m) => { const P = { x: x + 45 * s, f: 1, s, hipY: FL - 9 * s, lean: lerp(1.52, 1.1, m), neck: lerp(-0.3, -0.05, m), lL: [-1.47, 0], lR: [-1.52, 0.06] }; const sh = shoOf(P); P.aL = armTo(P, [sh[0] + 6, FL - 2], 1); P.aR = armTo(P, [sh[0] - 4, FL - 2], 1); return P; };
      const trip = (x, s, ph) => walking(x, 1, s, ph, 1, { lean: 0.75, neck: -0.2, aL: [2.0, 0.2], aR: [1.6, 0.3] });

      // ---------------- top: the parent clears every rock ----------------
      const TK0 = 420, TP0 = 560;                                          // kid behind, parent ahead
      const scrollTop = (t) => V * Math.min(t, T_STOP);
      const ST_END = scrollTop(T_STOP), BROOM_X = TP0 + 92;
      const TOP_TRIP = 760;                                                // the one rock left after 18
      const topRocks = []; for (let i = 0; i < 40; i++) { const wx = 640 + 92 * i + 30 * hash(i); if (wx < ST_END + BROOM_X - 10) topRocks.push(wx); }
      const T_WALK = 13.7, T_KTRIP = T_WALK + (TOP_TRIP - 18 - TK0) / 190, T_DOWN = T_KTRIP + 0.32;
      const topKid = (t) => {
        const s = kidS(t);
        if (t < T_WALK) return walking(TK0, 1, s, t * 11, 0.9);
        if (t < T_KTRIP) return walking(TK0 + 190 * (t - T_WALK), 1, s, t * 11, 1.0);
        const xk = TOP_TRIP - 18;
        if (t < T_DOWN) return blend(trip(xk, s, T_KTRIP * 11), prone(xk, s), sstep((t - T_KTRIP) / 0.32));
        // a weak try to get up, then nothing
        const u = (t - 16.6) / 0.9;
        if (u > 0 && u < 1) return pushup(xk, s, 0.55 * Math.sin(Math.PI * u));
        return prone(xk, s);
      };
      const topParent = (t) => {
        if (t < T_STOP) {
          const sw = Math.sin(t * 7);
          const P = walking(TP0, 1, PS, t * 8, 0.55, { lean: 0.3, neck: 0.15 });
          const top = [TP0 + 18, P.hipY - 66], tip = [BROOM_X + 18 * sw, FL - 3];
          const at = (u) => [lerp(top[0], tip[0], u), lerp(top[1], tip[1], u)];
          P.aL = armTo(P, at(0.18), -1); P.aR = armTo(P, at(0.42), -1); P.broom = [top, tip];
          return P;
        }
        // stops at the sign, leans on the broom
        const P = std(TP0, 1, PS, { lean: 0.05, neck: t > T_DOWN ? 0.25 : 0.1 });
        const top = [TP0 + 30, P.hipY - 80], tip = [TP0 + 36, FL - 3];
        P.aL = armTo(P, [TP0 + 31, P.hipY - 60], -1);
        P.aR = t > T_DOWN + 0.1 && t < T_DOWN + 1.6 ? [lerp(0.4, 1.3, sstep((t - T_DOWN - 0.1) / 0.3)), 0.1] : armTo(P, [TP0 + 33, P.hipY - 30], -1);
        P.broom = [top, tip];
        return P;
      };

      // ---------------- bottom: the parent lets him fall ----------------
      const BK0 = 440, BP0 = 300;                                          // kid ahead, parent behind
      const FALLS = [], CNT = [1, 3, 5, 7, 10, 12]; for (let i = 0; i < 6; i++) { const t0 = 1.0 + 2.18 * i, k = i / 5; FALLS.push({ t0, fall: 0.3, lie: lerp(0.4, 0.15, k), up: lerp(0.5, 0.32, k), n: CNT[i] }); }
      for (const F of FALLS) F.t1 = F.t0 + F.fall + F.lie + F.up;
      const scrollBot = (t) => { t = Math.min(t, T_STOP); let p = 0; for (const F of FALLS) p += clamp(t - F.t0, 0, F.t1 - F.t0); return V * (t - p); };
      const SB_END = scrollBot(T_STOP);
      const botRocks = FALLS.map((F) => scrollBot(F.t0) + BK0 + 26 * kidS(F.t0));
      const BOT_TRIP = 640, B_WALK = 13.7, B_KTRIP = B_WALK + (BOT_TRIP - 22 - BK0) / 190;
      const B_FALL = { t0: B_KTRIP, fall: 0.3, lie: 0.3, up: 0.5 }; B_FALL.t1 = B_FALL.t0 + 1.1;
      const fallPose = (x, s, F, t, ph) => {
        const a = t - F.t0, b = a - F.fall, c = b - F.lie;
        const kn = kneel(x + 20 * s, 1, s, { lean: 0.55, neck: -0.1, aL: [1.0, 0.1], aR: [0.8, 0.2] });
        if (a < F.fall) return blend(trip(x, s, ph), prone(x, s), sstep(a / F.fall));
        if (b < F.lie) return prone(x, s);
        if (c < F.up * 0.55) return blend(prone(x, s), kn, sstep(c / (F.up * 0.55)));
        return blend(kn, std(x, 1, s, { lean: 0.08 }), sstep((c - F.up * 0.55) / (F.up * 0.45)));
      };
      const fallsBot = (t) => { let n = 0; for (const F of FALLS) if (t >= F.t0 + 0.25) n = F.n; if (t >= B_FALL.t0 + 0.25) n = 13; return n; };
      const botKid = (t) => {
        const s = kidS(t);
        if (t < T_STOP + 0.2) { for (const F of FALLS) if (t >= F.t0 && t < F.t1) return fallPose(BK0, s, F, t, F.t0 * 11); return walking(BK0, 1, s, scrollBot(t) / V * 11, 0.9); }
        if (t < B_WALK) return walking(BK0, 1, s, t * 11, 0.9);
        if (t < B_KTRIP) return walking(BK0 + 190 * (t - B_WALK), 1, s, t * 11, 1.0);
        const xk = BOT_TRIP - 22;
        if (t < B_FALL.t1) return fallPose(xk, s, B_FALL, t, B_KTRIP * 11);
        // gets up and walks on, alone
        const d = t - B_FALL.t1;
        return walking(xk + 210 * d, 1, s, d * 10, 1.05, { lean: 0.04, neck: -0.08 });
      };
      const botParent = (t) => {
        const moving = t < T_STOP && !FALLS.some((F) => t >= F.t0 && t < F.t1);
        if (moving) return walking(BP0, 1, PS, scrollBot(t) / V * 8, 0.55, { lean: 0.04 });
        // stands, lets it happen, watches
        const P = std(BP0, 1, PS, { lean: 0.0, neck: 0.12, aL: [0.1, 0.2], aR: [-0.05, 0.2] });
        if (t > B_FALL.t1 + 0.4) { P.neck = -0.05; P.aR = [lerp(-0.05, 2.3, sstep((t - B_FALL.t1 - 0.4) / 0.5)), 0.4 * Math.sin(t * 8)]; } // a small wave
        return P;
      };

      // ---------------- drawing ----------------
      const rock = (x, y, r, a) => { if (a <= 0 || x < -30 || x > 1110) return; g.save(); g.globalAlpha = a; g.fillStyle = "#6c707a"; g.shadowColor = "rgba(200,210,230,0.25)"; g.shadowBlur = 8; g.beginPath(); g.ellipse(x, y, r * 1.3, r, 0, Math.PI, 0); g.closePath(); g.fill(); g.restore(); };
      const broom = (b) => { if (!b) return; const [p, q] = b; g.save(); g.strokeStyle = "#c79a52"; g.lineWidth = 6; g.lineCap = "round"; g.shadowColor = "rgba(255,190,90,0.5)"; g.shadowBlur = 10; g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(q[0], q[1]); g.stroke(); g.fillStyle = "#d9a85a"; g.beginPath(); g.moveTo(q[0] - 6, q[1] - 22); g.lineTo(q[0] + 6, q[1] - 22); g.lineTo(q[0] + 22, q[1] + 2); g.lineTo(q[0] - 14, q[1] + 2); g.closePath(); g.fill(); g.restore(); };
      const sign = (x, a) => { if (a <= 0 || x < -60 || x > 1140) return; g.save(); g.globalAlpha = a; g.strokeStyle = "#e9ebf0"; g.lineWidth = 5; g.shadowColor = "rgba(255,255,255,0.5)"; g.shadowBlur = 10; g.beginPath(); g.moveTo(x, FL); g.lineTo(x, FL - 230); g.stroke(); g.fillStyle = "#f4f5f7"; g.beginPath(); g.roundRect(x - 34, FL - 280, 68, 52, 8); g.fill(); g.restore(); txt("18", x, FL - 254, 30, "#0b0c10", { ls: 2 }); };
      const counter = (label, n, col, pop) => {
        txt(label, 60, 70, 20, "#8a8f99", { ls: 5, al: "left", w: 700 });
        const k = 1 + 0.35 * pop; g.save(); g.translate(180, 70); g.scale(k, k); txt(String(n).padStart(2, "0"), 0, 0, 40, col, { ls: 4, al: "left", glow: col === WHITE ? 0 : 12 }); g.restore();
      };
      const panelFloor = () => { const gr = g.createLinearGradient(0, 0, 1080, 0); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.5, "rgba(255,255,255,0.45)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, FL, 1080, 2.5); };
      const bubble = (s, x, y, a) => {
        if (a <= 0) return; const k = 0.7 + 0.3 * eo(clamp(a, 0, 1));
        g.save(); g.font = "800 24px " + FONT; g.letterSpacing = "2px"; const w = g.measureText(s).width + 36; g.restore();
        g.save(); g.globalAlpha = a; g.translate(x, y); g.scale(k, k); g.fillStyle = "#f4f5f7"; g.shadowColor = "rgba(255,255,255,0.4)"; g.shadowBlur = 12;
        g.beginPath(); g.roundRect(-w / 2, -28, w, 56, 18); g.fill(); g.beginPath(); g.moveTo(-12, 26); g.lineTo(4, 26); g.lineTo(-18, 46); g.closePath(); g.fill(); g.restore();
        g.save(); g.translate(x, y); g.scale(k, k); txt(s, 0, 0, 24, "#0b0c10", { ls: 2, a }); g.restore();
      };

      const panelTop = (t) => {
        panelFloor();
        const sc = scrollTop(t);
        // rocks: each one is swept away just before the kid would reach it
        for (let i = 0; i < topRocks.length; i++) {
          const wx = topRocks[i], x = wx - sc, r = 9 + 4 * hash(i + 3);
          if (x > BROOM_X) rock(x, FL, r, 1);
          else { const d = (BROOM_X - x) / V; if (d < 0.6) { const fx = BROOM_X + 280 * d, fy = FL - 4 - 420 * d + 1100 * d * d; rock(fx, Math.min(fy, FL), r * 0.8, 1 - d / 0.6); } }
        }
        rock(TOP_TRIP - (sc - ST_END), FL, 11, 1); rock(TOP_TRIP + 190 - (sc - ST_END), FL, 9, 1);
        sign(ST_END + TP0 + 46 - sc, 1);
        const P = topParent(t), Kd = topKid(t);
        fig(Object.assign({ col: "#eef0f4", glowCol: "rgba(255,255,255,0.45)" }, P)); broom(P.broom);
        const dim = 1 - 0.35 * sstep((t - T_DOWN - 1.5) / 2.0);
        fig(Object.assign({ col: "#eef0f4", glowCol: "rgba(255,255,255," + 0.45 * dim + ")", a: 0.55 + 0.45 * dim }, Kd));
        bubble("I CAN'T GET UP.", TOP_TRIP + 70, FL - 120, showFor(t, 17.6, 24.5));
        const n = t >= T_KTRIP + 0.25 ? 1 : 0;
        counter("FALLS", n, n ? RED : WHITE, n ? 1 - sstep((t - T_KTRIP - 0.25) / 0.3) : 0);
        txt("CLEARS EVERY ROCK", 540, FL + 62, 24, "#c9ccd3", { ls: 10, w: 700 });
      };
      const panelBot = (t) => {
        panelFloor();
        const sc = scrollBot(t);
        for (const wx of botRocks) rock(wx - sc, FL, 10, 1);
        rock(BOT_TRIP - (sc - SB_END), FL, 11, 1);
        sign(SB_END + BP0 + 46 - sc, 1);
        const n = fallsBot(t);
        // the kid gets brighter with every fall; a burst once he stands up at 18
        const burst = sstep((t - B_FALL.t1 + 0.2) / 0.4);
        const Kd = botKid(t), P = botParent(t);
        if (burst > 0) { const kx = Kd.x, rg = g.createRadialGradient(kx, FL - 110, 10, kx, FL - 110, 260); rg.addColorStop(0, "rgba(255,201,74," + 0.3 * burst + ")"); rg.addColorStop(1, "rgba(255,201,74,0)"); g.fillStyle = rg; g.beginPath(); g.arc(kx, FL - 110, 260, 0, 7); g.fill(); }
        fig(Object.assign({ col: "#eef0f4", glowCol: "rgba(255,255,255,0.45)" }, P));
        fig(Object.assign({ col: mixC(n), glowCol: "rgba(255,201,74," + (0.45 + 0.04 * n + 0.3 * burst) + ")" }, Kd));
        let pop = 0; for (const F of FALLS.concat([B_FALL])) if (t >= F.t0 + 0.25) pop = 1 - sstep((t - F.t0 - 0.25) / 0.25);
        counter("FALLS", n, GOLD, pop);
        txt("LETS HIM FALL", 540, FL + 62, 24, GOLD, { ls: 10, w: 700, glow: 8 });
      };
      const mixC = (n) => { const m = clamp(n / 13, 0, 1); return "rgb(" + Math.round(lerp(255, 255, m)) + "," + Math.round(lerp(236, 201, m)) + "," + Math.round(lerp(190, 74, m)) + ")"; };

      const scene = (t) => {
        g.fillStyle = "#040405"; g.fillRect(0, 0, 1080, 1920);
        const rg = g.createRadialGradient(540, 960, 200, 540, 960, 1200); rg.addColorStop(0, "rgba(30,32,40,0.5)"); rg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = rg; g.fillRect(0, 0, 1080, 1920);
        // the age, at the top; replaced by the closing lines
        const endA = sstep((t - 19.0) / 0.4);
        if (endA < 1) {
          txt("AGE", 540, 92, 22, "#8a8f99", { ls: 8, a: 1 - endA });
          const a_ = Math.floor(age(t)), pop = a_ === 18 ? 1 - sstep((t - T_STOP) / 0.35) : 0;
          g.save(); g.translate(540, 170); g.scale(1 + 0.3 * pop, 1 + 0.3 * pop); txt(String(a_), 0, 0, 76, a_ === 18 ? GOLD : WHITE, { ls: 4, a: 1 - endA, glow: a_ === 18 ? 14 : 6 }); g.restore();
        }
        if (endA > 0) {
          txt("HE NEVER FELL.", 540, 120, 46, WHITE, { ls: 6, a: sstep((t - 19.0) / 0.35), glow: 6 });
          txt("SO HE NEVER LEARNED", 540, 186, 40, GOLD, { ls: 5, a: sstep((t - 20.0) / 0.35), glow: 10 });
          txt("TO GET UP.", 540, 238, 40, GOLD, { ls: 5, a: sstep((t - 20.0) / 0.35), glow: 10 });
        }
        g.save(); g.translate(0, OY[0]); g.beginPath(); g.rect(0, 20, 1080, 640); g.clip(); panelTop(t); g.restore();
        g.save(); g.translate(0, OY[1]); g.beginPath(); g.rect(0, 20, 1080, 640); g.clip(); panelBot(t); g.restore();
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
