"""Dark Stickman 24 "The Escalator" (four down-escalators stacked: EGO, TALENT, DISCIPLINE, MOTIVATION), 24 s.
"LIFE IS A DOWN ESCALATOR." All four walk up stairs that run down. EGO turns, sits and lies back with his hands
behind his head; TALENT sits and falls asleep; both ride down to the bottom. MOTIVATION slows, kneels, tries once
more and sinks back. DISCIPLINE keeps the same pace and reaches the top under the light (18.5 s).
End line: "STOP WALKING, / YOU GO BACKWARDS."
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
      const GOLD = "#ffc94a";
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const sstep = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
      const mixA = (a, b, m) => [lerp(a[0], b[0], m), lerp(a[1], b[1], m)];
      const blend = (A, B, m) => Object.assign({}, m < 0.5 ? A : B, { x: lerp(A.x, B.x, m), lean: lerp(A.lean || 0, B.lean || 0, m), neck: lerp(A.neck || 0, B.neck || 0, m), hipY: lerp(A.hipY, B.hipY, m), lL: mixA(A.lL, B.lL, m), lR: mixA(A.lR, B.lR, m), aL: mixA(A.aL, B.aL, m), aR: mixA(A.aR, B.aR, m) });
      const ang = (a, b, f) => Math.atan2(f * (b[0] - a[0]), b[1] - a[1]);
      // two-bone IK, angles as fig() wants them (from straight down, + toward the facing side); .e = the middle joint
      const ik2 = (a, b, r1, r2, f, bend) => {
        const vx = b[0] - a[0], vy = b[1] - a[1], d = clamp(Math.hypot(vx, vy), 1, r1 + r2 - 0.5), phi = Math.atan2(f * vx, vy);
        const al = Math.acos(clamp((r1 * r1 + d * d - r2 * r2) / (2 * r1 * d), -1, 1)), A1 = phi + bend * al;
        const e = [a[0] + f * Math.sin(A1) * r1, a[1] + Math.cos(A1) * r1], A2 = Math.atan2(f * (b[0] - e[0]), b[1] - e[1]);
        const r = [A1, A2 - A1]; r.e = e; return r;
      };

      // ---------------- the world: four down escalators ----------------
      const SCL = 0.42, TANA = 0.53, TD = 26, EV = 34, EX0 = 70, EX1 = 810, RISE = (EX1 - EX0) * TANA;
      const YT = [560, 795, 1030, 1265], YB = YT.map((y) => y + RISE);
      const LTH = LEN.th * SCL, LSH = LEN.sh * SCL, LTO = LEN.to * SCL, LUA = LEN.ua * SCL, LFA = LEN.fa * SCL;
      const surf = (k, x) => (x <= EX0 ? YB[k] : x >= EX1 ? YT[k] : YB[k] - (x - EX0) * TANA);
      // the top of the tread under x (treads ride down with the belt; E = belt travel)
      const tread = (k, x, E) => { if (x <= EX0) return YB[k]; if (x >= EX1) return YT[k]; const m = Math.floor((x - EX0 + E) / TD + 0.5); return clamp(YB[k] - (m * TD - E) * TANA, YT[k], YB[k]); };
      // a point on the surface, arc length d along it (+ = uphill)
      const along = (k, x, d) => { const st = d > 0 ? 1.5 : -1.5; let acc = 0, px = x, py = surf(k, x); for (let i = 0; i < 400 && acc < Math.abs(d); i++) { const nx = px + st, ny = surf(k, nx); acc += Math.hypot(st, ny - py); px = nx; py = ny; } return [px, py]; };
      const belt = (t) => EV * t;

      // ---------------- rigs (all in world space) ----------------
      const HH = 63; // hip height above the stair line while climbing
      // climbing: p = how far he has walked on the belt (belt frame), E = belt travel
      const climb = (k, p, E, o) => {
        o = o || {}; const fat = o.fat || 0, amp = o.amp == null ? 1 : o.amp;
        const hx = EX0 + p - E, cyc = p / (2 * TD);
        const bob = 3 * Math.abs(Math.sin(Math.PI * 2 * cyc));
        const hip = [hx, (hx >= EX1 ? YT[k] : surf(k, hx)) - HH + 6 * fat + bob];
        const foot = (j) => {
          const kk = (p / TD - j) / 2, n = Math.floor(kk), fr = kk - n, a = (2 * n + j + 1) * TD;
          if (fr < 0.5) { const x = EX0 + a - E; return [x, tread(k, x, E) - 4]; }
          const m = sstep((fr - 0.5) / 0.5), xa = EX0 + a - E, xb = EX0 + a + 2 * TD - E, x = lerp(xa, xb, m);
          return [x, lerp(tread(k, xa, E), tread(k, xb, E), m) - 4 - Math.sin(Math.PI * m) * 16 * amp];
        };
        const c = Math.sin(Math.PI * 2 * cyc);
        const lean = (o.lean == null ? 0.22 : o.lean) + 0.35 * fat;
        return { x: hx, hipY: hip[1], f: 1, s: SCL, lean, neck: (o.neck || -0.05) + 0.45 * fat,
          lL: ik2(hip, foot(0), LTH, LSH, 1, 1), lR: ik2(hip, foot(1), LTH, LSH, 1, 1),
          aL: [-0.45 * c * amp * (1 - 0.6 * fat) + 0.1, 0.5 + 0.2 * fat], aR: [0.45 * c * amp * (1 - 0.6 * fat) + 0.1, 0.5 + 0.2 * fat] };
      };
      // standing on two treads
      const standR = (k, hx, E, f, o) => {
        o = o || {}; const drop = o.drop || 0;
        const hip = [hx, (hx >= EX1 ? YT[k] : surf(k, hx)) - HH - 4 + drop];
        const fa = [hx - 8 * f, tread(k, hx - 8 * f, E) - 4], fb = [hx + 14 * f, tread(k, hx + 14 * f, E) - 4];
        const P = { x: hx, hipY: hip[1], f, s: SCL, lean: o.lean || 0.03, neck: o.neck || 0, lL: ik2(hip, fb, LTH, LSH, f, 1), lR: ik2(hip, fa, LTH, LSH, f, 1), aL: o.aL || [0.12, 0.15], aR: o.aR || [-0.1, 0.15] };
        if (o.handsKnees) { const sho = [hx + f * Math.sin(P.lean) * LTO, hip[1] - Math.cos(P.lean) * LTO]; P.aL = ik2(sho, [P.lL.e[0] + 4 * f, P.lL.e[1] + 2], LUA, LFA, f, -1); P.aL[0] -= P.lean; P.aR = ik2(sho, [P.lR.e[0] + 8 * f, P.lR.e[1] + 6], LUA, LFA, f, -1); P.aR[0] -= P.lean; }
        return P;
      };
      // sitting on a tread, facing downhill (f = -1)
      const sitR = (k, hx, E, o) => {
        o = o || {}; const f = -1, lean = o.lean == null ? -0.12 : o.lean;
        const hip = [hx, tread(k, hx, E) - 9];
        const ft = [hx - 62, tread(k, hx - 62, E) - 4], ft2 = [hx - 54, tread(k, hx - 54, E) - 4];
        const P = { x: hx, hipY: hip[1], f, s: SCL, lean, neck: o.neck || 0, lL: ik2(hip, ft, LTH, LSH, f, 1), lR: ik2(hip, ft2, LTH, LSH, f, 1) };
        const sho = [hx + f * Math.sin(lean) * LTO, hip[1] - Math.cos(lean) * LTO];
        P.aL = ik2(sho, [P.lL.e[0] - 2, P.lL.e[1] - 2], LUA, LFA, f, -1); P.aL[0] -= lean;
        P.aR = ik2(sho, [P.lR.e[0] + 6, P.lR.e[1] + 4], LUA, LFA, f, -1); P.aR[0] -= lean;
        return P;
      };
      // lying on the back, head uphill (f = -1); hands "head" (behind the head) or "side"
      const lieR = (k, hx, o) => {
        o = o || {}; const f = -1, up = 7;
        const hip = [hx, surf(k, hx) - up];
        const sp = along(k, hx, LTO), sho = [sp[0], sp[1] - up - 1];
        const lean = Math.PI - ang(hip, sho, f); // torso points from hip to shoulder
        const fs = along(k, hx, -(LTH + LSH) * 0.97), fk = along(k, hx, -(LTH + LSH) * (o.knee || 0.97));
        const P = { x: hx, hipY: hip[1], f, s: SCL, lean, neck: o.neck == null ? 0.15 : o.neck,
          lL: ik2(hip, [fk[0], fk[1] - 4], LTH, LSH, f, -1), lR: ik2(hip, [fs[0], fs[1] - 4], LTH, LSH, f, 1) };
        const na = lean + P.neck, head = [sho[0] + f * Math.sin(na) * (LEN.hr + 10) * SCL, sho[1] - Math.cos(na) * (LEN.hr + 10) * SCL];
        if (o.hands === "head") { P.aL = ik2(sho, [head[0] + 6, head[1] + 4], LUA, LFA, f, -1); P.aR = ik2(sho, [head[0] + 2, head[1] + 6], LUA, LFA, f, -1); }
        else { const hp = along(k, hx, 10); P.aL = ik2(sho, [hp[0] - 4, hp[1] - 6], LUA, LFA, f, 1); P.aR = ik2(sho, [hp[0] + 4, hp[1] - 5], LUA, LFA, f, 1); }
        P.aL[0] -= lean; P.aR[0] -= lean;
        return P;
      };
      // down on one knee, facing uphill
      const kneelR = (k, hx, E, o) => {
        o = o || {}; const f = 1, lean = o.lean == null ? 0.5 : o.lean;
        const kx = hx - 2, K = [kx, tread(k, kx, E) - 5];
        const hip = [hx, K[1] - LTH * 0.97];
        const bf = along(k, kx, -LSH), back = [bf[0], Math.min(bf[1], tread(k, bf[0], E)) - 4];
        const ff = [hx + 34, tread(k, hx + 34, E) - 4];
        const P = { x: hx, hipY: hip[1], f, s: SCL, lean, neck: o.neck == null ? 0.55 : o.neck, lR: [ang(hip, K, f), ang(K, back, f) - ang(hip, K, f)], lL: ik2(hip, ff, LTH, LSH, f, 1) };
        const sho = [hx + Math.sin(lean) * LTO, hip[1] - Math.cos(lean) * LTO];
        P.aL = ik2(sho, [P.lL.e[0] + 2, P.lL.e[1] - 3], LUA, LFA, f, -1); P.aL[0] -= lean;
        P.aR = o.aR || ik2(sho, [K[0] + 12, K[1] - 14], LUA, LFA, f, -1); if (!o.aR) P.aR[0] -= lean;
        return P;
      };

      // ---------------- the four ----------------
      // walked distance on the belt: integrate the walking speed once
      const DT = 1 / 120, NT = Math.ceil(24.5 / DT);
      const integ = (wf) => { const a = new Float32Array(NT + 1); for (let i = 1; i <= NT; i++) a[i] = a[i - 1] + wf((i - 0.5) * DT) * DT; return (t) => { const u = clamp(t / DT, 0, NT), i = Math.floor(u); return i >= NT ? a[NT] : lerp(a[i], a[i + 1], u - i); }; };
      const WV = 62;
      const pin = (k, x) => Math.max(x, EX0 - 40); // the belt drops them on the bottom landing

      // EGO: climbs, thinks he made it, turns, sits, lies back with his hands behind his head
      const EG_STOP = 2.45, EG_TURN = 2.7, EG_SIT = 2.8, EG_LIE = 3.3, EG0 = 455;
      const egoW = integ((t) => WV * (1 - sstep((t - 2.15) / 0.3)));
      const egoP = (t) => {
        const k = 0, E = belt(t), p = EG0 + egoW(t), hx = pin(k, EX0 + p - E);
        const C = climb(k, p, E), St = standR(k, hx, E, 1, { lean: 0.02 });
        if (t < EG_STOP) return blend(C, St, sstep(prog(t, 2.2, 0.25)));
        if (t < EG_TURN) return St;
        const St2 = standR(k, hx, E, -1, { lean: 0.0, neck: -0.1 });
        if (t < EG_SIT) return St2;
        const Si = sitR(k, hx, E, { lean: -0.25, neck: -0.1 });
        if (t < EG_LIE) return blend(St2, Si, sstep(prog(t, EG_SIT, 0.4)));
        const Li = lieR(k, pin(k, EX0 + p - 8 - E), { hands: "head", knee: 0.62, neck: 0.32 + 0.03 * Math.sin(t * 2.4) });
        return blend(Si, Li, sstep(prog(t, EG_LIE, 0.5)));
      };
      // TALENT: climbs a little longer, sits, nods off, lies down asleep
      const TA_STOP = 4.3, TA_TURN = 4.55, TA_SIT = 4.65, TA_LIE = 6.1, TA0 = 390;
      const talW = integ((t) => WV * (1 - sstep((t - 4.0) / 0.3)));
      const talP = (t) => {
        const k = 1, E = belt(t), p = TA0 + talW(t), hx = pin(k, EX0 + p - E);
        const C = climb(k, p, E, { fat: 0.15 * sstep((t - 3) / 1.2) }), St = standR(k, hx, E, 1, { lean: 0.06, neck: 0.2 });
        if (t < TA_STOP) return blend(C, St, sstep(prog(t, 4.05, 0.25)));
        if (t < TA_TURN) return St;
        const St2 = standR(k, hx, E, -1, { lean: 0.04, neck: 0.25 });
        if (t < TA_SIT) return St2;
        const nod = 0.25 + 0.45 * sstep((t - 5.0) / 0.8) + 0.08 * Math.sin(t * 3.3);
        const Si = sitR(k, hx, E, { lean: 0.12, neck: nod });
        if (t < TA_LIE) return blend(St2, Si, sstep(prog(t, TA_SIT, 0.45)));
        const Li = lieR(k, pin(k, EX0 + p - 8 - E), { hands: "side", knee: 0.97, neck: 0.05 + 0.02 * Math.sin(t * 1.6) });
        return blend(Si, Li, sstep(prog(t, TA_LIE, 0.6)));
      };
      // DISCIPLINE: the same pace the whole way, steps off at the top and stands under the light
      const DI0 = 228, DI_TOP = (EX1 - 6 - EX0 - DI0) / (WV - EV), DI_STOP = 19.25, DI_X = 878;
      const disW = integ((t) => t < DI_TOP ? WV : WV * (1 - sstep((t - (DI_STOP - 0.45)) / 0.45)));
      const disP = (t) => {
        const k = 2, E = belt(Math.min(t, DI_TOP)), p = DI0 + disW(t), hx = EX0 + p - E;
        const C = climb(k, p, E, { lean: t > DI_TOP ? lerp(0.16, 0.05, sstep((t - DI_TOP) / 0.5)) : 0.16 });
        if (t < DI_STOP - 0.3) return C;
        const St = standR(k, hx, E, 1, { lean: -0.02, neck: -0.12, aL: [0.1, 0.08], aR: [-0.08, 0.08] });
        return blend(C, St, sstep(prog(t, DI_STOP - 0.3, 0.5)));
      };
      // MOTIVATION: fast start, fades, hands on knees, one knee, one more try, sinks back
      const MO0 = 300, MO_STOP = 7.3, MO_KNEE = 8.6, MO_TRY = 12.3, MO_WALK = 12.85, MO_FAIL = 14.15;
      const motW = integ((t) => t < 1.5 ? WV : t < MO_STOP ? WV * (1 - (t - 1.5) / (MO_STOP - 1.5)) : t < MO_WALK ? 0 : t < MO_FAIL ? 56 * Math.sin(Math.PI * (t - MO_WALK) / (MO_FAIL - MO_WALK)) : 0);
      const motP = (t) => {
        const k = 3, E = belt(t), p = MO0 + motW(t), hx = pin(k, EX0 + p - E);
        const fat = sstep((t - 2) / 5);
        const breath = 0.04 * Math.sin(t * 5.2);
        const C = climb(k, p, E, { fat, amp: 1 - 0.3 * fat });
        if (t < MO_STOP - 0.2) return C;
        const Bn = standR(k, hx, E, 1, { lean: 0.9 + breath, neck: 0.4, drop: 10, handsKnees: true });
        if (t < MO_KNEE) return blend(C, Bn, sstep(prog(t, MO_STOP - 0.2, 0.5)));
        const Kn = kneelR(k, hx, E, { lean: 0.55 + breath, neck: 0.55 });
        if (t < MO_TRY) return blend(Bn, Kn, sstep(prog(t, MO_KNEE, 0.4)));
        const C2 = climb(k, p, E, { fat: 1, amp: 0.7 });
        if (t < MO_WALK) return blend(Kn, C2, sstep(prog(t, MO_TRY, MO_WALK - MO_TRY)));
        if (t < MO_FAIL) return C2;
        const Kn2 = kneelR(k, hx, E, { lean: 0.75 + breath * 0.6, neck: 0.8, aR: [0.05, 0.1] });
        return blend(C2, Kn2, sstep(prog(t, MO_FAIL, 0.35)));
      };

      // joint positions of a pose without drawing it (same maths as fig)
      const headOf = (P) => { const f = P.f || 1, s = P.s || 1, lean = P.lean || 0, sho = [P.x + f * Math.sin(lean) * LEN.to * s, P.hipY - Math.cos(lean) * LEN.to * s], na = lean + (P.neck || 0); return [sho[0] + f * Math.sin(na) * (LEN.hr + 10) * s, sho[1] - Math.cos(na) * (LEN.hr + 10) * s]; };

      // ---------------- drawing the escalators ----------------
      const escalator = (k, E, lampA) => {
        const yt = YT[k], yb = YB[k], TH = 46;
        // glass balustrade + handrail behind the steps
        g.save();
        g.fillStyle = "rgba(150,165,190,0.05)"; g.beginPath(); g.moveTo(EX0 - 40, yb - 4); g.lineTo(EX1 + 40, yt - 4); g.lineTo(EX1 + 40, yt - 88); g.lineTo(EX0 - 40, yb - 88); g.closePath(); g.fill();
        g.strokeStyle = "#8d95a3"; g.lineWidth = 5; g.lineCap = "round"; g.shadowColor = "rgba(190,205,230,0.45)"; g.shadowBlur = 10;
        g.beginPath(); g.moveTo(EX0 - 70, yb - 40); g.quadraticCurveTo(EX0 - 70, yb - 88, EX0 - 30, yb - 88); g.lineTo(EX1 + 30, yt - 88); g.quadraticCurveTo(EX1 + 70, yt - 88, EX1 + 70, yt - 40); g.stroke();
        g.restore();
        // truss body under the steps
        g.save();
        const gr = g.createLinearGradient(0, yt, 0, yb + TH); gr.addColorStop(0, "#1b1f27"); gr.addColorStop(1, "#0d0f14");
        g.fillStyle = gr; g.beginPath(); g.moveTo(-260, yb); g.lineTo(EX0, yb); g.lineTo(EX1, yt); g.lineTo(EX1 + 140, yt); g.lineTo(EX1 + 140, yt + TH); g.lineTo(EX1 + 10, yt + TH); g.lineTo(EX0 + 10, yb + TH); g.lineTo(-260, yb + TH); g.closePath(); g.fill();
        g.strokeStyle = "rgba(255,255,255,0.08)"; g.lineWidth = 2; g.beginPath(); g.moveTo(-260, yb + TH); g.lineTo(EX0 + 10, yb + TH); g.lineTo(EX1 + 10, yt + TH); g.lineTo(EX1 + 140, yt + TH); g.stroke();
        // landings
        g.strokeStyle = "#a9b0bc"; g.lineWidth = 3; g.shadowColor = "rgba(220,230,255,0.35)"; g.shadowBlur = 8;
        g.beginPath(); g.moveTo(-260, yb); g.lineTo(EX0, yb); g.stroke(); g.beginPath(); g.moveTo(EX1, yt); g.lineTo(EX1 + 140, yt); g.stroke();
        // moving steps: treads light, risers darker
        g.shadowBlur = 0; const off = E % TD;
        for (let m = -1; m <= (EX1 - EX0) / TD + 1; m++) {
          const xc = EX0 + m * TD - off; if (xc < EX0 - TD / 2 || xc > EX1 + TD / 2) continue;
          const xa = Math.max(EX0, xc - TD / 2), xb = Math.min(EX1, xc + TD / 2), y = clamp(YB[k] - (xc - EX0) * TANA, yt, yb);
          g.strokeStyle = "#7d8592"; g.lineWidth = 2.5; g.beginPath(); g.moveTo(xa, y); g.lineTo(xb, y); g.stroke();
          if (xb < EX1) { g.strokeStyle = "#4b515c"; g.lineWidth = 2; g.beginPath(); g.moveTo(xb, y); g.lineTo(xb, Math.max(yt, y - TD * TANA)); g.stroke(); }
        }
        g.restore();
        // the lamp over the top landing
        const lx = EX1 + 70, ly = yt - 178;
        g.save();
        const beam = g.createLinearGradient(0, ly, 0, yt);
        beam.addColorStop(0, "rgba(255,248,230," + (0.16 + 0.3 * lampA) + ")"); beam.addColorStop(1, "rgba(255,240,205," + (0.04 + 0.22 * lampA) + ")");
        g.fillStyle = beam; g.beginPath(); g.moveTo(lx - 14, ly + 8); g.lineTo(lx + 14, ly + 8); g.lineTo(lx + 62 + 20 * lampA, yt); g.lineTo(lx - 62 - 20 * lampA, yt); g.closePath(); g.fill();
        if (lampA > 0) { const pool = g.createRadialGradient(lx, yt - 60, 10, lx, yt - 60, 170); pool.addColorStop(0, "rgba(255,226,160," + 0.3 * lampA + ")"); pool.addColorStop(1, "rgba(255,226,160,0)"); g.fillStyle = pool; g.fillRect(lx - 180, yt - 240, 360, 260); }
        g.fillStyle = "#2c3038"; g.fillRect(lx - 2, ly - 50, 4, 50);
        g.fillStyle = "#3a3f49"; g.beginPath(); g.moveTo(lx - 10, ly - 4); g.lineTo(lx + 10, ly - 4); g.lineTo(lx + 18, ly + 8); g.lineTo(lx - 18, ly + 8); g.closePath(); g.fill();
        g.shadowColor = "#fff6d8"; g.shadowBlur = 18 + 30 * lampA; g.fillStyle = "#fff6d8"; g.beginPath(); g.ellipse(lx, ly + 8, 15, 3.5, 0, 0, 7); g.fill();
        g.restore();
      };

      // ---------------- camera ----------------
      const CAMS = [];
      const camAt = (t, H) => {
        const mid2 = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2];
        const keys = [
          [0, 0.01, () => [540, 1010, 1.0]],
          [1.6, 0.9, () => { const m = mid2(H.ego, H.tal); return [m[0] + 10, m[1] + 40, 1.6]; }],
          [4.7, 1.0, () => [520, 1060, 1.12]],
          [6.2, 1.0, () => { const m = [(H.tal[0] + H.dis[0] + H.mot[0]) / 3, (H.tal[1] + H.dis[1] + H.mot[1]) / 3]; return [m[0] + 20, m[1] + 30, 1.5]; }],
          [9.6, 1.0, () => { const m = mid2(H.dis, H.mot); return [m[0] + 30, m[1] + 20, 1.85]; }],
          [14.8, 1.1, () => [H.dis[0] + 20, H.dis[1] + 40, 2.25]],
          [19.6, 1.0, () => [475, 1040, 0.98]],
        ];
        let c = keys[0][2]();
        for (const [ts, d, fn] of keys) if (t > ts) { const m = sstep((t - ts) / d), n = fn(); c = [lerp(c[0], n[0], m), lerp(c[1], n[1], m), lerp(c[2], n[2], m)]; }
        return c;
      };

      // ---------------- text ----------------
      const typed = (s, t0, cps) => s.slice(0, Math.max(0, Math.floor((T_ - t0) * cps)));
      let T_ = 0;
      const back = (cam) => {
        g.fillStyle = "#06070a"; g.fillRect(0, 0, 1080, 1920);
        // faint vertical light columns, slow parallax
        g.save(); for (let i = 0; i < 9; i++) { const x = ((i * 157 + 40 - (cam[0] - 540) * 0.25) % 1240 + 1240) % 1240 - 80, w = 30 + 40 * hash(i); const gr = g.createLinearGradient(x, 0, x + w, 0); gr.addColorStop(0, "rgba(120,140,170,0)"); gr.addColorStop(0.5, "rgba(120,140,170," + (0.035 + 0.03 * hash(i + 9)) + ")"); gr.addColorStop(1, "rgba(120,140,170,0)"); g.fillStyle = gr; g.fillRect(x, 0, w, 1920); } g.restore();
        const rg = g.createRadialGradient(540, 980, 200, 540, 980, 1200); rg.addColorStop(0, "rgba(40,48,64,0.35)"); rg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = rg; g.fillRect(0, 0, 1080, 1920);
      };
      const dust = (t, cam) => {
        g.save(); g.fillStyle = "#dfe6f2";
        for (let i = 0; i < 70; i++) { const px = ((hash(i) * 1300 + t * (6 + 10 * hash(i + 3)) - (cam[0] - 540) * 0.5) % 1300 + 1300) % 1300 - 110, py = ((hash(i + 7) * 2100 - t * (8 + 12 * hash(i + 5)) - (cam[1] - 1000) * 0.5) % 2100 + 2100) % 2100 - 90; g.globalAlpha = 0.12 + 0.25 * hash(i + 11); g.beginPath(); g.arc(px, py, 1 + 2 * hash(i + 13), 0, 7); g.fill(); }
        g.restore();
      };
      const label = (s, h, a, col) => { if (a <= 0) return; txt(s, h[0], h[1] - 32, 17, col, { ls: 3, a, glow: col === GOLD ? 10 : 4 }); };

      const scene = (t) => {
        T_ = t;
        const P = [egoP(t), talP(t), disP(t), motP(t)];
        const H = { ego: headOf(P[0]), tal: headOf(P[1]), dis: headOf(P[2]), mot: headOf(P[3]) };
        const cam = camAt(t, H);
        back(cam);
        g.save(); g.translate(540, 960); g.scale(cam[2], cam[2]); g.translate(-cam[0], -cam[1]);
        const lamp = sstep(prog(t, DI_STOP - 0.4, 0.7));
        for (let k = 0; k < 4; k++) escalator(k, belt(k === 2 ? t : t), k === 2 ? lamp : 0);
        const cols = [["#e9ebf0", "rgba(255,255,255,0.45)"], ["#e9ebf0", "rgba(255,255,255,0.45)"], ["#ffffff", "rgba(255,201,74,0.75)"], ["#e9ebf0", "rgba(255,255,255,0.45)"]];
        const heads = [];
        for (let i = 0; i < 4; i++) heads.push(fig(Object.assign({ col: cols[i][0], glowCol: cols[i][1] }, P[i])).head);
        const la = sstep(prog(t, 0.55, 0.4));
        label("EGO", heads[0], la, WHITE); label("TALENT", heads[1], la, WHITE); label("DISCIPLINE", heads[2], la, GOLD); label("MOTIVATION", heads[3], la, WHITE);
        // TALENT is asleep
        if (t > 6.7) for (let i = 0; i < 3; i++) { const u = ((t - 6.7) / 1.8 + i / 3) % 1; const h = heads[1]; txt("z", h[0] + 10 + 26 * u, h[1] - 52 - 60 * u, 14 + 10 * u, WHITE, { ls: 0, a: Math.sin(Math.PI * u) * 0.9 * sstep((t - 6.7) / 0.4) }); }
        g.restore();
        dust(t, cam);
        // vignette
        const vg = g.createRadialGradient(540, 960, 520, 540, 960, 1250); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.6)"); g.fillStyle = vg; g.fillRect(0, 0, 1080, 1920);
        // title and the closing line
        const ta = 1 - sstep(prog(t, 3.3, 0.4));
        if (ta > 0) txt(typed("LIFE IS A DOWN ESCALATOR.", 0.3, 24), 540, 300, 34, "#e3e7ee", { ls: 6, a: ta, w: 700, glow: 6 });
        if (t > 20.2) {
          txt(typed("STOP WALKING,", 20.2, 22), 540, 290, 30, "#c9ced8", { ls: 8, w: 700 });
          txt(typed("YOU GO BACKWARDS.", 21.0, 20), 540, 360, 50, "#f4f4f2", { ls: 4, w: 800, glow: 10 });
        }
        return true;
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
