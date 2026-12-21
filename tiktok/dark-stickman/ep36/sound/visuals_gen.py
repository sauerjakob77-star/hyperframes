"""Dark Stickman 36 "Your Plan vs God's Plan" (stacked split: top / bottom), 24 s.
Both panels start the same: a figure walks over a rope bridge between two cliffs. TOP, YOUR PLAN: he crosses, opens
a small chest, holds up one coin ("JUST AS PLANNED.") and sits down beside it ("GOOD ENOUGH."). BOTTOM, GOD'S PLAN
(gold hero): mid-bridge the planks snap, he falls deep into a dark cave, lands, gets up ("WHY ME?!"), finds one
glowing coin - and when he lifts it, the light shows a cave full of gold, gems, chests and a crown; he climbs a pile
and cheers. "SAME BRIDGE. / DIFFERENT PLAN." -> "WHEN YOUR PLAN BREAKS, / HIS PLAN BEGINS." Text sits right above the
picture.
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
      const coin = (x, y, r, a) => { if (a <= 0) return; g.save(); g.globalAlpha = a; g.fillStyle = GOLD; g.shadowColor = GOLD; g.shadowBlur = 14; g.beginPath(); g.arc(x, y, r || 11, 0, 7); g.fill(); g.shadowBlur = 0; g.strokeStyle = "#9a6c12"; g.lineWidth = 2; g.beginPath(); g.arc(x, y, (r || 11) * 0.62, 0, 7); g.stroke(); g.restore(); };
      const bubble = (s, x, y, a, size) => {
        if (a <= 0) return; a = Math.min(a, 1); size = size || 22; const k = 0.7 + 0.3 * eo(clamp(a, 0, 1));
        g.save(); g.font = "800 " + size + "px " + FONT; g.letterSpacing = "2px"; const bw = g.measureText(s).width + size * 1.4; g.restore();
        x = clamp(x, bw / 2 + 16, 1080 - bw / 2 - 16);
        g.save(); g.globalAlpha = a; g.translate(x, y); g.scale(k, k); g.fillStyle = "#f4f5f7"; g.shadowColor = "rgba(255,255,255,0.4)"; g.shadowBlur = 10;
        g.beginPath(); g.roundRect(-bw / 2, -size * 1.15, bw, size * 2.3, size * 0.7); g.fill(); g.beginPath(); g.moveTo(-bw / 2 + 12, size * 1.05); g.lineTo(-bw / 2 + 26, size * 1.05); g.lineTo(-bw / 2 + 6, size * 1.9); g.closePath(); g.fill(); g.restore();
        g.save(); g.translate(x, y); g.scale(k, k); txt(s, 0, 0, size, "#0b0c10", { ls: 2, a }); g.restore();
      };

      const at = (t, t0, d) => clamp((t - t0) / (d || 0.3), 0, 1);

      // ---------------- two stacked panels ----------------
      const PS = 0.95, PH = 680, TOPY = 430, BOTY = 1170, CAM0 = 640, CAMC = 1860;
      const panel = (y0, cam, fn) => { g.save(); g.beginPath(); g.rect(0, y0, 1080, PH); g.clip(); g.translate(0, y0); g.scale(PS, PS); g.translate(0, -cam); fn(); g.restore(); };
      const toScr = (y0, cam, p) => [p[0] * PS, y0 + (p[1] - cam) * PS];

      // ---------------- the world: two cliffs, a rope bridge, a cave below ----------------
      const CL = 1100, BX0 = 255, BX1 = 815, SAG = 46, CAVE = 2400, SC = 0.9, LEGH = (LEN.th + LEN.sh + 9) * SC;
      const bridgeY = (x) => (x < BX0 || x > BX1) ? CL : CL + SAG * Math.sin(Math.PI * (x - BX0) / (BX1 - BX0));
      const WALL_L = [[0, CL], [BX0, CL], [236, 1300], [190, 1600], [128, 1900], [70, 2160], [0, 2200]];
      const WALL_R = [[BX1, CL], [1140, CL], [1140, 2200], [1085, 2160], [1010, 1900], [905, 1600], [838, 1300]];
      const poly = (P, col) => { g.beginPath(); g.moveTo(P[0][0], P[0][1]); for (const p of P) g.lineTo(p[0], p[1]); g.closePath(); g.fillStyle = col; g.fill(); };
      const world = () => {
        const bg = g.createLinearGradient(0, 600, 0, 2600); bg.addColorStop(0, "#0d0e12"); bg.addColorStop(0.35, "#060608"); bg.addColorStop(1, "#0a0907"); g.fillStyle = bg; g.fillRect(0, 500, 1140, 2200);
        // far cave rocks
        for (let i = 0; i < 12; i++) { const x = hash(i) * 1140, y = 1300 + hash(i + 9) * 900, r = 60 + hash(i + 3) * 120; g.fillStyle = "rgba(255,255,255,0.025)"; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
        poly(WALL_L, "#1b1c21"); poly(WALL_R, "#1b1c21");
        g.fillStyle = "#24252b"; g.fillRect(0, CL, BX0, 10); g.fillRect(BX1, CL, 330, 10);
        const hl = g.createLinearGradient(0, 0, 1140, 0); hl.addColorStop(0, "rgba(255,255,255,0.05)"); hl.addColorStop(0.5, "rgba(255,255,255,0.35)"); hl.addColorStop(1, "rgba(255,255,255,0.05)"); g.fillStyle = hl; g.fillRect(0, CL - 2, BX0, 3); g.fillRect(BX1, CL - 2, 330, 3);
        // cave floor and ceiling teeth
        g.fillStyle = "#17171b"; g.fillRect(0, CAVE, 1140, 400); g.fillStyle = "rgba(255,255,255,0.18)"; g.fillRect(0, CAVE, 1140, 3);
        g.fillStyle = "#121215"; for (let i = 0; i < 9; i++) { const x = 140 + i * 105, h = 40 + 50 * hash(i + 20); if (x > 180 && x < 980) { g.beginPath(); g.moveTo(x - 16, 2000 + 60 * hash(i)); g.lineTo(x + 16, 2000 + 60 * hash(i)); g.lineTo(x, 2000 + 60 * hash(i) + h); g.fill(); } }
      };
      // the bridge; brk = seconds since it snapped (null = whole)
      const posts = () => { g.fillStyle = "#5a4630"; for (const x of [BX0 - 8, BX1 + 8]) { g.fillRect(x - 7, CL - 78, 14, 80); g.beginPath(); g.arc(x, CL - 80, 9, 0, 7); g.fill(); } };
      const plank = (x, y, ang, w) => { g.save(); g.translate(x, y); g.rotate(ang); g.fillStyle = "#8a6a44"; g.fillRect(-w / 2, -6, w, 12); g.strokeStyle = "#4a3820"; g.lineWidth = 2; g.strokeRect(-w / 2, -6, w, 12); g.restore(); };
      const bridge = (brk) => {
        posts();
        const N = 17, step = (BX1 - BX0) / N;
        g.strokeStyle = "#b99a6c"; g.lineWidth = 3;
        if (brk == null) {
          g.beginPath(); for (let i = 0; i <= 40; i++) { const x = BX0 + (BX1 - BX0) * i / 40; i ? g.lineTo(x, bridgeY(x) - 62) : g.moveTo(x, bridgeY(x) - 62); } g.stroke();
          g.beginPath(); for (let i = 0; i <= 40; i++) { const x = BX0 + (BX1 - BX0) * i / 40; i ? g.lineTo(x, bridgeY(x) + 4) : g.moveTo(x, bridgeY(x) + 4); } g.stroke();
          for (let i = 0; i < N; i++) { const x = BX0 + step * (i + 0.5); g.beginPath(); g.moveTo(x, bridgeY(x) - 62); g.lineTo(x, bridgeY(x)); g.stroke(); const x2 = BX0 + step * (i + 1), a = Math.atan2(bridgeY(x2) - bridgeY(x2 - step), step); plank(x, bridgeY(x), a, step - 5); }
          return;
        }
        // two halves swing down from their anchors, with a damped wobble
        const sw = Math.min(1, brk / 0.55), th = Math.PI / 2 * (sw < 1 ? eio(sw) * 1.12 : 1 + 0.12 * Math.cos((brk - 0.55) * 7) * Math.exp(-(brk - 0.55) * 2.2));
        const half = (ax, dir) => {
          const L = (BX1 - BX0) / 2 - 10, n = Math.floor(N / 2);
          const ux = Math.cos(th) * dir, uy = Math.sin(th);
          g.beginPath(); g.moveTo(ax, CL - 62); g.lineTo(ax + ux * L * 0.9, CL + uy * L * 0.9 - 30); g.stroke();
          g.beginPath(); g.moveTo(ax, CL + 4); g.lineTo(ax + ux * L, CL + uy * L); g.stroke();
          for (let i = 0; i < n; i++) { const d = step * (i + 0.5); plank(ax + ux * d, CL + uy * d, Math.atan2(uy, ux), step - 5); }
        };
        half(BX0, 1); half(BX1, -1);
      };
      const debris = (brk) => {
        if (brk == null || brk > 3.2) return;
        for (let i = 0; i < 5; i++) { const x = 520 + 40 * (i - 2) + 30 * brk * (hash(i) - 0.5), y = CL + 4 + 0.5 * 900 * brk * brk * (0.8 + 0.3 * hash(i + 4)); plank(x, y, brk * (3 + 4 * hash(i + 7)) * (i % 2 ? 1 : -1), 28); }
      };
      const chest = (x, y, lid, glow) => {
        g.save();
        if (glow > 0) { const r = g.createRadialGradient(x, y - 40, 5, x, y - 40, 160); r.addColorStop(0, "rgba(255,210,120," + 0.5 * glow + ")"); r.addColorStop(1, "rgba(255,210,120,0)"); g.fillStyle = r; g.fillRect(x - 170, y - 210, 340, 260); }
        g.fillStyle = "#7a5228"; g.fillRect(x - 46, y - 52, 92, 52); g.strokeStyle = GOLD; g.lineWidth = 4; g.strokeRect(x - 46, y - 52, 92, 52); g.fillRect(x - 6, y - 40, 12, 14);
        if (glow > 0) { g.fillStyle = "rgba(255,214,110," + glow + ")"; g.fillRect(x - 40, y - 56, 80, 8); }
        g.translate(x - 46, y - 52); g.rotate(-1.9 * lid); g.fillStyle = "#8a5d2e"; g.beginPath(); g.moveTo(0, 0); g.lineTo(92, 0); g.quadraticCurveTo(92, -30, 46, -32); g.quadraticCurveTo(0, -30, 0, 0); g.fill(); g.strokeStyle = GOLD; g.stroke();
        g.restore();
      };
      // the treasure under the bridge
      const HILLS = [[120, 380, 210], [440, 330, 110], [1020, 420, 235]];
      const hillH = (x) => { let h = 0; for (const [c, w, hh] of HILLS) { const u = (x - c) / (w / 2); if (Math.abs(u) < 1) h = Math.max(h, hh * (1 - u * u)); } return h; };
      const treasure = () => {
        g.save();
        for (const [c, w, hh] of HILLS) {
          const gr = g.createLinearGradient(0, CAVE - hh, 0, CAVE); gr.addColorStop(0, "#ffd56a"); gr.addColorStop(1, "#b5781c");
          g.fillStyle = gr; g.beginPath(); g.moveTo(c - w / 2, CAVE); for (let i = 0; i <= 30; i++) { const x = c - w / 2 + w * i / 30; g.lineTo(x, CAVE - hillH(x)); } g.closePath(); g.fill();
        }
        for (let i = 0; i < 420; i++) { const [c, w] = HILLS[i % 3], x = c + (hash(i) - 0.5) * w * 0.95, h = hillH(x); if (h < 4) continue; const y = CAVE - h * (0.15 + 0.85 * hash(i + 300)); g.fillStyle = i % 3 ? "#ffe08a" : "#c98c22"; g.beginPath(); g.ellipse(x, y, 11, 4, 0, 0, 7); g.fill(); }
        const GEMS = ["#3ee08f", "#4fb4ff", "#ff4f7a", "#b27bff"];
        for (let i = 0; i < 16; i++) { const [c, w] = HILLS[i % 3], x = c + (hash(i + 40) - 0.5) * w * 0.8, y = CAVE - hillH(x) * (0.3 + 0.7 * hash(i + 60)); g.fillStyle = GEMS[i % 4]; g.shadowColor = GEMS[i % 4]; g.shadowBlur = 12; g.beginPath(); g.moveTo(x, y - 11); g.lineTo(x + 9, y); g.lineTo(x, y + 11); g.lineTo(x - 9, y); g.closePath(); g.fill(); }
        g.shadowBlur = 0; g.restore();
        chest(70, CAVE - 40, 0.55, 0.9); chest(1060, CAVE - 70, 0.6, 0.9); chest(330, CAVE - 10, 0.5, 0.8);
        // crown on the right hill
        g.save(); g.translate(930, CAVE - hillH(930) - 4); g.fillStyle = GOLD; g.shadowColor = GOLD; g.shadowBlur = 16; g.beginPath(); g.moveTo(-28, 0); g.lineTo(-30, -30); g.lineTo(-14, -14); g.lineTo(0, -36); g.lineTo(14, -14); g.lineTo(30, -30); g.lineTo(28, 0); g.closePath(); g.fill(); g.restore();
      };

      // ---------------- timing ----------------
      const V = 128, X0 = 120, WALK_END = 5.8;                // both start the same walk
      const BRK = 3.5, FALL0 = 3.62, LAND = 5.6, UP0 = 7.4, UP1 = 8.4, GO0 = 9.6, GO1 = 11.2, BEND = 11.2, LIFT = 11.8, REVEAL = 12.3, CLIMB0 = 14.8, CLIMB1 = 17.0, CHEER = 17.2;
      const OPEN = 6.3, GRAB = 7.0, SITT = 9.9;
      const stand = (x, y, f) => ({ x, hipY: y - LEGH, f: f || 1, s: SC, lean: 0.02, neck: 0, lL: [0.05, -0.05], lR: [-0.05, -0.05], aL: [0.15, 0.2], aR: [-0.1, 0.2] });
      const walker = (x, t, amp) => { const w = walk(t * 7.5, amp == null ? 1 : amp); const P = stand(x, bridgeY(x)); P.hipY -= 4 * Math.abs(Math.sin(t * 7.5)) * (amp == null ? 1 : amp); return Object.assign(P, w, { lean: 0.06 }); };

      // top: YOUR PLAN - across the bridge, a small chest, done
      const planTop = (t) => {
        const xw = Math.min(X0 + V * t, 860);
        let P = t < WALK_END ? walker(xw, t) : stand(860, CL);
        let coinAt = null;
        if (t >= WALK_END) {
          const bend = Object.assign(stand(860, CL), { lean: 0.55 }); bend.aR = armTo(bend, [920, CL - 50], 1); bend.aL = armTo(bend, [905, CL - 44], 1);
          const hold = stand(860, CL); hold.aR = armTo(hold, [905, CL - 250], 1); hold.aL = [0.2, 0.3];
          const sit = { x: 895, hipY: CL - 18, f: -1, s: SC, lean: -0.12, neck: 0.15, lL: [1.35, 0.3], lR: [1.5, 0.12], aL: [-0.5, 0.2], aR: [0, 0] }; sit.aL = armTo(sit, [835, CL - 135], 1);
          const kB = Math.min(sstep((t - WALK_END) / 0.4), 1 - sstep((t - GRAB - 0.5) / 0.4)), kH = sstep((t - GRAB - 0.4) / 0.5) * (1 - sstep((t - SITT) / 0.7)), kS = sstep((t - SITT) / 0.7);
          P = mixP(mixP(mixP(stand(860, CL), bend, kB), hold, kH), sit, kS);
        }
        const lid = eio(at(t, OPEN, 0.5)), glow = 0.5 * at(t, OPEN + 0.2, 0.4);
        chest(960, CL, lid, glow);
        const F = fig(Object.assign({ col: "#eef0f4", glowCol: "rgba(255,255,255,0.45)" }, P));
        if (t >= GRAB + 0.3) { const kS = sstep((t - SITT) / 0.7), hp = kS > 0.5 ? F.hL : F.hR; coin(hp[0] + 6 * (kS > 0.5 ? -1 : 1), hp[1] - 6, 12, 1); }
        return F;
      };

      // bottom: GOD'S PLAN - the bridge breaks, the fall, the dark, one coin, then everything
      const godPath = (t) => {
        if (t < FALL0) return { y: bridgeY(Math.min(X0 + V * t, 860)) - LEGH };
        if (t < LAND) { const u = (t - FALL0) / (LAND - FALL0); return { y: bridgeY(X0 + V * FALL0) - LEGH + (CAVE - LEGH - bridgeY(X0 + V * FALL0) + LEGH) * u * u }; }
        return { y: CAVE - LEGH };
      };
      const camOf = (t) => clamp(godPath(t).y - 360, CAM0, CAMC);
      const lieP = (x) => ({ x, hipY: CAVE - 20, f: 1, s: SC, lean: 1.5, neck: 0.1, lL: [-1.5, 0.05], lR: [-1.45, -0.05], aL: [0.4, 0.3], aR: [-0.3, 0.2] });
      const planGod = (t) => {
        const brk = t >= BRK ? t - BRK : null;
        let P, coinAt = null;
        const xb = X0 + V * FALL0;
        if (t < BRK) P = walker(X0 + V * t, t);
        else if (t < FALL0) { P = walker(X0 + V * t, BRK, 0.4); P.lean = -0.15; P.aL = [-2.2, 0.3]; P.aR = [-2.6, 0.2]; }
        else if (t < LAND) {
          const u = (t - FALL0) / (LAND - FALL0), y = godPath(t).y, fl = Math.sin(t * 18);
          P = { x: xb + 40 * u, hipY: y, f: 1, s: SC, lean: -0.2 + 0.3 * u, neck: 0, lL: [0.4 + 0.3 * fl, -0.6], lR: [-0.3 - 0.3 * fl, -0.4], aL: [-2.6 + 0.4 * fl, 0.3], aR: [2.6 - 0.4 * fl, 0.3] };
        } else if (t < UP1) { const L = lieP(xb + 40), U = stand(xb + 40, CAVE); P = mixP(L, U, eio(at(t, UP0, UP1 - UP0))); }
        else if (t < GO1) { const x = lerp(xb + 40, 760, eio(at(t, GO0, GO1 - GO0))); P = t > GO0 && t < GO1 ? walker(x, t, 0.8) : stand(x, CAVE); P.hipY = CAVE - LEGH - (t > GO0 ? 4 * Math.abs(Math.sin(t * 7.5)) * 0.8 : 0); }
        else if (t < CLIMB0) {
          const S0 = stand(760, CAVE), B = Object.assign(stand(760, CAVE), { lean: 0.8 }); B.aR = armTo(B, [805, CAVE - 10], 1); B.aL = [0.6, 0.3];
          const H = stand(760, CAVE); H.aR = armTo(H, [790, CAVE - LEGH - 250], 1); H.aL = [0.3, 0.4];
          P = mixP(mixP(S0, B, Math.min(sstep((t - BEND) / 0.3), 1 - sstep((t - LIFT) / 0.3))), H, sstep((t - LIFT) / 0.4));
        } else if (t < CLIMB1) {
          const u = eio(at(t, CLIMB0, CLIMB1 - CLIMB0)), x = lerp(760, 430, u); P = walker(x, t, 0.8); P.f = -1; P.hipY = CAVE - hillH(x) - LEGH - 4 * Math.abs(Math.sin(t * 7.5));
          P.aR = [2.4, 0.3];
        } else {
          const y = CAVE - hillH(430) - LEGH, j = Math.max(0, Math.sin((t - CHEER) * 7)) * 18 * (t > CHEER ? 1 : 0);
          const C = { x: 430, hipY: y - j, f: 1, s: SC, lean: -0.05, neck: -0.15, lL: [0.15, -0.1], lR: [-0.15, -0.1], aL: [-2.75, 0.2], aR: [2.75, -0.2] };
          P = mixP(Object.assign(stand(430, CAVE - hillH(430)), { aR: [2.4, 0.3] }), C, eio(at(t, CLIMB1, 0.4)));
        }
        // draw: treasure, bridge, then the hero, then the dark
        treasure(); bridge(brk); debris(brk);
        if (t < GO1 + 0.6) { const gl = 0.6 + 0.4 * Math.sin(t * 6); coin(805, CAVE - 9, 9, t < BEND + 0.55 ? 1 : 0); g.save(); g.globalAlpha = gl * (t < BEND + 0.55 ? 1 : 0) * at(t, 8.6, 0.5); g.strokeStyle = "#fff3c4"; g.lineWidth = 2; g.beginPath(); g.moveTo(790, CAVE - 9); g.lineTo(820, CAVE - 9); g.moveTo(805, CAVE - 24); g.lineTo(805, CAVE + 6); g.stroke(); g.restore(); }
        const F = fig(Object.assign({ col: "#ffffff", glowCol: "rgba(255,201,74,0.9)" }, P));
        if (t >= BEND + 0.55 && t < CLIMB1 + 0.4) coin(F.hR[0] + 6, F.hR[1] - 6, 12, 1);
        // darkness: only the hero's own glow, until the coin lights up the cave
        const rv = eio(at(t, REVEAL, 1.9));
        const lc = rv > 0 ? [lerp(800, 560, rv), lerp(CAVE - 250, CAVE - 300, rv)] : [F.hip[0], F.hip[1] - 40];
        const R = lerp(240, 1700, rv), dark = (t < FALL0 ? 0 : at(t, FALL0, 1.2)) * 0.94;
        if (dark > 0) { const dg = g.createRadialGradient(lc[0], lc[1], R * 0.3, lc[0], lc[1], R); dg.addColorStop(0, "rgba(0,0,0,0)"); dg.addColorStop(1, "rgba(0,0,0," + dark + ")"); g.fillStyle = dg; g.fillRect(0, 1150, 1140, 1500); }
        if (rv > 0) { const flash = (1 - at(t, REVEAL, 0.45)) * 0.3; g.fillStyle = "rgba(255,220,140," + flash + ")"; g.fillRect(0, 1150, 1140, 1500); }
        // a few gold sparkles once it is lit
        if (rv > 0.3) for (let i = 0; i < 26; i++) { const x = hash(i + 90) * 1140, y = CAVE - 40 - ((hash(i + 120) * 520 + (t - REVEAL) * 60) % 520), a = (0.5 + 0.5 * Math.sin(t * 5 + i)) * rv; g.fillStyle = "rgba(255,236,170," + a + ")"; g.beginPath(); g.arc(x, y, 2.5, 0, 7); g.fill(); }
        return F;
      };

      // ---------------- the film ----------------
      const scene = (t) => {
        g.fillStyle = "#050506"; g.fillRect(0, 0, 1080, 1920);
        let A, B; const cb = camOf(t);
        panel(TOPY, CAM0, () => { world(); bridge(null); A = planTop(t); });
        panel(BOTY, cb, () => { world(); B = planGod(t); });
        // panel frames and labels
        g.save(); g.strokeStyle = "rgba(255,255,255,0.12)"; g.lineWidth = 2; g.strokeRect(1, TOPY, 1078, PH); g.strokeRect(1, BOTY, 1078, PH); g.restore();
        txt("YOUR PLAN", MID, TOPY + 44, 30, "#eef0f4", { ls: 6, box: "rgba(0,0,0,0.55)" });
        txt("GOD'S PLAN", MID, BOTY + 44, 30, GOLD, { ls: 6, glow: 10, box: "rgba(0,0,0,0.55)" });
        // voices
        const ah = toScr(TOPY, CAM0, A.head), bh = toScr(BOTY, cb, B.head);
        bubble("JUST AS PLANNED.", ah[0] - 60, ah[1] - 85, showFor(t, 7.8, 9.4));
        bubble("GOOD ENOUGH.", ah[0] - 60, ah[1] - 85, showFor(t, 13.6, 15.2));
        bubble("WHY ME?!", bh[0] + 40, bh[1] - 85, showFor(t, 8.3, 9.8));
        // the statement, close above the picture
        const LINES = [[0, 20.3, "SAME BRIDGE.", "DIFFERENT PLAN."], [20.3, 25, "WHEN YOUR PLAN BREAKS,", "HIS PLAN BEGINS."]];
        for (const [a, b, l1, l2] of LINES) {
          const al = (a === 0 ? 1 : sstep((t - a) / 0.3)) * (1 - sstep((t - b + 0.25) / 0.25)); if (al <= 0) continue;
          txt(l1, MID, 300, 46, WHITE, { ls: 5, a: al, glow: 6 });
          txt(l2, MID, 368, 54, GOLD, { ls: 6, a: al * (a === 0 ? 1 : sstep((t - 20.8) / 0.3)), glow: 12 });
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
