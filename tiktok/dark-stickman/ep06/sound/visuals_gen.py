"""Dark Stickman 06 "Focus", 24 s, a 1 s flash-forward cold open + three side-by-side comparisons, hard cuts, loops.
0 FLASH-FORWARD (0-1 s): the payoff of comparison 3 (the paper bursting into flame, 41 vs 233 degrees), then a hard cut.
  Comparison 3 ends on the same fire, so the loop back to frame 0 is seamless.
1 MULTITASKER vs FOCUSED (1-8 s): one hour, five tasks. Switching back and forth costs up to 40% of the time (APA),
  so five bars stop at 36% (0 done) vs three tasks done one after another.
2 NOTIFICATIONS ON vs OFF (8-16 s): a 9-to-5 day; 12 pings, each about 23 min to get back into the task (Gloria Mark,
  UC Irvine): 8 h - 12 x 23 min = 3 h 24 min focused vs 8 h.
3 SCATTERED vs FOCUSED (16-24 s): the same sunlight through the same magnifying glass; moved around the paper only
  gets warm, held still it reaches 233 C (451 F) and the paper ignites.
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
      const GOLD = "#ffc94a", GREEN = "#7dff9a", RED = "#ff5a4e", BLUE = "#4aa8ff", ORANGE = "#ff8a2a";
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const FF = 1.0; // flash-forward cold open length
      const HIP_Y = FLOOR - 144 - 9;
      // two-bone arm IK: angles for fig() so the hand lands on (tx, ty); the elbow bends downward
      const reach = (x, f, lean, tx, ty) => {
        const ua = LEN.ua, fa = LEN.fa;
        const sx = x + f * Math.sin(lean) * LEN.to, sy = HIP_Y - Math.cos(lean) * LEN.to;
        let dx = f * (tx - sx), dy = ty - sy, d = Math.hypot(dx, dy); const dm = ua + fa - 2;
        if (d > dm) { dx *= dm / d; dy *= dm / d; d = dm; }
        const th = Math.atan2(dx, dy), al = Math.acos(clamp((ua * ua + d * d - fa * fa) / (2 * ua * d), -1, 1));
        const a = th - al, ex = Math.sin(a) * ua, ey = Math.cos(a) * ua;
        return [a - lean, Math.atan2(dx - ex, dy - ey) - a];
      };

      // ---------------- segment 1: MULTITASKER vs FOCUSED (7 s, after the cold open) ----------------
      const TASKS = ["EMAIL", "REPORT", "SLIDES", "CODE", "CALLS"];
      const BY = (i) => 870 + i * 66, BW = 180, BH = 26;
      const W0 = 0.2, WD = 5.0, SLOT = WD / 15; // one hour of work; the multitasker switches 15 times
      const taskBars = (x0, fills, active, done, warn) => {
        for (let i = 0; i < 5; i++) {
          const y = BY(i);
          txt(TASKS[i], x0, y - 22, 16, i === active ? "#ffffff" : "#7d828c", { al: "left", ls: 2 });
          g.save(); g.fillStyle = "#1b1d22"; g.strokeStyle = i === active ? (warn ? RED : "rgba(255,255,255,0.75)") : "#3a3d44"; g.lineWidth = i === active ? 3 : 2;
          g.beginPath(); g.roundRect(x0, y - 6, BW, BH, 6); g.fill(); g.stroke();
          const f = clamp(fills[i], 0, 1);
          if (f > 0.002) { g.fillStyle = done[i] ? GREEN : GOLD; g.shadowColor = g.fillStyle; g.shadowBlur = 12; g.beginPath(); g.roundRect(x0 + 3, y - 3, (BW - 6) * f, BH - 6, 4); g.fill(); }
          g.restore();
          if (done[i]) txt("✓", x0 + BW + 24, y + 7, 28, GREEN, { glow: 12, a: eo(prog(done[i], 0, 0.15)) });
        }
      };
      const ORDER = [0, 3, 1, 4, 2, 1, 4, 0, 2, 3, 2, 0, 3, 1, 4]; // every task gets three turns
      const seg1 = (t) => {
        spot(LX, 1); spot(RX, 1); floorLine(); divider();
        const w = clamp(t - W0, 0, WD);
        // left: 15 turns of 4 min; the first 40% of each turn is spent getting back into the task
        const fillsL = [0, 0, 0, 0, 0];
        const k = Math.min(14, Math.floor(w / SLOT)), su = (w - k * SLOT) / SLOT;
        for (let j = 0; j <= k; j++) { const part = j < k ? 1 : su; fillsL[ORDER[j]] += 0.36 * SLOT * clamp((part - 0.4) / 0.6, 0, 1); } // 60% of each turn at 0.6 tasks/s
        const working = t > W0 && t < W0 + WD, act = working ? ORDER[k] : -1, warn = working && su < 0.4;
        taskBars(215, fillsL, act, [0, 0, 0, 0, 0], warn);
        const tgtL = act >= 0 ? [215 + 6, BY(act) + 6] : [215 - 30, 1080];
        const prevT = k > 0 && working ? [221, BY(ORDER[k - 1]) + 6] : tgtL, mv = eo(clamp(su / 0.25, 0, 1));
        const hx = lerp(prevT[0], tgtL[0], mv), hy = lerp(prevT[1], tgtL[1], mv);
        fig({ x: 120, f: 1, neck: working ? 0.25 * Math.sin(t * 13) : 0.1, aR: reach(120, 1, 0, hx, hy), aL: [0.25 + (working ? 0.3 * Math.abs(Math.sin(t * 9)) : 0), 0.4] });
        // right: the same hour, one task at a time: 20 min each, three done
        const fillsR = [0, 0, 0, 0, 0], doneR = [0, 0, 0, 0, 0], per = WD / 3;
        for (let i = 0; i < 3; i++) { fillsR[i] = clamp((w - i * per) / per, 0, 1); if (fillsR[i] >= 1) doneR[i] = Math.max(1e-3, w - (i + 1) * per); }
        const cur = Math.min(2, Math.floor(w / per));
        taskBars(760, fillsR, working ? cur : -1, doneR, false);
        const fr = working ? (w - cur * per) / per : 1;
        const rh = working ? [760 + 8 + 160 * fr * 0.15 + 3 * Math.sin(t * 30), BY(cur) + 6] : [700, 1080];
        fig({ x: 665, f: 1, neck: 0.15, aR: reach(665, 1, 0, rh[0], rh[1]), aL: t > W0 + WD ? [lerp(0.25, 2.3, eo(prog(t, W0 + WD, 0.3))), 0.1] : [0.25, 0.4] });
        const doneN = doneR.filter((d) => d > 0).length;
        txt("DONE 0/5", LX, 1300, 30, "#9aa0aa", { ls: 3 });
        txt("DONE " + doneN + "/5", RX, 1300, 30, GREEN, { ls: 3, glow: doneN ? 10 : 0 });
        txt("MIN " + Math.round(60 * w / WD), MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("1 HOUR", MID, 815, 22, "#9aa0aa", { ls: 3 });
        txt("MULTITASKER", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("FOCUSED", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("ONE THING AT A TIME.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 5.4, 0.4)), ls: 2 });
      };

      // ---------------- segment 2: NOTIFICATIONS ON vs OFF (9 AM to 5 PM) ----------------
      const D0 = 0.2, DD = 6.0, MPS = 480 / DD; // 480 minutes in 6 s
      const PINGS = Array.from({ length: 12 }, (_, i) => 0.3 + 0.5 * i);
      const clock = (m) => { const h = 9 + Math.floor(m / 60), mm = Math.floor(m % 60); return ((h - 1) % 12 + 1) + ":" + String(mm).padStart(2, "0") + (h < 12 ? " AM" : " PM"); };
      const hm = (m) => Math.floor(m / 60) + "H " + String(Math.floor(m % 60)).padStart(2, "0") + "M";
      const desk = (x0, x1) => { g.save(); g.fillStyle = "#3a3d44"; g.fillRect(x0, 1050, x1 - x0, 10); g.fillStyle = "#2a2c31"; g.fillRect(x0 + 14, 1060, 8, FLOOR - 1060); g.fillRect(x1 - 22, 1060, 8, FLOOR - 1060); g.restore(); };
      const laptop = (x, lines, glow) => {
        g.save(); g.fillStyle = "#5a5e68"; g.fillRect(x, 1044, 96, 6);
        g.fillStyle = "#15171b"; g.strokeStyle = "#6c717b"; g.lineWidth = 3; g.beginPath(); g.roundRect(x + 4, 966, 88, 72, 5); g.fill(); g.stroke();
        g.fillStyle = "rgba(200,225,255," + (0.1 + 0.22 * glow) + ")"; g.shadowColor = "rgba(160,200,255,0.8)"; g.shadowBlur = 22 * glow; g.fillRect(x + 9, 971, 78, 62); g.shadowBlur = 0;
        g.fillStyle = "rgba(255,255,255,0.8)";
        for (let i = 0; i < Math.ceil(lines); i++) { const full = 34 + 32 * hash(i * 3.1), wd = i < Math.floor(lines) ? full : full * (lines % 1); g.fillRect(x + 14, 977 + i * 6.6, wd, 2.6); }
        g.restore();
      };
      const phoneFlat = (x, lit, off) => {
        g.save(); g.fillStyle = "#23262c"; g.beginPath(); g.roundRect(x - 17, 1039, 34, 10, 3); g.fill();
        if (lit > 0) { g.fillStyle = BLUE; g.shadowColor = BLUE; g.shadowBlur = 25 * lit; g.globalAlpha = lit; g.fillRect(x - 14, 1037, 28, 3); }
        g.restore();
        if (off) txt("OFF", x, 1016, 15, "#7d828c", { ls: 2 });
      };
      const seg2 = (t) => {
        spot(LX, 1); spot(RX, 1); floorLine(); divider();
        const m = clamp((t - D0) * MPS, 0, 480);
        // left: every ping pulls him out; 23 min until he is back in the task
        let lost = 0; for (const p of PINGS) { const pm = (p - D0) * MPS; lost += clamp(m - pm, 0, 23); }
        const focL = m - lost;
        desk(215, 435); laptop(270, Math.min(8, focL / 60), 0.6);
        let ph = -1, pk = -1; for (let i = 0; i < PINGS.length; i++) if (t >= PINGS[i] && t < PINGS[i] + 0.5) { ph = t - PINGS[i]; pk = i; }
        const PX = 237;
        const ring = ph >= 0 && ph < 0.14 ? 1 : 0, held = ph >= 0.1 && ph < 0.42;
        const pickup = ph < 0 ? 0 : ph < 0.1 ? eo(ph / 0.1) * 0.5 : ph < 0.16 ? 0.5 + 0.5 * eo((ph - 0.1) / 0.06) : ph < 0.36 ? 1 : ph < 0.46 ? 1 - eo((ph - 0.36) / 0.1) : 0;
        const ppos = [lerp(PX, 258, pickup), lerp(1040, 955, pickup)];
        const lean = 0.25, typ = [290 + 8 * Math.sin(t * 31), 1038 - 4 * Math.abs(Math.sin(t * 27))];
        const hand = ph >= 0 && ph < 0.46 ? (ph < 0.1 ? [lerp(typ[0], PX, eo(ph / 0.1)), lerp(typ[1], 1036, eo(ph / 0.1))] : [ppos[0], ppos[1] + 14]) : typ;
        fig({ x: 175, f: 1, lean, neck: held ? 0.45 : 0.15, aR: reach(175, 1, lean, hand[0], hand[1]), aL: reach(175, 1, lean, 300 + 6 * Math.sin(t * 29 + 1), 1040) });
        if (pickup > 0.02) { g.save(); g.translate(ppos[0], ppos[1]); g.rotate(lerp(-Math.PI / 2, -0.2, pickup)); g.fillStyle = "#23262c"; g.beginPath(); g.roundRect(-10, -17, 20, 34, 4); g.fill(); g.fillStyle = BLUE; g.shadowColor = BLUE; g.shadowBlur = 24; g.fillRect(-7, -14, 14, 28); g.restore(); }
        else phoneFlat(PX, ring ? 1 : 0.15, false);
        if (ring) for (let r = 0; r < 2; r++) { const q = (ph / 0.14 + r * 0.5) % 1; g.save(); g.strokeStyle = BLUE; g.globalAlpha = 1 - q; g.lineWidth = 4; g.beginPath(); g.arc(PX, 1036, 16 + 46 * q, Math.PI * 1.1, Math.PI * 1.9); g.stroke(); g.restore(); }
        if (pk >= 0) txt("-23 MIN", 330, 900 - 70 * eo(ph / 0.5), 26, RED, { a: 1 - prog(ph, 0.3, 0.2), ls: 2, glow: 10 });
        // right: notifications off, the phone stays face down
        desk(725, 945); laptop(780, Math.min(8, m / 60), 0.8);
        phoneFlat(745, 0, t > 0.3);
        fig({ x: 685, f: 1, lean, neck: 0.15, aR: reach(685, 1, lean, 800 + 8 * Math.sin(t * 33 + 2), 1038 - 4 * Math.abs(Math.sin(t * 25))), aL: reach(685, 1, lean, 812 + 6 * Math.sin(t * 28), 1040) });
        txt("FOCUSED " + hm(focL), LX, 1300, 28, "#9aa0aa", { ls: 2 });
        txt("FOCUSED " + hm(m), RX, 1300, 28, BLUE, { ls: 2, glow: 8 });
        txt(clock(m), MID, 760, 30, "#ffffff", { ls: 3, box: "rgba(20,22,26,0.9)" });
        txt("WORKDAY", MID, 815, 22, "#9aa0aa", { ls: 3 });
        txt("NOTIFICATIONS ON", LX, 650, 29, "#d9dbe0", { ls: 4 }); txt("NOTIFICATIONS OFF", RX, 650, 29, "#d9dbe0", { ls: 4 });
        txt("EVERY PING = 23 MIN TO REFOCUS.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 1 });
      };

      // ---------------- segment 3: SCATTERED vs FOCUSED (the same sun, the same lens) ----------------
      const IGN = 5.5;
      const sun = (x) => {
        g.save(); const gr = g.createRadialGradient(x, 470, 4, x, 470, 120); gr.addColorStop(0, "rgba(255,236,170,0.55)"); gr.addColorStop(1, "rgba(255,236,170,0)");
        g.fillStyle = gr; g.beginPath(); g.arc(x, 470, 120, 0, 7); g.fill(); g.fillStyle = "#fff3c4"; g.shadowColor = "#ffd76a"; g.shadowBlur = 40; g.beginPath(); g.arc(x, 470, 30, 0, 7); g.fill(); g.restore();
      };
      const lens = (hx, hy, lx, ly) => {
        g.save(); g.strokeStyle = "#7a5434"; g.lineWidth = 9; g.lineCap = "round"; g.beginPath(); g.moveTo(hx, hy); g.lineTo(lerp(hx, lx, 0.55), lerp(hy, ly, 0.55)); g.stroke();
        g.fillStyle = "rgba(190,225,255,0.22)"; g.strokeStyle = "#c9ccd3"; g.lineWidth = 6; g.beginPath(); g.ellipse(lx, ly, 36, 12, 0, 0, 7); g.fill(); g.stroke();
        g.strokeStyle = "rgba(255,255,255,0.7)"; g.lineWidth = 2; g.beginPath(); g.ellipse(lx - 8, ly - 3, 16, 4, 0, Math.PI, Math.PI * 1.7); g.stroke(); g.restore();
      };
      const beam = (sx, lx, ly, fx, spot_r, k) => {
        g.save(); g.fillStyle = "rgba(255,240,190,0.10)"; g.beginPath(); g.moveTo(sx - 30, 500); g.lineTo(sx + 30, 500); g.lineTo(lx + 36, ly); g.lineTo(lx - 36, ly); g.closePath(); g.fill();
        const gr = g.createLinearGradient(0, ly, 0, FLOOR); gr.addColorStop(0, "rgba(255,240,190,0.12)"); gr.addColorStop(1, "rgba(255,240,190," + (0.15 + 0.4 * k) + ")");
        g.fillStyle = gr; g.beginPath(); g.moveTo(lx - 34, ly); g.lineTo(lx + 34, ly); g.lineTo(fx + spot_r, FLOOR - 6); g.lineTo(fx - spot_r, FLOOR - 6); g.closePath(); g.fill();
        g.fillStyle = "rgba(255,250,220," + (0.35 + 0.6 * k) + ")"; g.shadowColor = "#ffe38a"; g.shadowBlur = 10 + 30 * k; g.beginPath(); g.ellipse(fx, FLOOR - 6, spot_r, Math.max(2, spot_r * 0.3), 0, 0, 7); g.fill(); g.restore();
      };
      const paper = (x, w, char) => {
        g.save(); g.fillStyle = "#e9e6dc"; g.beginPath(); g.moveTo(x - w, FLOOR - 1); g.lineTo(x + w, FLOOR - 1); g.lineTo(x + w - 14, FLOOR - 9); g.lineTo(x - w + 14, FLOOR - 9); g.closePath(); g.fill();
        if (char > 0) { g.fillStyle = "rgba(40,22,10," + Math.min(0.9, char * 1.2) + ")"; g.beginPath(); g.ellipse(x, FLOOR - 5, 6 + 30 * char, 3 + 3 * char, 0, 0, 7); g.fill(); }
        g.restore();
      };
      const flame = (x, y, h, t) => {
        if (h <= 0) return;
        g.save(); g.globalCompositeOperation = "lighter";
        const gl = g.createRadialGradient(x, y - h * 0.3, 5, x, y - h * 0.3, h * 1.3); gl.addColorStop(0, "rgba(255,140,40,0.45)"); gl.addColorStop(1, "rgba(255,90,20,0)");
        g.fillStyle = gl; g.beginPath(); g.arc(x, y - h * 0.3, h * 1.3, 0, 7); g.fill();
        for (let i = 0; i < 7; i++) {
          const ox = (i - 3) * 13 * (h / 120), hh = h * (0.55 + 0.45 * hash(i + 1)) * (0.8 + 0.2 * Math.sin(t * 11 + i * 1.7)), ww = 16 * (h / 120) + 8, sway = 8 * Math.sin(t * 7 + i);
          const gr = g.createLinearGradient(0, y, 0, y - hh); gr.addColorStop(0, "rgba(255,240,170,0.95)"); gr.addColorStop(0.45, "rgba(255,150,40,0.8)"); gr.addColorStop(1, "rgba(255,60,20,0)");
          g.fillStyle = gr; g.beginPath(); g.moveTo(x + ox - ww, y); g.quadraticCurveTo(x + ox - ww, y - hh * 0.5, x + ox + sway, y - hh); g.quadraticCurveTo(x + ox + ww, y - hh * 0.5, x + ox + ww, y); g.closePath(); g.fill();
        }
        for (let i = 0; i < 22; i++) { const p = (t * 1.2 + hash(i + 40)) % 1; g.fillStyle = "rgba(255,200,90," + (1 - p) + ")"; g.beginPath(); g.arc(x + (hash(i + 7) - 0.5) * 90 * p + 10 * Math.sin(t * 5 + i), y - h * 0.4 - 280 * p, 3.2 * (1 - p) + 1, 0, 7); g.fill(); }
        g.restore();
      };
      const smoke = (x, t, a) => { if (a <= 0) return; g.save(); g.strokeStyle = "rgba(170,170,175," + 0.45 * a + ")"; g.lineWidth = 5; g.lineCap = "round"; for (let i = 0; i < 3; i++) { const p = (t * 0.9 + i / 3) % 1; g.globalAlpha = 1 - p; g.beginPath(); for (let s = 0; s <= 10; s++) { const yy = FLOOR - 10 - s * 9 - p * 80; const xx = x + 10 * Math.sin(s * 0.7 + t * 4 + i * 2); s ? g.lineTo(xx, yy) : g.moveTo(xx, yy); } g.stroke(); } g.restore(); };
      const tempR = (t) => (t >= IGN ? 233 : 20 + 213 * Math.pow(prog(t, 0.3, IGN - 0.3), 1.6));
      const tempL = (t) => 20 + 21 * eo(prog(t, 0.3, 5.0));
      const seg3 = (t, ff) => {
        sun(LX); sun(RX); floorLine(); divider();
        // left: the lens never stays in one place, so the spot wanders and never gets hot
        const lean = 0.05, wx = 42 * Math.sin(t * 2.3) + 26 * Math.sin(t * 5.1 + 1), wy = 18 * Math.sin(t * 3.7);
        const hL = [270 + wx, 1030 + wy], lL = [hL[0] + 50, hL[1] + 42];
        paper(325, 70, 0);
        beam(LX, lL[0], lL[1], lL[0] + 0.15 * wx, 10 + 1.2 * Math.abs(wy), 0.15);
        fig({ x: 175, f: 1, lean, neck: 0.3 + 0.15 * Math.sin(t * 6), aR: reach(175, 1, lean, hL[0], hL[1]), aL: [0.25 + 0.25 * Math.abs(Math.sin(t * 4)), 0.4] });
        lens(hL[0], hL[1], lL[0], lL[1]);
        // right: held still over one spot
        const TR = tempR(t), hot = prog(TR, 20, 213), burn = prog(t, IGN, 0.6), cheer = eo(prog(t, IGN + 0.2, 0.35));
        const hR = [780 - 18 * cheer, 1030 - 10 * cheer], lR = [hR[0] + 50, hR[1] + 42], fx = 830;
        paper(fx, 70 - 30 * prog(t, IGN, 3), prog(TR, 120, 113) + burn);
        beam(RX, lR[0], lR[1], fx, 5, hot);
        smoke(fx, t, prog(TR, 150, 60) * (1 - burn));
        flame(fx, FLOOR - 6, 125 * eo(burn) * (ff ? 1.35 : 1), t);
        fig({ x: 685 - 14 * cheer, f: 1, lean: lean - 0.12 * cheer, neck: 0.35 - 0.5 * cheer, aR: reach(685 - 14 * cheer, 1, lean - 0.12 * cheer, hR[0], hR[1]), aL: [lerp(0.25, 2.5, cheer), lerp(0.4, 0.1, cheer)] });
        lens(hR[0], hR[1], lR[0], lR[1]);
        if (!ff) {
          txt("PAPER " + Math.round(tempL(t)) + "°C", LX, 1300, 30, "#9aa0aa", { ls: 3 });
          txt("PAPER " + Math.round(TR) + "°C", RX, 1300, 30, t >= IGN ? ORANGE : "#ffffff", { ls: 3, glow: t >= IGN ? 14 : 0 });
          if (t >= IGN) txt("PAPER IGNITES AT 233°C", RX, 1340, 17, "#9aa0aa", { ls: 1, a: eo(prog(t, IGN, 0.3)) });
          txt("SAME ENERGY. FOCUSED.", MID, 1395, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
        }
        txt("SECOND " + Math.round(20 * prog(t, 0.3, IGN - 0.3)), MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("SAME SUNLIGHT", MID, 815, 22, "#9aa0aa", { ls: 3 });
        txt("SCATTERED", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("FOCUSED", RX, 650, 34, "#d9dbe0", { ls: 6 });
        return fx;
      };

      // ---------------- the cold open: the payoff first, already moving on frame 0 ----------------
      const coldOpen = (t) => {
        const fx = 830, fy = FLOOR - 60, s = 1.0 + 0.12 * eo(t / FF);
        g.save(); g.translate(fx, fy); g.scale(s, s); g.translate(-fx, -fy); seg3(8 + t, true); g.restore();
        // sparks flying at the camera
        g.save(); g.globalCompositeOperation = "lighter";
        for (let i = 0; i < 18; i++) { const p = (t * 1.4 + hash(i + 70)) % 1, an = -Math.PI * (0.15 + 0.7 * hash(i + 90)); const d = 40 + 900 * p * p;
          g.fillStyle = "rgba(255," + Math.round(170 + 60 * hash(i)) + ",80," + (1 - p) + ")"; g.shadowColor = ORANGE; g.shadowBlur = 20; g.beginPath(); g.arc(fx + Math.cos(an) * d, fy + Math.sin(an) * d * 0.9, 3 + 14 * p, 0, 7); g.fill(); }
        g.restore();
        const pp = eo(clamp(t / 0.3, 0, 1));
        g.save(); g.translate(RX, 1345); g.scale(1.3 - 0.3 * pp, 1.3 - 0.3 * pp); txt("233°C", 0, 0, 96, ORANGE, { ls: 2, glow: 30 }); g.restore();
        txt("41°C", LX, 1345, 72, "#8a8f99", { ls: 2 });
      };

      const SEGS = [seg1, seg2, seg3];
      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        let k;
        if (t < FF) { k = 2; coldOpen(t); }
        else {
          k = Math.min(SEGS.length - 1, Math.floor(t / SEG)); const u = t - k * SEG;
          if (k === 0) seg1(u - FF); else SEGS[k](u);
        }
        drawLogo(g, 1, MID, 1000, 0.7, 0.5); // QUICK WHY watermark, centred
        txt("WHICH ONE ARE YOU?", MID, 300, 46, "#ffffff", { ls: 5 });
        for (let i = 0; i < 3; i++) { g.save(); g.fillStyle = i === k ? "#ffffff" : "rgba(255,255,255,0.25)"; g.fillRect(MID - 75 + i * 55, 345, 40, 5); g.restore(); }
        if (t >= FF && t < FF + 0.12) { g.save(); g.fillStyle = "rgba(255,255,255," + 0.35 * (1 - (t - FF) / 0.12) + ")"; g.fillRect(0, 0, 1080, 1920); g.restore(); }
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
