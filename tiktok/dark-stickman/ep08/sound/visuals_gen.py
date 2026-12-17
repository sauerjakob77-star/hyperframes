"""Dark Stickman 08 "The Bridge" (split screen), 24 s, a 1 s flash-forward cold open + one story in three 8 s acts, loops.
Left, JUMP AND HOPE: two people run at the canyon, jump and fall; then more and more people gather at the edge,
  too scared to try (15 by the end; a third jumper falls at 12 s).
Right, STEP BY STEP: YOU lays one plank a day (time-lapse in act 2), sags at day 96, plank 100 connects, he walks over.
No flash-forward: act 1 starts on frame 0, so the ending stays a surprise.
The 100 days are a plainly symbolic number. Style: see ../../STYLE.md. Run from the sound folder: python3 visuals_gen.py"""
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
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const frac = (x) => x - Math.floor(x);
      const FF = 1.0; // flash-forward cold open length
      const HIP_Y = FLOOR - 144 - 9;
      const reach = (x, f, lean, tx, ty, hipY) => {
        const ua = LEN.ua, fa = LEN.fa, hy = hipY == null ? HIP_Y : hipY;
        const sx = x + f * Math.sin(lean) * LEN.to, sy = hy - Math.cos(lean) * LEN.to;
        let dx = f * (tx - sx), dy = ty - sy, d = Math.hypot(dx, dy); const dm = ua + fa - 2;
        if (d > dm) { dx *= dm / d; dy *= dm / d; d = dm; }
        const th = Math.atan2(dx, dy), al = Math.acos(clamp((ua * ua + d * d - fa * fa) / (2 * ua * d), -1, 1));
        const a = th - al, ex = Math.sin(a) * ua, ey = Math.cos(a) * ua;
        return [a - lean, Math.atan2(dx - ex, dy - ey) - a];
      };

      // ---------------- split screen: each half is drawn in a 750-wide virtual space, scaled to 540 ----------------
      const SC = 0.8, VW = 540 / SC;
      let SX0 = 0;
      const toScreen = (vx, vy) => [SX0 + vx * SC, FLOOR + (vy - FLOOR) * SC];
      const half = (x0, fn) => { g.save(); g.beginPath(); g.rect(x0, 0, 540, 1920); g.clip(); SX0 = x0; g.translate(x0, FLOOR); g.scale(SC, SC); g.translate(0, -FLOOR); fn(); g.restore(); };
      const vtxt = (s, vx, vy, size, col, o) => { const p = toScreen(vx, vy); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); txt(s, p[0], p[1], size, col, o); g.restore(); };

      // ---------------- the canyon (virtual coords) ----------------
      const CL = 230, CR = 545, NP = 100, PW = (CR - CL) / NP, BOT = 2200;
      const cliff = (pts) => { g.save(); g.fillStyle = "#17181c"; g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (const p of pts.slice(1)) g.lineTo(p[0], p[1]); g.closePath(); g.fill(); g.strokeStyle = "#2c2e34"; g.lineWidth = 3; g.stroke(); g.restore(); };
      const canyon = () => {
        const mg = g.createLinearGradient(0, FLOOR, 0, BOT); mg.addColorStop(0, "rgba(255,255,255,0)"); mg.addColorStop(0.5, "rgba(140,150,170,0.06)"); mg.addColorStop(1, "rgba(0,0,0,0)");
        g.save(); g.fillStyle = mg; g.fillRect(CL - 40, FLOOR, CR - CL + 80, BOT - FLOOR); g.restore();
        cliff([[-20, FLOOR], [CL, FLOOR], [CL - 14, FLOOR + 90], [CL + 6, FLOOR + 230], [CL - 30, FLOOR + 480], [CL - 8, BOT], [-20, BOT]]);
        cliff([[VW + 20, FLOOR], [CR, FLOOR], [CR + 16, FLOOR + 70], [CR - 4, FLOOR + 260], [CR + 28, FLOOR + 520], [CR + 10, BOT], [VW + 20, BOT]]);
        g.save(); g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(-20, FLOOR - 1, CL + 20, 3); g.fillRect(CR, FLOOR - 1, VW - CR + 20, 3); g.restore();
      };
      const flag = (T, lit) => {
        const x = 640, top = FLOOR - 230;
        g.save();
        if (lit > 0) { g.globalCompositeOperation = "lighter"; const R = 120 + 380 * lit, gl = g.createRadialGradient(x - 30, top + 40, 10, x - 30, top + 40, R); gl.addColorStop(0, "rgba(255,206,90," + 0.6 * lit + ")"); gl.addColorStop(1, "rgba(255,190,60,0)"); g.fillStyle = gl; g.beginPath(); g.arc(x - 30, top + 40, R, 0, 7); g.fill(); g.globalCompositeOperation = "source-over"; }
        g.strokeStyle = "#9aa0aa"; g.lineWidth = 6; g.lineCap = "round"; g.beginPath(); g.moveTo(x, FLOOR); g.lineTo(x, top); g.stroke();
        g.fillStyle = GOLD; g.shadowColor = GOLD; g.shadowBlur = 10 + 30 * lit; g.globalAlpha = 0.55 + 0.45 * lit;
        g.beginPath(); g.moveTo(x - 3, top + 4); for (let s = 0; s <= 10; s++) { const u = s / 10; g.lineTo(x - 3 - 80 * u, top + 4 + 6 * Math.sin(T * 5 + u * 5) * u); } for (let s = 10; s >= 0; s--) { const u = s / 10; g.lineTo(x - 3 - 80 * u, top + 60 - 15 * u + 6 * Math.sin(T * 5 + u * 5) * u); } g.closePath(); g.fill();
        g.restore();
      };

      // ---------------- the bridge: one plank a day ----------------
      const DEP = 24, DX = 16;
      const plank = (i, a) => {
        const x = CL + i * PW, w = PW - 0.6, sh = 0.75 + 0.25 * hash(i + 3);
        g.save(); g.globalAlpha = a == null ? 1 : a;
        g.fillStyle = "rgb(" + Math.round(150 * sh) + "," + Math.round(104 * sh) + "," + Math.round(62 * sh) + ")";
        g.beginPath(); g.moveTo(x, FLOOR); g.lineTo(x + w, FLOOR); g.lineTo(x + w + DX, FLOOR - DEP); g.lineTo(x + DX, FLOOR - DEP); g.closePath(); g.fill();
        g.fillStyle = "rgb(" + Math.round(92 * sh) + "," + Math.round(62 * sh) + "," + Math.round(36 * sh) + ")"; g.fillRect(x, FLOOR, w, 12);
        g.restore();
      };
      const post = (x, h) => { g.save(); g.fillStyle = "#6b4a2c"; g.fillRect(x - 5, FLOOR - h, 10, h + 10); g.fillRect(x - 5 + DX, FLOOR - DEP - h, 10, h); g.restore(); };
      const rope = (x0, x1, y, sag) => { g.save(); g.strokeStyle = "#a88a62"; g.lineWidth = 3; g.beginPath(); g.moveTo(x0, y); g.quadraticCurveTo((x0 + x1) / 2, y + sag, x1, y); g.stroke(); g.restore(); };
      const bridge = (n, ph) => {
        const full = Math.floor(n);
        post(CL, 96); post(CR, 96);
        for (let i = 0; i < Math.min(NP, full); i++) plank(i);
        if (full < NP && ph >= 0) { const k = eo(prog(ph, 0.05, 0.25)); g.save(); g.translate(0, -40 * (1 - k)); plank(full, k); g.restore(); }
        const tipX = CL + Math.min(NP, full + (ph >= 0.3 ? 1 : 0)) * PW;
        if (tipX > CL + 4) { const sg = 10 + 22 * (tipX - CL) / (CR - CL); rope(CL, tipX, FLOOR - 92, sg); rope(CL + DX, tipX + DX, FLOOR - 92 - DEP, sg); }
      };

      // ---------------- the clock: planks down at time T ----------------
      const ACT3 = [16.0, 16.45, 16.9, 17.35, 17.8, 18.25, 19.6, 19.95, 20.3];
      const LAST = 20.75, SAG = [18.7, 19.5];
      const days = (T) => {
        if (T < 1.2) return { done: 0, ph: -1 };
        if (T < 8.0) { const q = (T - 1.2) / 0.62; return { done: Math.floor(q), ph: frac(q) }; }
        if (T < 15.6) { const u = prog(T, 8.0, 7.6), q = 10.97 + 79.03 * (0.6 * u + 0.4 * u * u); return { done: Math.floor(q), ph: frac(q), lapse: true, q }; }
        if (T < 16.0) return { done: 90, ph: -1 };
        for (let i = 0; i < ACT3.length; i++) { const d = i < 6 ? 0.45 : 0.35; if (T >= ACT3[i] && T < ACT3[i] + d) return { done: 90 + i, ph: (T - ACT3[i]) / d }; if (T < ACT3[i]) return { done: 90 + i, ph: -1 }; }
        if (T < LAST) return { done: 99, ph: -1 };
        if (T < LAST + 0.3) return { done: 99, ph: (T - LAST) / 0.3 };
        return { done: 100, ph: -1 };
      };

      // ---------------- right: YOU, kneeling at the tip, hammering ----------------
      const STAND = 21.15, WALK = [21.45, 22.25], GOALX = 598;
      const you = (T) => {
        const d = days(T), n = d.done + (d.ph >= 0.3 ? 1 : 0), tip = CL + Math.min(NP, n) * PW;
        const kneelX = Math.min(tip, CR) - 40;
        const stand = eo(prog(T, STAND, 0.3)), wk = prog(T, WALK[0], WALK[1] - WALK[0]);
        const x = lerp(kneelX, GOALX, eo(wk)), hipY = lerp(FLOOR - 78, HIP_Y, stand);
        let s;
        if (d.lapse) s = Math.abs(Math.sin(T * 26));
        else if (d.ph >= 0) { const p = d.ph; s = p < 0.45 ? Math.sin(Math.PI * p / 0.45) : p < 0.8 ? Math.sin(Math.PI * (p - 0.45) / 0.35) : 0.3 * Math.sin(Math.PI * (p - 0.8) / 0.2); }
        else s = 0.15;
        const sag = prog(T, SAG[0], 0.25) * (1 - prog(T, SAG[1], 0.25));
        s *= 1 - sag;
        const lean = lerp(lerp(0.42, 0.75, sag), 0.05, stand), hand = [tip - 6 - 12 * s, FLOOR - 22 - 78 * s + 30 * sag];
        const o = { x, f: 1, lean, neck: lerp(lerp(0.35, 0.7, sag), 0.1, stand), hipY,
          lL: [lerp(1.57, 0.1, stand), lerp(-1.57, -0.05, stand)], lR: [lerp(0.12, -0.1, stand), lerp(-1.72, -0.05, stand)] };
        if (wk > 0 && wk < 1) Object.assign(o, walk(T * 14, 1.0), { lean: 0.1 });
        const ch = eo(prog(T, WALK[1], 0.35));
        if (stand < 0.01) { o.aR = reach(x, 1, lean, hand[0], hand[1], hipY); o.aL = reach(x, 1, lean, tip - 26, FLOOR - 14 + 20 * sag, hipY); }
        else if (ch > 0) { o.aR = [lerp(0.3, 2.8, ch), 0.15]; o.aL = [lerp(-0.3, -2.6, ch), -0.15]; o.neck = -0.3 * ch; o.lean = -0.08 * ch; }
        if (sag > 0) { o.col = "rgb(255," + Math.round(lerp(244, 110, sag)) + "," + Math.round(lerp(242, 100, sag)) + ")"; o.glowCol = "rgba(255,80,70," + 0.8 * sag + ")"; }
        o.hipY = hipY - 18 * Math.sin(Math.PI * prog(T, WALK[1], 0.4));
        const P = fig(o);
        if (stand < 0.5) {
          const th = lerp(0.35, -1.9, s), hx = P.hR[0], hy = P.hR[1], ex = hx + Math.cos(th) * 40, ey = hy + Math.sin(th) * 40;
          g.save(); g.strokeStyle = "#8a6a46"; g.lineWidth = 7; g.lineCap = "round"; g.beginPath(); g.moveTo(hx, hy); g.lineTo(ex, ey); g.stroke();
          g.translate(ex, ey); g.rotate(th); g.fillStyle = "#c9ccd3"; g.fillRect(-6, -13, 12, 26); g.restore();
          if (!d.lapse && d.ph >= 0 && ((d.ph > 0.43 && d.ph < 0.52) || (d.ph > 0.78 && d.ph < 0.86))) { g.save(); g.globalCompositeOperation = "lighter"; g.fillStyle = "rgba(255,230,160,0.8)"; for (let k = 0; k < 5; k++) { const an = -Math.PI * (0.15 + 0.7 * k / 4); g.fillRect(tip - 2 + Math.cos(an) * 22, FLOOR - 16 + Math.sin(an) * 22, 5, 5); } g.restore(); }
        }
        vtxt("YOU", P.head[0], P.head[1] - 60, 20, sag > 0.3 ? "#ff8a80" : "#ffffff", { ls: 4, glow: 10 });
        return { d, n };
      };

      // ---------------- left: the jumpers, then the crowd that never tries ----------------
      const JUMPS = [{ t: 1.1, wait: 0 }, { t: 2.5, wait: 0.5 }, { t: 11.0, wait: 0 }];
      const FALLS = JUMPS.map((j) => j.t + 0.55 + j.wait + 0.45 + 0.1);
      const jumper = (T, j, i) => {
        const t0 = j.t, edge = t0 + 0.55, jt = edge + j.wait, ft = jt + 0.45;
        if (T < t0 || T > ft + 1.0) return;
        const run = prog(T, t0, 0.55), jmp = prog(T, jt, 0.45), fall = prog(T, ft, 1.0);
        let x = lerp(-60, 210, eo(run)), y = 0, rot = 0, a = 1;
        const o = { x: 0, f: 1, col: "#9aa0aa", glowCol: "rgba(200,205,215,0.25)", lean: 0.3, neck: 0.1, hipY: HIP_Y };
        if (run < 1) Object.assign(o, walk(T * 18, 1.3), { lean: 0.3 });
        else if (jmp <= 0) { o.lean = 0.3; o.neck = 0.9; o.aL = [0.5, 0.3]; o.aR = [-0.5, 0.3]; } // peeks over the edge
        if (jmp > 0) { x = lerp(210, 390, jmp); y = -160 * Math.sin(Math.PI * Math.min(jmp, 1) * 0.85); o.lL = [0.9, -1.2]; o.lR = [-0.5, -0.4]; o.aL = [2.6, 0.2]; o.aR = [2.3, 0.3]; o.lean = 0.2; }
        if (fall > 0) { x = lerp(390, 425, fall); y = -160 * Math.sin(Math.PI * 0.85) + 1300 * fall * fall; rot = 2.2 * fall; a = 1 - prog(fall, 0.4, 0.5); o.lL = [1.3, -2.0]; o.lR = [1.0, -1.8]; o.aL = [2.9 + Math.sin(T * 30) * 0.4, 0.3]; o.aR = [-2.9 + Math.sin(T * 27) * 0.4, -0.3]; }
        o.a = a;
        g.save(); g.translate(x, y + HIP_Y); g.rotate(rot); g.translate(0, -HIP_Y); fig(o); g.restore();
        if (fall > 0 && fall < 1) { const p = toScreen(400, FLOOR - 150); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); const k = eo(prog(T, ft, 0.2)); g.translate(p[0], p[1]); g.scale(0.6 + 0.4 * k, 0.6 + 0.4 * k); txt("FELL.", 0, 0, 26, RED, { ls: 3, a: 1 - prog(T, ft + 0.7, 0.3), glow: 10 }); g.restore(); }
      };
      // the crowd: three rows; front row arrives first, right at the edge
      const SLOTS = [[0, 205], [0, 158], [1, 182], [0, 111], [1, 135], [2, 160], [0, 64], [1, 88], [2, 113], [0, 17], [1, 41], [2, 66], [1, -6], [2, 19], [2, -28]];
      const ARRIVE = [4.3, 4.9, 5.5, 6.1, 6.7].concat(Array.from({ length: 10 }, (_, i) => 8.3 + 0.72 * i));
      const ROW = [{ dy: 0, s: 0.92, c: 165 }, { dy: -24, s: 0.84, c: 105 }, { dy: -44, s: 0.76, c: 66 }];
      const waiting = (T) => ARRIVE.filter((a) => T >= a + 0.9).length;
      const fell = (T) => FALLS.filter((f) => T >= f).length;
      const THOUGHTS = [[9.0, 0, "WHAT IF I FALL?"], [10.2, 3, "TOO RISKY"], [12.9, 1, "MAYBE TOMORROW"], [14.0, 6, "I'LL WAIT"], [16.4, 4, "SOMEONE ELSE FIRST"], [17.7, 2, "NOT TODAY"], [19.0, 8, "I'M NOT READY"]];
      const crowd = (T) => {
        const heads = [];
        const shock = Math.max(...FALLS.map((f) => Math.sin(Math.PI * prog(T, f - 0.4, 0.9))));
        for (const r of [2, 1, 0]) {
          SLOTS.forEach(([row, sx], i) => {
            if (row !== r || T < ARRIVE[i]) return;
            const R = ROW[r], w = prog(T, ARRIVE[i], 0.9), x = lerp(-70, sx, eo(w));
            const c = R.c + Math.round(10 * hash(i)), o = { x, f: 1, s: R.s, floor: FLOOR + R.dy, col: "rgb(" + c + "," + (c + 4) + "," + (c + 12) + ")", glowCol: "rgba(200,205,215," + (0.12 + 0.1 * (2 - r)) + ")" };
            if (w < 1) Object.assign(o, walk(T * 13 + i, 0.9));
            else {
              const fid = Math.sin(T * (1.3 + hash(i + 7)) + i * 2);
              o.neck = 0.45 + 0.2 * fid; o.lean = -0.06 - 0.12 * shock + 0.04 * fid;
              o.aL = [0.25 + 0.15 * hash(i), 0.5]; o.aR = [-0.15, 0.6 + 0.3 * hash(i + 2)];
              if (i % 3 === 1) { o.aL = [1.25, 1.9]; o.aR = [1.15, 2.05]; } // arms crossed
              // when the bridge on the right connects, they all turn to look
              const look = eo(prog(T, LAST + 0.4, 0.6)); o.neck = lerp(o.neck, -0.25, look);
            }
            const P = fig(o); heads.push([i, P.head]);
          });
        }
        for (const [t0, k, s] of THOUGHTS) {
          const h = heads.find((q) => q[0] === k); const p = prog(T, t0, 1.3); if (!h || p <= 0 || p >= 1) continue;
          vtxt(s, Math.max(100, Math.min(500, h[1][0])), h[1][1] - 70 - 20 * p, 16, "#d9dbe0", { ls: 1, box: "rgba(58,61,68,0.95)", a: Math.min(1, p * 6) * (1 - prog(p, 0.8, 0.2)) });
        }
      };

      // ---------------- one frame ----------------
      const sky = (T) => { g.save(); for (let i = 0; i < 70; i++) { const x = hash(i + 1) * 1080, y = 400 + hash(i + 50) * 560, tw = 0.35 + 0.35 * Math.sin(T * 2 + i); g.fillStyle = "rgba(255,255,255," + 0.35 * tw + ")"; g.fillRect(x, y, 2, 2); } g.restore(); };
      const scene = (T, ff) => {
        sky(T);
        const d = days(T), lit = eo(prog(T, LAST + 0.2, 0.9));
        if (d.lapse) {
          const an = frac(d.q) * Math.PI, isSun = frac(d.q / 2) < 0.5, x = 810 - 220 * Math.cos(an), y = 760 - 160 * Math.sin(an);
          g.save(); g.shadowColor = isSun ? "#ffd76a" : "#cfd8ff"; g.shadowBlur = 30; g.fillStyle = isSun ? "#fff0b8" : "#e8ecff"; g.beginPath(); g.arc(x, y, 20, 0, 7); g.fill();
          if (!isSun) { g.globalCompositeOperation = "destination-out"; g.beginPath(); g.arc(x + 8, y - 5, 17, 0, 7); g.fill(); }
          g.restore();
        }
        if (lit > 0) { g.save(); g.globalCompositeOperation = "lighter"; const gl = g.createRadialGradient(960, FLOOR - 80, 20, 960, FLOOR - 80, 900 * lit); gl.addColorStop(0, "rgba(255,206,90," + 0.35 * lit + ")"); gl.addColorStop(1, "rgba(255,190,60,0)"); g.fillStyle = gl; g.fillRect(0, 0, 1080, 1920); g.restore(); }
        half(0, () => { canyon(); crowd(T); JUMPS.forEach((j, i) => jumper(T, j, i)); });
        let Y;
        half(540, () => {
          canyon(); flag(T, lit); bridge(d.done, d.ph);
          if (T >= LAST + 0.25 && T < LAST + 0.85) { const q = prog(T, LAST + 0.25, 0.6); g.save(); g.globalCompositeOperation = "lighter"; g.strokeStyle = "rgba(255,225,140," + (1 - q) + ")"; g.lineWidth = 10 * (1 - q) + 2; g.shadowColor = GOLD; g.shadowBlur = 30; g.beginPath(); g.ellipse(CR, FLOOR - 10, 20 + 260 * q, 8 + 90 * q, 0, 0, 7); g.stroke(); g.restore(); }
          Y = you(T);
        });
        // the divider
        g.save(); const dg = g.createLinearGradient(0, 600, 0, 1700); dg.addColorStop(0, "rgba(255,255,255,0)"); dg.addColorStop(0.5, "rgba(255,255,255,0.16)"); dg.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = dg; g.fillRect(MID - 1, 600, 2, 1100); g.restore();
        txt("JUMP AND HOPE", 270, 650, 30, "#d9dbe0", { ls: 5 }); txt("STEP BY STEP", 810, 650, 30, "#d9dbe0", { ls: 5 });
        if (ff) return;
        const n = Math.max(1, Math.min(100, Y.n)), done = T >= LAST + 0.3;
        txt("FELL " + fell(T), 270, 1330, 32, fell(T) ? RED : GREY, { ls: 3, box: "rgba(0,0,0,0.7)" });
        txt("TOO SCARED TO TRY " + waiting(T), 270, 1376, 18, "#c9ccd3", { ls: 2 });
        txt("DAY " + n, 810, 1330, 32, n === 100 && done ? GOLD : "#ffffff", { ls: 3, glow: n === 100 && done ? 16 : 0, box: "rgba(0,0,0,0.7)" });
        txt("PLANK " + n + " OF 100", 810, 1376, 18, GREY, { ls: 3 });
        if (d.lapse) txt("TIME-LAPSE ▸▸", 810, 560, 18, "#9aa0aa", { ls: 3, a: 0.6 + 0.4 * Math.abs(Math.sin(T * 4)) });
        const lesson = (s, t0, y, col, size) => txt(s, MID, y, size || 30, col || "#ffffff", { a: eo(prog(T, t0, 0.4)), ls: 2, glow: col ? 12 : 0 });
        if (T > 6.3 && T < 8) lesson("A JUMP IS A GAMBLE.", 6.3, 1450);
        if (T > 14.2 && T < 16) lesson("THEY WAIT. YOU BUILD.", 14.2, 1450);
        if (T > 22.3) { g.save(); g.globalAlpha = 0.8 * eo(prog(T, 22.3, 0.4)); g.fillStyle = "#000"; g.beginPath(); g.roundRect(MID - 330, 1418, 660, 112, 18); g.fill(); g.restore(); lesson("ONE PLANK A DAY.", 22.3, 1450, null, 34); lesson("THAT'S HOW YOU GET ACROSS.", 22.55, 1498, GOLD, 26); }
      };

      // ---------------- cold open: plank 100 slams in, the crowd is still standing there ----------------
      const coldOpen = (t) => {
        const cx = 810, cy = FLOOR - 80, s = 1.0 + 0.1 * eo(t / FF);
        g.save(); g.translate(cx, cy); g.scale(s, s); g.translate(-cx, -cy); scene(LAST + 0.1 + 0.95 * t, true); g.restore();
        const pp = eo(clamp(t / 0.3, 0, 1));
        g.save(); g.translate(810, 1350); g.scale(1.3 - 0.3 * pp, 1.3 - 0.3 * pp); txt("DAY 100", 0, 0, 80, GOLD, { ls: 3, glow: 30 }); g.restore();
        txt("STILL WAITING", 270, 1350, 40, "#8a8f99", { ls: 2 });
      };

      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        let k;
        // no flash-forward: act 1 starts on frame 0 (story clock 1.3-8 stretched over 0-8 s)
        k = Math.min(2, Math.floor(t / SEG)); scene(t < SEG ? 1.3 + t * (SEG - 1.3) / SEG : t, false);
        drawLogo(g, 1, MID, 1000, 0.7, 0.5); // QUICK WHY watermark, centred
        txt("WHICH ONE ARE YOU?", MID, 300, 46, "#ffffff", { ls: 5 });
        for (let i = 0; i < 3; i++) { g.save(); g.fillStyle = i === k ? "#ffffff" : "rgba(255,255,255,0.25)"; g.fillRect(MID - 75 + i * 55, 345, 40, 5); g.restore(); }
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
