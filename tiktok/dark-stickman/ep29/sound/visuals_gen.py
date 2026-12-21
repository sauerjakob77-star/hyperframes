"""Dark Stickman 29 "The Tire" (five lanes: ???, FEAR, EGO, ANGER, DISCIPLINE), 24 s.
"NEW DARE: FLIP THE TIRE. FIRST ONE TO QUIT LOSES." FEAR fails one lift ("IT'S TOO HEAVY.") and sits down.
EGO flips fast ("TOO EASY."), flexes, collapses. ANGER slams two flips ("MOVE!!"), burns out, collapses.
"DISCIPLINE WINS." ... but the dark top lane lights up: ??? (gold, a bigger tire) never stopped.
End: "??? NEVER STOPPED." / "WHO IS ???" / "COMMENT YOUR GUESS."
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

      // ---------------- lanes (each drawn with its floor at y = 0) ----------------
      const FS = 0.5;                                     // figure scale in world units
      const LY = [520, 810, 1100, 1390, 1680];            // lane floors: ???, FEAR, EGO, ANGER, DISCIPLINE
      const grounded = (F) => { if (F.hipY != null) return F; const s = F.s, fy = (p) => (Math.cos(p[0]) * LEN.th + Math.cos(p[0] + p[1]) * LEN.sh) * s; return Object.assign({}, F, { hipY: -Math.max(fy(F.lL), fy(F.lR)) - 9 * s }); };
      const std = (x, o) => grounded(Object.assign({ x, f: 1, s: FS, lean: 0.03, neck: 0, lL: [0.05, -0.05], lR: [-0.05, -0.05], aL: [0.12, 0.15], aR: [-0.1, 0.15] }, o || {}));
      const walking = (x, ph, amp, o) => grounded(Object.assign({ x, f: 1, s: FS, lean: 0.06, neck: 0 }, walk(ph, amp), o || {}));
      const shoOf = (P) => [P.x + P.f * Math.sin(P.lean) * LEN.to * P.s, P.hipY - Math.cos(P.lean) * LEN.to * P.s];
      const armTo = (P, h, bend) => { const a = ik2(shoOf(P), h, LEN.ua * P.s, LEN.fa * P.s, P.f, bend); a[0] -= P.lean; return a; };
      const squat = (x) => grounded({ x, f: 1, s: FS, lean: 0.6, neck: -0.25, lL: [1.55, -2.35], lR: [1.25, -2.15], aL: [1.2, 0.3], aR: [1.0, 0.4] });
      const half = (x) => grounded({ x, f: 1, s: FS, lean: 0.45, neck: -0.2, lL: [0.7, -1.1], lR: [0.35, -0.85], aL: [1.4, 0.2], aR: [1.2, 0.3] });
      const push = (x) => grounded({ x, f: 1, s: FS, lean: 0.75, neck: -0.25, lL: [-0.55, -0.05], lR: [0.6, -0.8], aL: [1.5, 0.1], aR: [1.4, 0.15] });
      const prone = (x) => ({ x: x + 45 * FS, f: 1, s: FS, hipY: -9 * FS, lean: 1.52, neck: -0.3, lL: [-1.47, 0], lR: [-1.52, 0.06], aL: [0.08, 0.1], aR: [-0.3, 0.5] });
      const kneelP = (x) => grounded({ x, f: 1, s: FS, lean: 0.7, neck: 0.3, lL: [1.57, -1.57], lR: [0, -1.57], aL: [0.9, 0.2], aR: [0.7, 0.3] });

      // ---------------- the tire ----------------
      // flat it spans [x0, x0 + D]; it tips about its far bottom corner, stands on edge, falls over: ADV further on
      const tireAt = (x0, th, D, H) => {
        // returns a transform (pivot, angle) and a rect in that frame
        if (th <= Math.PI / 2) return { p: [x0 + D, 0], a: th, r: [-D, -H, D, H] };
        return { p: [x0 + D + H, 0], a: th - Math.PI / 2, r: [-H, -D, H, D] };
      };
      const tirePt = (T, u, v) => { const lx = T.r[0] + u * T.r[2], ly = T.r[1] + v * T.r[3], c = Math.cos(T.a), s = Math.sin(T.a); return [T.p[0] + lx * c - ly * s, T.p[1] + lx * s + ly * c]; };
      const drawTire = (T, a, glow) => {
        g.save(); g.globalAlpha = a; g.translate(T.p[0], T.p[1]); g.rotate(T.a);
        const [x, y, w, h] = T.r;
        g.fillStyle = "#17181c"; g.strokeStyle = "#5d616c"; g.lineWidth = 3; g.shadowColor = glow || "rgba(0,0,0,0)"; g.shadowBlur = glow ? 18 : 0;
        g.beginPath(); g.roundRect(x, y, w, h, Math.min(w, h) * 0.35); g.fill(); g.stroke();
        g.shadowBlur = 0; g.strokeStyle = "#34363d"; g.lineWidth = 2;
        const long = w > h, n = 9;
        g.beginPath(); for (let i = 1; i < n; i++) { if (long) { const xx = x + w * i / n; g.moveTo(xx, y + 4); g.lineTo(xx - 5, y + h - 4); } else { const yy = y + h * i / n; g.moveTo(x + 4, yy); g.lineTo(x + w - 4, yy - 5); } } g.stroke();
        g.restore();
      };

      // one flip, u in [0,1]: angle of the tire and the figure's pose
      const flipAt = (x0, u, D, H, kind, maxLift) => {
        const ADV = D + H, fx0 = x0 - 30 * FS, xh = x0 + 0.45 * D - 30, xp = x0 + D - 58;
        let th = 0;
        if (kind === "full") {
          if (u < 0.22) th = 0;
          else if (u < 0.55) th = 1.25 * sstep((u - 0.22) / 0.33);
          else if (u < 0.72) th = lerp(1.25, Math.PI / 2 + 0.3, sstep((u - 0.55) / 0.17));
          else if (u < 0.88) { const m = (u - 0.72) / 0.16; th = lerp(Math.PI / 2 + 0.3, Math.PI, m * m); }
          else th = Math.PI;
        } else {
          if (u < 0.25) th = 0; else if (u < 0.7) th = maxLift * sstep((u - 0.25) / 0.45); else { const m = clamp((u - 0.7) / 0.12, 0, 1); th = maxLift * (1 - m * m); }
        }
        const T = tireAt(x0, th, D, H);
        let P;
        if (u < 0.22) P = blend(std(fx0), squat(fx0), sstep(u / 0.18));
        else if (u < 0.55 || kind !== "full") {
          const m = kind === "full" ? sstep((u - 0.22) / 0.33) : (u < 0.7 ? 0.7 * sstep((u - 0.25) / 0.45) : 0.7 * (1 - sstep((u - 0.7) / 0.25)));
          P = blend(squat(fx0), half(lerp(fx0, kind === "full" ? xh : fx0 + 12, m)), m);
        }
        else if (u < 0.72) P = blend(half(xh), push(xp), sstep((u - 0.55) / 0.17));
        else if (u < 0.86) P = blend(push(xp), std(xp), sstep((u - 0.72) / 0.14));
        else { const m = (u - 0.86) / 0.14; P = walking(lerp(xp, fx0 + ADV, sstep(m)), m * 9, 0.8); }
        // hands on the tire while it is in them
        if (u >= 0.18 && (kind !== "full" ? u < 0.86 : u < 0.74)) {
          let h1, h2;
          if (th <= Math.PI / 2) { h1 = tirePt(T, 0.06, 0.3); h2 = tirePt(T, 0.12, 0.7); }
          else { h1 = tirePt(T, 0.0, 0.35); h2 = tirePt(T, 0.0, 0.6); }
          if (u < 0.22) { h1 = [x0 + 4, -H * 0.3]; h2 = [x0 + 10, -H * 0.6]; }
          P.aL = armTo(P, h1, 1); P.aR = armTo(P, h2, 1);
        }
        return { P, T };
      };

      // a lane's schedule: [t0, dur, kind, maxLift]
      const runLane = (t, sched, D, H, x00) => {
        let x0 = x00, act = null;
        for (const s of sched) { if (t >= s[0] + s[1]) { if (s[2] === "full") x0 += D + H; } else if (t >= s[0]) { act = s; break; } }
        if (act) { const r = flipAt(x0, (t - act[0]) / act[1], D, H, act[2], act[3] || 0); return Object.assign(r, { x0, busy: true }); }
        return { P: std(x0 - 30 * FS), T: tireAt(x0, 0, D, H), x0, busy: false };
      };
      const series = (t0, every, dur, until) => { const a = []; for (let s = t0; s + dur < until; s += every) a.push([s, dur, "full"]); return a; };

      const D0 = 130, H0 = 38, DB = 210, HB = 58;
      const SCH = [
        series(0.3, 1.75, 1.6, 30),                                           // ??? never stops (big tire)
        [[0.2, 2.1, "full"], [2.7, 1.3, "fail", 0.45]],                        // FEAR
        series(0.1, 1.3, 1.15, 7.2).concat([[7.5, 0.95, "full"], [9.8, 0.75, "fail", 0.55]]), // EGO
        series(0.4, 1.45, 1.3, 11.4).concat([[11.75, 0.95, "full"], [12.8, 0.95, "full"], [13.85, 0.6, "fail", 0.4]]), // ANGER
        series(0.6, 1.9, 1.75, 17.4),                                         // DISCIPLINE
      ];
      const FEAR_T = 4.0, EGO_FLEX = 8.5, EGO_DOWN = 10.45, ANG_DOWN = 14.4, DISC_DONE = 17.4, REVEAL = 18.2;
      const QUIT = [99, 5.6, 10.9, 14.9, 99];

      const lanePose = (i, t) => {
        const big = i === 0, D = big ? DB : D0, H = big ? HB : H0;
        const R = runLane(t, SCH[i], D, H, 200);
        const x0 = R.x0, fx = x0 - 30 * FS;
        if (i === 1 && t >= FEAR_T) {           // FEAR backs off, shaking, then sits on the tire
          const sh = 2.5 * Math.sin(t * 55);
          const back = std(fx - 45 + sh, { lean: -0.12, neck: 0.25, aL: [0.5, 1.6], aR: [0.4, 1.7] });
          if (t < FEAR_T + 0.4) R.P = blend(std(fx), back, sstep((t - FEAR_T) / 0.4));
          else if (t < 5.0) R.P = back;
          else {
            const sit = { x: x0 + 26, f: -1, s: FS, hipY: -H - 4, lean: 0.35, neck: 0.65, lL: [1.35, -1.4], lR: [1.2, -1.3], aL: [0.9, 0.6], aR: [0.7, 0.7] };
            if (t < 5.5) { const m = sstep((t - 5.0) / 0.5); R.P = blend(walking(lerp(fx - 45, x0 + 26, m), t * 9, 0.6, { f: m > 0.5 ? -1 : 1 }), sit, sstep((t - 5.3) / 0.2)); }
            else R.P = sit;
          }
        }
        if (i === 2 && t >= EGO_FLEX && t < 9.8) {   // EGO shows off
          const flex = std(fx + 4, { lean: -0.05, neck: -0.15, lL: [0.25, -0.1], lR: [-0.25, -0.1], aL: [2.2, -2.2 + 0.15 * Math.sin(t * 9)], aR: [-2.2, 2.2 - 0.15 * Math.sin(t * 9)] });
          R.P = blend(std(fx), flex, sstep((t - EGO_FLEX) / 0.25));
        }
        if (i === 2 && t >= EGO_DOWN) R.P = blend(half(fx + 8), prone(fx - 10), sstep((t - EGO_DOWN) / 0.3));
        if (i === 3 && t >= ANG_DOWN) {
          if (t < ANG_DOWN + 0.4) R.P = blend(half(fx + 8), kneelP(fx), sstep((t - ANG_DOWN) / 0.3));
          else R.P = blend(kneelP(fx), prone(fx - 10), sstep((t - ANG_DOWN - 0.5) / 0.35));
        }
        if (i === 4 && t >= DISC_DONE) R.P = std(fx, { lean: -0.03, neck: -0.08 });
        return R;
      };

      // ---------------- camera ----------------
      // [t, lane in focus (-1 = all), zoom]
      const CAM = [[0, -1], [2.4, -1], [2.9, 1], [6.1, 1], [6.6, -1], [7.0, -1], [7.4, 2], [10.9, 2], [11.3, -1], [11.4, -1], [11.8, 3], [14.9, 3], [15.4, -1], [18.4, -1], [19.0, 0], [24, 0]];
      const camAt = (t) => {
        const val = (k) => k < 0 ? [540, 1105, 0.97, 1150] : [560, LY[k] - 85, 2.05, 1330];
        for (let i = 1; i < CAM.length; i++) if (t < CAM[i][0]) { const a = val(CAM[i - 1][1]), b = val(CAM[i][1]), m = eio(clamp((t - CAM[i - 1][0]) / (CAM[i][0] - CAM[i - 1][0]), 0, 1)); return { c: [lerp(a[0], b[0], m), lerp(a[1], b[1], m), lerp(a[2], b[2], m), lerp(a[3], b[3], m)], focus: (m < 0.5 ? CAM[i - 1][1] : CAM[i][1]), fw: CAM[i - 1][1] === CAM[i][1] ? (CAM[i][1] < 0 ? 0 : 1) : (CAM[i][1] < 0 ? 1 - m : m) }; }
        return { c: val(0), focus: 0, fw: 1 };
      };

      // ---------------- drawing bits ----------------
      const NAMES = ["???", "FEAR", "EGO", "ANGER", "DISCIPLINE"];
      const COLS = ["#ffe7a8", "#5ab0ff", "#b07cff", "#ff4a3d", "#eef0f4"];
      const GLOWS = ["rgba(255,201,74,0.9)", "rgba(80,160,255,0.75)", "rgba(170,110,255,0.75)", "rgba(255,60,40,0.8)", "rgba(255,255,255,0.55)"];
      const bubble = (s, x, y, a, size) => {
        if (a <= 0) return; size = size || 15; const k = 0.7 + 0.3 * eo(clamp(a, 0, 1));
        g.save(); g.font = "800 " + size + "px " + FONT; g.letterSpacing = "1px"; const w = g.measureText(s).width + size * 1.4; g.restore();
        g.save(); g.globalAlpha = a; g.translate(x, y); g.scale(k, k); g.fillStyle = "#f4f5f7"; g.shadowColor = "rgba(255,255,255,0.4)"; g.shadowBlur = 10;
        g.beginPath(); g.roundRect(-w / 2, -size * 1.15, w, size * 2.3, size * 0.7); g.fill(); g.beginPath(); g.moveTo(-w / 2 + 10, size * 1.05); g.lineTo(-w / 2 + 22, size * 1.05); g.lineTo(-w / 2 + 4, size * 1.9); g.closePath(); g.fill(); g.restore();
        g.save(); g.translate(x, y); g.scale(k, k); txt(s, 0, 0, size, "#0b0c10", { ls: 1, a }); g.restore();
      };
      const steam = (x, y, t, a) => { if (a <= 0) return; g.save(); for (let i = 0; i < 5; i++) { const ph = (t * 0.9 + hash(i + 70)) % 1, sx = x + (hash(i + 80) - 0.5) * 16 + 4 * Math.sin(t * 5 + i); g.globalAlpha = a * 0.45 * Math.sin(Math.PI * ph); g.fillStyle = "#ff6a5c"; g.beginPath(); g.arc(sx, y - 50 * ph, 3 + 6 * ph, 0, 7); g.fill(); } g.restore(); };
      const ring = (x, y, t, t0) => { const d = t - t0; if (d < 0 || d > 0.6) return; g.save(); g.globalAlpha = 1 - d / 0.6; g.strokeStyle = RED; g.shadowColor = RED; g.shadowBlur = 14; g.lineWidth = 3; g.beginPath(); g.arc(x, y, 20 + 160 * eo(d / 0.6), 0, 7); g.stroke(); g.restore(); };
      const shakeLines = (x, y, a) => { if (a <= 0) return; g.save(); g.globalAlpha = a; g.strokeStyle = "#cfe6ff"; g.lineWidth = 2.5; g.lineCap = "round"; g.beginPath(); for (let k = -1; k <= 1; k++) { const an = -1.9 + k * 0.45; g.moveTo(x + Math.cos(an) * 24, y + Math.sin(an) * 24); g.lineTo(x + Math.cos(an) * 34, y + Math.sin(an) * 34); } g.stroke(); g.restore(); };
      const dust = (x, t, t0) => { const d = t - t0; if (d < 0 || d > 0.7) return; g.save(); for (let i = 0; i < 6; i++) { const dir = i < 3 ? -1 : 1; g.globalAlpha = 0.35 * (1 - d / 0.7); g.fillStyle = "#9aa0aa"; g.beginPath(); g.arc(x + dir * (10 + 60 * d * (0.6 + 0.4 * hash(i))), -4 - 14 * d * hash(i + 4), 4 + 8 * d, 0, 7); g.fill(); } g.restore(); };

      const drawLane = (i, t, dim) => {
        const R = lanePose(i, t);
        const off = R.x0 - 470;                                  // follow the flipper
        const hidden = i === 0 ? 1 - sstep((t - REVEAL) / 0.6) : 0;
        g.save(); g.translate(-off, LY[i]);
        g.globalAlpha = dim;
        // light from above
        const lx = R.P.x + 40, lit = i === 0 ? 1 - 0.85 * hidden : 1;
        const cone = g.createLinearGradient(0, -330, 0, 0); cone.addColorStop(0, "rgba(255,250,235,0)"); cone.addColorStop(1, "rgba(255,250,235," + 0.07 * lit + ")");
        g.fillStyle = cone; g.beginPath(); g.moveTo(lx - 20, -330); g.lineTo(lx + 20, -330); g.lineTo(lx + 170, 0); g.lineTo(lx - 170, 0); g.closePath(); g.fill();
        // floor with tiles, so the scrolling reads
        g.fillStyle = "rgba(255,255,255," + (0.08 + 0.1 * lit) + ")"; g.fillRect(off - 100, 0, 1300, 2.5);
        g.fillStyle = "rgba(255,255,255,0.05)"; g.fillRect(off - 100, 2.5, 1300, 26);
        g.fillStyle = "rgba(0,0,0,0.5)"; for (let k = Math.floor((off - 100) / 70); k < (off + 1200) / 70; k++) g.fillRect(k * 70, 2.5, 2, 26);
        // the tire and the figure
        const col = i === 0 ? (hidden > 0.5 ? "#33363e" : COLS[0]) : COLS[i];
        const glow = i === 0 ? (hidden > 0.5 ? "rgba(0,0,0,0)" : GLOWS[0]) : GLOWS[i];
        drawTire(R.T, (1 - 0.5 * hidden) * dim, i === 0 && hidden < 0.5 ? "rgba(255,201,74,0.35)" : null);
        if (i === 0 && hidden < 1) { const rg = g.createRadialGradient(R.P.x, -90, 5, R.P.x, -90, 200); rg.addColorStop(0, "rgba(255,201,74," + 0.25 * (1 - hidden) + ")"); rg.addColorStop(1, "rgba(255,201,74,0)"); g.fillStyle = rg; g.beginPath(); g.arc(R.P.x, -90, 200, 0, 7); g.fill(); }
        const quit = t >= QUIT[i];
        const Fh = fig(Object.assign({ col: quit ? "#6e737d" : col, glowCol: quit ? "rgba(120,125,135,0.25)" : glow, a: (i === 0 ? 1 - 0.55 * hidden : 1) * dim }, R.P));
        // per-character extras
        if (i === 1) { shakeLines(Fh.head[0], Fh.head[1], (t > 3.3 && t < 5.2 ? 1 : 0) * (0.5 + 0.5 * Math.sin(t * 30))); bubble("IT'S TOO HEAVY.", Fh.head[0] + 70, Fh.head[1] - 66, showFor(t, 3.4, 5.4)); }
        if (i === 2) { bubble("TOO EASY.", Fh.head[0] + 55, Fh.head[1] - 66, showFor(t, 7.45, 9.0)); dust(R.P.x + 40, t, EGO_DOWN + 0.25); bubble("...", Fh.head[0] + 30, Fh.head[1] - 66, showFor(t, 10.9, 11.4)); }
        if (i === 3) { steam(Fh.head[0], Fh.head[1] - 18, t, t > 11.0 && t < 14.6 ? 1 : 0); for (const s of SCH[3]) if (s[0] > 11) ring(R.x0, -40, t, s[0] + s[1] * 0.86); bubble("MOVE!!", Fh.head[0] + 50, Fh.head[1] - 66, showFor(t, 12.0, 13.4)); dust(R.P.x + 40, t, ANG_DOWN + 0.8); }
        if (i === 4 && t > DISC_DONE) bubble("DONE.", Fh.head[0] + 48, Fh.head[1] - 66, showFor(t, DISC_DONE + 0.2, 18.4));
        // name over the head
        const la = i === 0 ? 1 - hidden : 1;
        if (la > 0) txt(NAMES[i], Fh.head[0], Fh.head[1] - 34, 15, quit ? "#80858f" : (i === 0 ? GOLD : col), { ls: 3, a: la * dim, glow: quit ? 0 : 6 });
        g.restore();
        // QUIT tag, fixed in the lane
        const qa = sstep((t - QUIT[i]) / 0.2);
        if (qa > 0) { g.save(); g.globalAlpha = qa * dim; g.translate(880, LY[i] - 70); g.rotate(-0.12); g.scale(1 + 0.4 * (1 - qa), 1 + 0.4 * (1 - qa)); g.strokeStyle = RED; g.lineWidth = 3; g.shadowColor = RED; g.shadowBlur = 10; g.beginPath(); g.roundRect(-46, -20, 92, 40, 6); g.stroke(); g.restore(); txt("QUIT", 880, LY[i] - 70, 22, RED, { ls: 4, a: qa * dim, glow: 8 }); }
      };

      const scene = (t) => {
        g.fillStyle = "#040405"; g.fillRect(0, 0, 1080, 1920);
        const C = camAt(t), [cx, cy, z, ay] = C.c;
        g.save(); g.translate(540, ay); g.scale(z, z); g.translate(-cx, -cy);
        for (let i = 0; i < 5; i++) { const dim = C.focus >= 0 && i !== C.focus ? 1 - 0.8 * C.fw : 1; drawLane(i, t, dim); }
        g.restore();
        // ---- headlines ----
        const a1 = 1 - sstep((t - 15.4) / 0.3);
        if (a1 > 0) {
          g.save(); g.font = "800 40px " + FONT; g.letterSpacing = "4px"; const w1 = g.measureText("NEW DARE: FLIP THE TIRE.").width, wa = g.measureText("NEW DARE: FLIP THE ").width, w2 = g.measureText("FIRST ONE TO QUIT LOSES.").width, wb = g.measureText("FIRST ONE TO ").width, wc = g.measureText("FIRST ONE TO QUIT").width; g.restore();
          txt("NEW DARE: FLIP THE ", 540 - w1 / 2, 120, 40, WHITE, { ls: 4, al: "left", a: a1, glow: 4 }); txt("TIRE.", 540 - w1 / 2 + wa, 120, 40, GOLD, { ls: 4, al: "left", a: a1, glow: 10 });
          txt("FIRST ONE TO ", 540 - w2 / 2, 180, 40, WHITE, { ls: 4, al: "left", a: a1, glow: 4 }); txt("QUIT", 540 - w2 / 2 + wb, 180, 40, RED, { ls: 4, al: "left", a: a1, glow: 10 }); txt(" LOSES.", 540 - w2 / 2 + wc, 180, 40, WHITE, { ls: 4, al: "left", a: a1, glow: 4 });
        }
        txt("DISCIPLINE WINS.", 540, 150, 54, WHITE, { ls: 6, a: showFor(t, 15.6, 18.5), glow: 8 });
        const nA = showFor(t, 18.7, 21.3);
        if (nA > 0) { g.save(); g.font = "800 54px " + FONT; g.letterSpacing = "6px"; const w = g.measureText("??? NEVER STOPPED.").width, wq = g.measureText("??? ").width; g.restore(); txt("???", 540 - w / 2, 150, 54, GOLD, { ls: 6, al: "left", a: nA, glow: 14 }); txt("NEVER STOPPED.", 540 - w / 2 + wq, 150, 54, WHITE, { ls: 6, al: "left", a: nA, glow: 6 }); }
        const wA = sstep((t - 21.4) / 0.3);
        if (wA > 0) { g.save(); g.font = "800 64px " + FONT; g.letterSpacing = "8px"; const w = g.measureText("WHO IS ???").width, wq = g.measureText("WHO IS ").width; g.restore(); txt("WHO IS ", 540 - w / 2, 140, 64, WHITE, { ls: 8, al: "left", a: wA, glow: 6 }); txt("???", 540 - w / 2 + wq, 140, 64, GOLD, { ls: 8, al: "left", a: wA, glow: 16 }); txt("COMMENT YOUR GUESS.", 540, 222, 28, "#c9ccd3", { ls: 6, a: sstep((t - 22.0) / 0.3) }); }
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
