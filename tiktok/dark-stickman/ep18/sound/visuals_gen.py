"""Dark Stickman 18 "The Climb" (stacked split: top / bottom), 24 s, almost no words.
Top, OVERTHINKER: stands at the foot of the wall, touches the first hold, checks a map, shakes his head, sits; night falls.
Bottom, DOER: falling on frame 0; slips and falls three times, each time higher (FALLS n), then climbs the whole wall
  in one go with a dyno, mantles onto the summit at sunrise and plants a flag (SUMMIT 1).
Ends on the user's line: "FALL = WIN. YOU ONLY HAVE TO STAND UP."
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
      const GOLD = "#ffc94a", RED = "#ff5a4e", GREY = "#8a8f99";
      const frac = (x) => x - Math.floor(x);
      let T_ = 0;
      const tw = (s, t0, cps) => s.slice(0, Math.max(0, Math.floor((T_ - t0) * (cps || 22))));
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const sstep = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
      const mixP = (a, b, m) => [lerp(a[0], b[0], m), lerp(a[1], b[1], m)];

      // ---------------- two stacked panels, each with its own height camera ----------------
      const PS = 0.95, VW = 1080 / PS;
      const TOPY = 430, BOTY = 1170, PH = 680, FLOOR_TOP = 1040, FLOOR_BOT = 1780;
      const Yh = (h) => FLOOR - h; // heights go up, canvas y goes down
      const panel = (y0, floorY, camH, fn) => { g.save(); g.beginPath(); g.rect(0, y0, 1080, PH); g.clip(); g.translate(0, floorY); g.scale(PS, PS); g.translate(0, -FLOOR + camH); fn(); g.restore(); };

      // ---------------- the wall and the route ----------------
      const CS = 0.85, DC = 110, HIP0 = 112, WX0 = 250, C_TOP = 14;
      const HIPH = (c) => DC * c + HIP0;
      const SUMH = HIPH(C_TOP) + 170; // the summit ledge
      const rx = (h) => 640 + 60 * Math.sin(h * 0.004);
      const XS = rx(SUMH);
      // limbs: 0 right hand, 1 left hand, 2 left foot, 3 right foot
      const LIMBS = [{ ph: 0, R: 300, side: 75, hand: 1 }, { ph: 0.5, R: 300, side: -75, hand: 1 }, { ph: 0.25, R: 100, side: -45 }, { ph: 0.75, R: 100, side: 45 }];
      const holdP = (l, k) => { const L = LIMBS[l], h = DC * (k - L.ph) + L.R; return [rx(h) + L.side + (hash(k * 4 + l) - 0.5) * 36, h]; };
      const limbAt = (l, c) => { const L = LIMBS[l], v = c + L.ph, k = Math.floor(v), f = v - k, a = holdP(l, k); if (f < 0.72) return a; const b = holdP(l, k + 1), m = sstep((f - 0.72) / 0.28); return [lerp(a[0], b[0], m) + Math.sin(Math.PI * m) * (L.hand ? 18 : 26) * Math.sign(L.side), lerp(a[1], b[1], m) + Math.sin(Math.PI * m) * 10]; };
      const normalPose = (c) => { const h = HIPH(c) + 8 * Math.sin(4 * Math.PI * c); return { hip: [rx(h) + 14 * Math.sin(2 * Math.PI * c), h], hands: [limbAt(0, c), limbAt(1, c)], feet: [limbAt(2, c), limbAt(3, c)], hd: [0, 4] }; };
      const mixPose = (A, B, m) => ({ hip: mixP(A.hip, B.hip, m), hands: [mixP(A.hands[0], B.hands[0], m), mixP(A.hands[1], B.hands[1], m)], feet: [mixP(A.feet[0], B.feet[0], m), mixP(A.feet[1], B.feet[1], m)], hd: mixP(A.hd, B.hd, m) });

      // two-bone limb: root a, target b; out = which way the joint bends
      const ik = (a, b, L1, L2, out) => {
        let dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy); const mx = L1 + L2 - 0.5;
        if (d > mx) { b = [a[0] + dx / d * mx, a[1] + dy / d * mx]; dx = b[0] - a[0]; dy = b[1] - a[1]; d = mx; }
        d = Math.max(d, 1e-3); const al = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)) * out, base = Math.atan2(dy, dx);
        return [[a[0] + Math.cos(base + al) * L1, a[1] + Math.sin(base + al) * L1], b];
      };
      // a climber seen from behind
      const climber = (P, col, glowCol) => {
        const s = CS, ua = 58 * s, fa = 56 * s, th = 72 * s, sh = 72 * s, hip = P.hip, sc = [hip[0], hip[1] + 112 * s];
        const sR = [sc[0] + 24 * s, sc[1]], sL = [sc[0] - 24 * s, sc[1]], hR = [hip[0] + 13 * s, hip[1]], hL = [hip[0] - 13 * s, hip[1]];
        const aR = ik(sR, P.hands[0], ua, fa, -1), aL = ik(sL, P.hands[1], ua, fa, 1), leg = (r, f, o) => { const a = ik(r, f, th, sh, o), b = ik(r, f, th, sh, -o); return P.kneesUp && b[0][1] > a[0][1] ? b : a; }, lL = leg(hL, P.feet[0], -1), lR = leg(hR, P.feet[1], 1);
        const head = [sc[0] + P.hd[0], sc[1] + 40 * s + P.hd[1]];
        g.save(); g.strokeStyle = col; g.fillStyle = col; g.lineCap = "round"; g.lineJoin = "round"; g.lineWidth = 17 * s; g.shadowColor = glowCol; g.shadowBlur = 22;
        const pl = (pts) => { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], Yh(p[1])) : g.moveTo(p[0], Yh(p[1])))); g.stroke(); };
        pl([hL, lL[0], lL[1]]); pl([hR, lR[0], lR[1]]); pl([hL, hR]); pl([hip, sc]); pl([sL, sR]); pl([sR, aR[0], aR[1]]); pl([sL, aL[0], aL[1]]);
        g.beginPath(); g.arc(head[0], Yh(head[1]), 30 * s, 0, 7); g.fill(); g.restore();
        return { head, hands: [aR[1], aL[1]] };
      };

      // ---------------- sky, mountains, rock ----------------
      const sky = (camH, t, night) => {
        const u = prog(t, 0, 15.5), lo = camH - 90, hi = camH + 760, dn = 1 - night;
        const gr = g.createLinearGradient(0, Yh(hi), 0, Yh(lo)); gr.addColorStop(0, "#03050a");
        gr.addColorStop(1, "rgb(" + Math.round(lerp(14, 150, u) * dn + 6 * night) + "," + Math.round(lerp(20, 66, u) * dn + 9 * night) + "," + Math.round(lerp(38, 44, u) * dn + 22 * night) + ")");
        g.fillStyle = gr; g.fillRect(0, Yh(hi), VW, hi - lo);
        if (night > 0) { g.save(); g.globalAlpha = night; for (let i = 0; i < 40; i++) { g.fillStyle = "rgba(255,255,255," + (0.4 + 0.5 * hash(i)) + ")"; g.fillRect(hash(i + 7) * VW, Yh(lo + 220 + hash(i + 3) * 520), 2, 2); } g.fillStyle = "#e8ecff"; g.shadowColor = "#e8ecff"; g.shadowBlur = 24; g.beginPath(); g.arc(120, Yh(camH + 640), 22, 0, 7); g.fill(); g.shadowBlur = 0; g.fillStyle = "#03050a"; g.beginPath(); g.arc(130, Yh(camH + 647), 19, 0, 7); g.fill(); g.restore(); }
        // far ridge, slow parallax
        g.save(); g.beginPath(); g.moveTo(0, Yh(lo)); for (let x = 0; x <= VW; x += 20) g.lineTo(x, Yh(camH * 0.82 + 170 + 110 * Math.abs(Math.sin(x * 0.006 + 1)) + 40 * Math.sin(x * 0.023))); g.lineTo(VW, Yh(lo)); g.closePath(); g.fillStyle = "#0c0e15"; g.fill(); g.restore();
      };
      const edge = (h) => WX0 + 25 * Math.sin(h * 0.011) + 14 * Math.sin(h * 0.037);
      const rock = (camH, holds) => {
        const lo = camH - 90, hi = camH + 760;
        g.save(); g.beginPath(); g.moveTo(VW + 10, Yh(lo)); for (let h = lo; h <= Math.min(hi + 20, SUMH - 80); h += 16) g.lineTo(edge(h), Yh(h));
        g.lineTo(edge(SUMH - 80), Yh(SUMH - 80)); g.lineTo(440, Yh(SUMH)); g.lineTo(840, Yh(SUMH)); g.lineTo(950, Yh(SUMH + 110)); g.lineTo(VW + 10, Yh(SUMH + 40)); g.closePath();
        const gr = g.createLinearGradient(WX0, 0, VW, 0); gr.addColorStop(0, "#2b2d37"); gr.addColorStop(1, "#191b22"); g.fillStyle = gr; g.fill();
        g.strokeStyle = "rgba(200,210,235,0.35)"; g.lineWidth = 3; g.stroke(); g.clip();
        g.strokeStyle = "rgba(255,255,255,0.07)"; g.lineWidth = 3;
        for (let i = 0; i < 60; i++) { let x = WX0 + 80 + hash(i) * (VW - WX0 - 120), h = hash(i + 1) * SUMH; if (h < lo - 100 || h > hi + 100) continue; g.beginPath(); g.moveTo(x, Yh(h)); for (let j = 0; j < 4; j++) { x += (hash(i * 7 + j) - 0.5) * 50; h -= 20 + 25 * hash(i * 3 + j); g.lineTo(x, Yh(h)); } g.stroke(); }
        // filler holds (grey) and the route's holds (coloured)
        for (let i = 0; i < 90; i++) { const x = WX0 + 70 + hash(i + 40) * (VW - WX0 - 110), h = 60 + hash(i + 90) * (SUMH - 100); if (h < lo || h > hi || Math.abs(x - rx(h)) < 130) continue; g.fillStyle = "rgba(150,155,170,0.35)"; g.beginPath(); g.ellipse(x, Yh(h), 10, 7, hash(i) * 3, 0, 7); g.fill(); }
        if (holds) { const COLS = ["#e0b04a", "#d9584a", "#5aa0e0", "#9ad06a"]; for (let l = 0; l < 4; l++) for (let k = 0; k <= C_TOP + 2; k++) { const p = holdP(l, k); if (p[1] < lo || p[1] > hi || p[1] > SUMH - 18 || (holds.gone && holds.gone(l, k))) continue; g.fillStyle = COLS[(k + l) % 4]; g.shadowColor = g.fillStyle; g.shadowBlur = 8; g.beginPath(); g.ellipse(p[0], Yh(p[1]) + 4, 14, 10, hash(k + l * 9) * 3, 0, 7); g.fill(); } g.shadowBlur = 0; }
        g.restore();
        if (lo < 0) { g.fillStyle = "#14130f"; g.fillRect(0, Yh(0), VW, 200); g.strokeStyle = "rgba(255,230,190,0.3)"; g.lineWidth = 3; g.beginPath(); g.moveTo(0, Yh(0)); g.lineTo(VW, Yh(0)); g.stroke(); }
      };

      // ---------------- the DOER's attempts (time-lapse in the middle) ----------------
      const NF = 3, L0 = 100, L1 = 101, CSPD = 0.45, CHS = [3, 5, 7]; // three real-time attempts, no time-lapse
      const CH = [], FS = [], SS = [], LE = [];
      (() => { let s = 0.05 - CSPD * 3; for (let i = 0; i < NF; i++) { const c = CHS[i]; CH[i] = c; SS[i] = s; FS[i] = s + CSPD * c; LE[i] = FS[i] + 0.7 + 0.1 * c; s = LE[i] + 0.3; } })();
      const UEND = LE[NF - 1] + 0.3, LS = (UEND - L0) / (L1 - L0);
      const tau = (t) => (t < L0 ? t : t < L1 ? L0 + LS * (t - L0) : UEND + (t - L1));
      const falls = (t) => { const u = tau(t); let n = 0; for (let i = 0; i < NF; i++) if (u >= FS[i]) n++; return n; };
      const hangPose = (c, tf) => {
        const h0 = HIPH(c), drop = 190 * Math.pow(Math.min(1, tf / 0.3), 2), bounce = tf > 0.3 ? 30 * Math.exp(-(tf - 0.3) * 6) * Math.sin((tf - 0.3) * 22) : 0;
        const lower = tf > 0.7 ? sstep((tf - 0.7) / (0.1 * c)) : 0;
        const h = lerp(h0 - 190 + bounce, HIP0, lower), x = rx(h) + 10 * Math.sin(tf * 9) * (1 - lower), fl = Math.max(0, 1 - tf / 0.45), w = Math.sin(tf * 14) * lower * 18;
        return { hip: [x, h], hands: [mixP([x + 18, h + 190], [x + 75, h + 160], fl), mixP([x + 4, h + 205], [x - 80, h + 150], fl)], feet: [[x - 42 + w, h - 108], [x + 42 - w, h - 100]], hd: [0, 6] };
      };
      const A0 = 10.2, DY0 = 12.8, DY1 = 13.7, TOPT = 15.0, CDY0 = 9.5, CDY1 = 11;
      const JUG = holdP(0, CDY1);
      const doerPose = (t) => {
        if (t < A0) {
          const u = tau(t); let i = 0; while (i < NF - 1 && u >= SS[i + 1]) i++;
          if (u < FS[i]) return normalPose(Math.max(0, (u - SS[i]) / CSPD));
          if (u < LE[i]) return hangPose(CH[i], u - FS[i]);
          return mixPose(hangPose(CH[i], LE[i] - FS[i]), normalPose(0), sstep((u - LE[i]) / 0.3));
        }
        if (t < DY0) return normalPose(CDY0 * Math.pow(prog(t, A0, DY0 - A0), 1.12));
        if (t < DY1) {
          // the dyno: crouch, jump, catch the jug with one hand, swing, and get back on
          const q = prog(t, DY0, DY1 - DY0), A = normalPose(CDY0), B = normalPose(CDY1);
          if (q < 0.18) { const m = sstep(q / 0.18); return { ...A, hip: [A.hip[0], A.hip[1] - 28 * m] }; }
          const hang = [JUG[0] - 6, JUG[1] - 190];
          if (q < 0.5) { const r = sstep((q - 0.18) / 0.32), hp = [lerp(A.hip[0], hang[0], r) - 30 * Math.sin(Math.PI * r), lerp(A.hip[1] - 28, hang[1], r) + 40 * Math.sin(Math.PI * r)];
            return { hip: hp, hands: [mixP(A.hands[0], JUG, r), mixP(A.hands[1], [JUG[0] - 95, JUG[1] - 10], r)], feet: [mixP(A.feet[0], [hp[0] - 30, hp[1] - 115], Math.min(1, r * 1.6)), mixP(A.feet[1], [hp[0] + 30, hp[1] - 118], Math.min(1, r * 1.6))], hd: [0, 8] }; }
          const r2 = (q - 0.5) / 0.5, sw = 0.5 * Math.exp(-r2 * 2.5) * Math.sin(r2 * 10), hp = [JUG[0] + Math.sin(sw) * 190, JUG[1] - Math.cos(sw) * 190];
          const S2 = { hip: hp, hands: [JUG, [JUG[0] - 90 + 40 * r2, JUG[1] - 30 + 20 * Math.sin(r2 * 6)]], feet: [[hp[0] - 30 + Math.sin(sw * 1.6) * 90, hp[1] - 115], [hp[0] + 30 + Math.sin(sw * 1.6) * 90, hp[1] - 118]], hd: [0, 8] };
          return mixPose(S2, B, sstep((q - 0.7) / 0.3));
        }
        if (t < TOPT) return normalPose(lerp(CDY1, C_TOP, prog(t, DY1, TOPT - DY1)));
        // mantle onto the ledge, stand, arms up
        const E = normalPose(C_TOP), m = sstep(prog(t, TOPT, 0.6)), cheer = sstep(prog(t, 15.8, 0.4));
        const top = { hip: [XS, SUMH + HIP0 - 4], hands: [[XS + 40, SUMH + 100], [XS - 40, SUMH + 100]], feet: [[XS - 22, SUMH], [XS + 22, SUMH]], hd: [0, 6] };
        const mid = { hip: [XS, SUMH + 40], hands: [[XS + 55, SUMH + 4], [XS - 55, SUMH + 4]], feet: [[XS - 40, SUMH - 60], [XS + 30, SUMH + 10]], hd: [0, 2] };
        const P = m < 0.5 ? mixPose(E, mid, m * 2) : mixPose(mid, top, (m - 0.5) * 2);
        P.hands = [mixP(P.hands[0], [XS + 70, SUMH + HIP0 + 270], cheer), mixP(P.hands[1], [XS - 70, SUMH + HIP0 + 270], cheer)];
        return P;
      };

      // ---------------- bottom: the DOER ----------------
      const doer = (t) => {
        const P = doerPose(t), camH = clamp(P.hip[1] - 330, 0, SUMH - 160);
        panel(BOTY, FLOOR_BOT, camH, () => {
          sky(camH, t, 0);
          // the sun comes up behind the summit
          const sh = SUMH + lerp(-80, 230, sstep(prog(t, 12.0, 4.5))); g.save(); g.fillStyle = "#ffd08a"; g.shadowColor = "#ffb060"; g.shadowBlur = 70; g.beginPath(); g.arc(170, Yh(sh), 48, 0, 7); g.fill(); g.restore();
          rock(camH, {});
          // a hold breaks off as he falls
          if (t < A0) { const u = tau(t); for (let i = 0; i < NF; i++) { const d = u - FS[i] + 0.06; if (d < 0 || d > 1.2) continue; const p0 = [rx(HIPH(CH[i])) + 70, HIPH(CH[i]) + 175]; g.save(); g.fillStyle = "#c9bca0"; g.translate(p0[0] + 30 * d, Yh(p0[1] + 120 * d - 900 * d * d)); g.rotate(d * 9); g.fillRect(-11, -8, 22, 16); g.restore();
            g.save(); for (let k = 0; k < 12; k++) { const r = (0.3 + hash(k + i * 5)) * 70 * eo(Math.min(1, d * 2)), a = hash(k + 11) * 6.3; g.globalAlpha = 0.7 * Math.max(0, 1 - d * 1.6); g.fillStyle = "#d8cdb8"; g.beginPath(); g.arc(p0[0] + Math.cos(a) * r, Yh(p0[1] + Math.sin(a) * r * 0.6 - 40 * d), 6 + 8 * hash(k), 0, 7); g.fill(); } g.restore(); } }
          // rope from the harness up to the anchor at the top
          if (t < TOPT + 0.4) { g.save(); g.strokeStyle = "rgba(235,110,80,0.85)"; g.lineWidth = 4; g.beginPath(); g.moveTo(P.hip[0], Yh(P.hip[1] + 6)); g.lineTo(XS + 20, Yh(SUMH - 12)); g.stroke(); g.restore(); }
          // flag on the summit
          if (t > 15.9) { const f = sstep(prog(t, 15.9, 0.4)); g.save(); g.strokeStyle = "#e8e2cf"; g.lineWidth = 5; g.beginPath(); g.moveTo(XS + 110, Yh(SUMH)); g.lineTo(XS + 110, Yh(SUMH + 190 * f)); g.stroke(); g.fillStyle = GOLD; g.shadowColor = GOLD; g.shadowBlur = 16; g.beginPath(); g.moveTo(XS + 110, Yh(SUMH + 190 * f)); for (let k = 0; k <= 8; k++) g.lineTo(XS + 110 + k * 11 * f, Yh(SUMH + 190 * f - 4 - 6 * Math.sin(t * 7 + k * 0.8))); for (let k = 8; k >= 0; k--) g.lineTo(XS + 110 + k * 11 * f, Yh(SUMH + 190 * f - 60 - 6 * Math.sin(t * 7 + k * 0.8))); g.closePath(); g.fill(); g.restore(); }
          climber(P, "#fff6dc", "rgba(255,201,74,0.6)");
        });
        return P;
      };

      // ---------------- top: the OVERTHINKER at the foot of the wall ----------------
      const OX = 720;
      const overthinker = (t) => {
        const night = eio(prog(t, 15.4, 1.6)), sit = sstep(prog(t, 10.6, 1.0));
        panel(TOPY, FLOOR_TOP, 0, () => {
          sky(0, t, night); rock(0, {});
          // his rope, still coiled
          g.save(); g.strokeStyle = "rgba(235,110,80,0.85)"; g.lineWidth = 4; for (let k = 0; k < 4; k++) { g.beginPath(); g.ellipse(880, Yh(14 + k * 7), 46 - k * 3, 12, 0, 0, 7); g.stroke(); } g.restore();
          const hipH = lerp(HIP0 - 4, 30, sit);
          const P = { hip: [OX, hipH], feet: [[OX - 22 + 4 * sit, 0], [OX + 22 - 4 * sit, 0]], hd: [0, 0], kneesUp: sit > 0.5, hands: [[OX + 40, hipH + 6], [OX - 40, hipH + 6]] };
          const look = sstep(prog(t, 0.3, 0.6)) * (1 - sstep(prog(t, 4.8, 0.4))) + sstep(prog(t, 12.6, 0.6));
          const reach = sstep(prog(t, 2.6, 0.6)) * (1 - sstep(prog(t, 3.9, 0.5)));
          P.hands[0] = mixP(P.hands[0], [OX + 64 + (reach > 0.95 ? 3 * Math.sin(t * 30) : 0), 292], reach);
          const map = sstep(prog(t, 5.0, 0.5)) * (1 - sstep(prog(t, 9.4, 0.5)));
          P.hands[0] = mixP(P.hands[0], [OX + 128, 200], map); P.hands[1] = mixP(P.hands[1], [OX + 56, 196], map);
          P.hands = [mixP(P.hands[0], [OX + 34, 118], sit), mixP(P.hands[1], [OX - 34, 118], sit)];
          const shake = t > 7.6 && t < 8.6 ? 9 * Math.sin((t - 7.6) * 22) : 0;
          P.hd = [16 * map + shake, 9 * Math.min(1, look) - 6 * map];
          if (map > 0.05) { g.save(); g.globalAlpha = map; g.fillStyle = "#e9e2c8"; g.translate(48, 0); g.fillRect(OX + 4, Yh(232), 78, 58); g.strokeStyle = "#8a6a4a"; g.lineWidth = 3; g.beginPath(); g.moveTo(OX + 14, Yh(185)); g.bezierCurveTo(OX + 30, Yh(230), OX + 50, Yh(190), OX + 70, Yh(225)); g.stroke(); g.strokeStyle = RED; g.beginPath(); g.moveTo(OX + 62, Yh(218)); g.lineTo(OX + 76, Yh(204)); g.moveTo(OX + 76, Yh(218)); g.lineTo(OX + 62, Yh(204)); g.stroke(); g.restore(); }
          climber(P, "#ffffff", "rgba(255,255,255,0.5)");
        });
      };

      // ---------------- his excuses, in speech bubbles ----------------
      const EXCUSES = [[0.9, "IT'S TOO HIGH."], [3.0, "I CAN'T REACH IT."], [5.5, "WHAT IF I FALL?"], [7.7, "I NEED A BETTER PLAN."], [11.7, "MAYBE TOMORROW."], [13.9, "HE'S JUST LUCKY."]];
      const bubble = (t) => {
        const sit = sstep(prog(t, 10.6, 1.0)), headH = lerp(241, 158, sit), hx = OX * PS, hy = FLOOR_TOP - PS * headH;
        for (const [t0, s] of EXCUSES) {
          const d = t - t0; if (d < 0 || d > 1.6) continue;
          const k = d < 0.18 ? bko(d / 0.18) : 1, a = 1 - prog(d, 1.35, 0.25);
          g.save(); g.globalAlpha = a; g.font = "800 28px " + FONT; g.letterSpacing = "1px";
          const w = g.measureText(s).width + 36, h = 56, cx = clamp(hx + 20, w / 2 + 30, 1050 - w / 2), cy = hy - 92;
          g.translate(hx, hy - 40); g.scale(k, k); g.translate(-hx, -(hy - 40));
          g.fillStyle = "#ffffff"; g.shadowColor = "rgba(255,255,255,0.5)"; g.shadowBlur = 14;
          g.beginPath(); g.roundRect(cx - w / 2, cy - h / 2, w, h, 18); g.fill();
          g.beginPath(); g.moveTo(hx - 6, cy + h / 2 - 2); g.lineTo(hx + 22, cy + h / 2 - 2); g.lineTo(hx + 2, hy - 46); g.closePath(); g.fill();
          g.shadowBlur = 0; g.fillStyle = "#0b0d12"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s, cx, cy + 1);
          g.restore();
        }
      };

      // ---------------- one frame ----------------
      const scene = (t) => {
        T_ = t;
        overthinker(t);
        const P = doer(t);
        bubble(t);
        const la = 1 - prog(t, 19.6, 0.3), lb = la * (1 - eio(prog(t, 16.4, 0.4)));
        const lapse = t > L0 && t < L1, hm = Math.round(clamp((P.hip[1] - HIP0) / (SUMH - HIP0 + 10), 0, 1) * 30);
        txt("HEIGHT  0 M", 40, TOPY + 44, 30, RED, { al: "left", ls: 3, a: lb });
        txt("HEIGHT  " + hm + " M", 40, BOTY + 44, 30, "#e4e6ea", { al: "left", ls: 3, a: lb });
        txt("FALLS  " + falls(t), 40, BOTY + 88, 30, "#e4e6ea", { al: "left", ls: 3, a: lb });
        if (t > TOPT + 0.3) txt("SUMMIT  1", 40, BOTY + 132, 30, GOLD, { al: "left", ls: 3, a: lb * eo(prog(t, TOPT + 0.3, 0.3)), glow: 12 });
        if (lapse) { txt("TIME-LAPSE ▸▸", 1040, TOPY + 44, 18, GREY, { al: "right", ls: 3, a: 0.8 }); txt("TIME-LAPSE ▸▸", 1040, BOTY + 44, 18, GREY, { al: "right", ls: 3, a: 0.8 }); }
        g.save(); g.globalAlpha = la; g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(140, 1130, 800, 2); g.restore();
        txt("OVERTHINKER", MID, 1106, 22, "#d9dbe0", { ls: 6, a: la }); txt("DOER", MID, 1156, 22, "#d9dbe0", { ls: 6, a: la });
        if (t > 16.9 && t < 19.6) txt(tw("HE PLANNED.", 16.9), MID, 400, 36, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        if (t > 17.7 && t < 19.6) txt(tw("HE FELL 3 TIMES.", 17.7), MID, 1240, 36, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        const lesson = (s, t0, y, col, size) => txt(s, MID, y, size || 30, col || "#ffffff", { a: eo(prog(t, t0, 0.4)), ls: 2, glow: col ? 12 : 0, box: "rgba(0,0,0,0.8)" });
        if (t > 19.8) { lesson("FALL = WIN.", 19.8, 1086, null, 56); lesson("YOU ONLY HAVE TO STAND UP.", 20.2, 1166, GOLD, 40); }
      };

      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        scene(t);
        drawLogo(g, 1, MID, 1000, 0.7, 0.5); // QUICK WHY watermark, centred
        txt("WHICH ONE ARE YOU?", MID, 300, 46, "#ffffff", { ls: 5 });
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
