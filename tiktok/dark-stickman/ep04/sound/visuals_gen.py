"""Dark Stickman 04 "The Long Game", 24 s, three 8 s side-by-side comparisons, hard cuts, loops.
1 SPRINTER vs WALKER: a marathon (42.2 km); sprints at 15 km/h and collapses (19.5 km) vs walks 6 km/h and finishes (7:02 h).
2 PICKER vs PLANTER: eats the one apple at once, the little tree dies vs waters it 4 years, 60 apples.
3 QUITTER vs FINISHER: digging a well; stops at 9 m vs hits water at 10 m.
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
      const GOLD = "#ffc94a", RED = "#ff5a4e", CYAN = "#5fd8ff", LEAF = "#3f8a4c";
      const sitGround = { lL: [2.5, -2.4], lR: [2.35, -2.3] };
      const sitPose = (x, f, floor) => fig(Object.assign({ x, f, floor, hipY: (floor || FLOOR) - 25, lean: 0.3, neck: 0.5, aL: [-0.35, 1.5], aR: [-0.3, 1.4] }, sitGround));
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

      // ---------------- segment 1: SPRINTER vs WALKER (a marathon, 42.2 km) ----------------
      const HRS = 7.05, toT = (h) => 0.2 + (h * 6.0) / HRS, toH = (t) => clamp(((t - 0.2) * HRS) / 6.0, 0, HRS);
      const RUNS = [[0, 0.6], [2.1, 2.5], [4.0, 4.3]]; // his sprints in hours, 15 km/h
      const kmL = (h) => RUNS.reduce((s, [a, b]) => s + 15 * clamp(h - a, 0, b - a), 0);
      const kmR = (h) => Math.min(42.2, 6 * h);
      const PXKM = 26;
      const track = (x0, x1, km, cx, finish) => {
        g.save(); g.beginPath(); g.rect(x0, 380, x1 - x0, 1140); g.clip();
        for (let k = Math.floor(km) - 12; k <= Math.floor(km) + 12; k++) { if (k < 0) continue; const x = cx + (k - km) * PXKM; g.fillStyle = "rgba(255,255,255,0.25)"; g.fillRect(x, FLOOR + 14, 12, 3);
          if (k % 5 === 0) { g.fillStyle = "#3a3d44"; g.fillRect(x, FLOOR - 70, 5, 70); txt(k + "", x + 2, FLOOR - 86, 18, "#8a909a", { ls: 1 }); } }
        if (finish) { const x = cx + (42.2 - km) * PXKM + 60; g.fillStyle = "#4a4e57"; g.fillRect(x, FLOOR - 190, 8, 190); g.save(); g.fillStyle = GOLD; g.shadowColor = GOLD; g.shadowBlur = 22; g.beginPath(); g.moveTo(x + 8, FLOOR - 188); g.lineTo(x + 80, FLOOR - 164); g.lineTo(x + 8, FLOOR - 140); g.closePath(); g.fill(); g.restore(); txt("FINISH", x + 4, FLOOR - 210, 20, GOLD, { ls: 2 }); }
        g.restore();
      };
      const seg1 = (t) => {
        const h = toH(t), hh = Math.floor(h), mm = Math.floor((h - hh) * 60);
        spot(LX, 1); spot(RX, 1); floorLine(); divider();
        const kl = kmL(h), kr = kmR(h);
        track(0, MID - 2, kl, LX - 20, false); track(MID + 2, 1080, kr, RX - 20, true);
        // left: sprints, collapses, sprints again, gives up
        const run = RUNS.find(([a, b]) => h >= a && h < b);
        if (run) fig(Object.assign({ x: LX - 20, f: 1, lean: 0.38 }, walk(t * 22, 1.5)));
        else if (h < 4.3) { const p = Math.sin(t * 14); fig({ x: LX - 20, f: 1, lean: 0.95 + 0.05 * p, neck: -0.75, aL: [-0.75, 0.15], aR: [-0.65, 0.2], lL: [0.12, -0.05], lR: [-0.08, -0.05] }); }
        else sitPose(LX - 20, 1);
        if (!run && h > 0.6) { for (let k = 0; k < 3; k++) { const u = (t * 1.6 + k / 3) % 1; g.save(); g.globalAlpha = 0.8 * (1 - u); g.fillStyle = CYAN; g.beginPath(); g.ellipse(LX + 25 + 12 * k, (h < 4.3 ? 1020 : 1110) + 60 * u, 4, 7, 0, 0, 7); g.fill(); g.restore(); } }
        txt("KM " + kl.toFixed(1), LX, 1300, 30, "#9aa0aa", { ls: 3 });
        // right: walks, never fast, never stops
        if (kr < 42.2) fig(Object.assign({ x: RX - 20, f: 1, lean: 0.08 }, walk(t * 9, 1)));
        else { const e = eo(prog(t, toT(42.2 / 6), 0.35)); fig({ x: RX - 20, f: 1, neck: -0.15, aL: [lerp(0.2, 2.8, e), 0.1], aR: [lerp(0.1, 2.6, e), 0.1] }); }
        txt("KM " + kr.toFixed(1), RX, 1300, 30, GOLD, { ls: 3 });
        txt("TIME " + hh + ":" + String(mm).padStart(2, "0"), MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("MARATHON 42.2 KM", MID, 815, 22, "#9aa0aa", { ls: 3 });
        txt("SPRINTER", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("WALKER", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("CONSISTENCY BEATS INTENSITY.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
      };

      // ---------------- segment 2: PICKER vs PLANTER ----------------
      const apple = (x, y, r, a) => { g.save(); g.globalAlpha = a == null ? 1 : a; g.fillStyle = RED; g.shadowColor = RED; g.shadowBlur = 12; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.shadowBlur = 0; g.fillStyle = "rgba(255,255,255,0.45)"; g.beginPath(); g.arc(x - r * 0.35, y - r * 0.35, r * 0.28, 0, 7); g.fill(); g.restore(); };
      const tree = (x, gr, dead) => { // gr 0 = sapling .. 1 = grown
        const th = lerp(70, 300, gr), tw = lerp(6, 26, gr), cr = lerp(26, 150, gr);
        const leaf = dead ? "rgba(120,98,70," + (1 - 0.6 * dead) + ")" : LEAF;
        g.save(); g.strokeStyle = dead ? "#5a4a3a" : "#7a5a3a"; g.lineCap = "round"; g.lineWidth = tw; g.beginPath(); g.moveTo(x, FLOOR); g.lineTo(x, FLOOR - th); g.stroke();
        if (gr > 0.3) { g.lineWidth = tw * 0.5; g.beginPath(); g.moveTo(x, FLOOR - th * 0.7); g.lineTo(x - cr * 0.5, FLOOR - th - cr * 0.2); g.moveTo(x, FLOOR - th * 0.75); g.lineTo(x + cr * 0.55, FLOOR - th - cr * 0.1); g.stroke(); }
        g.fillStyle = leaf; g.shadowColor = dead ? "rgba(0,0,0,0)" : "rgba(80,200,110,0.35)"; g.shadowBlur = 18;
        const blobs = [[0, -0.55, 0.75], [-0.5, -0.25, 0.55], [0.5, -0.25, 0.55], [-0.25, 0.05, 0.5], [0.3, 0.08, 0.5], [0, -1.0, 0.45]];
        const keep = dead ? Math.max(1, Math.round(6 * (1 - dead))) : 6;
        blobs.slice(0, keep).forEach(([dx, dy, r]) => { g.beginPath(); g.arc(x + dx * cr, FLOOR - th + dy * cr, r * cr, 0, 7); g.fill(); });
        g.restore();
        return { cx: x, cy: FLOOR - th - 0.3 * cr, cr };
      };
      const seg2 = (t) => {
        const yr = 1 + 4 * prog(t, 0.2, 6.0);
        spot(LX, 1); spot(RX, 1); floorLine(); divider();
        // left: one apple, eaten at once; nobody waters the little tree
        const dead = prog(t, 2.0, 3.5);
        const T1 = tree(LX + 70, 0.08, dead);
        const picked = t >= 0.75;
        if (!picked) apple(T1.cx + 14, T1.cy + 18, 13);
        let F;
        if (t < 0.5) F = fig(Object.assign({ x: lerp(LX - 110, LX - 10, eo(t / 0.5)), f: 1 }, walk(t * 10, 0.8)));
        else if (t < 0.85) F = fig({ x: LX - 10, f: 1, aR: [lerp(0.3, 1.9, eo(prog(t, 0.5, 0.25))), 0.2], aL: [0.2, 0.2] });
        else if (t < 2.2) { const ch = Math.abs(Math.sin(t * 9)); F = fig({ x: LX - 10, f: 1, neck: 0.1 * ch, aR: [0.6, 2.2], aL: [0.2, 0.2] }); const a = 1 - prog(t, 0.9, 1.2); if (a > 0) apple(F.hR[0] + 4, F.hR[1] - 6, 13 * (0.4 + 0.6 * a)); }
        else if (t < 5.0) { const look = Math.sin(t * 1.8); F = fig({ x: LX - 10, f: look > 0 ? 1 : -1, neck: 0.1, aL: [0.75, -1.9], aR: [0.6, -1.95] }); }
        else F = sitPose(LX - 40, 1);
        txt("APPLES " + (picked ? 1 : 0), LX, 1300, 30, "#9aa0aa", { ls: 3 });
        // right: plants, waters every year, waits; from year 4 it never stops giving
        const gr = eio(prog(yr, 1, 3.2)), tx = RX + 50;
        const T2 = tree(tx, gr, 0);
        const N = Math.floor(60 * prog(yr, 3.6, 1.2));
        const shown = Math.min(14, Math.floor(18 * prog(yr, 3.2, 0.6)));
        for (let k = 0; k < shown; k++) { const ang = hash(k) * 6.28, rr = Math.sqrt(hash(k + 9)) * T2.cr * 0.85; apple(T2.cx + Math.cos(ang) * rr, T2.cy + Math.sin(ang) * rr * 0.7, 11); }
        const water = Math.max(0, ...[1.2, 2.2, 3.2].map((y) => Math.sin(Math.PI * prog(yr, y - 0.25, 0.45))));
        const PX = RX - 110;
        if (yr < 1.1) { const d = Math.abs(Math.sin(t * 10)); fig({ x: PX, f: 1, lean: 0.7, neck: -0.2, aL: [0.9 + 0.3 * d, 0.3], aR: [0.8 + 0.3 * d, 0.3], lL: [0.5, -0.9], lR: [0.1, -0.4] }); }
        else if (water > 0.05) {
          const W = fig({ x: PX, f: 1, aR: [1.2, -0.2], aL: [0.2, 0.2] });
          g.save(); g.translate(W.hR[0], W.hR[1]); g.fillStyle = "#6a707b"; g.fillRect(-14, -14, 40, 26); g.fillRect(24, -12, 26, 6); g.restore();
          g.save(); g.fillStyle = CYAN; g.shadowColor = CYAN; g.shadowBlur = 10; for (let k = 0; k < 6; k++) { const u = ((t * 3 + k / 6) % 1); g.globalAlpha = water; g.beginPath(); g.ellipse(W.hR[0] + 52 + 30 * u, W.hR[1] - 8 + (FLOOR - W.hR[1]) * u * u, 3, 6, 0, 0, 7); g.fill(); } g.restore();
        } else if (yr >= 3.9) { const r = Math.abs(Math.sin(t * 5)); const P = fig({ x: PX + 20, f: 1, aR: [lerp(1.6, 2.6, r), 0.2], aL: [0.5, -1.2] }); g.save(); g.strokeStyle = "#a88a5a"; g.lineWidth = 6; g.beginPath(); g.arc(P.hL[0] + 4, P.hL[1] + 22, 26, 0, Math.PI); g.stroke(); g.restore(); for (let k = 0; k < Math.min(5, Math.floor(N / 10)); k++) apple(P.hL[0] - 12 + 10 * (k % 3), P.hL[1] + 22 - 6 * Math.floor(k / 3), 9); }
        else fig({ x: PX, f: 1, aL: [0.75, -1.9], aR: [0.6, -1.95] });
        txt("APPLES " + N, RX, 1300, 30, RED, { ls: 3 });
        txt("YEAR " + Math.floor(yr), MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("PICKER", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("PLANTER", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("PLANT TODAY. HARVEST FOR YEARS.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
      };

      // ---------------- segment 3: QUITTER vs FINISHER (digging a well) ----------------
      const GR = 960, PXM = 30;   // ground level, pixels per metre
      const earth = () => {
        g.save(); const eg = g.createLinearGradient(0, GR, 0, FLOOR + 30); eg.addColorStop(0, "#3b2e24"); eg.addColorStop(1, "#1d1712"); g.fillStyle = eg; g.fillRect(0, GR, 1080, FLOOR + 30 - GR);
        g.fillStyle = "rgba(255,255,255,0.45)"; g.fillRect(0, GR, 1080, 3);
        for (let k = 0; k < 40; k++) { g.fillStyle = "rgba(255,255,255,0.05)"; g.beginPath(); g.arc(hash(k) * 1080, GR + 20 + hash(k + 3) * 300, 3 + 5 * hash(k + 7), 0, 7); g.fill(); }
        // the water layer at 10 m
        const wy = GR + 10 * PXM; const wg = g.createLinearGradient(0, wy - 6, 0, wy + 26); wg.addColorStop(0, "rgba(95,216,255,0.0)"); wg.addColorStop(0.4, "rgba(95,216,255,0.22)"); wg.addColorStop(1, "rgba(95,216,255,0.05)"); g.fillStyle = wg; g.fillRect(0, wy - 6, 1080, 32);
        g.restore();
      };
      const hole = (x, d) => { if (d <= 0) return; g.save(); g.fillStyle = "#07090b"; g.fillRect(x - 62, GR, 124, d * PXM); g.strokeStyle = "rgba(255,255,255,0.18)"; g.lineWidth = 3; g.strokeRect(x - 62, GR, 124, d * PXM); g.restore(); };
      const pile = (x, d) => { const h = 14 + 7 * d; g.save(); g.fillStyle = "#4a3a2c"; g.beginPath(); g.moveTo(x - 30 - h, GR); g.quadraticCurveTo(x, GR - 2 * h, x + 30 + h, GR); g.closePath(); g.fill(); g.restore(); };
      const digger = (x, d, t, f) => {
        const fl = GR + d * PXM, s = Math.sin(t * 8);
        const F = fig({ x, f, s: 0.75, floor: fl, lean: 0.45 + 0.3 * s, neck: -0.2, aL: [0.9 + 0.4 * s, 0.4], aR: [0.7 + 0.4 * s, 0.5], lL: [0.35, -0.5], lR: [-0.1, -0.1] });
        g.save(); g.strokeStyle = "#a88a5a"; g.lineWidth = 6; g.lineCap = "round"; const hx = (F.hL[0] + F.hR[0]) / 2, hy = (F.hL[1] + F.hR[1]) / 2; const bx = hx + f * 30, by = fl - 4;
        g.beginPath(); g.moveTo(hx - f * 26, hy - 26); g.lineTo(bx, by); g.stroke(); g.fillStyle = "#9aa0aa"; g.fillRect(bx - 12, by - 14, 24, 16); g.restore();
        if (s > 0.6) { const u = (s - 0.6) / 0.4; g.save(); g.fillStyle = "#5a4634"; g.beginPath(); g.arc(x - f * (40 + 80 * u), fl - 60 - (fl - GR + 40) * Math.sin(Math.PI * u * 0.8), 8, 0, 7); g.fill(); g.restore(); }
        return F;
      };
      const seg3 = (t) => {
        const day = Math.min(30, Math.floor(1 + 29 * prog(t, 0.2, 5.6)));
        spot(LX, 1); spot(RX, 1); earth(); divider();
        // left: digs to 9 m, climbs out, walks away
        const dL = 9 * Math.pow(prog(t, 0, 4.4), 0.9);
        hole(LX, dL); pile(LX - 150, dL);
        if (t < 4.5) digger(LX, dL, t, 1);
        else if (t < 5.0) { const e = eio(prog(t, 4.5, 0.5)); fig({ x: LX - 100 * e, f: -1, s: 0.75, floor: lerp(GR + dL * PXM, GR, e), aL: [2.6 - 2.2 * e, 0.2], aR: [2.4 - 2.2 * e, 0.2] }); }
        else if (t < 6.6) fig(Object.assign({ x: LX - 100 - 90 * (t - 5.0), f: -1, s: 0.75, floor: GR }, walk(t * 8, 0.8)));
        if (t >= 4.5) { g.save(); g.strokeStyle = "#a88a5a"; g.lineWidth = 6; g.beginPath(); g.moveTo(LX + 40, GR - 70); g.lineTo(LX + 66, GR + 6); g.stroke(); g.fillStyle = "#9aa0aa"; g.fillRect(LX + 54, GR - 6, 24, 16); g.restore(); }
        txt("DEPTH " + Math.floor(dL + 1e-6) + " M", LX, 1300, 30, "#9aa0aa", { ls: 3 });
        if (t >= 5.0) txt("1 METER SHORT", LX, 1340, 20, "#9aa0aa", { ls: 3, a: eo(prog(t, 5.0, 0.3)) });
        // right: same pace, does not stop, hits water at 10 m
        const T_W = 5.3, dR = Math.min(10, 9 * Math.pow(prog(t, 0, 4.4), 0.9) + (t > 4.4 ? (t - 4.4) / 0.9 : 0));
        hole(RX, dR); pile(RX + 150, dR);
        if (t < T_W) digger(RX, dR, t + 0.4, -1);
        else {
          const u = prog(t, T_W, 0.5), top = lerp(GR + 10 * PXM, GR - 240, eo(u));
          g.save(); const wg = g.createLinearGradient(0, top, 0, GR + 10 * PXM); wg.addColorStop(0, "rgba(95,216,255,0.95)"); wg.addColorStop(1, "rgba(95,216,255,0.55)"); g.fillStyle = wg; g.shadowColor = CYAN; g.shadowBlur = 30;
          g.fillRect(RX - 58, Math.max(top, GR), 116, GR + 10 * PXM - Math.max(top, GR)); if (top < GR) { g.beginPath(); g.moveTo(RX - 30, GR); g.quadraticCurveTo(RX, top - 40, RX + 30, GR); g.fill(); } g.restore();
          for (let k = 0; k < 14; k++) { const v = ((t * 1.3 + k / 14) % 1); const ang = -Math.PI / 2 + (hash(k) - 0.5) * 1.6; g.save(); g.globalAlpha = u * (1 - v); g.fillStyle = CYAN; g.beginPath(); g.arc(RX + Math.cos(ang) * 260 * v, top + 40 + Math.sin(ang) * 220 * v + 380 * v * v, 6, 0, 7); g.fill(); g.restore(); }
          const e = eo(u); fig({ x: RX - 110, f: 1, s: 0.75, floor: GR, neck: -0.15, aL: [lerp(0.2, 2.8, e), 0.1], aR: [lerp(0.1, 2.6, e), 0.1] });
        }
        txt("DEPTH " + Math.floor(dR + 1e-6) + " M", RX, 1300, 30, CYAN, { ls: 3 });
        if (t >= T_W) txt("WATER!", RX, 1340, 20, CYAN, { ls: 3, a: eo(prog(t, T_W, 0.3)) });
        txt("DAY " + day, MID, 760, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        txt("QUITTER", LX, 650, 34, "#d9dbe0", { ls: 6 }); txt("FINISHER", RX, 650, 34, "#d9dbe0", { ls: 6 });
        txt("THE WATER WAS 1 METER AWAY.", MID, 1385, 30, "#ffffff", { a: eo(prog(t, 6.3, 0.4)), ls: 2 });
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
