"""Dark Stickman 03 "Morning vs Night", 24 s, three 8 s side-by-side comparisons, hard cuts, loops.
1 SNOOZER vs RISER: 6:00 to 6:45; five snoozes vs up at the first alarm and 5.6 km run into the sunrise.
2 NIGHT SCROLLER vs SLEEPER: 10 PM to 6 AM; phone until 3 AM (3 h sleep, empty battery) vs 8 h (full battery).
3 REACTOR vs PLANNER: 9 AM to 5 PM; every notification pulls him around vs a list of three, done one by one.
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
      const GOLD = "#ffc94a", BLUE = "#7fb4ff", RED = "#ff5a5f", GREEN = "#7dff9a";
      const MT = FLOOR - 85; // mattress top
      const clk = (h, m) => { const hh = ((Math.floor(h) + 11) % 12) + 1; return hh + ":" + String(Math.floor(m)).padStart(2, "0") + (Math.floor(h) % 24 < 12 ? " AM" : " PM"); };
      const bed = (cx, hs, blanketTo) => {
        g.save(); g.fillStyle = "#2c2f36"; g.fillRect(cx - 150, MT + 30, 300, 22); g.fillRect(cx - 150, MT + 52, 12, FLOOR - MT - 52); g.fillRect(cx + 138, MT + 52, 12, FLOOR - MT - 52);
        g.fillStyle = "#454952"; g.beginPath(); g.roundRect(cx - 148, MT, 296, 32, 10); g.fill();
        const hx = hs > 0 ? cx + 150 : cx - 166; g.fillStyle = "#2c2f36"; g.beginPath(); g.roundRect(hx, MT - 90, 16, FLOOR - MT + 90, 6); g.fill();
        g.fillStyle = "#b9bcc4"; g.beginPath(); g.roundRect(hs > 0 ? cx + 78 : cx - 138, MT - 16, 60, 20, 8); g.fill(); g.restore();
      };
      const blanket = (cx, hs, cover) => { // cover 1 = up to the chin, 0.4 = only the legs
        const a = cx - hs * 142, b = cx + hs * lerp(-20, 78, cover); const x0 = Math.min(a, b), x1 = Math.max(a, b);
        g.save(); g.fillStyle = "#5d6270"; g.beginPath(); g.moveTo(x0, MT + 8); g.quadraticCurveTo(x0 + 10, MT - 40, (x0 + x1) / 2, MT - 42); g.quadraticCurveTo(x1 - 10, MT - 40, x1, MT + 8); g.closePath(); g.fill(); g.restore();
      };
      const glowLine = (pts, col) => { g.save(); g.strokeStyle = col || WHITE; g.lineCap = "round"; g.lineJoin = "round"; g.lineWidth = 17; g.shadowColor = "rgba(255,255,255,0.55)"; g.shadowBlur = 22; g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i < pts.length; i++) g.lineTo(pts[i][0], pts[i][1]); g.stroke(); g.restore(); };
      const headAt = (x, y) => { g.save(); g.fillStyle = WHITE; g.shadowColor = "rgba(255,255,255,0.55)"; g.shadowBlur = 22; g.beginPath(); g.arc(x, y, 30, 0, 7); g.fill(); g.restore(); };
      const lie = (cx, hs, t, reach) => { // asleep under the blanket; reach = 0..1 arm out to the nightstand
        const hy = MT - 26 + 1.5 * Math.sin(t * 2.4), hx = cx + hs * 104;
        glowLine([[cx + hs * 66, MT - 12], [cx - hs * 120, MT - 12]]);
        blanket(cx, hs, 1); headAt(hx, hy);
        if (reach > 0) { const sh = [cx + hs * 60, MT - 20], tgt = [cx + hs * 200, MT - 30 - 30 * Math.sin(Math.PI * reach)]; const e = [lerp(sh[0], tgt[0], 0.5), sh[1] - 34 * reach]; glowLine([sh, [lerp(sh[0], e[0], reach), lerp(sh[1], e[1], reach)], [lerp(sh[0], tgt[0], reach), lerp(sh[1], tgt[1], reach)]]); }
        return [hx, hy];
      };
      const nightstand = (x, label, ring, t, col) => {
        g.save(); g.fillStyle = "#2c2f36"; g.fillRect(x - 36, FLOOR - 78, 72, 78);
        const sx = ring ? 4 * Math.sin(t * 90) : 0; g.translate(x + sx, FLOOR - 98); g.fillStyle = "#15171b"; g.beginPath(); g.roundRect(-38, -20, 76, 40, 8); g.fill(); g.restore();
        txt(label, x + sx, FLOOR - 98, 18, col || RED, { ls: 1, glow: 12 });
        if (ring) { g.save(); g.strokeStyle = col || RED; g.lineWidth = 3; g.globalAlpha = 0.8; for (let k = 0; k < 2; k++) { const r = 30 + 14 * k + 8 * ((t * 6) % 1); g.beginPath(); g.arc(x, FLOOR - 98, r + 20, -2.4, -0.7); g.stroke(); } g.restore(); }
      };
      const zzz = (x, y, t, a) => { for (let k = 0; k < 3; k++) { const u = ((t * 0.7 + k / 3) % 1); txt("Z", x + 30 * u + 6 * Math.sin(u * 9), y - 110 * u, 18 + 16 * u, "#cfd2d8", { a: a * Math.sin(Math.PI * u) * 0.9, ls: 0 }); } };
      const chair = (x, f) => { g.save(); g.strokeStyle = "#4a4e57"; g.lineWidth = 10; g.lineCap = "round"; g.beginPath(); g.moveTo(x - 50 * f, FLOOR); g.lineTo(x - 50 * f, FLOOR - 112); g.lineTo(x + 50 * f, FLOOR - 112); g.lineTo(x + 50 * f, FLOOR); g.moveTo(x - 58 * f, FLOOR - 112); g.lineTo(x - 58 * f, FLOOR - 250); g.stroke(); g.restore(); };
      const battery = (x, y, lvl, col) => { g.save(); g.strokeStyle = col; g.lineWidth = 5; g.shadowColor = col; g.shadowBlur = 14; g.strokeRect(x - 34, y - 17, 62, 34); g.fillStyle = col; g.fillRect(x + 30, y - 7, 7, 14); g.fillRect(x - 28, y - 11, 50 * lvl, 22); g.restore(); };

      // ---------------- segment 1: SNOOZER vs RISER ----------------
      const RINGS = [0, 1.4, 2.8, 4.2, 5.6];
      const seg1 = (t) => {
        const m = 45 * prog(t, 0.1, 6.6), time = clk(6, m);
        // the sun comes up on the right side only
        const sun = prog(t, 1.0, 5.5);
        g.save(); g.beginPath(); g.rect(MID + 2, 380, 1080 - MID, FLOOR - 380); g.clip();
        const sg = g.createRadialGradient(930, FLOOR, 20, 930, FLOOR, 620); sg.addColorStop(0, "rgba(255,170,70," + 0.55 * sun + ")"); sg.addColorStop(1, "rgba(255,120,40,0)"); g.fillStyle = sg; g.fillRect(MID, 380, 540, FLOOR - 380);
        g.fillStyle = "rgba(255,201,74," + sun + ")"; g.shadowColor = GOLD; g.shadowBlur = 40; g.beginPath(); g.arc(925, FLOOR + 70 - 190 * sun, 62, 0, 7); g.fill(); g.restore();
        spot(LX, 1); spot(RX, 1 - 0.6 * sun); floorLine(); divider();
        // left: five alarms, five snoozes
        const ringing = (r) => t >= r && t < r + 0.45;
        let snoozes = 0, reach = 0; RINGS.forEach((r) => { if (t >= r + 0.45) snoozes++; if (t > r + 0.15 && t < r + 0.8) reach = Math.sin(Math.PI * prog(t, r + 0.15, 0.65)); });
        bed(LX - 20, 1); nightstand(LX + 185, time, RINGS.some(ringing), t);
        const hd = lie(LX - 20, 1, t, reach); if (!RINGS.some((r) => t > r - 0.1 && t < r + 0.9)) zzz(hd[0] - 20, hd[1] - 40, t, 1);
        txt("SNOOZES " + snoozes, LX, 1300, 30, "#9aa0aa", { ls: 3 });
        // right: one alarm, up, out, running into the sunrise
        const X = Math.max(0, t - 1.35) * 230, sx = (x) => x - X;
        g.save(); g.beginPath(); g.rect(MID + 2, 380, 1080 - MID, 1140); g.clip();
        bed(sx(RX + 20), -1); nightstand(sx(RX - 185), t < 0.45 ? time : "OFF", t < 0.45, t, t < 0.45 ? RED : "#5a606b");
        if (t < 0.55) lie(RX + 20, -1, t, Math.sin(Math.PI * prog(t, 0.1, 0.5))); else blanket(sx(RX + 20), -1, 0.35);
        g.fillStyle = "rgba(255,255,255,0.28)"; for (let k = -2; k < 8; k++) { const x = ((k * 110 - X) % 1100 + 1100) % 1100 + MID; g.fillRect(x, FLOOR + 14, 40, 3); }
        g.restore();
        if (t >= 0.55 && t < 1.05) fig(Object.assign({ x: RX - 30, f: 1, hipY: MT - 4, lean: 0.1, neck: 0.1, aL: [0.4, 0.3], aR: [0.2, 0.3] }, sitLegs));
        else if (t >= 1.05 && t < 1.35) { const e = eo(prog(t, 1.05, 0.3)); fig({ x: RX - 30, f: 1, aL: [lerp(0.2, 2.8, e), 0.1], aR: [lerp(0.1, 2.6, e), 0.1] }); }
        else if (t >= 1.35) fig(Object.assign({ x: RX - 30, f: 1, lean: 0.18 }, walk(t * 14, 1.15)));
        const km = Math.max(0, (m - 3) / 7.5);
        txt("KM RUN " + km.toFixed(1), RX, 1300, 30, GOLD, { ls: 3 });
        txt(time, MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("SNOOZER", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("RISER", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("WIN THE MORNING, WIN THE DAY.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
      };

      // ---------------- segment 2: NIGHT SCROLLER vs SLEEPER ----------------
      const seg2 = (t) => {
        const h = 22 + 8 * prog(t, 0.2, 6.0), time = clk(h, (h % 1) * 60), wake = t >= 6.25;
        spot(LX, 0.55); spot(RX, 0.55); floorLine(); divider();
        // left: sitting up in bed on the phone until 3 AM, then 3 hours of sleep
        const T_SLEEP = 0.2 + 6.0 * 5 / 8;
        bed(LX - 20, 1); nightstand(LX + 185, time, false, t, "#5a606b");
        if (wake) {
          const F = fig(Object.assign({ x: LX + 20, f: -1, hipY: MT - 4, lean: 0.3, neck: 0.85, aL: [0.15, 0.2], aR: [0.05, 0.2] }, sitLegs));
          blanket(LX - 20, 1, 0.35); battery(F.head[0], F.head[1] - 85, 0.15, RED);
        } else if (t < T_SLEEP) {
          const flick = Math.abs(Math.sin(t * 7));
          const F = fig({ x: LX + 60, f: -1, hipY: MT - 6, lean: -0.25, neck: 0.55, lL: [1.57, 0], lR: [1.5, 0.05], aL: [0.85, -1.95], aR: [0.7, -1.8 + 0.15 * flick] });
          blanket(LX - 20, 1, 0.4);
          g.save(); g.translate(F.hL[0] - 10, F.hL[1] - 16); g.rotate(0.5); g.shadowColor = BLUE; g.shadowBlur = 40; g.fillStyle = "#cfe3ff"; g.fillRect(-12, -22, 24, 44); g.restore();
          g.save(); const gl = g.createRadialGradient(F.head[0], F.head[1], 5, F.head[0], F.head[1], 140); gl.addColorStop(0, "rgba(127,180,255,0.38)"); gl.addColorStop(1, "rgba(127,180,255,0)"); g.fillStyle = gl; g.beginPath(); g.arc(F.head[0], F.head[1], 140, 0, 7); g.fill(); g.restore();
        } else { const hd = lie(LX - 20, 1, t, 0); zzz(hd[0] - 20, hd[1] - 40, t, prog(t, T_SLEEP + 0.2, 0.4)); }
        const sl = Math.max(0, h - 27);
        txt("SLEEP " + Math.floor(sl + 1e-6) + " H", LX, 1300, 30, "#9aa0aa", { ls: 3 });
        // right: asleep at 10 PM, 8 hours
        bed(RX + 20, -1); nightstand(RX - 185, time, false, t, "#5a606b");
        if (wake) { const e = eo(prog(t, 6.25, 0.3)); const F = fig({ x: RX + 30, f: -1, neck: -0.15, aL: [lerp(0.2, 2.9, e), 0.1], aR: [lerp(0.1, 2.7, e), 0.1] }); blanket(RX + 20, -1, 0.3); battery(F.head[0], F.head[1] - 120, 1, GREEN); }
        else { const hd = lie(RX + 20, -1, t, 0); zzz(hd[0] - 10, hd[1] - 40, t, 1); }
        txt("SLEEP " + Math.floor(h - 22 + 1e-6) + " H", RX, 1300, 30, BLUE, { ls: 3 });
        txt(time, MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("NIGHT SCROLLER", LX, 650, 30, "#d9dbe0", { ls: 5 }); txt("SLEEPER", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("YOUR NIGHT DECIDES YOUR DAY.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.4, 0.4)), ls: 2 });
      };

      // ---------------- segment 3: REACTOR vs PLANNER ----------------
      const PINGS = ["NEW MESSAGE", "3 LIKES", "BREAKING NEWS", "SALE -50%", "REPLY?", "TRENDING", "NEW FOLLOWER", "REMINDER", "LIVE NOW", "2 MENTIONS"];
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const TASKS = [["WORKOUT", 2.0], ["DEEP WORK", 4.0], ["CALL MOM", 5.8]];
      const seg3 = (t) => {
        const h = 9 + 8 * prog(t, 0.2, 6.0), time = clk(h, (h % 1) * 60);
        spot(LX, 1); spot(RX, 1); floorLine(); divider();
        // left: every ping pulls him somewhere else
        const RATE = 0.32, last = Math.floor(t / RATE);
        let lastX = LX;
        const bubbles = [];
        for (let k = Math.max(0, last - 3); k <= last; k++) { const u = t - k * RATE; if (u < 0 || u > 1.0) continue; const bx = 120 + 220 * hash(k), by = 820 + 330 * hash(k + 50); bubbles.push([PINGS[k % PINGS.length], bx, by, u]); if (k === last) lastX = bx; }
        const turn = lastX < LX - 10 ? -1 : 1, jerk = Math.max(0, 1 - (t % RATE) / 0.12);
        const F = fig({ x: LX - 10, f: turn, lean: 0.06 * jerk, neck: -0.25 * jerk + 0.15, aL: [0.75, -1.9], aR: [0.4 + 0.3 * jerk, -0.6] });
        g.save(); g.translate(F.hL[0] + 8 * turn, F.hL[1] - 16); g.shadowColor = RED; g.shadowBlur = 20; g.fillStyle = "#e8eef8"; g.fillRect(-11, -20, 22, 40); g.fillStyle = RED; g.beginPath(); g.arc(11, -20, 8, 0, 7); g.fill(); g.restore();
        bubbles.forEach(([s, x, y, u]) => { g.save(); g.translate(x, y); const sc = bko(prog(u, 0, 0.18)); g.scale(sc, sc); txt(s, 0, 0, 18, "#ffffff", { box: "rgba(255,90,95,0.92)", ls: 1, a: 1 - prog(u, 0.7, 0.3) }); g.restore(); });
        txt("TASKS DONE 0", LX, 1300, 30, "#9aa0aa", { ls: 3 });
        // right: a list of three, done one by one
        const bx = 860, by = 800; g.save(); g.fillStyle = "#1a1c21"; g.strokeStyle = "#4a4e57"; g.lineWidth = 4; g.beginPath(); g.roundRect(bx - 100, by - 40, 200, 150, 10); g.fill(); g.stroke(); g.restore();
        txt("TODAY", bx, by - 18, 18, "#9aa0aa", { ls: 3 });
        let done = 0;
        TASKS.forEach(([s, tt], i) => {
          const y = by + 16 + i * 34, ck = t >= tt; if (ck) done++;
          g.save(); g.strokeStyle = "#8a909a"; g.lineWidth = 3; g.strokeRect(bx - 86, y - 11, 22, 22); g.restore();
          txt(s, bx - 52, y, 18, ck ? "#6c717b" : "#e6e7ea", { al: "left", ls: 1 });
          if (ck) { const e = eo(prog(t, tt, 0.2)); g.save(); g.strokeStyle = GREEN; g.shadowColor = GREEN; g.shadowBlur = 12; g.lineWidth = 5; g.lineCap = "round"; g.beginPath(); g.moveTo(bx - 82, y); g.lineTo(bx - 76, y + 7 * Math.min(1, e * 2)); if (e > 0.5) g.lineTo(lerp(bx - 76, bx - 62, (e - 0.5) * 2), y + 7 - lerp(0, 20, (e - 0.5) * 2)); g.stroke();
            g.globalAlpha = 0.7; g.fillStyle = "#6c717b"; g.fillRect(bx - 52, y - 1, 120 * e, 3); g.restore(); }
        });
        const tick = (tt) => Math.sin(Math.PI * prog(t, tt - 0.3, 0.45));
        const tk = Math.max(...TASKS.map(([, tt]) => tick(tt)));
        const PX = RX - 90;
        if (tk > 0.02) fig({ x: PX + 40, f: 1, aR: [lerp(0.2, 2.3, tk), 0.2], aL: [0.2, 0.2] });
        else if (t < 1.75) { const u = 0.5 - 0.5 * Math.cos(t * 2 * Math.PI * 1.4); fig({ x: PX + 40, f: 1, lean: 0.45 * u, neck: -0.2 * u, aL: [1.5 * u + 0.1, 0], aR: [1.4 * u + 0.1, 0], lL: [lerp(0.05, 1.45, u), lerp(-0.05, -2.2, u)], lR: [lerp(-0.05, 1.35, u), lerp(-0.05, -2.1, u)] }); }
        else if (t < 3.75) {
          chair(PX, 1); g.save(); g.fillStyle = "#3a3d44"; g.fillRect(PX + 70, FLOOR - 150, 130, 10); g.fillRect(PX + 185, FLOOR - 140, 8, 140); g.fillStyle = "#cfe3ff"; g.shadowColor = "#cfe3ff"; g.shadowBlur = 25; g.save(); g.translate(PX + 140, FLOOR - 152); g.rotate(-0.25); g.fillRect(-4, -48, 8, 48); g.restore(); g.fillStyle = "#8a909a"; g.shadowBlur = 0; g.fillRect(PX + 92, FLOOR - 156, 50, 6); g.restore();
          const ty = Math.sin(t * 30);
          fig(Object.assign({ x: PX, f: 1, hipY: FLOOR - 118, lean: 0.12, neck: 0.2, aL: [1.2 + 0.05 * ty, -0.5], aR: [1.1 - 0.05 * ty, -0.4] }, sitLegs));
        } else if (t < 5.55) {
          const F = fig(Object.assign({ x: PX + 40 + 25 * Math.sin((t - 3.75) * 2), f: Math.cos((t - 3.75) * 2) > 0 ? 1 : -1, aR: [2.0, 2.3], aL: [0.3 + 0.2 * Math.sin(t * 5), 0.5] }, walk(t * 4, 0.25)));
          g.save(); g.translate(F.hR[0], F.hR[1]); g.fillStyle = "#e8eef8"; g.shadowColor = GREEN; g.shadowBlur = 14; g.fillRect(-8, -18, 16, 36); g.restore();
        } else { const e = eo(prog(t, 6.15, 0.3)); fig({ x: PX + 40, f: 1, aL: [lerp(0.2, 2.8, e), 0.1], aR: [lerp(0.1, 2.6, e), 0.1] }); }
        txt("TASKS DONE " + done, RX, 1300, 30, GREEN, { ls: 3 });
        txt(time, MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("REACTOR", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("PLANNER", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("PLAN YOUR DAY OR IT PLANS YOU.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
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
