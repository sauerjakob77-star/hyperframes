"""Dark Stickman 02 "Fear vs Growth", 24 s, three 8 s side-by-side comparisons, hard cuts, loops.
1 WAITER vs JUMPER: the same gap; one waits a whole year at the edge, one runs and jumps three gaps.
2 SAFE vs CURIOUS: one stays in his small circle of light, one walks into the dark and opens 7 doors.
3 EXCUSES vs REPS: 30 days; a new excuse every day vs 50 push-ups a day (1,500).
Style: see ../../STYLE.md. Run from the sound folder: python3 visuals_gen.py"""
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
      const GOLD = "#ffc94a", MINT = "#7dffc4", ORANGE = "#ff8a3d";
      const sitGround = { lL: [2.5, -2.4], lR: [2.35, -2.3] };
      const day365 = (t) => Math.min(365, Math.floor(1 + 364 * prog(t, 0.2, 6.0)));
      const ledge = (x0, x1) => {
        g.save(); const grd = g.createLinearGradient(0, FLOOR, 0, FLOOR + 230); grd.addColorStop(0, "#262a31"); grd.addColorStop(1, "rgba(10,11,13,0)");
        g.fillStyle = grd; g.fillRect(x0, FLOOR, x1 - x0, 230); g.fillStyle = "rgba(255,255,255,0.5)"; g.fillRect(x0, FLOOR, x1 - x0, 3); g.restore();
      };

      // ---------------- segment 1: WAITER vs JUMPER ----------------
      const WORDS1 = ["WHAT IF I FALL?", "NOT YET.", "WAIT FOR A SIGN", "TOO RISKY", "NEXT YEAR", "MAYBE TOMORROW"];
      const LEDGES = [[-1400, 200], [320, 620], [780, 1100], [1300, 4000]];
      const JUMPS = [[190, 350, 110], [610, 810, 140], [1090, 1330, 170]];
      const RUN = 240, JX = 735;
      const Xj = (t) => -40 + RUN * Math.min(t, 6.0);
      const seg1 = (t) => {
        const day = day365(t);
        spot(LX, 1); spot(RX, 1); divider();
        // left: the same gap; he steps up, looks down, backs off, and finally sits down and waits
        ledge(20, 300); ledge(430, MID - 14);
        const app = (a, d) => eio(prog(t, a, d));
        if (t < 5.0) {
          const fwd = Math.max(app(0, 0.9) - app(1.5, 0.35), 0) + Math.max(app(3.2, 0.7) - app(4.3, 0.35), 0);
          const peek = Math.max(Math.sin(Math.PI * prog(t, 0.8, 0.8)), Math.sin(Math.PI * prog(t, 3.8, 0.6)));
          const jerk = Math.max(Math.sin(Math.PI * prog(t, 1.5, 0.5)), Math.sin(Math.PI * prog(t, 4.3, 0.5)));
          const moving = (t < 0.9) || (t > 1.5 && t < 1.85) || (t > 3.2 && t < 3.9) || (t > 4.3 && t < 4.65);
          const W = moving ? walk(t * 10, 0.55) : { lL: [0.08, -0.04], lR: [-0.08, -0.04], aL: [0.15, 0.25], aR: [-0.1, 0.25] };
          const cross = !moving && !peek ? { aL: [0.75, -1.9], aR: [0.6, -1.95] } : {};
          fig(Object.assign({ x: lerp(185, 262, fwd), f: 1, lean: 0.22 * peek - 0.12 * jerk, neck: 0.55 * peek }, W, cross, jerk > 0.05 ? { aL: [1.6 * jerk, 0.5], aR: [1.3 * jerk, 0.6] } : {}));
        } else {
          const e = eio(prog(t, 5.0, 0.5));
          fig(Object.assign({ x: 190, f: 1, hipY: lerp(FLOOR - 153, FLOOR - 25, e), lean: 0.3 * e, neck: 0.5 * e, aL: [lerp(0.15, -0.35, e), lerp(0.25, 1.5, e)], aR: [lerp(-0.1, -0.3, e), lerp(0.25, 1.4, e)] }, e < 0.5 ? {} : sitGround));
        }
        for (let i = 0; i < WORDS1.length; i++) { const t0 = 0.3 + i * 0.95, u = t - t0; if (u < 0 || u > 1.6) continue; txt(WORDS1[i], LX - 45 + (i % 2 ? 30 : -40), 940 - 120 * eo(u / 1.6), 26, "#cfd2d8", { a: Math.min(1, u * 6) * (1 - prog(u, 1.1, 0.5)), ls: 2 }); }
        txt("GAPS CROSSED 0", LX, 1300, 28, "#9aa0aa", { ls: 2 });
        // right: he runs at it and jumps, and every gap after it is a bit wider
        const X = Xj(t), sx = (x) => x - X + JX;
        g.save(); g.beginPath(); g.rect(MID + 2, 380, 1080 - MID, 1140); g.clip();
        LEDGES.forEach(([a, b]) => ledge(sx(a), sx(b)));
        const fx = sx(1470); g.fillStyle = "#4a4e57"; g.fillRect(fx, FLOOR - 170, 8, 170);
        g.save(); g.fillStyle = GOLD; g.shadowColor = GOLD; g.shadowBlur = 22; g.beginPath(); g.moveTo(fx + 8, FLOOR - 168); g.lineTo(fx + 78, FLOOR - 144 + 6 * Math.sin(t * 6)); g.lineTo(fx + 8, FLOOR - 120); g.closePath(); g.fill(); g.restore();
        g.restore();
        let crossed = 0, air = null;
        JUMPS.forEach(([a, b, h]) => { if (X >= b) crossed++; else if (X > a) { const u = (X - a) / (b - a); air = 4 * h * u * (1 - u); } });
        if (t >= 6.0) { const e = eio(prog(t, 6.0, 0.35)); fig({ x: JX, f: 1, neck: -0.15 * e, aL: [lerp(0.3, 2.8, e), 0.1], aR: [lerp(-0.2, 2.6, e), 0.1] }); }
        else if (air != null) fig({ x: JX, f: 1, hipY: FLOOR - 150 - air, lean: 0.25, aL: [2.5, 0.2], aR: [2.2, 0.3], lL: [1.3, -1.7], lR: [0.6, -1.2] });
        else fig(Object.assign({ x: JX, f: 1, lean: 0.22 }, walk(t * 15, 1.15)));
        txt("GAPS CROSSED " + crossed, RX, 1300, 28, GOLD, { ls: 2 });
        txt("DAY " + day, MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("WAITER", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("JUMPER", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("THE PERFECT MOMENT NEVER COMES.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
      };

      // ---------------- segment 2: SAFE vs CURIOUS ----------------
      const door = (cx, o, vis) => {
        g.save();
        if (o > 0) {
          g.save(); g.globalAlpha = o; g.shadowColor = MINT; g.shadowBlur = 40; g.fillStyle = "rgba(125,255,196,0.85)"; g.fillRect(cx - 45, FLOOR - 200, 90, 200); g.restore();
          const pool = g.createRadialGradient(cx, FLOOR + 10, 5, cx, FLOOR + 10, 150); pool.addColorStop(0, "rgba(125,255,196," + 0.35 * o + ")"); pool.addColorStop(1, "rgba(125,255,196,0)");
          g.fillStyle = pool; g.beginPath(); g.ellipse(cx, FLOOR + 12, 150, 26, 0, 0, 7); g.fill();
        }
        g.globalAlpha = vis; const w = 90 * (1 - 0.82 * o);
        g.fillStyle = "#2b2f36"; g.fillRect(cx - 45, FLOOR - 200, w, 200);
        g.fillStyle = "#6a707b"; g.beginPath(); g.arc(cx - 45 + w - 12, FLOOR - 100, 5, 0, 7); g.fill();
        g.strokeStyle = "#5a606b"; g.lineWidth = 6; g.strokeRect(cx - 48, FLOOR - 203, 96, 203);
        g.restore();
      };
      const DOORS = [200, 390, 580, 770, 960, 1150, 1340];
      const WALK2 = 230;
      const Xc = (t) => WALK2 * Math.min(t, 6.2);
      const seg2 = (t) => {
        // left: he stays in his small circle of light; two doors wait in the dark
        spot(LX, 1, 120); door(75, 0, 0.22); door(MID - 72, 0, 0.22); floorLine(); divider();
        if (t < 5.6) {
          const p1 = Math.sin(Math.PI * prog(t, 1.6, 1.3)), p2 = Math.sin(Math.PI * prog(t, 3.9, 1.3));
          const f = p2 > 0 ? 1 : -1, reach = Math.max(p1, p2), shiver = 3 * Math.sin(t * 40);
          const moving = reach > 0.05 && reach < 0.95;
          const W = moving ? walk(t * 9, 0.5) : { lL: [0.06, -0.04], lR: [-0.06, -0.04] };
          fig(Object.assign({ x: LX + f * 95 * reach + shiver, f, lean: 0.12 * reach, neck: 0.45 * reach }, W, { aL: [0.75, -1.9], aR: [0.6, -1.95] }));
        } else {
          const e = eio(prog(t, 5.6, 0.5));
          fig(Object.assign({ x: LX - 20, f: 1, hipY: lerp(FLOOR - 153, FLOOR - 25, e), lean: 0.3 * e, neck: 0.5 * e, aL: [lerp(0.15, -0.35, e), lerp(0.25, 1.5, e)], aR: [lerp(-0.1, -0.3, e), lerp(0.25, 1.4, e)] }, e < 0.5 ? {} : sitGround));
        }
        txt("DOORS OPENED 0", LX, 1300, 28, "#9aa0aa", { ls: 2 });
        // right: he walks out of the light with a lantern; every door he reaches opens
        const X = Xc(t), sx = (x) => x - X + JX;
        g.save(); g.beginPath(); g.rect(MID + 2, 380, 1080 - MID, 1140); g.clip();
        spot(sx(0), 1, 120);
        let opened = 0;
        DOORS.forEach((d) => { const o = eo(prog(X, d - 70, 60)); if (X >= d - 25) opened++; const near = clamp(1 - Math.abs(sx(d) - JX) / 320, 0, 1); door(sx(d), o, 0.2 + 0.8 * Math.max(near, o)); });
        g.restore();
        floorLine(); divider();
        let F;
        if (t < 6.2) F = fig(Object.assign({ x: JX, f: 1, lean: 0.08 }, walk(t * 9, 1), { aR: [1.0, -0.35] }));
        else { const e = eio(prog(t, 6.2, 0.35)); F = fig({ x: JX, f: 1, neck: -0.15 * e, aL: [lerp(0.2, 2.6, e), 0.1], aR: [lerp(1.0, 2.9, e), lerp(-0.35, 0.05, e)] }); }
        g.save(); const lp = F.hR; const gl = g.createRadialGradient(lp[0], lp[1], 4, lp[0], lp[1], 170); gl.addColorStop(0, "rgba(125,255,196,0.30)"); gl.addColorStop(1, "rgba(125,255,196,0)"); g.fillStyle = gl; g.beginPath(); g.arc(lp[0], lp[1], 170, 0, 7); g.fill();
        g.shadowColor = MINT; g.shadowBlur = 25; g.fillStyle = MINT; g.beginPath(); g.arc(lp[0], lp[1] + 16, 11, 0, 7); g.fill(); g.restore();
        txt("DOORS OPENED " + opened, RX, 1300, 28, MINT, { ls: 2 });
        txt("SAFE", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("CURIOUS", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("GROWTH STARTS WHERE COMFORT ENDS.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
      };

      // ---------------- segment 3: EXCUSES vs REPS ----------------
      const EXC = ["TOO TIRED", "NO TIME", "TOO COLD", "BAD KNEE", "NOT TODAY", "BUSY WEEK", "TOO LATE", "NEXT MONTH"];
      const couch = (x) => { g.save(); g.fillStyle = "#33363e"; g.beginPath(); g.roundRect(x - 125, FLOOR - 100, 250, 46, 12); g.fill(); g.beginPath(); g.roundRect(x - 140, FLOOR - 215, 40, 175, 14); g.fill(); g.beginPath(); g.roundRect(x + 100, FLOOR - 140, 34, 86, 12); g.fill(); g.fillStyle = "#26282e"; g.fillRect(x - 118, FLOOR - 54, 14, 54); g.fillRect(x + 104, FLOOR - 54, 14, 54); g.restore(); };
      const rig = (lines, head, glowCol, blur) => {
        g.save(); g.strokeStyle = WHITE; g.fillStyle = WHITE; g.lineCap = "round"; g.lineJoin = "round"; g.lineWidth = 17; g.shadowColor = glowCol; g.shadowBlur = blur;
        lines.forEach((p) => { g.beginPath(); g.moveTo(p[0][0], p[0][1]); for (let i = 1; i < p.length; i++) g.lineTo(p[i][0], p[i][1]); g.stroke(); });
        g.beginPath(); g.arc(head[0], head[1], 30, 0, 7); g.fill(); g.restore();
      };
      const pushup = (xf, f, u, glowCol, blur) => {
        const yF = FLOOR - 9, dy = lerp(113, 41, u), Lb = 256, dx = Math.sqrt(Lb * Lb - dy * dy);
        const sho = [xf + f * dx, yF - dy], bx = (sho[0] - xf) / Lb, by = (sho[1] - yF) / Lb;
        const hip = [xf + bx * 144, yF + by * 144], knee = [xf + bx * 72, yF + by * 72];
        const head = [sho[0] + bx * 44, sho[1] + by * 44 - 14], hand = [sho[0] + f * 6, yF];
        const d = Math.hypot(hand[0] - sho[0], hand[1] - sho[1]), half = Math.min(d / 2, 56.5), k = Math.sqrt(57 * 57 - half * half);
        const mx = (sho[0] + hand[0]) / 2, my = (sho[1] + hand[1]) / 2, nx = -(hand[1] - sho[1]) / d, ny = (hand[0] - sho[0]) / d;
        let ex = mx + nx * k, ey = my + ny * k; if ((ex - mx) * f > 0) { ex = mx - nx * k; ey = my - ny * k; }
        rig([[[xf - f * 16, yF + 2], knee, hip, sho], [sho, [ex, ey], hand]], head, glowCol, blur);
      };
      const seg3 = (t) => {
        const day = Math.min(30, Math.floor(1 + 29 * prog(t, 0.2, 5.8))), pw = prog(t, 0.2, 5.8);
        spot(LX, 1); spot(RX, 1); floorLine(); divider();
        // left: on the couch, a new excuse on his sign every day
        couch(LX - 30);
        const F = fig(Object.assign({ x: LX - 20, f: 1, hipY: FLOOR - 118, lean: -0.32, neck: 0.15, aL: [0.5, 0.7], aR: [3.0 + 0.06 * Math.sin(t * 3), 0.1] }, sitLegs));
        const hx = F.hR[0], hy = F.hR[1];
        g.save(); g.strokeStyle = "#8a6a44"; g.lineWidth = 7; g.lineCap = "round"; g.beginPath(); g.moveTo(hx, hy + 10); g.lineTo(hx, hy - 70); g.stroke(); g.restore();
        const i = Math.floor(t / 0.8) % EXC.length, flip = eo(Math.min(1, (t % 0.8) / 0.14));
        g.save(); g.translate(hx, hy - 100); g.scale(1, Math.max(0.05, flip)); txt(EXC[i], 0, 0, 24, "#e6e7ea", { box: "rgba(60,63,72,0.97)", ls: 1 }); g.restore();
        txt("EXCUSES " + day, LX, 1300, 30, "#9aa0aa", { ls: 3 });
        // right: 50 push-ups a day for 30 days, and he starts to glow
        const glow = "rgba(255,138,61," + (0.35 + 0.55 * pw).toFixed(3) + ")", blur = 22 + 26 * pw;
        if (t < 6.0) pushup(RX + 150, -1, 0.5 - 0.5 * Math.cos(2 * Math.PI * 2 * t), glow, blur);
        else { const e = eio(prog(t, 6.0, 0.35)); fig({ x: RX + 10, f: -1, glowCol: glow, neck: -0.1 * e, hipY: lerp(FLOOR - 100, FLOOR - 153, e), aL: [lerp(0.2, 2.8, e), 0.1], aR: [lerp(0.1, 2.55, e), 0.15] }); }
        txt("PUSH-UPS " + (50 * day).toLocaleString("en-US"), RX, 1300, 30, ORANGE, { ls: 3 });
        txt("DAY " + day, MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("50 A DAY", MID, 815, 22, "#9aa0aa", { ls: 3 });
        txt("EXCUSES", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("REPS", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("EXCUSES DON'T BUILD MUSCLE.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
      };

      const SEGS = [seg1, seg2, seg3];
      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        const k = Math.min(SEGS.length - 1, Math.floor(t / SEG)), u = t - k * SEG;
        SEGS[k](u);
        drawLogo(g, 1, MID, 1000, 0.7, 0.5); // QUICK WHY watermark, centred
        txt("WHICH ONE ARE YOU?", MID, 300, 46, "#ffffff", { ls: 5 });
        // three little progress dashes under the question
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
