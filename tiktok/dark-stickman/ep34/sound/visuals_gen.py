"""Dark Stickman 34 "Perfectionist vs Action Taker", 24 s (revised).
"ONE WANTS IT PERFECT. / ONE JUST STARTS." Two easels on one table. The PERFECTIONIST stays at the very beginning
of his one canvas: a pencil plan, a few strokes, hand on chin ("NOT YET."), measures with his thumb ("ALMOST..."),
wipes it out ("NOT RIGHT.", "START OVER."), scratches his head - and at the end is still "STILL PLANNING...".
The ACTION TAKER (gold) paints a try every second; failed tries go on the pile ("NEXT!"), and every 3-4 tries he
masters a new motif (sunset, night lake, green hills, northern lights) that flies up into a gold gallery ("GOT IT!").
"15 TRIES. / 4 MASTERED." He starts #16. End: "DONE IS BETTER / THAN PERFECT." Text sits low, right above the wall.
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
      const ik2 = (a, b, r1, r2, f, bend) => {
        const vx = b[0] - a[0], vy = b[1] - a[1], d = clamp(Math.hypot(vx, vy), 1, r1 + r2 - 0.5), phi = Math.atan2(f * vx, vy);
        const al = Math.acos(clamp((r1 * r1 + d * d - r2 * r2) / (2 * r1 * d), -1, 1)), A1 = phi + bend * al;
        const e = [a[0] + f * Math.sin(A1) * r1, a[1] + Math.cos(A1) * r1], A2 = Math.atan2(f * (b[0] - e[0]), b[1] - e[1]);
        return [A1, A2 - A1];
      };
      const armTo = (P, h, bend) => { const s = P.s, f = P.f, lean = P.lean, sho = [P.x + f * Math.sin(lean) * LEN.to * s, P.hipY - Math.cos(lean) * LEN.to * s]; const a = ik2(sho, h, LEN.ua * s, LEN.fa * s, f, bend); a[0] -= lean; return a; };
      const mixP = (A, B, k) => {
        if (k <= 0) return A; if (k >= 1) return B;
        const o = { f: k < 0.5 ? A.f : B.f };
        for (const key of ["x", "hipY", "s", "lean", "neck"]) o[key] = A[key] + (B[key] - A[key]) * k;
        for (const key of ["lL", "lR", "aL", "aR"]) o[key] = [A[key][0] + (B[key][0] - A[key][0]) * k, A[key][1] + (B[key][1] - A[key][1]) * k];
        return o;
      };
      const lerpC = (a, b, k) => "rgb(" + Math.round(a[0] + (b[0] - a[0]) * k) + "," + Math.round(a[1] + (b[1] - a[1]) * k) + "," + Math.round(a[2] + (b[2] - a[2]) * k) + ")";

      // ---------------- the studio ----------------
      const SC = 1.15, FLR = 1760, TT = 1590;                 // figure scale, floor, table top
      const LEGH = (LEN.th + LEN.sh) * SC + 9 * SC;
      const CW = 200, CH = 150, CY = 1440;                     // canvas size, canvas centre height
      const CXP = 430, CXA = 650;                              // perfectionist's canvas, action taker's canvas
      const XP = 225, XA = 855;                                // where they stand (heads stay clear of the canvases)
      const PILE = [540, 1700];
      const ZS = 1.3, ZG = 1790;                              // zoom of the whole set, where its floor sits on screen
      const toS = (x, y) => [540 + (x - 540) * ZS, ZG + (y - FLR) * ZS];

      // a painting; q = skill (0 crude .. 1 beautiful), r = how much of it is painted (top down), m = motif
      const painting = (cx, cy, w, h, q, r, seed, rot, m) => {
        m = m || 0;
        g.save(); g.translate(cx, cy); if (rot) g.rotate(rot);
        const x0 = -w / 2, y0 = -h / 2, u = h / 150;
        g.fillStyle = "#3a2a1c"; g.fillRect(x0 - 7 * u, y0 - 7 * u, w + 14 * u, h + 14 * u);          // frame
        g.fillStyle = "#f1ede4"; g.fillRect(x0, y0, w, h);                                       // blank canvas
        if (r > 0) {
          g.save(); g.beginPath(); g.rect(x0, y0, w, h * r); g.clip();
          const j = (1 - q) * 9 * u, J = (k) => (hash(seed * 31 + k) - 0.5) * 2 * j;
          const ridge = (col, base, amp, ph, hz) => { g.fillStyle = col; g.beginPath(); g.moveTo(x0, hz + 2); for (let k = 0; k <= 10; k++) { const x = x0 + k / 10 * w, y = base - amp * (0.5 + 0.5 * Math.sin(k * 1.3 + ph + seed)) + J(10 + k) * 1.5; g.lineTo(x, y); } g.lineTo(x0 + w, hz + 2); g.closePath(); g.fill(); };
          const stars = (n, yMax) => { for (let k = 0; k < n; k++) { g.fillStyle = "rgba(255,255,240," + (0.5 + 0.5 * hash(k * 13 + seed)) + ")"; g.beginPath(); g.arc(x0 + hash(k * 7 + 1) * w, y0 + hash(k * 11 + 3) * (yMax - y0), (1 + hash(k * 5) * 1.6) * u, 0, 7); g.fill(); } };
          let stray = "rgba(40,80,200,0.6)";
          if (m === 0) {           // sunset over the lake
            const hz = y0 + h * 0.62;
            const sky = g.createLinearGradient(0, y0, 0, hz);
            sky.addColorStop(0, lerpC([58, 111, 216], [38, 30, 86], q)); sky.addColorStop(0.55, lerpC([70, 130, 225], [176, 70, 140], q)); sky.addColorStop(1, lerpC([110, 170, 240], [255, 150, 80], q));
            g.fillStyle = sky; g.fillRect(x0 + J(1), y0 + J(2), w - Math.abs(J(3)), hz - y0);
            const sx = (hash(seed) - 0.5) * w * 0.5 * (1 - q), sy = y0 + h * (0.25 + 0.37 * q), sr = h * (0.11 + 0.03 * q);
            if (q > 0.45) { const gl = g.createRadialGradient(sx, sy, 2, sx, sy, sr * 3.2); gl.addColorStop(0, "rgba(255,220,140," + (q - 0.4) + ")"); gl.addColorStop(1, "rgba(255,170,90,0)"); g.fillStyle = gl; g.fillRect(x0, y0, w, h); }
            g.fillStyle = lerpC([255, 225, 60], [255, 214, 130], q); g.beginPath(); g.arc(sx + J(4), sy + J(5), sr, 0, 7); g.fill();
            if (q < 0.4) { g.strokeStyle = "#ffd23a"; g.lineWidth = 3 * u; for (let k = 0; k < 7; k++) { const a = k / 7 * 6.28 + seed; g.beginPath(); g.moveTo(sx + Math.cos(a) * sr * 1.3, sy + Math.sin(a) * sr * 1.3); g.lineTo(sx + Math.cos(a) * sr * 2, sy + Math.sin(a) * sr * 2); g.stroke(); } }
            if (q < 0.5) { g.fillStyle = "#7a5230"; g.beginPath(); g.moveTo(x0 + w * 0.1 + J(20), hz); g.lineTo(x0 + w * 0.35 + J(21), y0 + h * 0.3 + J(22)); g.lineTo(x0 + w * 0.6 + J(23), hz); g.closePath(); g.fill(); }
            ridge(lerpC([110, 80, 50], [92, 45, 110], q), hz - 6 * u, h * 0.14 * (0.4 + q), 0.4, hz);
            ridge(lerpC([90, 64, 40], [56, 30, 78], q), hz, h * 0.09 * (0.5 + q), 2.1, hz);
            const wa = g.createLinearGradient(0, hz, 0, y0 + h); wa.addColorStop(0, lerpC([60, 110, 200], [70, 40, 100], q)); wa.addColorStop(1, lerpC([40, 80, 170], [20, 16, 44], q));
            g.fillStyle = wa; g.fillRect(x0, hz, w, y0 + h - hz);
            if (q > 0.35) { g.strokeStyle = "rgba(255,190,110," + (q - 0.3) + ")"; g.lineWidth = 2 * u; for (let k = 0; k < 6; k++) { const yy = hz + (6 + k * 9) * u, hw = (18 - k * 2) * q * u; g.beginPath(); g.moveTo(sx - hw, yy); g.lineTo(sx + hw, yy); g.stroke(); } }
          } else if (m === 1) {    // moon over a night lake
            const hz = y0 + h * 0.6;
            const sky = g.createLinearGradient(0, y0, 0, hz); sky.addColorStop(0, lerpC([30, 50, 150], [8, 12, 34], q)); sky.addColorStop(1, lerpC([40, 70, 170], [40, 52, 110], q));
            g.fillStyle = sky; g.fillRect(x0 + J(1), y0 + J(2), w - Math.abs(J(3)), hz - y0);
            if (q > 0.25) stars(Math.round(16 * q), hz - 14 * u);
            const mx = x0 + w * (0.68 - 0.25 * (1 - q) * hash(seed)), my = y0 + h * 0.24, mr = h * (0.08 + 0.02 * q);
            if (q > 0.4) { const gl = g.createRadialGradient(mx, my, 2, mx, my, mr * 3.5); gl.addColorStop(0, "rgba(230,235,255," + (q - 0.35) * 0.8 + ")"); gl.addColorStop(1, "rgba(200,210,255,0)"); g.fillStyle = gl; g.fillRect(x0, y0, w, h); }
            g.fillStyle = lerpC([255, 230, 40], [240, 240, 222], q); g.beginPath(); g.arc(mx + J(4), my + J(5), mr, 0, 7); g.fill();
            if (q > 0.6) { g.fillStyle = lerpC([40, 70, 170], [12, 18, 48], q); g.beginPath(); g.arc(mx + mr * 0.45, my - mr * 0.25, mr * 0.85, 0, 7); g.fill(); }
            ridge(lerpC([20, 30, 60], [22, 26, 52], q), hz - 4 * u, h * 0.18 * (0.5 + q), 1.2, hz);
            ridge(lerpC([10, 20, 40], [12, 14, 30], q), hz, h * 0.1 * (0.5 + q), 3.3, hz);
            const wa = g.createLinearGradient(0, hz, 0, y0 + h); wa.addColorStop(0, lerpC([40, 90, 200], [26, 36, 82], q)); wa.addColorStop(1, lerpC([20, 50, 160], [6, 8, 22], q));
            g.fillStyle = wa; g.fillRect(x0, hz, w, y0 + h - hz);
            if (q > 0.3) { g.strokeStyle = "rgba(235,238,255," + (q - 0.2) + ")"; g.lineWidth = 2 * u; for (let k = 0; k < 7; k++) { const yy = hz + (5 + k * 8) * u, hw = (14 - k * 1.5) * q * u * (0.7 + 0.6 * hash(k + 9)); g.beginPath(); g.moveTo(mx - hw, yy); g.lineTo(mx + hw, yy); g.stroke(); } }
            stray = "rgba(255,230,40,0.55)";
          } else if (m === 2) {    // green hills, a tree, a summer day
            const hz = y0 + h * 0.58;
            const sky = g.createLinearGradient(0, y0, 0, hz); sky.addColorStop(0, lerpC([70, 150, 255], [92, 160, 235], q)); sky.addColorStop(1, lerpC([90, 170, 255], [255, 228, 190], q));
            g.fillStyle = sky; g.fillRect(x0 + J(1), y0 + J(2), w - Math.abs(J(3)), hz - y0 + 20 * u);
            const sx = x0 + w * (0.8 - 0.1 * (1 - q)), sy = y0 + h * 0.2, sr = h * 0.08;
            if (q > 0.4) { const gl = g.createRadialGradient(sx, sy, 2, sx, sy, sr * 4); gl.addColorStop(0, "rgba(255,245,200," + (q - 0.3) + ")"); gl.addColorStop(1, "rgba(255,240,200,0)"); g.fillStyle = gl; g.fillRect(x0, y0, w, h); }
            g.fillStyle = lerpC([255, 220, 0], [255, 246, 214], q); g.beginPath(); g.arc(sx + J(4), sy + J(5), sr, 0, 7); g.fill();
            if (q > 0.5) { g.fillStyle = "rgba(255,255,255," + (q - 0.3) + ")"; for (const [cx2, cy2] of [[0.25, 0.18], [0.5, 0.28]]) { g.beginPath(); g.ellipse(x0 + w * cx2, y0 + h * cy2, 18 * u, 6 * u, 0, 0, 7); g.ellipse(x0 + w * cx2 + 9 * u, y0 + h * cy2 - 4 * u, 10 * u, 6 * u, 0, 0, 7); g.fill(); } }
            g.fillStyle = lerpC([60, 190, 40], [120, 170, 90], q); g.beginPath(); g.ellipse(x0 + w * 0.75 + J(6), hz + 18 * u, w * 0.55, h * 0.24, 0, Math.PI, 0); g.fill();
            g.fillStyle = lerpC([40, 170, 30], [64, 128, 62], q); g.beginPath(); g.ellipse(x0 + w * 0.2 + J(7), hz + 30 * u, w * 0.6, h * 0.26, 0, Math.PI, 0); g.fill();
            g.fillStyle = lerpC([40, 170, 30], [44, 98, 48], q); g.fillRect(x0, hz + 28 * u, w, y0 + h - hz);
            const tx = x0 + w * 0.3 + J(8), ty = hz + 6 * u;
            g.fillStyle = lerpC([140, 80, 30], [86, 58, 40], q); g.fillRect(tx - 4 * u, ty - 26 * u, 8 * u, 32 * u);
            if (q < 0.5) { g.fillStyle = "#2fbf2f"; g.beginPath(); g.arc(tx, ty - 40 * u, 20 * u, 0, 7); g.fill(); }
            else { for (const [dx, dy, rr, c] of [[-12, -34, 15, [36, 96, 44]], [12, -36, 15, [36, 96, 44]], [0, -50, 17, [52, 120, 56]], [-4, -40, 13, [70, 140, 70]]]) { g.fillStyle = lerpC(c, c, 1); g.beginPath(); g.arc(tx + dx * u, ty + dy * u, rr * u, 0, 7); g.fill(); } }
            if (q > 0.6) { for (let k = 0; k < 12; k++) { g.fillStyle = k % 2 ? "#ffd84a" : "#ff6f8a"; g.beginPath(); g.arc(x0 + hash(k * 3 + 2) * w, y0 + h * (0.82 + 0.15 * hash(k * 5 + 1)), 2.2 * u, 0, 7); g.fill(); } }
            stray = "rgba(30,160,30,0.6)";
          } else {                 // northern lights over snowy peaks
            const hz = y0 + h * 0.66;
            const sky = g.createLinearGradient(0, y0, 0, hz); sky.addColorStop(0, lerpC([20, 30, 90], [6, 10, 26], q)); sky.addColorStop(1, lerpC([30, 50, 120], [16, 40, 64], q));
            g.fillStyle = sky; g.fillRect(x0 + J(1), y0 + J(2), w - Math.abs(J(3)), hz - y0);
            if (q > 0.25) stars(Math.round(18 * q), hz - 10 * u);
            g.save(); g.lineCap = "round";
            for (let k = 0; k < 3; k++) {
              g.strokeStyle = q < 0.5 ? "rgba(60,230,90,0.9)" : "rgba(" + (80 + k * 40) + ",255," + (160 + k * 30) + "," + (0.25 + 0.15 * q) + ")";
              g.lineWidth = (q < 0.5 ? 7 : 14 - k * 3) * u; if (q >= 0.5) { g.shadowColor = "rgba(90,255,170,0.9)"; g.shadowBlur = 16 * u * q; }
              const yb = y0 + h * (0.22 + k * 0.1);
              g.beginPath(); g.moveTo(x0 - 5, yb + J(30 + k)); g.bezierCurveTo(x0 + w * 0.3, yb - 26 * u + J(31), x0 + w * 0.6, yb + 24 * u, x0 + w + 5, yb - 10 * u + J(32 + k)); g.stroke();
            }
            g.restore();
            const peak = (px, pw, ph2) => { g.fillStyle = lerpC([170, 170, 190], [38, 48, 78], q); g.beginPath(); g.moveTo(px - pw, hz + 2); g.lineTo(px + J(40), hz - ph2); g.lineTo(px + pw, hz + 2); g.closePath(); g.fill();
              g.fillStyle = lerpC([255, 255, 255], [236, 242, 255], q); g.beginPath(); g.moveTo(px - pw * 0.32, hz - ph2 * 0.68); g.lineTo(px + J(40), hz - ph2); g.lineTo(px + pw * 0.32, hz - ph2 * 0.68); if (q > 0.5) { g.lineTo(px + pw * 0.12, hz - ph2 * 0.6); g.lineTo(px, hz - ph2 * 0.72); g.lineTo(px - pw * 0.15, hz - ph2 * 0.6); } g.closePath(); g.fill(); };
            peak(x0 + w * 0.3, w * 0.32, h * 0.36); peak(x0 + w * 0.72, w * 0.36, h * 0.3);
            const sn = g.createLinearGradient(0, hz, 0, y0 + h); sn.addColorStop(0, lerpC([230, 235, 245], [150, 170, 200], q)); sn.addColorStop(1, lerpC([230, 235, 245], [60, 72, 100], q));
            g.fillStyle = sn; g.fillRect(x0, hz, w, y0 + h - hz);
            stray = "rgba(60,220,90,0.6)";
          }
          // crude stray strokes, fewer as he gets better
          g.strokeStyle = stray; g.lineWidth = 4 * u; for (let k = 0; k < Math.round((1 - q) * 6); k++) { const a = x0 + hash(seed + k * 7) * w, b = y0 + hash(seed + k * 9) * h; g.beginPath(); g.moveTo(a, b); g.lineTo(a + 30 * u * (hash(k + seed) - 0.5), b + 20 * u); g.stroke(); }
          g.restore();
          if (r < 1) { g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(x0, y0 + h * r - 2, w, 3); }
        }
        g.restore();
      };
      // the perfectionist's careful pencil plan on his canvas
      const sketch = (cx, cy, w, h, a) => {
        g.save(); g.globalAlpha = a; g.translate(cx, cy); const x0 = -w / 2, y0 = -h / 2;
        g.strokeStyle = "rgba(70,72,80,0.55)"; g.lineWidth = 1.2;
        for (let k = 1; k < 4; k++) { g.beginPath(); g.moveTo(x0 + w * k / 4, y0); g.lineTo(x0 + w * k / 4, y0 + h); g.moveTo(x0, y0 + h * k / 4); g.lineTo(x0 + w, y0 + h * k / 4); g.stroke(); }
        g.strokeStyle = "rgba(50,52,60,0.8)"; g.lineWidth = 1.6;
        g.beginPath(); g.moveTo(x0, y0 + h * 0.62); g.lineTo(x0 + w, y0 + h * 0.62); g.stroke();
        g.beginPath(); g.arc(0, y0 + h * 0.6, h * 0.14, Math.PI, 0); g.stroke();
        g.beginPath(); g.moveTo(x0, y0 + h * 0.6); g.lineTo(x0 + w * 0.3, y0 + h * 0.42); g.lineTo(x0 + w * 0.5, y0 + h * 0.56); g.lineTo(x0 + w * 0.75, y0 + h * 0.4); g.lineTo(x0 + w, y0 + h * 0.58); g.stroke();
        g.font = "700 10px " + FONT; g.fillStyle = "rgba(50,52,60,0.8)"; g.fillText("v7", x0 + w - 22, y0 + h - 8);
        g.restore();
      };
      const easel = (cx) => {
        g.save(); g.strokeStyle = "#6b4a2c"; g.lineWidth = 6; g.lineCap = "round";
        g.beginPath(); g.moveTo(cx, CY - CH / 2 - 20); g.lineTo(cx, TT); g.moveTo(cx - 40, TT); g.lineTo(cx - 10, CY + CH / 2); g.moveTo(cx + 40, TT); g.lineTo(cx + 10, CY + CH / 2); g.stroke();
        g.restore();
      };
      const studio = () => {
        g.save();
        for (const lx of [300, 780]) {
          const cone = g.createLinearGradient(0, 300, 0, ZG); cone.addColorStop(0, "rgba(255,240,215,0.16)"); cone.addColorStop(1, "rgba(255,240,215,0.03)");
          g.fillStyle = cone; g.beginPath(); g.moveTo(lx - 40, 312); g.lineTo(lx + 40, 312); g.lineTo(lx + 420, ZG); g.lineTo(lx - 420, ZG); g.closePath(); g.fill();
          g.fillStyle = "#2a2c31"; g.fillRect(lx - 3, 240, 6, 60); g.fillStyle = "#3a3d44"; g.beginPath(); g.moveTo(lx - 60, 314); g.quadraticCurveTo(lx, 262, lx + 60, 314); g.closePath(); g.fill();
          g.shadowColor = "#fff4dc"; g.shadowBlur = 30; g.fillStyle = "#fff4dc"; g.beginPath(); g.ellipse(lx, 314, 40, 8, 0, 0, 7); g.fill(); g.shadowBlur = 0;
        }
        const fl = g.createLinearGradient(0, ZG, 0, 1920); fl.addColorStop(0, "#16171b"); fl.addColorStop(1, "#060607"); g.fillStyle = fl; g.fillRect(0, ZG, 1080, 1920 - ZG);
        g.restore();
      };
      const table = () => {
        g.save(); g.fillStyle = "#121317"; g.fillRect(290, TT, 500, FLR - TT);
        g.fillStyle = "#2b2d33"; g.fillRect(280, TT - 6, 520, 12); g.fillStyle = "rgba(255,59,59,0.7)"; g.fillRect(280, TT + 6, 520, 3);
        g.strokeStyle = "rgba(255,255,255,0.06)"; g.lineWidth = 2; g.strokeRect(310, TT + 30, 220, FLR - TT - 50); g.strokeRect(550, TT + 30, 220, FLR - TT - 50);
        const pots = [["#3a6fd8", 300], ["#ff9a52", 320], ["#b84f8f", 340], ["#ffd23a", 760], ["#2fbf2f", 780]];
        for (const [c, x] of pots) { g.fillStyle = "#d9dce2"; g.fillRect(x - 8, TT - 22, 16, 16); g.fillStyle = c; g.fillRect(x - 7, TT - 22, 14, 5); }
        g.restore();
      };

      // ---------------- ACTION TAKER: a new try every ~1 s; every 3-4 tries he masters a new motif ----------------
      const N0 = 0.4, NP = 1.08, PAINT = 0.72, EXTRA = 0.5, FL = 0.8, N16 = 20.95;
      const MS = [4, 8, 12, 15];                                // the tries he gets right -> the gallery
      const grp = (n) => n <= 4 ? [0, n - 1, 4] : n <= 8 ? [1, n - 5, 4] : n <= 12 ? [2, n - 9, 4] : n <= 15 ? [3, n - 13, 3] : [1, 0, 1];
      const motifOf = (n) => grp(n)[0];
      const qOf = (n) => { if (n >= 16) return 1; const [m, i, len] = grp(n); const qs = len === 4 ? [0.06, 0.38, 0.68, 1] : [0.14, 0.58, 1]; return qs[i] === 1 ? 1 : Math.min(0.95, qs[i] + 0.04 * m); };
      const ST = [0, N0]; for (let n = 1; n <= 15; n++) ST.push(ST[n] + NP + (MS.includes(n) ? EXTRA : 0));   // ST[n] = start of try n
      const tossOf = (n) => ST[n] + PAINT + 0.02;               // when try n leaves the easel
      const landOf = (i) => tossOf(MS[i]) + FL;                  // when masterpiece i lands in the gallery
      const atNum = (t) => { if (t >= N16 - 0.35) return 16; let n = 1; while (n < 15 && t >= ST[n + 1]) n++; return n; };
      const FAILED = []; for (let n = 1; n <= 15; n++) if (!MS.includes(n)) FAILED.push(n);
      const pileSlot = (n) => { const i = FAILED.indexOf(n); return [PILE[0] + (hash(n * 3) - 0.5) * 70, PILE[1] - Math.min(i, 8) * 3, (hash(n * 7) - 0.5) * 0.5]; };
      const flight = (n, t, from) => {
        const t0 = tossOf(n), u = clamp((t - t0) / 0.36, 0, 1), to = pileSlot(n);
        return { x: from[0] + (to[0] - from[0]) * u, y: from[1] + (to[1] - from[1]) * u - 160 * Math.sin(Math.PI * u), rot: to[2] * u + 0.6 * Math.sin(Math.PI * u) * (n % 2 ? 1 : -1), s: 1 - 0.25 * u, u };
      };
      const GX = [270, 450, 630, 810], GY = 790, GW = 150, GH = 112;   // the gallery wall (screen space)
      const atPose = (t) => {
        const base = { x: XA, hipY: FLR - LEGH, f: -1, s: SC, lean: 0.3, neck: -0.1, lL: [-0.3, -0.02], lR: [0.25, -0.25] };
        const n = atNum(t), ts = n <= 15 ? ST[n] : N16, u = t - ts;
        let tgt;
        if (t < N0) tgt = [CXA + 95, CY + 20];
        else if (n >= 16) tgt = [CXA + 82 + 14 * Math.sin(t * 17), CY - CH / 2 + CH * clamp((t - N16) / 1.6, 0, 1) + 10 * Math.sin(t * 29)];
        else if (u < PAINT) tgt = [CXA + 82 + 16 * Math.sin(t * 19), CY - CH / 2 + CH * clamp(u / PAINT, 0, 1) + 10 * Math.sin(t * 31)];
        else if (!MS.includes(n)) { const k = clamp((u - PAINT) / 0.36, 0, 1); tgt = [CXA + 95 - 140 * Math.sin(Math.PI * k), CY + 30 + 140 * Math.sin(Math.PI * k)]; }
        else tgt = [CXA + 95, CY + 20];
        const P = Object.assign({}, base);
        P.aR = armTo(P, tgt, 1); P.aL = armTo(P, [XA - 60, TT - 8], 1);
        if (n <= 15 && MS.includes(n) && u >= PAINT) {   // he got it: arm up, little hop, looks at it flying to the wall
          const c = u - PAINT, hop = Math.max(0, Math.sin(Math.PI * clamp(c / 0.35, 0, 1)));
          const cheer = Object.assign({}, base, { lean: -0.06, neck: -0.3, hipY: base.hipY - 16 * hop, lL: [-0.12, -0.25 * hop - 0.02], lR: [0.12, -0.25 * hop - 0.02], aR: [2.7, 0.15], aL: [0.9, 1.9] });
          if (n < 15) return mixP(P, cheer, sstep(c / 0.18) * (1 - sstep((c - 0.62) / 0.24)));
          // the last one: stays proud, points at his wall, then goes again
          const proud = Object.assign({}, base, { lean: -0.05, neck: -0.35, hipY: base.hipY, lL: [-0.1, -0.03], lR: [0.12, -0.04], aR: [2.55, 0.05], aL: [0.55, -1.3] });
          const mid = mixP(cheer, proud, sstep((c - 0.9) / 0.4));
          if (t < N16 - 0.45) return mixP(P, mid, sstep(c / 0.18));
          const back = Object.assign({}, base); back.aR = armTo(back, [CXA + 82, CY - CH / 2], 1); back.aL = P.aL;
          return mixP(mid, back, sstep((t - N16 + 0.45) / 0.4));
        }
        return P;
      };

      // ---------------- PERFECTIONIST: plans, thinks, a few strokes, wipes it, stays at the very beginning ----------------
      const PK = [[0, 0], [0.5, 0], [2.2, 0.05], [4.6, 0.05], [6.2, 0.08], [7.6, 0.08], [9.3, 0.11], [10.0, 0], [12.4, 0], [14.2, 0.05], [15.6, 0.05], [16.3, 0], [19.2, 0], [21.2, 0.035], [99, 0.035]];
      const pOf = (t) => { let i = 0; while (i < PK.length - 2 && t >= PK[i + 1][0]) i++; const [a, pa] = PK[i], [b, pb] = PK[i + 1]; return pa + (pb - pa) * clamp((t - a) / (b - a), 0, 1); };
      const PH = [[0, "paint"], [2.2, "chin"], [4.6, "paint"], [6.2, "measure"], [7.6, "paint"], [9.3, "wipe"], [10.0, "scratch"], [12.4, "paint"], [14.2, "measure"], [15.6, "wipe"], [16.3, "chin"], [19.2, "paint"], [21.2, "scratch"]];
      const phaseIdx = (t) => { let i = 0; while (i < PH.length - 1 && t >= PH[i + 1][0]) i++; return i; };
      const phase = (t) => PH[phaseIdx(t)][1];
      const pPoseOf = (name, t) => {
        const close = { x: XP, hipY: FLR - LEGH, f: 1, s: SC, lean: 0.3, neck: 0.05, lL: [-0.3, -0.02], lR: [0.28, -0.28] };
        const back = { x: XP - 25, hipY: FLR - LEGH, f: 1, s: SC, lean: -0.04, neck: 0.1, lL: [-0.06, -0.04], lR: [0.1, -0.06] };
        if (name === "paint") { const P = Object.assign({}, close), pt = pOf(t); P.aR = armTo(P, [CXP - 118 + 5 * Math.sin(t * 3), CY - CH / 2 + CH * Math.max(pt, 0.02) + 5 + 3 * Math.sin(t * 5)], 1); P.aL = armTo(P, [XP + 55, TT - 10], 1); return P; }
        if (name === "wipe") { const P = Object.assign({}, close); P.aR = armTo(P, [CXP - 112 + 14 * Math.sin(t * 22), CY - CH / 2 + 18 + 10 * Math.sin(t * 15)], 1); P.aL = armTo(P, [XP + 55, TT - 10], 1); return P; }
        if (name === "chin") return Object.assign({}, back, { neck: 0.1 + 0.05 * Math.sin(t * 2), aL: [0.8, 2.3 + 0.1 * Math.sin(t * 9)], aR: [0.1, 0.1] });
        if (name === "measure") return Object.assign({}, back, { neck: -0.05, aL: [0.1, 0.1], aR: [1.62, 0.0] });
        // scratching his head
        return Object.assign({}, back, { neck: 0.18, lean: -0.08, aL: [2.75, 1.9 + 0.25 * Math.sin(t * 14)], aR: [0.1, 0.1] });
      };
      const pPose = (t) => {
        const i = phaseIdx(t), cur = pPoseOf(PH[i][1], t);
        if (i === 0 || t - PH[i][0] >= 0.35) return cur;
        return mixP(pPoseOf(PH[i - 1][1], t), cur, sstep((t - PH[i][0]) / 0.35));
      };

      // ---------------- the film ----------------
      const scene = (t) => {
        g.fillStyle = "#050506"; g.fillRect(0, 0, 1080, 1920);
        const bg = g.createRadialGradient(540, 1100, 100, 540, 1100, 1000); bg.addColorStop(0, "rgba(70,60,48,0.45)"); bg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
        studio();
        // the gallery wall: four empty frames waiting to be earned
        for (let i = 0; i < 4; i++) {
          const L = landOf(i);
          if (t < L) { g.save(); g.strokeStyle = "rgba(255,255,255,0.16)"; g.lineWidth = 2; g.setLineDash([8, 8]); g.strokeRect(GX[i] - GW / 2 - 7, GY - GH / 2 - 7, GW + 14, GH + 14); g.restore(); txt("?", GX[i], GY, 40, "rgba(255,255,255,0.14)"); continue; }
          const k = 1 - sstep((t - L) / 0.6), sc = 1 + 0.12 * Math.sin(Math.PI * clamp((t - L) / 0.3, 0, 1));
          g.save(); g.translate(GX[i], GY); g.scale(sc, sc);
          g.shadowColor = GOLD; g.shadowBlur = 18 + 30 * k; g.strokeStyle = GOLD; g.lineWidth = 4; g.strokeRect(-GW / 2 - 10, -GH / 2 - 10, GW + 20, GH + 20); g.restore();
          g.save(); g.translate(GX[i], GY); g.scale(sc, sc); painting(0, 0, GW, GH, 1, 1, MS[i], 0, i); g.restore();
          if (k > 0) {   // arrival burst
            g.save(); g.globalAlpha = k; g.strokeStyle = GOLD; g.lineWidth = 3; g.shadowColor = GOLD; g.shadowBlur = 14;
            g.beginPath(); g.ellipse(GX[i], GY, (GW / 2 + 20) + 60 * (1 - k), (GH / 2 + 20) + 50 * (1 - k), 0, 0, 7); g.stroke();
            g.fillStyle = "#fff6d0"; for (let s = 0; s < 8; s++) { const a = s / 8 * 6.283 + i, d = 80 + 70 * (1 - k); g.beginPath(); g.arc(GX[i] + Math.cos(a) * d * 1.1, GY + Math.sin(a) * d * 0.8, 4 * k + 1, 0, 7); g.fill(); }
            g.restore();
          }
        }
        g.save(); g.translate(540, ZG); g.scale(ZS, ZS); g.translate(-540, -FLR);
        const nAt = atNum(t);
        easel(CXP); easel(CXA);
        const PP = pPose(t), AP = atPose(t);
        // perfectionist's canvas: the pencil plan and the first few strokes - again and again
        painting(CXP, CY, CW, CH, 1, pOf(t), 99, 0, 0);
        sketch(CXP, CY, CW, CH, 1);
        // action taker's canvas on the easel
        const blank = (a) => { if (a <= 0) return; g.save(); g.globalAlpha = a; painting(CXA, CY, CW, CH, 0, 0, 0, 0, 0); g.restore(); };
        if (t < N0) blank(1);
        else if (nAt <= 15) {
          const u = t - ST[nAt];
          if (u < PAINT + 0.02) painting(CXA, CY, CW, CH, qOf(nAt), clamp(u / PAINT, 0, 1), nAt, 0, motifOf(nAt));
          else if (nAt < 15) blank(sstep((t - tossOf(nAt) - 0.12) / 0.15));
          else blank(sstep((t - N16 + 0.6) / 0.2));
        } else if (t >= N16) painting(CXA, CY, CW, CH, 0.9, clamp((t - N16) / 1.6, 0, 1), 16, 0, 1);
        else blank(1);
        table();
        // the pile of tries that didn't work out
        for (const n of FAILED) { if (t >= tossOf(n) + 0.36) { const s = pileSlot(n); painting(s[0], s[1], CW * 0.75, CH * 0.75, qOf(n), 1, n, s[2], motifOf(n)); } }
        // the figures
        const A = fig(Object.assign({ col: "#eef0f4", glowCol: "rgba(255,255,255,0.45)" }, PP));
        const B = fig(Object.assign({ col: "#ffffff", glowCol: "rgba(255,201,74,0.8)" }, AP));
        const brush = (F, P, col) => { if (P.aR[0] > 2.0) return; g.save(); g.strokeStyle = "#c9a27a"; g.lineWidth = 5; g.lineCap = "round"; const h = F.hR, dx = P.f * 30; g.beginPath(); g.moveTo(h[0] - dx * 0.4, h[1] + 6); g.lineTo(h[0] + dx, h[1] - 8); g.stroke(); g.fillStyle = col; g.beginPath(); g.arc(h[0] + dx, h[1] - 8, 5, 0, 7); g.fill(); g.restore(); };
        const ph = phase(t);
        if (ph === "paint") brush(A, PP, "#b84f8f");
        if (ph === "wipe") { g.save(); g.fillStyle = "#e6e2d8"; g.fillRect(A.hR[0] + 4, A.hR[1] - 12, 30, 24); g.restore(); }
        brush(B, AP, "#ff9a52");
        // tries flying onto the pile
        for (const n of FAILED) {
          const t0 = tossOf(n); if (t < t0 || t >= t0 + 0.36) continue;
          const f = flight(n, t, [CXA, CY]);
          painting(f.x, f.y, CW * f.s, CH * f.s, qOf(n), 1, n, f.rot, motifOf(n));
        }
        // counters and names on the table front
        txt("#1", 335, TT + 58, 34, "#c9ccd3", { ls: 3 });
        const bump = nAt <= 15 ? sstep((t - ST[nAt]) / 0.12) : sstep((t - N16 + 0.35) / 0.12);
        txt("#" + nAt, 745, TT + 58, 34 + 6 * (1 - bump), GOLD, { ls: 3, glow: 10 });
        txt("PERFECTIONIST", 300, FLR + 34, 18, "#c9ccd3", { ls: 4 });
        txt("ACTION TAKER", 780, FLR + 34, 18, GOLD, { ls: 4, glow: 6 });
        g.restore();
        // masterpieces flying up onto the wall (screen space, in front of everything)
        for (let i = 0; i < 4; i++) {
          const t0 = tossOf(MS[i]), L = landOf(i); if (t < t0 || t >= L) continue;
          const u = sstep((t - t0) / FL), from = toS(CXA, CY), w0 = CW * ZS, h0 = CH * ZS;
          const x = from[0] + (GX[i] - from[0]) * u, y = from[1] + (GY - from[1]) * u - 140 * Math.sin(Math.PI * u), w = w0 + (GW - w0) * u, h = h0 + (GH - h0) * u;
          g.save(); g.shadowColor = GOLD; g.shadowBlur = 30; g.fillStyle = "rgba(255,201,74,0.25)"; g.fillRect(x - w / 2 - 12, y - h / 2 - 12, w + 24, h + 24); g.restore();
          painting(x, y, w, h, 1, 1, MS[i], 0.25 * Math.sin(Math.PI * u) * (i % 2 ? 1 : -1), i);
        }
        // voices
        const hp = toS(A.head[0], A.head[1]), ha = toS(B.head[0], B.head[1]);
        const bp = [hp[0] + 90, Math.min(hp[1], 1250) - 105], ba = [ha[0] - 80, Math.min(ha[1], 1250) - 105];
        bubble("NOT YET.", bp[0], bp[1], showFor(t, 2.5, 4.2));
        bubble("ALMOST...", bp[0], bp[1], showFor(t, 6.4, 7.7));
        bubble("NOT RIGHT.", bp[0], bp[1], showFor(t, 9.3, 10.6));
        bubble("HMM...", bp[0], bp[1], showFor(t, 11.0, 12.2));
        bubble("START OVER.", bp[0], bp[1], showFor(t, 15.7, 17.1));
        bubble("STILL PLANNING...", bp[0] + 30, bp[1], showFor(t, 21.5, 23.95));
        let gotIt = 0; for (let i = 0; i < 4; i++) gotIt += showFor(t, tossOf(MS[i]) + 0.05, tossOf(MS[i]) + (i === 3 ? 1.6 : 0.95));
        bubble("GOT IT!", ba[0], ba[1], gotIt);
        bubble("NEXT!", ba[0], ba[1], showFor(t, tossOf(1), tossOf(1) + 0.8) + showFor(t, tossOf(6), tossOf(6) + 0.8) + showFor(t, tossOf(10), tossOf(10) + 0.8) + showFor(t, 20.55, 21.5));
        // the lines, directly above the wall
        const LINES = [[0, 18.6, "ONE WANTS IT PERFECT.", "ONE JUST STARTS."], [18.6, 21.0, "15 TRIES.", "4 MASTERED."], [21.0, 25, "DONE IS BETTER", "THAN PERFECT."]];
        for (const [a, b, l1, l2] of LINES) {
          const al = (a === 0 ? 1 : sstep((t - a) / 0.3)) * (1 - sstep((t - b + 0.25) / 0.25));
          if (al <= 0) continue;
          txt(l1, 540, 585, a === 0 ? 48 : 56, WHITE, { ls: 6, a: al, glow: 6 });
          txt(l2, 540, 659, 62, GOLD, { ls: 8, a: al * (a === 21.0 ? sstep((t - 21.5) / 0.3) : a === 18.6 ? sstep((t - 19.0) / 0.3) : 1), glow: 12 });
        }
      };

      const bubble = (s, x, y, a, size) => {
        if (a <= 0) return; a = Math.min(a, 1); size = size || 22; const k = 0.7 + 0.3 * eo(clamp(a, 0, 1));
        g.save(); g.font = "800 " + size + "px " + FONT; g.letterSpacing = "2px"; const bw = g.measureText(s).width + size * 1.4; g.restore();
        x = clamp(x, bw / 2 + 16, 1080 - bw / 2 - 16);
        g.save(); g.globalAlpha = a; g.translate(x, y); g.scale(k, k); g.fillStyle = "#f4f5f7"; g.shadowColor = "rgba(255,255,255,0.4)"; g.shadowBlur = 10;
        g.beginPath(); g.roundRect(-bw / 2, -size * 1.15, bw, size * 2.3, size * 0.7); g.fill(); g.beginPath(); g.moveTo(-bw / 2 + 12, size * 1.05); g.lineTo(-bw / 2 + 26, size * 1.05); g.lineTo(-bw / 2 + 6, size * 1.9); g.closePath(); g.fill(); g.restore();
        g.save(); g.translate(x, y); g.scale(k, k); txt(s, 0, 0, size, "#0b0c10", { ls: 2, a }); g.restore();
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
