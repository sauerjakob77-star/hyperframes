"""Dark Stickman 07 "The Last Key", 24 s, a 1 s flash-forward cold open + one story in three 8 s acts, loops.
0 FLASH-FORWARD (0-1 s): key 100 turning and the door bursting open with light.
1 (1-8 s): 100 keys, one door. TALENT, LUCK and MOTIVATION try 3, 1 and 6 keys and quit; YOU keeps going.
2 (8-16 s): they sit and laugh while YOU tries key after key (time-lapse to 96).
3 (16-24 s): 97, 98, 99 fail, YOU sags; key 100 opens the door. "MOST PEOPLE QUIT ONE KEY TOO EARLY."
The 100 keys are a plainly symbolic number. Style: see ../../STYLE.md. Run from the sound folder: python3 visuals_gen.py"""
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
      const FF = 1.0; // flash-forward cold open length
      const HIP_Y = FLOOR - 144 - 9;
      // two-bone arm IK: angles for fig() so the hand lands on (tx, ty); the elbow bends downward
      const reach = (x, f, lean, tx, ty, hipY) => {
        const ua = LEN.ua, fa = LEN.fa, hy = hipY == null ? HIP_Y : hipY;
        const sx = x + f * Math.sin(lean) * LEN.to, sy = hy - Math.cos(lean) * LEN.to;
        let dx = f * (tx - sx), dy = ty - sy, d = Math.hypot(dx, dy); const dm = ua + fa - 2;
        if (d > dm) { dx *= dm / d; dy *= dm / d; d = dm; }
        const th = Math.atan2(dx, dy), al = Math.acos(clamp((ua * ua + d * d - fa * fa) / (2 * ua * d), -1, 1));
        const a = th - al, ex = Math.sin(a) * ua, ey = Math.cos(a) * ua;
        return [a - lean, Math.atan2(dx - ex, dy - ey) - a];
      };
      const frac = (x) => x - Math.floor(x);

      // ---------------- the two doors ----------------
      const DT = 820, KY = 1030;
      const DL = { x0: 150, x1: 330, kx: 182 }, DR = { x0: 742, x1: 922, kx: 774 };
      const door = (D, open, leak) => {
        const { x0, x1, kx } = D, cx = (x0 + x1) / 2;
        // whatever is behind it leaks a thin line of gold under the door
        g.save(); g.globalCompositeOperation = "lighter";
        const lk = g.createRadialGradient(cx, FLOOR, 4, cx, FLOOR, 140); lk.addColorStop(0, "rgba(255,201,74," + 0.35 * leak + ")"); lk.addColorStop(1, "rgba(255,201,74,0)");
        g.fillStyle = lk; g.beginPath(); g.ellipse(cx, FLOOR + 2, 140, 22, 0, 0, 7); g.fill();
        g.fillStyle = "rgba(255,214,110," + leak + ")"; g.fillRect(x0 + 4, FLOOR - 3, x1 - x0 - 8, 3);
        g.restore();
        if (open > 0) {
          // the room behind: pure light
          g.save();
          const gr = g.createLinearGradient(0, DT, 0, FLOOR); gr.addColorStop(0, "#fff3c8"); gr.addColorStop(1, "#ffd36a");
          g.fillStyle = gr; g.globalAlpha = clamp(open * 3, 0, 1); g.fillRect(x0, DT, x1 - x0, FLOOR - DT);
          g.globalCompositeOperation = "lighter"; g.globalAlpha = 1;
          const R = 160 + 620 * open, gl = g.createRadialGradient(cx, (DT + FLOOR) / 2, 30, cx, (DT + FLOOR) / 2, R);
          gl.addColorStop(0, "rgba(255,214,110," + 0.55 * open + ")"); gl.addColorStop(1, "rgba(255,190,60,0)");
          g.fillStyle = gl; g.beginPath(); g.arc(cx, (DT + FLOOR) / 2, R, 0, 7); g.fill();
          // light spilling over the floor toward us
          const fl = g.createLinearGradient(0, FLOOR, 0, FLOOR + 230); fl.addColorStop(0, "rgba(255,214,110," + 0.32 * open + ")"); fl.addColorStop(1, "rgba(255,214,110,0)");
          g.fillStyle = fl; g.beginPath(); g.moveTo(x0, FLOOR); g.lineTo(x1, FLOOR); g.lineTo(x1 + 260 * open, FLOOR + 330); g.lineTo(x0 - 420 * open, FLOOR + 330); g.closePath(); g.fill();
          // rays
          for (let i = 0; i < 7; i++) {
            const an = -Math.PI * (0.1 + 0.8 * i / 6), L = (260 + 260 * hash(i + 3)) * open;
            g.fillStyle = "rgba(255,225,140," + 0.10 * open + ")"; g.beginPath(); g.moveTo(cx, (DT + FLOOR) / 2);
            g.lineTo(cx + Math.cos(an - 0.06) * L * 1.6, (DT + FLOOR) / 2 + Math.sin(an - 0.06) * L); g.lineTo(cx + Math.cos(an + 0.06) * L * 1.6, (DT + FLOOR) / 2 + Math.sin(an + 0.06) * L); g.closePath(); g.fill();
          }
          g.restore();
        } else { g.save(); g.fillStyle = "#050506"; g.fillRect(x0, DT, x1 - x0, FLOOR - DT); g.restore(); }
        // the frame
        g.save(); g.strokeStyle = "#454952"; g.lineWidth = 12; g.lineJoin = "round"; g.beginPath(); g.moveTo(x0 - 6, FLOOR); g.lineTo(x0 - 6, DT - 6); g.lineTo(x1 + 6, DT - 6); g.lineTo(x1 + 6, FLOOR); g.stroke(); g.restore();
        // the panel swings toward us on its right-hand hinge
        const a = open * 1.38, w = (x1 - x0) * Math.cos(a), xe = x1 - w, sw = Math.sin(a);
        g.save();
        g.fillStyle = "#1d1f24"; g.strokeStyle = "#5a5e68"; g.lineWidth = 4;
        g.beginPath(); g.moveTo(x1, DT); g.lineTo(xe, DT - 46 * sw); g.lineTo(xe, FLOOR + 22 * sw); g.lineTo(x1, FLOOR); g.closePath(); g.fill(); g.stroke();
        if (open < 0.02) {
          g.strokeStyle = "#2e3138"; g.lineWidth = 4;
          g.strokeRect(x0 + 22, DT + 24, x1 - x0 - 44, 160); g.strokeRect(x0 + 22, DT + 220, x1 - x0 - 44, FLOOR - DT - 250);
          // lock plate and keyhole
          g.fillStyle = "#6c6f78"; g.beginPath(); g.roundRect(kx - 13, KY - 34, 26, 68, 6); g.fill();
          g.fillStyle = "#0b0b0d"; g.beginPath(); g.arc(kx, KY - 6, 6, 0, 7); g.fill(); g.beginPath(); g.moveTo(kx - 4, KY - 4); g.lineTo(kx + 4, KY - 4); g.lineTo(kx + 6, KY + 14); g.lineTo(kx - 6, KY + 14); g.closePath(); g.fill();
        } else {
          g.fillStyle = "#6c6f78"; g.beginPath(); g.roundRect(xe + 4 * Math.cos(a) + 2, KY - 34, Math.max(4, 26 * Math.cos(a)), 68, 4); g.fill();
        }
        g.restore();
      };

      // ---------------- keys ----------------
      // turn = how far the key is rotated in the lock (0 flat, 1 = a quarter turn: the bow squashes to an edge)
      const key = (x, y, rot, s, turn, a) => {
        g.save(); g.globalAlpha = a == null ? 1 : a; g.translate(x, y); g.rotate(rot); g.scale(s, s * Math.max(0.12, Math.cos((turn || 0) * Math.PI / 2)));
        g.strokeStyle = GOLD; g.fillStyle = GOLD; g.shadowColor = "rgba(255,201,74,0.7)"; g.shadowBlur = 10; g.lineWidth = 5; g.lineCap = "round";
        g.beginPath(); g.arc(-10, 0, 9, 0, 7); g.stroke();
        g.beginPath(); g.moveTo(-1, 0); g.lineTo(32, 0); g.stroke();
        g.lineWidth = 4; g.beginPath(); g.moveTo(22, 0); g.lineTo(22, 8); g.moveTo(29, 0); g.lineTo(29, 6); g.stroke();
        g.restore();
      };
      const ring = (x, y, left) => {
        g.save(); g.strokeStyle = GOLD; g.lineWidth = 3; g.shadowColor = "rgba(255,201,74,0.6)"; g.shadowBlur = 8; g.beginPath(); g.arc(x, y + 12, 12, 0, 7); g.stroke(); g.restore();
        const n = Math.round(clamp(left, 0, 1) * 7);
        for (let i = 0; i < n; i++) key(x + (i - (n - 1) / 2) * 5, y + 26, Math.PI / 2 + (i - (n - 1) / 2) * 0.22, 0.55, 0, 0.95);
      };
      // the tried keys pile up in front of the door
      const pileSpot = (D, i) => {
        const w = D.x1 - D.x0 - 20, u = hash(i * 1.7 + 0.3), hh = 30 * Math.sqrt(Math.min(1, i / 100)) * (1 - Math.abs(2 * u - 1)) * hash(i + 9);
        return [D.x0 + 10 + w * u, FLOOR + 6 - hh, (hash(i + 4) - 0.5) * 2.4];
      };
      const pile = (D, n) => { for (let i = 0; i < Math.min(n, 100); i++) { const p = pileSpot(D, i); key(p[0], p[1], p[2], 0.5, 0.75, 0.9); } };
      // one failed try, ph 0..1: reach in, wiggle, red cross, toss it onto the pile
      const tryFail = (D, ph, rest, idx) => {
        const lock = [D.kx - 34, KY];
        const ins = eo(prog(ph, 0, 0.28)), back = eo(prog(ph, 0.62, 0.3));
        const hand = ph < 0.62 ? [lerp(rest[0], lock[0], ins), lerp(rest[1], lock[1], ins)] : [lerp(lock[0], rest[0], back), lerp(lock[1], rest[1], back)];
        if (ph < 0.62) key(hand[0] + 6, hand[1], 0, 0.85, ph > 0.3 ? 0.35 * Math.abs(Math.sin((ph - 0.3) * 30)) : 0);
        else { const p = prog(ph, 0.62, 0.38), sp = pileSpot(D, idx); key(lerp(lock[0], sp[0], p), lerp(lock[1], sp[1], p) - 120 * Math.sin(Math.PI * p), (1 - p) * 0 + p * (sp[2] + 6 * Math.PI), 0.7, 0); }
        if (ph > 0.42 && ph < 0.85) txt("✗", D.kx + 4, KY - 74, 46, RED, { glow: 16, a: 1 - prog(ph, 0.6, 0.25), ls: 0 });
        return hand;
      };

      // ---------------- the story, on one clock T (0..24) ----------------
      // right: YOU, steady, key after key. 1-8 one every 0.5 s; 8-15.6 time-lapse to 96; then 97, 98, 99 fail; 100 opens.
      const ACT3 = [[16.0, 1.1], [17.1, 1.1], [18.2, 1.2]];
      const OPEN_T = 21.3, TURN_T = 21.0, INS_T = 20.6, SLUMP = [19.4, 20.3];
      const youKeys = (T) => {
        if (T < 1.2) return { done: 0, ph: -1 };
        if (T < 8.0) { const q = (T - 1.2) / 0.5; return { done: Math.floor(q), ph: frac(q) }; }
        if (T < 15.6) { const u = prog(T, 8.0, 7.6), q = 13.6 + 82.4 * (0.6 * u + 0.4 * u * u); return { done: Math.floor(q), ph: frac(q), lapse: true }; }
        if (T < 16.0) return { done: 96, ph: -1 };
        for (let i = 0; i < 3; i++) { const [a, d] = ACT3[i]; if (T < a + d) return { done: 96 + i, ph: (T - a) / d }; }
        return { done: 99, ph: -1 };
      };
      const YX = 672;
      const you = (T) => {
        const k = youKeys(T), rest = [YX + 44, 1095];
        let hand = rest, col = WHITE, glow = null, lean = 0.06, neck = 0.1, aL = [0.55, 0.85], keyInLock = false;
        if (k.ph >= 0 && !k.lapse) hand = tryFail(DR, k.ph, rest, k.done);
        if (k.lapse) {
          // time-lapse: the hand stays at the lock and keys stream onto the pile
          hand = [DR.kx - 34 + 4 * Math.sin(T * 47), KY + 3 * Math.sin(T * 61)];
          key(hand[0] + 6, hand[1], 0, 0.85, 0.3 * Math.abs(Math.sin(T * 40)));
          for (let j = 0; j < 3; j++) { const p = frac(k.ph + j / 3), sp = pileSpot(DR, k.done + j); key(lerp(DR.kx - 34, sp[0], p), lerp(KY, sp[1], p) - 110 * Math.sin(Math.PI * p), p * 9, 0.7, 0, 0.9); }
          if (frac(T * 6) < 0.5) txt("✗", DR.kx + 4, KY - 74, 40, RED, { glow: 14, a: 0.85, ls: 0 });
        }
        // key 99 fails: he sags and goes red for a moment
        const sl = prog(T, SLUMP[0], 0.3) * (1 - prog(T, SLUMP[1], 0.3));
        if (sl > 0) { lean = lerp(0.06, 0.42, eo(sl)); neck = lerp(0.1, 0.55, eo(sl)); hand = [lerp(rest[0], YX + 30, sl), lerp(rest[1], 1130, sl)]; aL = [lerp(0.55, 0.1, sl), lerp(0.85, 0.15, sl)]; col = "rgb(255," + Math.round(lerp(244, 110, sl)) + "," + Math.round(lerp(242, 100, sl)) + ")"; glow = "rgba(255,80,70," + 0.8 * sl + ")"; }
        // key 100
        const lock = [DR.kx - 34, KY];
        if (T >= INS_T && T < OPEN_T + 0.05) { const ins = eo(prog(T, INS_T, 0.35)); hand = [lerp(rest[0], lock[0], ins), lerp(rest[1], lock[1], ins)]; keyInLock = true; }
        const turn = eo(prog(T, TURN_T, 0.25));
        if (keyInLock) key(hand[0] + 6, hand[1], 0, 0.85, turn);
        if (T >= TURN_T + 0.25 && T < TURN_T + 0.6) { const q = prog(T, TURN_T + 0.25, 0.35); g.save(); g.globalCompositeOperation = "lighter"; g.fillStyle = "rgba(255,230,150," + (1 - q) + ")"; g.shadowColor = GOLD; g.shadowBlur = 40; g.beginPath(); g.arc(DR.kx, KY, 10 + 50 * q, 0, 7); g.fill(); g.restore(); }
        const ch = eo(prog(T, OPEN_T + 0.25, 0.35));
        if (T >= OPEN_T + 0.05) hand = [lerp(lock[0], rest[0], eo(prog(T, OPEN_T + 0.05, 0.2))), lerp(lock[1], rest[1], eo(prog(T, OPEN_T + 0.05, 0.2)))];
        const opts = { x: YX, f: 1, lean: lean - 0.1 * ch, neck: neck - 0.35 * ch, col, glowCol: glow, hipY: HIP_Y - 18 * Math.sin(Math.PI * prog(T, OPEN_T + 0.25, 0.4)) };
        opts.aR = ch > 0 ? [lerp(reach(YX, 1, lean, hand[0], hand[1])[0], 2.75, ch), lerp(reach(YX, 1, lean, hand[0], hand[1])[1], 0.15, ch)] : reach(YX, 1, lean, hand[0], hand[1], opts.hipY);
        opts.aL = [lerp(aL[0], -2.6, ch), lerp(aL[1], -0.15, ch)];
        if (k.ph < 0 || k.lapse || true) opts.lL = [0.12, -0.05], opts.lR = [-0.12, -0.05];
        const P = fig(opts);
        if (ch < 0.5 && !keyInLock) ring(P.hL[0], P.hL[1], 1 - k.done / 100);
        txt("YOU", P.head[0], P.head[1] - 62, 24, sl > 0.3 ? "#ff8a80" : "#ffffff", { ls: 5, glow: 10 });
        return k;
      };

      // left: three who try a few keys each and stop
      const THEM = [
        { name: "TALENT", enter: -1, t0: 1.1, P: 0.55, n: 3, seat: 362 },
        { name: "LUCK", enter: 2.9, t0: 3.75, P: 0.6, n: 1, seat: 430 },
        { name: "MOTIVATION", enter: 4.45, t0: 5.25, P: 0.28, n: 6, seat: 497 },
      ];
      const LXP = 92, SEAT_Y = FLOOR - 20, STAND = 21.65;
      const seated = { lL: [2.6, -2.45], lR: [2.5, -2.35] };
      const them = (T) => {
        let tried = 0, cur = null, msg = null;
        THEM.forEach((m, i) => {
          const tEnd = m.t0 + m.P * m.n, wIn = m.enter < 0 ? 1 : prog(T, m.enter, 0.75), wOut = prog(T, tEnd + 0.3, 0.8), sit = eo(prog(T, tEnd + 1.1, 0.25));
          if (m.enter >= 0 && T < m.enter) return;
          const trying = T >= m.t0 && T < tEnd, ph = trying ? frac((T - m.t0) / m.P) : -1, kk = trying ? Math.floor((T - m.t0) / m.P) : m.n;
          tried += T >= m.t0 ? Math.min(m.n, Math.floor((T - m.t0) / m.P)) : 0;
          const rest = [LXP + 44, 1095];
          let x = wOut > 0 ? lerp(LXP, m.seat, eo(wOut)) : lerp(-90, LXP, eo(wIn)), o = { f: 1, col: GREY, glowCol: "rgba(200,205,215,0.25)", lean: 0.04, neck: 0.1 };
          const walking = (wIn > 0 && wIn < 1) || (wOut > 0 && wOut < 1);
          if (walking) Object.assign(o, walk(T * 11 + i, 0.9));
          let hand = null;
          if (trying) { hand = tryFail(DL, ph, rest, tried); cur = { name: m.name, k: kk + 1 }; }
          if (T >= tEnd && T < tEnd + 0.3) { const q = Math.sin(Math.PI * prog(T, tEnd, 0.3)); o.aL = [lerp(0.4, 1.4, q), 0.5]; o.aR = [lerp(-0.3, -1.4, q), 0.5]; o.neck = -0.15 * q; }
          if (T >= tEnd && T < tEnd + 1.3) msg = { s: "QUIT AT KEY " + m.n, a: 1 - prog(T, tEnd + 1.0, 0.3), p: eo(prog(T, tEnd, 0.2)) };
          // sitting on the floor, laughing at the one still trying; they get up when the door opens
          const up = eo(prog(T, STAND, 0.5)), st = sit * (1 - up);
          if (sit > 0) {
            const bob = T > 8 && T < STAND ? 0.08 * Math.abs(Math.sin(T * 9 + i * 1.3)) : 0;
            o.hipY = lerp(HIP_Y, SEAT_Y, st); o.lL = [lerp(0.05, seated.lL[0], st), lerp(-0.05, seated.lL[1], st)]; o.lR = [lerp(-0.05, seated.lR[0], st), lerp(-0.05, seated.lR[1], st)];
            o.lean = lerp(0.04, 0.12 - bob, st); o.neck = lerp(0.1, -0.35 - bob, st);
            o.aL = [lerp(0.4, 1.1 + bob * 3, st), lerp(0.4, 0.5, st)]; o.aR = [lerp(-0.2, 0.9, st), lerp(0.4, 0.9, st)];
            if (up > 0) { o.aL = [lerp(0.9, 2.55, up), lerp(0.6, 1.2, up)]; o.neck = lerp(-0.25, -0.1, up); o.col = "rgb(" + Math.round(lerp(138, 215, up)) + "," + Math.round(lerp(143, 195, up)) + "," + Math.round(lerp(153, 150, up)) + ")"; }
          } else if (hand) { o.aR = reach(x, 1, o.lean, hand[0], hand[1]); o.aL = [0.55, 0.85]; }
          o.x = x;
          const P = fig(o);
          if (sit === 0 && !walking && T < tEnd) ring(P.hL[0], P.hL[1], 1 - kk / 100);
          txt(m.name, P.head[0], P.head[1] - 56 - (sit > 0.5 ? 28 * (i % 2) : 0), 17, "#9aa0aa", { ls: 3 });
        });
        return { tried, cur, msg };
      };

      // what they shout while he keeps going
      const MOCK = ["HA HA", "STILL TRYING?", "GIVE UP", "IT'S LOCKED", "HA HA HA", "NONE OF THEM FIT", "WASTE OF TIME", "JUST STOP"];
      const mocks = (T) => {
        const list = MOCK.map((s, i) => [8.3 + 0.92 * i, s, i % 3]).concat([[19.45, "TOLD YOU.", 1]]);
        for (const [t0, s, who] of list) {
          const p = prog(T, t0, 1.5); if (p <= 0 || p >= 1) continue;
          const sx = THEM[who].seat + 20, x = lerp(sx, 610, eo(p)), y = lerp(990, 860, eo(p)) - 70 * Math.sin(Math.PI * p);
          g.save(); g.translate(x, y); g.rotate((who - 1) * 0.08); txt(s, 0, 0, 20, "#e2e4e8", { ls: 2, box: "rgba(58,61,68,0.95)", a: Math.min(1, p * 6) * (1 - prog(p, 0.8, 0.2)) }); g.restore();
        }
      };

      // ---------------- one frame of the story ----------------
      const scene = (T, ff) => {
        spot(285, 1); spot(830, 1); floorLine(); divider();
        const open = eo(prog(T, OPEN_T, 0.8));
        door(DL, 0, 0.22 + 0.05 * Math.sin(T * 3));
        door(DR, open, 0.22 + 0.5 * prog(youKeys(T).done, 0, 100) + 0.05 * Math.sin(T * 3 + 1));
        const L = them(T);
        pile(DL, L.tried);
        const k = you(T);
        pile(DR, k.done);
        if (open > 0) { g.save(); g.globalCompositeOperation = "lighter"; g.fillStyle = "rgba(255,200,90," + 0.06 * open + ")"; g.fillRect(0, 0, 1080, 1920); g.restore(); }
        mocks(T);
        if (L.msg) { g.save(); g.translate(240, 760); g.scale(0.6 + 0.4 * L.msg.p, 0.6 + 0.4 * L.msg.p); txt(L.msg.s, 0, 0, 24, RED, { ls: 3, a: L.msg.a, glow: 10 }); g.restore(); }
        if (ff) return;
        // counters
        if (L.cur) txt(L.cur.name + "  KEY " + L.cur.k, 285, 1300, 26, "#c9ccd3", { ls: 2 });
        else if (T > 7.3) txt("THEY STOPPED AT KEY 6", 285, 1300, 22, GREY, { ls: 1 });
        const n = T >= INS_T ? 100 : Math.min(100, k.done + (k.ph >= 0 ? 1 : 0)) || 1;
        txt("KEY " + n, 810, 1300, 34, n === 100 && T >= TURN_T + 0.25 ? GOLD : "#ffffff", { ls: 3, glow: n === 100 && T >= TURN_T + 0.25 ? 16 : 0, box: open > 0 ? "rgba(0,0,0,0.78)" : null });
        txt("OF 100", 810, 1346, 18, open > 0 ? "#d9dbe0" : GREY, { ls: 3, box: open > 0 ? "rgba(0,0,0,0.78)" : null });
        if (k.lapse) txt("TIME-LAPSE ▸▸", 810, 760, 20, "#9aa0aa", { ls: 3, a: 0.6 + 0.4 * Math.abs(Math.sin(T * 4)) });
        // lessons
        if (T > 6.3 && T < 8) txt("MOST PEOPLE QUIT EARLY.", MID, 1405, 30, "#ffffff", { a: eo(prog(T, 6.3, 0.4)), ls: 2 });
        if (T > 14.2 && T < 16) txt("THEY LAUGH. YOU KEEP TRYING.", MID, 1405, 30, "#ffffff", { a: eo(prog(T, 14.2, 0.4)), ls: 2 });
        if (T > 22.2) { g.save(); g.globalAlpha = 0.8 * eo(prog(T, 22.2, 0.4)); g.fillStyle = "#000"; g.beginPath(); g.roundRect(MID - 330, 1368, 660, 118, 18); g.fill(); g.restore(); txt("MOST PEOPLE QUIT", MID, 1405, 32, "#ffffff", { a: eo(prog(T, 22.2, 0.4)), ls: 2 }); txt("ONE KEY TOO EARLY.", MID, 1452, 32, GOLD, { a: eo(prog(T, 22.45, 0.4)), ls: 2, glow: 12 }); }
      };

      // ---------------- the cold open: the last key turning, already moving on frame 0 ----------------
      const coldOpen = (t) => {
        const cx = DR.kx, cy = KY - 40, s = 1.0 + 0.14 * eo(t / FF);
        g.save(); g.translate(cx, cy); g.scale(s, s); g.translate(-cx, -cy); scene(OPEN_T - 0.02 + 0.95 * t, true); g.restore();
        const pp = eo(clamp(t / 0.3, 0, 1));
        g.save(); g.translate(810, 1330); g.scale(1.3 - 0.3 * pp, 1.3 - 0.3 * pp); txt("KEY 100", 0, 0, 92, GOLD, { ls: 3, glow: 30 }); g.restore();
        txt("QUIT AT KEY 6", 270, 1330, 40, "#8a8f99", { ls: 2 });
      };

      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        let k;
        if (t < FF) { k = 2; coldOpen(t); }
        else { k = Math.min(2, Math.floor(t / SEG)); scene(t, false); }
        drawLogo(g, 1, MID, 1000, 0.7, 0.5); // QUICK WHY watermark, centred
        txt("100 KEYS. ONE OPENS IT.", MID, 300, 44, "#ffffff", { ls: 4 });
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
