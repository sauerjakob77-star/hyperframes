"""Dark Stickman 05 "Money Mindset", 24 s, three 8 s side-by-side comparisons, hard cuts, loops.
1 SPENDER vs SAVER: $10 a day for 100 days; every coin spent on stuff vs into a jar ($1,000).
2 LOTTERY vs HABIT: $5 a day for a year; scratch cards, always TRY AGAIN ($1,825 spent, $0 won) vs a piggy bank ($1,825 saved).
3 SHOW-OFF vs INVESTOR: $10,000 each, 30 years; a car losing ~15% a year (scrap, $500) vs 7% a year ($76,123).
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
      const GOLD = "#ffc94a", GREEN = "#7dff9a", RED = "#ff5a4e", PINK = "#f2a0b5";
      const money = (n) => "$" + Math.round(n).toLocaleString("en-US");
      const coin = (x, y, r, a) => { g.save(); g.globalAlpha = a == null ? 1 : a; g.fillStyle = GOLD; g.shadowColor = GOLD; g.shadowBlur = 14; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.shadowBlur = 0; g.fillStyle = "#a87a22"; g.font = "800 " + Math.round(r * 1.25) + "px " + FONT; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText("$", x, y + 1); g.restore(); };
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

      // ---------------- segment 1: SPENDER vs SAVER ----------------
      const DROP = 0.55;
      const ITEMS = ["COFFEE", "SNEAKERS", "TAKEOUT", "GAME", "GADGET", "HOODIE", "DRINKS", "CAP", "SKIN", "SALE!", "CASE", "MERCH"];
      const seg1 = (t) => {
        const day = Math.min(100, Math.floor(1 + 99 * prog(t, 0.2, 6.0)));
        spot(LX, 1); spot(RX, 1); floorLine(); divider();
        const K = Math.floor(t / DROP), u = (t % DROP) / DROP;
        const reach = u < 0.6 ? Math.sin(Math.PI * Math.min(1, u / 0.6)) : 0;
        // left: every coin is spent at once; the stuff piles up and goes grey
        const nItems = t < 0.4 * DROP ? 0 : Math.floor((t - 0.75 * DROP) / DROP) + 1;
        for (let i = 0; i < Math.max(0, nItems); i++) {
          const age = t - (i * DROP + 0.75 * DROP), x = LX + 12 + (i % 3) * 90 + (Math.floor(i / 3) % 2) * 14, y = FLOOR - 22 - Math.floor(i / 3) * 38;
          g.save(); g.translate(x, y); g.rotate((hash(i) - 0.5) * 0.25); const sc = bko(prog(age, 0, 0.2)); g.scale(sc, sc);
          txt(ITEMS[i % ITEMS.length], 0, 0, 17, age < 0.5 ? "#ffffff" : "#8a8f99", { box: age < 0.5 ? "rgba(120,100,40,0.95)" : "rgba(50,52,58,0.95)", ls: 1 }); g.restore();
        }
        const FL = fig({ x: LX - 70, f: 1, aR: [lerp(0.4, 2.5, reach), 0.3], aL: [0.2 + 0.4 * Math.max(0, Math.sin(Math.PI * prog(u, 0.6, 0.4))), 0.3] });
        // right: every coin goes into the jar
        const JX = RX + 75, JW = 120, JH = 180;
        const saved = 10 * day;
        g.save(); const fillH = (JH - 16) * Math.min(1, saved / 1000);
        g.fillStyle = "rgba(255,201,74,0.35)"; g.shadowColor = GOLD; g.shadowBlur = 20; g.fillRect(JX - JW / 2 + 6, FLOOR - 6 - fillH, JW - 12, fillH); g.restore();
        for (let k = 0; k < Math.floor(fillH / 12) * 4; k++) coin(JX - JW / 2 + 20 + (k % 4) * 27 + (Math.floor(k / 4) % 2) * 12, FLOOR - 14 - Math.floor(k / 4) * 12, 11, 0.9);
        g.save(); g.strokeStyle = "rgba(255,255,255,0.6)"; g.lineWidth = 4; g.beginPath(); g.roundRect(JX - JW / 2, FLOOR - JH, JW, JH, 14); g.stroke(); g.fillStyle = "#4a4e57"; g.fillRect(JX - JW / 2 - 6, FLOOR - JH - 14, JW + 12, 14); g.restore();
        const FR = fig({ x: RX - 80, f: 1, aR: [lerp(0.4, 2.5, reach), 0.3], aL: [0.2, 0.3] });
        // the coins: fall from above into each hand, then go to the shop or the jar
        [[FL, true], [FR, false]].forEach(([F, spend]) => {
          for (let k = Math.max(0, K - 1); k <= K; k++) {
            const v = (t - k * DROP) / DROP; if (v < 0 || v > 1) continue;
            const hx = F.hR[0], hy = F.hR[1];
            if (v < 0.45) coin(hx, lerp(420, hy - 14, eo(v / 0.45) * eo(v / 0.45)), 16);
            else if (v < 0.75) { const w = (v - 0.45) / 0.3; const tx = spend ? LX + 110 : JX, ty = spend ? FLOOR - 80 : FLOOR - JH - 20;
              coin(lerp(hx, tx, w), lerp(hy - 14, ty, w) - 80 * Math.sin(Math.PI * w), 16, spend ? 1 - 0.6 * w : 1); }
          }
        });
        txt("SAVED $0", LX, 1300, 30, "#9aa0aa", { ls: 3 });
        txt("SAVED " + money(saved), RX, 1300, 30, GOLD, { ls: 3 });
        txt("DAY " + day, MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("$10 A DAY", MID, 815, 22, "#9aa0aa", { ls: 3 });
        txt("SPENDER", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("SAVER", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("KEEP SOME OF WHAT YOU EARN.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
      };

      // ---------------- segment 2: LOTTERY vs HABIT ----------------
      const TIX = 0.9, PIG = 0.45;
      const seg2 = (t) => {
        const day = Math.min(365, Math.floor(1 + 364 * prog(t, 0.2, 6.0)));
        spot(LX, 1); spot(RX, 1); floorLine(); divider();
        // left: a scratch card a day, always TRY AGAIN; the losing tickets pile up
        const nT = Math.floor(t / TIX), u = (t % TIX) / TIX;
        for (let i = 0; i < nT; i++) { const x = LX + 70 + hash(i) * 120, y = FLOOR - 8 - Math.floor(i / 3) * 7; g.save(); g.translate(x, y); g.rotate((hash(i + 3) - 0.5) * 0.9); g.fillStyle = "#6c717b"; g.fillRect(-26, -9, 52, 18); g.fillStyle = "rgba(255,90,78,0.7)"; g.fillRect(-16, -4, 32, 8); g.restore(); }
        const scr = Math.sin(t * 40);
        const F = fig({ x: LX - 70, f: 1, neck: 0.35, aL: [1.15, -0.9], aR: [1.0 + 0.08 * scr * (u < 0.65 ? 1 : 0), -0.6] });
        if (u < 0.85) {
          const cx = F.hL[0] + 34, cy = F.hL[1] - 10; g.save(); g.translate(cx, cy);
          g.fillStyle = "#e9e4d4"; g.fillRect(-46, -30, 92, 60); g.fillStyle = GOLD; g.fillRect(-46, -30, 92, 12);
          const rev = prog(u, 0.1, 0.55); g.fillStyle = "#b9bcc4"; g.fillRect(-38 + 76 * rev, -12, 76 * (1 - rev), 34); g.restore();
          if (rev > 0.6) txt("TRY AGAIN", cx, cy + 5, 13, RED, { ls: 0, a: prog(rev, 0.6, 0.4) });
        } else { const w = prog(u, 0.85, 0.15); g.save(); g.translate(lerp(F.hL[0] + 34, LX + 120, w), lerp(F.hL[1] - 10, FLOOR - 20, w)); g.rotate(w * 3); g.fillStyle = "#6c717b"; g.fillRect(-26, -9, 52, 18); g.restore(); }
        txt("SPENT " + money(5 * day), LX, 1300, 30, "#9aa0aa", { ls: 3 });
        txt("WON $0", LX, 1340, 20, RED, { ls: 3 });
        // right: $5 into the piggy bank, every day
        const saved = 5 * day, ps = 1 + 0.35 * Math.min(1, saved / 1825), PX = RX + 80, PY = FLOOR - 52 * ps;
        g.save(); g.translate(PX, PY); g.scale(ps, ps); g.fillStyle = PINK; g.shadowColor = "rgba(242,160,181,0.6)"; g.shadowBlur = 18;
        g.beginPath(); g.ellipse(0, 0, 62, 44, 0, 0, 7); g.fill(); g.beginPath(); g.ellipse(58, 6, 16, 14, 0, 0, 7); g.fill();
        g.beginPath(); g.moveTo(22, -36); g.lineTo(34, -58); g.lineTo(42, -32); g.fill(); g.fillRect(-40, 30, 14, 22); g.fillRect(22, 30, 14, 22);
        g.shadowBlur = 0; g.fillStyle = "#7a3b4a"; g.fillRect(-14, -44, 30, 6); g.beginPath(); g.arc(30, -8, 4, 0, 7); g.fill(); g.restore();
        const v = (t % PIG) / PIG, r2 = Math.sin(Math.PI * v);
        const FR = fig({ x: RX - 70, f: 1, aR: [lerp(0.5, 1.7, r2), lerp(0.4, -0.3, r2)], aL: [0.2, 0.3] });
        const slot = [PX, PY - 44 * ps - 6];
        coin(lerp(FR.hR[0], slot[0], eo(v)), lerp(FR.hR[1], slot[1], eo(v)) - 50 * Math.sin(Math.PI * v), 13, 1 - prog(v, 0.85, 0.15));
        txt("SAVED " + money(saved), RX, 1300, 30, GOLD, { ls: 3 });
        txt("DAY " + day, MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("$5 A DAY", MID, 815, 22, "#9aa0aa", { ls: 3 });
        txt("LOTTERY", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("HABIT", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("LUCK IS NOT A PLAN.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
      };

      // ---------------- segment 3: SHOW-OFF vs INVESTOR ($10,000 each, 30 years) ----------------
      const carV = (y) => Math.max(500, 10000 * Math.pow(0.85, y));
      const invV = (y) => 10000 * Math.pow(1.07, y);
      const car = (x, age) => {
        const k = Math.min(1, age / 20), col = "rgb(" + Math.round(lerp(255, 110, k)) + "," + Math.round(lerp(201, 104, k)) + "," + Math.round(lerp(74, 96, k)) + ")";
        g.save(); g.translate(x, FLOOR); g.rotate(-0.03 * prog(age, 18, 8));
        g.fillStyle = col; g.shadowColor = age < 3 ? GOLD : "rgba(0,0,0,0)"; g.shadowBlur = 25 * (1 - k);
        g.beginPath(); g.roundRect(-110, -78, 220, 44, 14); g.fill(); g.beginPath(); g.moveTo(-60, -78); g.lineTo(-34, -118); g.lineTo(44, -118); g.lineTo(72, -78); g.closePath(); g.fill();
        g.shadowBlur = 0; g.fillStyle = "rgba(20,22,26,0.85)"; g.beginPath(); g.moveTo(-46, -80); g.lineTo(-28, -110); g.lineTo(4, -110); g.lineTo(4, -80); g.closePath(); g.fill(); g.beginPath(); g.moveTo(12, -80); g.lineTo(12, -110); g.lineTo(38, -110); g.lineTo(58, -80); g.closePath(); g.fill();
        for (let i = 0; i < Math.floor(12 * prog(age, 8, 16)); i++) { g.fillStyle = "rgba(120,60,30,0.85)"; g.beginPath(); g.arc(-95 + 190 * hash(i), -70 + 30 * hash(i + 5), 3 + 4 * hash(i + 9), 0, 7); g.fill(); }
        [[-66, 0], [66, prog(age, 22, 4)]].forEach(([wx, flat]) => { g.fillStyle = "#15171b"; g.beginPath(); g.ellipse(wx, -24, 24, 24 - 8 * flat, 0, 0, 7); g.fill(); g.fillStyle = "#6c717b"; g.beginPath(); g.arc(wx, -24 + 4 * flat, 9, 0, 7); g.fill(); });
        if (age > 26) { g.strokeStyle = "rgba(200,200,200," + 0.5 * prog(age, 26, 3) + ")"; g.lineWidth = 3; g.beginPath(); g.moveTo(-108, -50); g.lineTo(-130, -40); g.stroke(); }
        g.restore();
      };
      const seg3 = (t) => {
        const y = 30 * prog(t, 0.2, 6.0);
        spot(LX, 1); spot(RX, 1); floorLine(); divider();
        // left: $10,000 on a car; it loses about 15% a year
        car(LX + 70, y);
        const sad = prog(y, 8, 14);
        fig({ x: LX - 130, f: 1, lean: -0.08 * (1 - sad) + 0.15 * sad, neck: -0.2 * (1 - sad) + 0.6 * sad, aL: [lerp(-0.5, 0.1, sad), lerp(2.1, 0.2, sad)], aR: [lerp(0.6, 0.15, sad), lerp(-2.0, 0.2, sad)] });
        txt("CAR WORTH " + money(carV(y)), LX, 1300, 28, "#9aa0aa", { ls: 2 });
        // right: $10,000 invested at 7% a year, left alone
        const bx0 = 670, bx1 = 1000, by0 = 690, by1 = 860;
        g.save(); g.fillStyle = "#15171b"; g.strokeStyle = "#4a4e57"; g.lineWidth = 4; g.beginPath(); g.roundRect(bx0, by0, bx1 - bx0, by1 - by0, 10); g.fill(); g.stroke(); g.restore();
        const px = (yy) => bx0 + 20 + (yy / 30) * (bx1 - bx0 - 40), py = (v) => by1 - 18 - (v / 80000) * (by1 - by0 - 40);
        g.save(); g.strokeStyle = "rgba(255,255,255,0.15)"; g.lineWidth = 2; g.beginPath(); g.moveTo(px(0), py(10000)); g.lineTo(px(30), py(10000)); g.stroke();
        g.strokeStyle = GREEN; g.shadowColor = GREEN; g.shadowBlur = 16; g.lineWidth = 6; g.lineCap = "round"; g.beginPath(); for (let yy = 0; yy <= y + 1e-6; yy += 0.25) { const X = px(yy), Y = py(invV(yy)); yy === 0 ? g.moveTo(X, Y) : g.lineTo(X, Y); } g.stroke(); g.restore();
        coin(px(y), py(invV(y)), 12);
        if (t < 6.2) fig({ x: RX - 20, f: 1, neck: -0.2, aL: [0.75, -1.9], aR: [0.6, -1.95] });
        else { const e = eo(prog(t, 6.2, 0.3)); fig({ x: RX - 20, f: 1, neck: -0.15, aL: [lerp(0.2, 2.2, e), 0.1], aR: [lerp(0.1, 2.0, e), 0.1] }); }
        txt("INVESTED " + money(invV(y)), RX, 1300, 28, GREEN, { ls: 2 });
        txt("YEAR " + Math.floor(y + 1e-6), MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("$10,000 EACH", MID, 815, 22, "#9aa0aa", { ls: 3 });
        txt("SHOW-OFF", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("INVESTOR", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("TIME MULTIPLIES MONEY.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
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
