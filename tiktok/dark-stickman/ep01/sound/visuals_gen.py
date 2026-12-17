"""Dark Stickman 01, 24 s, three 8 s side-by-side comparisons, hard cuts, loops.
1 COMPLAINER vs FIXER: a leaking pipe; one shouts at it while the water rises, one tapes it.
2 TALKER vs WALKER: one piles up "tomorrow"s at KM 0, one walks 100 days to the summit.
3 SCROLLER vs READER: 1 hour a day for a year: 365 hours on the phone vs 52 books.
Style: black, white glowing stick figures, one ceiling spotlight per side, small caps labels,
one accent colour per segment. Run from the sound folder: python3 visuals_gen.py"""
import os
from common import HEAD, JS_PRE, JS_POST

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
      const spot = (x, a) => {
        // a ceiling lamp and its cone of light
        g.save(); g.globalAlpha = a;
        const grd = g.createLinearGradient(0, 560, 0, FLOOR + 40);
        grd.addColorStop(0, "rgba(255,250,235,0.20)"); grd.addColorStop(1, "rgba(255,250,235,0.04)");
        g.fillStyle = grd; g.beginPath(); g.moveTo(x - 36, 572); g.lineTo(x + 36, 572); g.lineTo(x + 250, FLOOR + 30); g.lineTo(x - 250, FLOOR + 30); g.closePath(); g.fill();
        const pool = g.createRadialGradient(x, FLOOR + 10, 10, x, FLOOR + 10, 260); pool.addColorStop(0, "rgba(255,250,235,0.22)"); pool.addColorStop(1, "rgba(255,250,235,0)");
        g.fillStyle = pool; g.beginPath(); g.ellipse(x, FLOOR + 12, 260, 34, 0, 0, 7); g.fill();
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

      // ---------------- segment 1: COMPLAINER vs FIXER ----------------
      const CYAN = "#5fd8ff", PIPE_Y = 860;
      const WORDS1 = ["WHY ME?", "UNFAIR!", "NOT MY JOB", "TYPICAL.", "SOMEONE FIX IT!", "WHY ALWAYS ME?", "SO UNFAIR!", "I GIVE UP"];
      const pipe = (x0, x1, patched) => {
        g.save(); g.strokeStyle = "#5b606b"; g.lineWidth = 22; g.lineCap = "butt"; g.beginPath(); g.moveTo(x0, PIPE_Y); g.lineTo(x1, PIPE_Y); g.stroke();
        g.strokeStyle = "#7a808c"; g.lineWidth = 4; g.beginPath(); g.moveTo(x0, PIPE_Y - 7); g.lineTo(x1, PIPE_Y - 7); g.stroke();
        [x0 + 40, x1 - 40].forEach((x) => { g.fillStyle = "#5b606b"; g.fillRect(x - 10, PIPE_Y - 16, 20, 32); });
        if (patched > 0) { g.globalAlpha = patched; g.fillStyle = "#d8d2c0"; g.save(); g.translate((x0 + x1) / 2 + 20, PIPE_Y); g.rotate(-0.12); g.fillRect(-34, -16, 68, 32); g.restore(); }
        g.restore();
      };
      const drops = (x, t, rate, stop, floorY) => {
        g.save(); g.fillStyle = CYAN; g.shadowColor = CYAN; g.shadowBlur = 12;
        const per = 1 / rate;
        for (let k = Math.floor((t - 1.2) / per); k <= Math.floor(t / per); k++) {
          const t0 = k * per; if (t0 < -1 || (stop != null && t0 > stop)) continue;
          const u = t - t0; if (u < 0) continue; const y = PIPE_Y + 14 + 0.5 * 2600 * u * u;
          if (y < floorY) { g.beginPath(); g.ellipse(x + ((k * 37) % 9) - 4, y, 6, 10, 0, 0, 7); g.fill(); }
          else if (u < 1.2) { const v = clamp((y - floorY) / 300, 0, 1); g.globalAlpha = 1 - v; g.beginPath(); g.ellipse(x, floorY, 10 + 40 * v, 4 + 6 * v, 0, 0, 7); g.lineWidth = 3; g.strokeStyle = CYAN; g.stroke(); g.globalAlpha = 1; }
        }
        g.restore();
      };
      const water = (x0, x1, h, t) => {
        if (h <= 0.5) return; g.save(); g.fillStyle = "rgba(95,216,255,0.28)"; g.strokeStyle = CYAN; g.lineWidth = 3; g.shadowColor = CYAN; g.shadowBlur = 10;
        g.beginPath(); g.moveTo(x0, FLOOR); for (let x = x0; x <= x1; x += 12) g.lineTo(x, FLOOR - h + 5 * Math.sin(x * 0.03 + t * 5)); g.lineTo(x1, FLOOR); g.closePath(); g.fill();
        g.beginPath(); for (let x = x0; x <= x1; x += 12) { const y = FLOOR - h + 5 * Math.sin(x * 0.03 + t * 5); x === x0 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke(); g.restore();
      };
      const seg1 = (t) => {
        spot(LX, 1); spot(RX, 1); floorLine(); divider();
        pipe(40, MID - 30, 0); pipe(MID + 30, 1040, eo(prog(t, 1.55, 0.2)));
        // left: the leak gets worse, the water rises, he shouts at it
        const hL = 175 * Math.pow(prog(t, 0, 7.6), 1.25);
        drops(LX + 20, t, lerp(5, 11, prog(t, 0, 7)), null, FLOOR - hL);
        const sh = Math.sin(t * 9), pt = 0.5 + 0.5 * Math.sin(t * 2.2);
        fig({ x: LX - 60, f: 1, lean: -0.05 + 0.04 * sh, neck: -0.35, aL: [lerp(2.4, 2.9, pt), 0.1], aR: [0.5 + 0.25 * sh, -1.6], lL: [0.12, -0.05], lR: [-0.12, -0.05] });
        water(40, MID - 30, hL, t);
        for (let i = 0; i < WORDS1.length; i++) { const t0 = 0.05 + i * 0.92, u = t - t0; if (u < 0 || u > 1.6) continue; txt(WORDS1[i], LX - 40 + (i % 2 ? 70 : -50), 900 - 150 * eo(u / 1.6), 30, "#cfd2d8", { a: Math.min(1, u * 6) * (1 - prog(u, 1.1, 0.5)), ls: 2 }); }
        txt("WATER " + Math.round(hL * 0.46) + " CM", LX, 1300, 32, CYAN, { ls: 3 });
        // right: he looks up, tapes the crack, mops up, then rests
        drops(RX + 20, t, 5, 1.6, FLOOR);
        const hR = 10 * prog(t, 0, 1.6) * (1 - prog(t, 2.0, 2.2));
        if (t < 1.75) { const r = eo(prog(t, 0.5, 0.7)); fig({ x: RX, f: -1, neck: lerp(-0.1, -0.7, eo(prog(t, 0, 0.4))), aL: [lerp(0.1, 3.0, r), 0.15], aR: [lerp(-0.1, 2.9, r), 0.2], lL: [0.05 - 0.1 * r, -0.02], lR: [-0.05 - 0.1 * r, -0.02] }); }
        else if (t < 4.4) { const m = Math.sin((t - 1.75) * 7); const F = fig({ x: RX + 30 * m, f: -1, lean: 0.55, neck: 0.3, aL: [1.0 + 0.35 * m, 0.4], aR: [0.8 + 0.35 * m, 0.6], lL: [0.35, -0.4], lR: [-0.25, -0.2] });
          g.save(); g.strokeStyle = "#a88a5a"; g.lineWidth = 7; g.lineCap = "round"; g.beginPath(); g.moveTo(F.hL[0] + 20, F.hL[1] - 30); g.lineTo(F.hL[0] - 70, FLOOR - 8); g.stroke(); g.fillStyle = "#cfc4a8"; g.fillRect(F.hL[0] - 100, FLOOR - 14, 60, 12); g.restore(); }
        else { const e = eio(prog(t, 4.4, 0.6)); fig({ x: RX + 40, f: -1, lean: -0.05 * e, neck: 0.1 * e, aL: [lerp(0.3, -0.6, e), lerp(0.2, 2.4, e)], aR: [lerp(0.2, -0.5, e), lerp(0.2, 2.3, e)], lL: [0.12, -0.05], lR: [-0.25 * e - 0.05, -0.05] }); }
        water(MID + 30, 1040, hR, t);
        txt("WATER " + Math.round(hR * 0.46) + " CM", RX, 1300, 32, CYAN, { ls: 3 });
        txt("COMPLAINER", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("FIXER", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("COMPLAINING DOESN'T STOP THE LEAK.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.1, 0.4)), ls: 2 });
      };

      // ---------------- segment 2: TALKER vs WALKER ----------------
      const GOLD = "#ffc94a";
      const WORDS2 = ["TOMORROW", "MONDAY", "NEXT WEEK", "AFTER THIS", "SOON", "NEXT MONTH", "NEW YEAR", "WHEN I'M READY", "SOMEDAY"];
      const seg2 = (t) => {
        const day = Math.min(100, Math.floor(1 + 99 * prog(t, 0.2, 6.2)));
        spot(LX, 1); spot(RX, 1); floorLine(); divider();
        // left: he stays at KM 0 and his "tomorrow"s pile up at his feet
        g.save(); g.fillStyle = "#3a3d44"; g.fillRect(LX + 185, FLOOR - 120, 8, 120); txt("KM 0", LX + 189, FLOOR - 140, 24, "#9aa0aa", { ls: 2 }); g.restore();
        const talk = Math.sin(t * 11);
        fig({ x: LX - 70, f: 1, neck: 0.05 + 0.08 * talk, aL: [0.9 + 0.3 * Math.sin(t * 3), -1.2], aR: [0.4 + 0.2 * Math.sin(t * 3 + 1), -0.8] });
        const W = [];
        for (let i = 0; i < WORDS2.length; i++) {
          const t0 = 0.1 + i * 0.72, u = t - t0; if (u < 0) continue;
          const rest = { x: LX - 170 + (i % 3) * 150 + (Math.floor(i / 3) % 2) * 30, y: FLOOR - 20 - Math.floor(i / 3) * 40 };
          const fly = eo(prog(u, 0, 0.35)), drop = prog(u, 0.6, 0.45);
          const x = lerp(LX - 40, rest.x, drop), y = drop > 0 ? lerp(860 - 60 * fly, rest.y, drop * drop) : 860 - 60 * fly;
          W.push([WORDS2[i], x, y, (i % 2 ? 0.08 : -0.06) * drop]);
        }
        W.forEach(([s, x, y, r]) => { g.save(); g.translate(x, y); g.rotate(r); txt(s, 0, 0, 20, "#e6e7ea", { box: "rgba(60,63,72,0.95)", ls: 1 }); g.restore(); });
        txt("KM 0", LX, 1300, 32, "#9aa0aa", { ls: 3 });
        // right: he walks; the ground and the KM posts slide past; on day 100 he reaches the top
        g.save(); g.beginPath(); g.rect(MID + 2, 560, 1080 - MID, 900); g.clip();
        const km = 100 * prog(t, 0.2, 6.2);
        for (let k = Math.floor(km) - 1; k <= Math.floor(km) + 2; k++) { if (k < 1 || k > 100) continue; const x = RX + 60 + (k - km) * 260; g.fillStyle = "#3a3d44"; g.fillRect(x, FLOOR - 120, 8, 120); txt("KM " + k, x + 4, FLOOR - 140, 24, k === 100 ? GOLD : "#9aa0aa", { ls: 2 }); if (k === 100) { g.fillStyle = GOLD; g.shadowColor = GOLD; g.shadowBlur = 20; g.beginPath(); g.moveTo(x + 8, FLOOR - 118); g.lineTo(x + 70, FLOOR - 98); g.lineTo(x + 8, FLOOR - 78); g.closePath(); g.fill(); g.shadowBlur = 0; } }
        g.restore();
        if (t < 6.4) fig(Object.assign({ x: RX - 40, f: 1, lean: 0.08 }, walk(t * 9, 1)));
        else { const e = eio(prog(t, 6.4, 0.4)); fig({ x: RX - 40, f: 1, neck: 0.2 * e, aL: [lerp(0.2, 2.8, e), 0.1], aR: [lerp(-0.2, 2.6, e), 0.1] }); }
        txt("KM " + Math.round(km), RX, 1300, 32, GOLD, { ls: 3 });
        txt("DAY " + day, MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("TALKER", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("WALKER", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("SOMEDAY IS NOT A DAY.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
      };

      // ---------------- segment 3: SCROLLER vs READER ----------------
      const BOOKC = ["#ffc94a", "#e9b23c", "#f5d27a", "#d99a2b"];
      const chair = (x, f) => { g.save(); g.strokeStyle = "#4a4e57"; g.lineWidth = 10; g.lineCap = "round"; g.beginPath(); g.moveTo(x - 50 * f, FLOOR); g.lineTo(x - 50 * f, FLOOR - 112); g.lineTo(x + 50 * f, FLOOR - 112); g.lineTo(x + 50 * f, FLOOR); g.moveTo(x - 58 * f, FLOOR - 112); g.lineTo(x - 58 * f, FLOOR - 250); g.stroke(); g.restore(); };
      const seg3 = (t) => {
        const yr = prog(t, 0.2, 6.0), month = Math.min(12, 1 + Math.floor(12 * yr));
        spot(LX, 1); spot(RX, 1); floorLine(); divider();
        // left: phone in hand, thumb flicking, blue light on his face
        chair(LX - 40, 1);
        const flick = Math.abs(Math.sin(t * 7));
        const F = fig({ x: LX - 40, f: 1, hipY: FLOOR - 128, lean: 0.12, neck: 0.45, aL: [0.7, -1.9], aR: [0.55, -1.75 + 0.15 * flick], ...sitLegs });
        g.save(); const px = F.hL[0] + 12, py = F.hL[1] - 18; g.translate(px, py); g.rotate(-0.5); g.shadowColor = "#7fb4ff"; g.shadowBlur = 40; g.fillStyle = "#cfe3ff"; g.fillRect(-12, -22, 24, 44); g.restore();
        g.save(); const glow = g.createRadialGradient(F.head[0], F.head[1], 5, F.head[0], F.head[1], 120); glow.addColorStop(0, "rgba(127,180,255,0.35)"); glow.addColorStop(1, "rgba(127,180,255,0)"); g.fillStyle = glow; g.beginPath(); g.arc(F.head[0], F.head[1], 120, 0, 7); g.fill(); g.restore();
        txt("HOURS ON PHONE " + Math.round(365 * yr), LX, 1300, 28, "#9cc4ff", { ls: 2 });
        // right: reading; every finished book goes on the pile, 52 in a year
        chair(RX - 10, -1);
        const books = Math.floor(52 * yr);
        if (t < 6.5) {
          const flip = (t * 1.6) % 1;
          const R = fig({ x: RX - 10, f: -1, hipY: FLOOR - 128, lean: 0.1, neck: 0.4, aL: [0.75, -1.6], aR: [0.6, -1.5], ...sitLegs });
          g.save(); const bx = (R.hL[0] + R.hR[0]) / 2 - 6, by = Math.min(R.hL[1], R.hR[1]) - 14; g.translate(bx, by); g.rotate(0.35); g.fillStyle = GOLD; g.shadowColor = GOLD; g.shadowBlur = 14; g.fillRect(-36, -6, 72, 12); g.fillStyle = "#fff7e0"; g.fillRect(-32, -12, 30, 8); g.fillRect(2, -12, 30, 8); g.save(); g.translate(0, -12); g.scale(Math.cos(Math.PI * flip), 1); g.fillRect(0, 0, 30, 4); g.restore(); g.restore();
        } else {
          const e = eio(prog(t, 6.5, 0.5));
          fig({ x: RX - 10, f: -1, aL: [lerp(0.3, 2.7, e), 0.1], aR: [lerp(0.2, 2.5, e), 0.1] });
        }
        for (let i = 0; i < books; i++) { const y = FLOOR - 9 - i * 11; g.save(); g.fillStyle = BOOKC[i % 4]; g.shadowColor = GOLD; g.shadowBlur = 6; g.fillRect(RX + 120 + ((i * 7) % 11) - 5, y - 9, 86 - (i % 3) * 8, 10); g.restore(); }
        txt("BOOKS " + books, RX, 1300, 32, GOLD, { ls: 3 });
        txt("MONTH " + month, MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("1 HOUR A DAY", MID, 815, 22, "#9aa0aa", { ls: 3 });
        txt("SCROLLER", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("READER", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("SAME HOUR. DIFFERENT LIFE.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
      };

      const SEGS = [seg1, seg2, seg3];
      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        const k = Math.min(SEGS.length - 1, Math.floor(t / SEG)), u = t - k * SEG;
        SEGS[k](u);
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
open(os.path.join(HERE, "..", "compositions", "visuals.html"), "w").write(HEAD + root + pre + init + js + JS_POST)
print("ok")
