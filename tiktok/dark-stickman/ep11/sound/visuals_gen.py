"""Dark Stickman 11 "The Chain" (split screen), 24 s, one story in three 8 s acts, no flash-forward, loops.
Two figures chained by the ankle to anchor blocks under water. Each try: push off the sand, swim up, the chain goes
  taut and jerks them back; every jerk cracks a weak link a little (shown).
Left, GIVES UP: weaker tries, gives up at 10.4 s, passes out on the chain and slowly turns red.
Right, KEEPS GOING: keeps trying (time-lapse in act 2); the link snaps at the top of a try in act 3, he keeps rising,
  breaks the surface and climbs onto the bank into the dawn. Then the left one's link is shown: it was cracking too.
Try counts are plainly symbolic. Run from the sound folder: python3 visuals_gen.py"""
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
      const reach = (x, f, lean, tx, ty, hipY) => {
        const ua = LEN.ua, fa = LEN.fa, hy = hipY;
        const sx = x + f * Math.sin(lean) * LEN.to, sy = hy - Math.cos(lean) * LEN.to;
        let dx = f * (tx - sx), dy = ty - sy, d = Math.hypot(dx, dy); const dm = ua + fa - 2;
        if (d > dm) { dx *= dm / d; dy *= dm / d; d = dm; }
        const th = Math.atan2(dx, dy), al = Math.acos(clamp((ua * ua + d * d - fa * fa) / (2 * ua * d), -1, 1));
        const a = th - al, ex = Math.sin(a) * ua, ey = Math.cos(a) * ua;
        return [a - lean, Math.atan2(dx - ex, dy - ey) - a];
      };

      // ---------------- split screen: each half drawn in a 675-wide virtual space ----------------
      const SC = 0.8, VW = 540 / SC, GY = 1480;
      let SX0 = 0;
      const toScreen = (vx, vy) => [SX0 + vx * SC, GY + (vy - FLOOR) * SC];
      const half = (x0, fn) => { g.save(); g.beginPath(); g.rect(x0, 0, 540, 1920); g.clip(); SX0 = x0; g.translate(x0, GY); g.scale(SC, SC); g.translate(0, -FLOOR); fn(); g.restore(); };

      // ---------------- the water ----------------
      const SURF = 640, BANK = 612, AX = 420, FX = 330;
      const sea = (T, bankSide, dawn) => {
        // night sky above the surface
        const sk = g.createLinearGradient(0, 0, 0, SURF); sk.addColorStop(0, "#020308"); sk.addColorStop(1, "#0b1424"); g.fillStyle = sk; g.fillRect(-20, -400, VW + 40, SURF + 400);
        if (dawn > 0) { const dg = g.createLinearGradient(0, SURF - 300, 0, SURF); dg.addColorStop(0, "rgba(255,170,70,0)"); dg.addColorStop(1, "rgba(255,190,90," + 0.75 * dawn + ")"); g.fillStyle = dg; g.fillRect(-20, SURF - 300, VW + 40, 300); }
        for (let i = 0; i < 30; i++) { const x = hash(i + 3) * VW, y = SURF - 40 - hash(i + 33) * 300; g.fillStyle = "rgba(255,255,255," + (0.15 + 0.2 * Math.sin(T * 2 + i)) * (1 - dawn) + ")"; g.fillRect(x, y, 2, 2); }
        // water body
        const wg = g.createLinearGradient(0, SURF, 0, FLOOR); wg.addColorStop(0, "#0e3a5c"); wg.addColorStop(0.5, "#0a2740"); wg.addColorStop(1, "#06172a");
        g.fillStyle = wg; g.beginPath(); g.moveTo(-20, SURF);
        for (let x = -20; x <= VW + 20; x += 15) g.lineTo(x, SURF + 5 * Math.sin(x * 0.03 + T * 2.2));
        g.lineTo(VW + 20, FLOOR + 600); g.lineTo(-20, FLOOR + 600); g.closePath(); g.fill();
        // light rays from the surface
        g.save(); g.globalCompositeOperation = "lighter";
        for (let i = 0; i < 4; i++) { const x = 80 + i * 160 + 40 * Math.sin(T * 0.4 + i), w = 40 + 20 * hash(i), a = 0.035 + 0.02 * Math.sin(T * 0.9 + i * 2); g.fillStyle = "rgba(140,200,255," + a + ")"; g.beginPath(); g.moveTo(x, SURF); g.lineTo(x + w, SURF); g.lineTo(x + w + 160, FLOOR); g.lineTo(x + 90, FLOOR); g.closePath(); g.fill(); }
        g.restore();
        // the surface line
        g.strokeStyle = "rgba(170,220,255,0.55)"; g.lineWidth = 3; g.beginPath(); for (let x = -20; x <= VW + 20; x += 15) { const y = SURF + 5 * Math.sin(x * 0.03 + T * 2.2); x === -20 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke();
        // the bank on the outer side
        const bx0 = bankSide > 0 ? VW - 135 : -20, bx1 = bankSide > 0 ? VW + 20 : 135, edge = bankSide > 0 ? bx0 : bx1;
        g.fillStyle = "#1c1a17"; g.beginPath(); g.moveTo(bx0, FLOOR + 10); g.lineTo(bx0, BANK); g.lineTo(bx1, BANK); g.lineTo(bx1, FLOOR + 10); g.closePath(); g.fill();
        g.fillStyle = "#2a2722"; g.fillRect(bx0, BANK, bx1 - bx0, 14); g.fillStyle = "#4f7a36"; g.fillRect(bx0, BANK - 5, bx1 - bx0, 7);
        g.fillStyle = "rgba(10,40,64,0.45)"; g.fillRect(bx0, SURF, bx1 - bx0, FLOOR - SURF); // the bank's underwater part is tinted
        g.strokeStyle = "rgba(255,255,255,0.05)"; g.lineWidth = 2; for (let k = 0; k < 6; k++) { const y = BANK + 60 + k * 110; g.beginPath(); g.moveTo(edge, y); g.lineTo(edge + (bankSide > 0 ? 50 : -50), y + 30); g.stroke(); }
        // sand and seaweed
        g.fillStyle = "#2e2a22"; g.fillRect(-20, FLOOR, VW + 40, 600); g.fillStyle = "#3d372c"; g.fillRect(-20, FLOOR, VW + 40, 6);
        g.lineCap = "round";
        for (let i = 0; i < 9; i++) { const x = 30 + hash(i + 70) * (VW - 60); if (Math.abs(x - FX) < 90 || Math.abs(x - AX) < 60) continue; const h = 70 + 90 * hash(i + 71); g.strokeStyle = i % 2 ? "#1f5a3a" : "#2b6e45"; g.lineWidth = 7; g.beginPath(); g.moveTo(x, FLOOR); for (let k = 1; k <= 6; k++) g.lineTo(x + 14 * Math.sin(T * 1.3 + k * 0.7 + i) * k / 6, FLOOR - h * k / 6); g.stroke(); }
        // the anchor block and its ring
        g.fillStyle = "#3b3f46"; g.beginPath(); g.roundRect(AX - 46, FLOOR - 50, 92, 52, 8); g.fill(); g.fillStyle = "#4b5059"; g.fillRect(AX - 46, FLOOR - 50, 92, 8);
        g.strokeStyle = "#8b929c"; g.lineWidth = 6; g.beginPath(); g.arc(AX, FLOOR - 62, 12, 0, 7); g.stroke();
      };
      const bubbles = (T, x, y, seed0, every, n) => {
        g.save();
        for (let i = 0; i < n; i++) { const bt = Math.floor(T / every) * every - i * every + hash(seed0 + Math.floor(T / every) - i) * 0.1, age = T - bt; if (age < 0) continue; const by = y - age * 150; if (by < SURF + 6) continue; const bx = x + 10 * Math.sin(age * 5 + i) + 8 * hash(seed0 + i); g.strokeStyle = "rgba(200,235,255,0.7)"; g.lineWidth = 2; g.beginPath(); g.arc(bx, by, 3 + 3 * hash(seed0 + i * 3), 0, 7); g.stroke(); }
        g.restore();
      };

      // ---------------- the chain ----------------
      const CRACK_AT = 0.3; // the weak link sits 30% of the way from the ring to his hands
      let crackPos = [0, 0];
      const links = (pts, crack, hot, hiIdx) => {
        // pts: sampled points along the chain; a link every 22 px, alternating flat and edge-on
        g.save(); g.lineCap = "round";
        let acc = 0, k = 0;
        for (let i = 1; i < pts.length; i++) {
          const [x0, y0] = pts[i - 1], [x1, y1] = pts[i], d = Math.hypot(x1 - x0, y1 - y0); acc += d;
          if (acc < 22) continue; acc = 0; k++;
          const ang = Math.atan2(y1 - y0, x1 - x0);
          g.save(); g.translate(x1, y1); g.rotate(ang);
          const weak = hiIdx != null && k === hiIdx;
          g.strokeStyle = weak && hot > 0 ? "rgb(" + Math.round(lerp(139, 255, hot)) + "," + Math.round(lerp(146, 150, hot)) + "," + Math.round(lerp(156, 60, hot)) + ")" : "#8b929c";
          g.lineWidth = 5;
          if (k % 2) { g.beginPath(); g.ellipse(0, 0, 13, 7, 0, 0, 7); g.stroke(); } else { g.beginPath(); g.moveTo(-12, 0); g.lineTo(12, 0); g.stroke(); }
          if (weak && crack > 0) {
            crackPos = [x1, y1];
            const c = Math.sqrt(crack); g.strokeStyle = hot > 0.2 ? "rgba(255,170,60,0.95)" : "rgba(10,12,16,0.95)"; g.lineWidth = 3; if (hot > 0.2) { g.shadowColor = "#ff9a3a"; g.shadowBlur = 14 * hot; }
            g.beginPath(); g.moveTo(-2, -9); g.lineTo(2, -9 + 6 * c); g.lineTo(-3, -9 + 12 * c); g.lineTo(1, -9 + 18 * c); g.stroke();
            if (c > 0.5) { g.beginPath(); g.moveTo(2, -9 + 6 * c); g.lineTo(9, -9 + 9 * c); g.stroke(); }
          }
          g.restore();
        }
        g.restore();
      };
      const curve = (a, b, sag, n) => { const pts = [], mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2 + sag; for (let i = 0; i <= n; i++) { const t = i / n, u = 1 - t; pts.push([u * u * a[0] + 2 * u * t * mx + t * t * b[0], u * u * a[1] + 2 * u * t * my + t * t * b[1]]); } return pts; };
      // ring -> hands (taut) and hands -> ankle (sagging); the weak link is on the taut part
      const chain = (hands, ankle, crack, hot, taut) => {
        const ring = [AX, FLOOR - 62];
        const a = curve(ring, hands, lerp(30, 0, taut), 60), len = a.reduce((s, p, i) => (i ? s + Math.hypot(p[0] - a[i - 1][0], p[1] - a[i - 1][1]) : 0), 0);
        links(a, crack, hot, Math.max(2, Math.round((len * CRACK_AT) / 22)));
        links(curve(hands, ankle, 50, 40), 0, 0, null);
      };

      // ---------------- swimming up against the chain ----------------
      // one try per cycle: 0-0.18 crouch, 0.18-0.55 kick off and swim up, 0.55 the chain goes taut and jerks him back, then he sinks
      const HMAX = 175, JERK = 0.55;
      const tryH = (ph, amp) => {
        const hm = HMAX * amp;
        if (ph < 0.18) return 0;
        if (ph < JERK) return hm * eo((ph - 0.18) / (JERK - 0.18));
        if (ph < 0.64) return hm - 46 * amp * Math.sin(Math.PI * (ph - JERK) / 0.09);
        return hm * (1 - eio((ph - 0.64) / 0.36));
      };
      const swimPose = (ph, amp, T) => {
        const h = tryH(ph, amp), u = h / HMAX;
        const o = { x: lerp(FX, AX - 26, clamp(u, 0, 1)), f: 1, hipY: FLOOR - 150 - h, lean: 0, neck: -0.35 };
        if (ph < 0.18) { // crouch to push off
          const c = Math.sin(Math.PI * ph / 0.18); o.hipY = FLOOR - 150 + 38 * c; o.lean = 0.3 * c; o.neck = -0.35 + 0.2 * c;
          o.lL = [0.9 * c, -1.6 * c]; o.lR = [0.7 * c, -1.5 * c]; o.aL = [lerp(2.9, -0.6, c), 0.2]; o.aR = [lerp(-2.9, 0.5, c), -0.2];
        } else if (ph < JERK) { // kick and stroke upward
          const q = (ph - 0.18) / (JERK - 0.18), k = Math.sin(T * 22);
          o.lL = [0.1 + 0.18 * k, -0.15]; o.lR = [-0.1 - 0.18 * k, -0.15];
          const st = frac(q * 1.6), aa = st < 0.45 ? lerp(2.9, 0.4, eio(st / 0.45)) : lerp(0.4, 2.9, eio((st - 0.45) / 0.55));
          o.aL = [aa, -0.15]; o.aR = [-aa * 0.9, 0.15];
        } else if (ph < 0.64) { // yanked back by the ankle
          const j = Math.sin(Math.PI * (ph - JERK) / 0.09);
          o.lL = [-0.15 * j, 0]; o.lR = [-0.3 * j, -0.1]; o.neck = 0.55 * j; o.lean = 0.25 * j; o.aL = [2.6, 0.4]; o.aR = [-2.4, -0.4];
        } else { // sinking back down
          const q = (ph - 0.64) / 0.36;
          o.lL = [0.25 * q, -0.4 * q]; o.lR = [0.1 * q, -0.3 * q]; o.aL = [lerp(2.6, 2.9, q), 0.3]; o.aR = [lerp(-2.4, -2.9, q), -0.3]; o.neck = lerp(0.3, -0.3, q);
        }
        return { o, h, taut: ph >= JERK - 0.04 && ph < 0.66 ? 1 : clamp(u, 0, 1) * 0.6 };
      };
      // the chain straight from the ring to his ankle; the weak link 30% of the way up
      const chain2 = (ankle, crack, hot, taut) => {
        const ring = [AX, FLOOR - 62], a = curve(ring, ankle, lerp(60, 0, taut), 60);
        const len = a.reduce((s, p, i) => (i ? s + Math.hypot(p[0] - a[i - 1][0], p[1] - a[i - 1][1]) : 0), 0);
        links(a, crack, hot, Math.max(2, Math.round((len * CRACK_AT) / 22)));
      };

      // right: keeps trying; time-lapse in act 2; the link snaps on a try in act 3 and he keeps going up
      const cycR2 = (T) => T < 8 ? (T + 0.62) / 1.6 : T < 16 ? 8.62 / 1.6 + (T - 8) / 0.8 : 8.62 / 1.6 + 10 + (T - 16) / 1.3;
      let BRK = 18.6; { let best = 9; for (let t = 18.2; t < 19.0; t += 0.001) { const d = Math.abs(frac(cycR2(t)) - JERK); if (d < best) { best = d; BRK = t; } } }
      const NBR = Math.floor(cycR2(BRK) - JERK) + 1;
      const tries = (c) => (c < JERK ? 0 : Math.floor(c - JERK) + 1);
      const SURFT = BRK + 1.15, OUT = SURFT + 0.25, UPT = OUT + 0.8;
      // left: same at first, then weaker tries, gives up at 10.4 and passes out on the chain
      const STOP = 10.4;
      const cycL = (T) => { const t = Math.min(T, STOP); return t < 5 ? (t + 0.62) / 1.6 : t < 8 ? 5.62 / 1.6 + (t - 5) / 2.0 : 5.62 / 1.6 + 1.5 + (t - 8) / 2.4; };
      const ampL = (T) => T < 5 ? 1 : T < 8 ? lerp(1, 0.75, prog(T, 5, 1)) : 0.6;
      const crackL = (T) => { const c = cycL(T); let n = 0; for (let i = 0; i < 20; i++) { const tj = i + JERK; if (c >= tj) n += i < 3 ? 1 : i < 5 ? 0.75 : 0.35; } return n; };

      const rightSide = (T) => {
        const dawn = prog(T, SURFT - 0.2, 1.4);
        sea(T, 1, dawn);
        const c = cycR2(T);
        if (T < BRK) {
          const strain = T > 16 ? prog(T, 16, BRK - 16) : 0, sw = swimPose(frac(c), 1, T);
          if (strain > 0.3) sw.o.glowCol = "rgba(255,150,80," + 0.6 * strain + ")";
          const P = fig(sw.o);
          chain2(P.fL, tries(c) / NBR, strain, sw.taut);
          bubbles(T, P.head[0] + 18, P.head[1] - 10, 11, T > 8 && T < 16 ? 0.22 : 0.4, 8);
          const pf = frac(c) < 0.25 ? Math.sin(Math.PI * frac(c) / 0.25) : 0; if (pf > 0) { g.save(); g.fillStyle = "rgba(120,105,80," + 0.35 * pf + ")"; g.beginPath(); g.ellipse(FX + 10, FLOOR - 4, 40 + 30 * pf, 10 + 6 * pf, 0, 0, 7); g.fill(); g.restore(); }
          return { P, pulls: tries(c) };
        }
        // the snap at the top of a try: he keeps rising, up to the surface, then onto the bank
        const fb = prog(T, BRK, 0.5), h0 = HMAX;
        let o;
        if (T < SURFT) {
          const p = prog(T, BRK, SURFT - BRK), e = eo(p);
          o = { x: lerp(AX - 26, 470, e), f: 1, hipY: lerp(FLOOR - 150 - h0, SURF + 132, e), lean: 0.08, neck: -0.45 };
          const k = Math.sin(T * 22); o.lL = [0.1 + 0.18 * k, -0.15]; o.lR = [-0.1 - 0.18 * k, -0.15];
          const st = frac(T * 1.7), aa = st < 0.45 ? lerp(2.9, 0.4, eio(st / 0.45)) : lerp(0.4, 2.9, eio((st - 0.45) / 0.55)); o.aL = [aa, -0.15]; o.aR = [-aa * 0.9, 0.15];
        } else if (T < UPT) {
          const p = prog(T, OUT, UPT - OUT), e = eio(p);
          o = { x: lerp(470, 588, e), f: 1, hipY: lerp(SURF + 132, BANK - 153, e), lean: 0.8 * Math.sin(Math.PI * Math.min(1, p * 1.15)), neck: -0.2 };
          o.aL = reach(o.x, 1, o.lean, 560, BANK - 6, o.hipY); o.aR = reach(o.x, 1, o.lean, 590, BANK - 6, o.hipY);
          const st = eo(prog(p, 0.5, 0.5)); o.lL = [lerp(1.3, 0.05, st), lerp(-1.6, -0.05, st)]; o.lR = [lerp(0.5, -0.05, st), lerp(-0.9, -0.05, st)];
        } else {
          const ch = eo(prog(T, UPT + 0.2, 0.4));
          o = { x: 588, f: 1, hipY: BANK - 153, lean: 0, neck: lerp(-0.2, -0.45, ch), aR: [lerp(0.3, 2.8, ch), 0.15], aL: [lerp(0.3, -2.6, ch), -0.15], glowCol: "rgba(255,206,90,0.9)" };
        }
        const P = fig(o);
        links(curve([AX, FLOOR - 62], [AX + 50 + 20 * eo(fb), FLOOR - 6], 10, 20), 0, 0, null);
        const sw = 8 * Math.sin(T * 3); links(curve(P.fL, [P.fL[0] + sw, P.fL[1] + 80], 0, 16), 0, 0, null);
        if (fb < 1) { g.save(); g.globalCompositeOperation = "lighter"; g.strokeStyle = "rgba(255,220,160," + (1 - fb) + ")"; g.lineWidth = 6 * (1 - fb) + 1; g.beginPath(); g.arc(crackPos[0], crackPos[1], 20 + 260 * eo(fb), 0, 7); g.stroke(); g.restore(); }
        { g.save(); for (let i = 0; i < 28; i++) { const age = T - BRK - hash(i + 300) * 0.3; if (age < 0) continue; const y = crackPos[1] - age * (180 + 120 * hash(i + 301)); if (y < SURF + 6) continue; g.strokeStyle = "rgba(200,235,255,0.75)"; g.lineWidth = 2; g.beginPath(); g.arc(crackPos[0] + (hash(i + 302) - 0.5) * 90 + 10 * Math.sin(age * 6 + i), y, 3 + 5 * hash(i + 303), 0, 7); g.stroke(); } g.restore(); }
        if (T < SURFT) bubbles(T, P.head[0] + 18, P.head[1] - 10, 12, 0.18, 8);
        const sp = prog(T, SURFT, 1.0);
        if (sp > 0 && sp < 1) {
          g.save(); g.strokeStyle = "rgba(190,230,255," + (1 - sp) + ")"; g.lineWidth = 3;
          for (let k = 0; k < 2; k++) { const r = 30 + 160 * eo(clamp(sp - k * 0.2, 0, 1)); g.beginPath(); g.ellipse(470, SURF, r, r * 0.18, 0, 0, 7); g.stroke(); }
          g.fillStyle = "rgba(200,235,255," + (1 - sp) + ")"; for (let i = 0; i < 12; i++) { const a = -Math.PI / 2 + (hash(i + 400) - 0.5) * 2.2, v = 260 + 200 * hash(i + 401), t = sp * 0.9; g.beginPath(); g.arc(470 + Math.cos(a) * v * t, SURF - 40 + Math.sin(a) * v * t + 500 * t * t, 5, 0, 7); g.fill(); }
          g.restore();
        }
        return { P, pulls: NBR, free: true, top: T >= UPT };
      };
      const leftSide = (T) => {
        sea(T, -1, 0);
        const c = cycL(T), sw = swimPose(T < STOP ? frac(c) : 0.999, ampL(T), T);
        // passing out: goes limp, floats on the chain, turns red
        const lk = eo(prog(T, STOP, 1.6)), red = prog(T, STOP + 0.6, 4.5);
        let o = sw.o;
        if (lk > 0) {
          const bob = 10 * Math.sin(T * 0.9);
          const limp = { x: FX + 20, f: 1, hipY: FLOOR - 150 - 110 + bob, lean: 0.75, neck: 1.0, lL: [0.35, -0.6], lR: [-0.15, -0.45], aL: [2.2, 0.5], aR: [1.9, 0.7] };
          o = blend(Object.assign({ lL: [0, 0], lR: [0, 0], aL: [0, 0], aR: [0, 0] }, o), limp, lk);
        }
        if (red > 0) { o.col = "rgb(255," + Math.round(lerp(244, 80, red)) + "," + Math.round(lerp(242, 70, red)) + ")"; o.glowCol = "rgba(255,60,50," + 0.8 * red + ")"; }
        const P = fig(o);
        chain2(P.fL, crackL(T) / NBR, 0, lk > 0 ? lerp(sw.taut, 0.7, lk) : sw.taut);
        if (T < STOP + 0.2) bubbles(T, P.head[0] + 18, P.head[1] - 10, 21, 0.45, 6);
        // his last breath: a burst of bubbles, then nothing
        { g.save(); for (let i = 0; i < 14; i++) { const age = T - STOP - 0.2 - hash(i + 700) * 0.4; if (age < 0 || age > 4) continue; const y = P.head[1] - 10 - age * (150 + 80 * hash(i + 701)); if (y < SURF + 6) continue; g.strokeStyle = "rgba(200,235,255,0.7)"; g.lineWidth = 2; g.beginPath(); g.arc(P.head[0] + 18 + (hash(i + 702) - 0.5) * 30, y, 3 + 4 * hash(i + 703), 0, 7); g.stroke(); } g.restore(); }
        return { P, pulls: tries(c), red };
      };
      const blend = (a, b, k) => { const o = Object.assign({}, a); for (const key of ["x", "hipY", "lean", "neck"]) o[key] = lerp(a[key] || 0, b[key], k); for (const key of ["lL", "lR", "aL", "aR"]) o[key] = [lerp((a[key] || [0, 0])[0], b[key][0], k), lerp((a[key] || [0, 0])[1], b[key][1], k)]; return o; };

      // ---------------- one frame ----------------
      const LEFT_SAY = [[5.3, "IT'S TOO STRONG…"], [8.6, "I CAN'T…"], [9.9, "I GIVE UP."]];
      const scene = (T) => {
        let L, R;
        half(0, () => { L = leftSide(T); });
        const cpL = toScreenAt(0, crackPos);
        half(540, () => { R = rightSide(T); });
        const cpR = toScreenAt(540, crackPos);
        const lit = prog(T, SURFT, 1.4);
        if (lit > 0) { g.save(); g.globalCompositeOperation = "lighter"; const gl = g.createRadialGradient(1010, 880, 20, 1010, 880, 700 * lit); gl.addColorStop(0, "rgba(255,206,90," + 0.18 * lit + ")"); gl.addColorStop(1, "rgba(255,190,60,0)"); g.fillStyle = gl; g.fillRect(0, 0, 1080, 1920); g.restore(); }
        g.save(); let fg = g.createLinearGradient(0, 560, 0, 700); fg.addColorStop(0, "rgba(0,0,0,1)"); fg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = fg; g.fillRect(0, 0, 1080, 700);
        fg = g.createLinearGradient(0, 1700, 0, 1880); fg.addColorStop(0, "rgba(0,0,0,0)"); fg.addColorStop(1, "rgba(0,0,0,1)"); g.fillStyle = fg; g.fillRect(0, 1700, 1080, 220); g.restore();
        g.save(); const dg = g.createLinearGradient(0, 600, 0, 1800); dg.addColorStop(0, "rgba(255,255,255,0)"); dg.addColorStop(0.5, "rgba(255,255,255,0.2)"); dg.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = dg; g.fillRect(MID - 1, 600, 2, 1200); g.restore();
        txt("GIVES UP", 270, 640, 30, "#d9dbe0", { ls: 5 }); txt("KEEPS GOING", 810, 640, 30, "#d9dbe0", { ls: 5 });
        txt(T >= STOP + 0.3 ? "TRIES " + L.pulls + " · GAVE UP" : "TRIES " + L.pulls, 270, 690, 22, T >= STOP + 0.3 ? "#ff8a80" : "#9fd4ff", { ls: 2 });
        txt(R.free ? "TRIES " + R.pulls + " · FREE" : "TRIES " + R.pulls, 810, 690, 22, R.free ? GOLD : "#9fd4ff", { ls: 2 });
        if (T >= 8 && T < 16) txt("TIME-LAPSE ▸▸", MID, 750, 17, "#9aa0aa", { ls: 3, box: "rgba(20,22,26,0.9)", a: 0.6 + 0.4 * Math.abs(Math.sin(T * 4)) });
        // the weak link, pointed out on both sides
        const ring = (p, k, col) => { if (k <= 0) return; g.save(); g.globalAlpha = k; g.strokeStyle = col; g.lineWidth = 3; g.setLineDash([6, 6]); g.beginPath(); g.arc(p[0], p[1], 26, 0, 7); g.stroke(); g.restore(); };
        { const k = eo(prog(T, 6.3, 0.3)) * (1 - prog(T, 7.8, 0.3)); ring(cpL, k, "#ffd27a"); ring(cpR, k, "#ffd27a"); }
        { const k = eo(prog(T, UPT + 0.3, 0.5)) * (1 - prog(T, 22.0, 0.3)); ring(cpL, k, "#ff8a80"); if (k > 0) txt("HIS WAS CRACKING TOO.", 270, cpL[1] + 70, 19, "#ff8a80", { ls: 2, a: k, box: "rgba(0,0,0,0.8)" }); }
        const head = (P, x0) => [x0 + P.head[0] * SC, GY + (P.head[1] - FLOOR) * SC];
        const lh = head(L.P, 0);
        for (const [t0, s] of LEFT_SAY) { const p = prog(T, t0, 1.5); if (p > 0 && p < 1) txt(s, clamp(lh[0] + 30, 130, 410), lh[1] - 70 - 16 * p, 18, "#e2e4e8", { ls: 1, box: "rgba(58,61,68,0.95)", a: Math.min(1, p * 6) * (1 - prog(p, 0.8, 0.2)) }); }
        // the left one has passed out: his half darkens
        if (L.red > 0) { g.save(); const vg = g.createRadialGradient(270, 1380, 100, 270, 1380, 650); vg.addColorStop(0, "rgba(60,0,0,0)"); vg.addColorStop(1, "rgba(90,0,0," + 0.5 * L.red + ")"); g.fillStyle = vg; g.fillRect(0, 1004, 540, 916); g.restore(); }
        const lesson = (s, t0, y, col, size) => txt(s, MID, y, size || 30, col || "#ffffff", { a: eo(prog(T, t0, 0.4)), ls: 2, glow: col ? 12 : 0, box: "rgba(0,0,0,0.75)" });
        if (T > 6.3 && T < 8) lesson("EVERY TRY LEAVES A MARK.", 6.3, 1600, null, 28);
        if (T > 14.2 && T < 16) lesson("IT'S BREAKING. YOU JUST CAN'T SEE IT.", 14.2, 1600, null, 24);
        if (T > 22.2) { lesson("KEEP GOING.", 22.2, 1580, null, 36); lesson("IT BREAKS.", 22.45, 1632, GOLD, 36); }
      };
      const toScreenAt = (x0, p) => [x0 + p[0] * SC, GY + (p[1] - FLOOR) * SC];

      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        const k = Math.min(2, Math.floor(t / SEG));
        scene(t);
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
