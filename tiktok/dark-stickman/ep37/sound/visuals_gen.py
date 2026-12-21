"""Dark Stickman 37 "Timing / Beginner vs Master", 38 s - three scenes with hard cuts and an end card.
SCENE 1 (0-10.5) "TRUST THE TIMING / OF YOUR LIFE.": at dusk on a dirt road the gold hero runs after a military truck
full of grey figures; the last one reaches back, but he is too slow - the truck pulls away and climbs the hill ("WAIT!").
He stops at its foot, hands on knees ("..."). Behind the ridge the truck explodes; he shields his face, then stands.
SCENE 2 (10.5-24) stacked: BEGINNER shoots 3 times (TRIES 1-2-3, all miss: "THIS IS HARD.", "I'M NOT TALENTED.")
and walks off. MASTER (gold) shoots in a time-lapse, MISSED races to 10,000, the floor fills with balls - then one
swish, gold flash. "THE MASTER HAS FAILED MORE TIMES / THAN THE BEGINNER HAS EVEN TRIED."
SCENE 3 (24-34.4) "THE DIFFERENCE BETWEEN I HAVE TO WIN / AND I NEED TO WIN.": a stadium sprint, the camera runs with
them. HAVE TO (grey) leads, NEED TO (gold) closes in and dives over the line in slow motion - photo-finish flash,
"0.01 S", grey: "SO CLOSE...". END (34.4-38): black, no logo, only the message fading in out of a blur:
"YOUR TIME / WILL COME." (gold).
"""
import os
from common import HEAD, JS_PRE, JS_POST
LOGO = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'brand', 'logo.js')).read()

DUR = 38.0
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
      const CUT = 10.5, SC = 0.9, LEGH = (LEN.th + LEN.sh + 9) * SC;
      const stand = (x, fl, f) => ({ x, hipY: fl - LEGH, f: f || 1, s: SC, lean: 0.02, neck: 0, lL: [0.05, -0.05], lR: [-0.05, -0.05], aL: [0.15, 0.2], aR: [-0.1, 0.2] });
      const run = (x, fl, ph, amp, f) => Object.assign(stand(x, fl, f), walk(ph, amp), { hipY: fl - LEGH - 6 * Math.abs(Math.sin(ph)) * amp, lean: 0.12 * amp });
      const title = (l1, l2, s1, s2, a) => { txt(l1, MID, 300, s1, WHITE, { ls: 5, a, glow: 6 }); txt(l2, MID, 300 + s1 * 0.6 + s2 * 0.75, s2, GOLD, { ls: 5, a, glow: 12 }); };

      // ================= SCENE 1: TRUST THE TIMING =================
      const GY = 1560, HZ = 1330;
      const deadTree = (x, y, h, k) => { g.save(); g.strokeStyle = "#0b0807"; g.lineCap = "round"; const br = (x0, y0, a, l, w, d) => { if (d > 3 || l < 8) return; const x1 = x0 + Math.sin(a) * l, y1 = y0 - Math.cos(a) * l; g.lineWidth = w; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); br(x1, y1, a - 0.5 - 0.2 * hash(k + d), l * 0.62, w * 0.6, d + 1); br(x1, y1, a + 0.45 + 0.2 * hash(k + d + 5), l * 0.58, w * 0.6, d + 1); }; br(x, y, 0.05 * (hash(k) - 0.5), h, 9, 0); g.restore(); };
      // the road runs flat, then climbs a hill on the right and goes over its ridge
      const RIDGE = 1415, HILL0 = 620, HILL1 = 1110;
      const roadY = (x) => x <= HILL0 ? GY : x >= HILL1 ? RIDGE + (x - HILL1) * 0.25 : GY - (GY - RIDGE) * sstep((x - HILL0) / (HILL1 - HILL0));
      // truck x over time: a slow roll, then it pulls away and slows a little on the climb
      const truckX = (t) => 500 + 52 * t + 7 * t * t - 1.2 * Math.max(0, t - 3) * Math.max(0, t - 3);
      const truckPose = (t) => {
        const x = truckX(t), xr = x - 80, xf = x + 110, yr = roadY(xr), yf = roadY(xf);
        const ang = Math.atan2(yf - yr, xf - xr), bob = 2.2 * Math.sin(t * 13) + 1.4 * Math.sin(t * 7.3);
        return { x: (xr + xf) / 2 - 15, y: (yr + yf) / 2 + bob, ang };
      };
      const truck = (T, t, reachW) => {
        g.save(); g.translate(T.x, T.y); g.rotate(T.ang);
        g.fillStyle = "rgba(0,0,0,0.5)"; g.beginPath(); g.ellipse(0, 0, 190, 12, 0, 0, 7); g.fill();
        g.fillStyle = "#3f4a26"; g.fillRect(-175, -96, 330, 44);
        g.fillStyle = "#4d5a2e"; g.fillRect(-175, -152, 245, 58);
        g.strokeStyle = "#2c341a"; g.lineWidth = 4; for (let i = 1; i < 6; i++) { g.beginPath(); g.moveTo(-175 + i * 41, -150); g.lineTo(-175 + i * 41, -96); g.stroke(); }
        g.fillStyle = "#56652f"; g.beginPath(); g.moveTo(78, -52); g.lineTo(78, -175); g.lineTo(130, -175); g.lineTo(162, -120); g.lineTo(162, -52); g.closePath(); g.fill();
        g.fillStyle = "#1b2026"; g.beginPath(); g.moveTo(92, -165); g.lineTo(126, -165); g.lineTo(148, -124); g.lineTo(92, -124); g.closePath(); g.fill();
        g.fillStyle = "#ffcf7a"; g.fillRect(156, -84, 8, 12);
        // passengers sit in the bed (local coordinates); the last one reaches back
        [-150, -100, -50, 0].forEach((px, i) => {
          const sway = 0.06 * Math.sin(t * 6 + i);
          const P = { x: px, hipY: -150, f: i === 0 ? -1 : (i % 2 ? 1 : -1), s: 0.55, lean: 0.05 + sway, neck: 0, lL: [1.45, -1.4], lR: [1.4, -1.45], aL: [0.3, 0.4], aR: [0.2, 0.3] };
          if (i === 0 && reachW) { const c = Math.cos(-T.ang), s = Math.sin(-T.ang), dx = reachW[0] - T.x, dy = reachW[1] - T.y; P.lean = 0.4; P.aR = armTo(P, [dx * c - dy * s, dx * s + dy * c], 1); P.aL = [-0.5, 0.3]; }
          fig(Object.assign({ col: "#9a9ca3", glowCol: "rgba(150,150,160,0.25)" }, P));
        });
        g.fillStyle = "#4d5a2e"; g.fillRect(-175, -152, 245, 22);
        const rot = truckX(t) / 34;
        for (const wx of [-118, -40, 112]) { g.save(); g.translate(wx, -34); g.rotate(rot); g.fillStyle = "#121315"; g.beginPath(); g.arc(0, 0, 34, 0, 7); g.fill(); g.strokeStyle = "#555"; g.lineWidth = 4; g.beginPath(); g.moveTo(-18, 0); g.lineTo(18, 0); g.moveTo(0, -18); g.lineTo(0, 18); g.stroke(); g.restore(); }
        g.restore();
      };
      const dust = (t) => {
        for (let i = 0; i < 14; i++) {
          const born = t - (i * 0.18 + (t % 0.18)), age = t - born; if (born < 0 || age > 1.6) continue;
          const x = truckX(born) - 200 - 30 * age, y = roadY(x + 30 * age) - 10 - 40 * age;
          g.fillStyle = "rgba(150,110,80," + (0.22 * (1 - age / 1.6)) + ")"; g.beginPath(); g.arc(x, y, 14 + 26 * age, 0, 7); g.fill();
        }
      };
      const BOOM = 8.6, BX = 1060, BY = RIDGE - 30;
      const scene1 = (t) => {
        const zoom = 1 + 0.035 * (t / CUT);
        g.save(); g.beginPath(); g.rect(0, 430, 1080, 1420); g.clip();
        g.translate(540, 1140); g.scale(zoom, zoom); g.translate(-540, -1140);
        const sky = g.createLinearGradient(0, 430, 0, HZ); sky.addColorStop(0, "#050507"); sky.addColorStop(0.6, "#1c0e08"); sky.addColorStop(1, "#5a2a10"); g.fillStyle = sky; g.fillRect(-40, 400, 1160, HZ - 400);
        const gr = g.createRadialGradient(760, HZ, 20, 760, HZ, 520); gr.addColorStop(0, "rgba(255,140,60,0.35)"); gr.addColorStop(1, "rgba(255,140,60,0)"); g.fillStyle = gr; g.fillRect(-40, 800, 1160, 700);
        g.fillStyle = "#0e0907"; g.beginPath(); g.moveTo(-40, HZ + 10); for (let x = -40; x <= 1120; x += 40) g.lineTo(x, HZ - 18 - 26 * Math.sin(x * 0.011) - 14 * Math.sin(x * 0.031)); g.lineTo(1120, 1900); g.lineTo(-40, 1900); g.fill();
        deadTree(70, HZ - 10, 70, 1); deadTree(300, HZ - 22, 46, 2); deadTree(640, HZ - 30, 34, 4);
        // the explosion behind the ridge (the hill hides its bottom)
        if (t >= BOOM) {
          const u = t - BOOM, cx = BX, cy = BY;
          const fb = g.createRadialGradient(cx, cy, 5, cx, cy, 90 + 220 * eo(Math.min(u / 0.6, 1)));
          fb.addColorStop(0, "rgba(255,250,220," + Math.exp(-u * 3) + ")"); fb.addColorStop(0.35, "rgba(255,170,60," + (0.9 * Math.exp(-u * 0.9)) + ")"); fb.addColorStop(1, "rgba(255,90,20,0)");
          g.fillStyle = fb; g.fillRect(cx - 400, cy - 400, 800, 800);
          for (let i = 0; i < 10; i++) { const a = hash(i) * 6.28, r = 50 + (100 + 80 * hash(i + 3)) * eo(Math.min(u / 1.2, 1)); g.fillStyle = "rgba(255," + Math.round(120 + 80 * hash(i + 6)) + ",40," + (0.85 * Math.exp(-u * 0.8)) + ")"; g.beginPath(); g.arc(cx - Math.abs(Math.cos(a)) * r * 0.9, cy - Math.abs(Math.sin(a)) * r * 1.1, 34 + 30 * hash(i + 9), 0, 7); g.fill(); }
          for (let i = 0; i < 9; i++) { const r = 40 + 26 * hash(i + 30); g.fillStyle = "rgba(40,36,34," + (0.75 * at(t, BOOM + 0.5, 0.6) * Math.exp(-u * 0.2)) + ")"; g.beginPath(); g.arc(cx - 60 + (hash(i + 40) - 0.5) * 160, cy - 90 - u * 50 * (0.6 + hash(i)) - 24 * i, r + u * 12, 0, 7); g.fill(); }
          for (let i = 0; i < 24; i++) { const a = -1.4 - 1.5 * hash(i + 60), v = 300 + 300 * hash(i + 70); const sx = cx + Math.cos(a) * v * u, sy = cy + Math.sin(a) * v * u + 420 * u * u; if (u < 1.6) { g.fillStyle = "rgba(255,210,120," + (1 - u / 1.6) + ")"; g.beginPath(); g.arc(sx, sy, 3, 0, 7); g.fill(); } }
        }
        // ground with the hill and the road
        g.fillStyle = "#130d0a"; g.beginPath(); g.moveTo(-40, 1900); g.lineTo(-40, GY - 2); for (let x = -40; x <= 1130; x += 10) g.lineTo(x, roadY(x) - 2); g.lineTo(1130, 1900); g.closePath(); g.fill();
        g.strokeStyle = "rgba(255,170,110,0.28)"; g.lineWidth = 3; g.beginPath(); for (let x = -40; x <= 1130; x += 10) x === -40 ? g.moveTo(x, roadY(x)) : g.lineTo(x, roadY(x)); g.stroke();
        deadTree(1000, roadY(1000) + 4, 64, 3);
        if (t >= BOOM) { const u = t - BOOM; g.strokeStyle = "rgba(255,220,170," + Math.max(0, 0.55 - u * 0.45) + ")"; g.lineWidth = 3; g.beginPath(); g.arc(BX, BY, 30 + 560 * eo(Math.min(u / 1.4, 1)), 0, 7); g.stroke(); }
        // the runner: fast at first, but never fast enough; he gives out at the foot of the hill
        const rx = t < 5.4 ? 130 + 100 * t * (1 - t / 16) : 487 + 40 * eo(at(t, 5.4, 1.2));
        let P;
        const T = truckPose(t);
        if (t < 6.6) {
          const amp = t < 4.4 ? 1.35 : lerp(1.35, 0.3, at(t, 4.4, 2.2));
          P = run(rx, roadY(rx), t * 10 - 0.6 * Math.max(0, t - 4.4) * Math.max(0, t - 4.4), amp, 1); P.lean = 0.28 * amp;
          if (t > 1.6 && t < 5.0) { const Rr = Object.assign({}, P); Rr.aR = armTo(Rr, [rx + 160, roadY(rx) - LEGH - 120], 1); P = mixP(P, Rr, Math.min(sstep((t - 1.6) / 0.5), 1 - sstep((t - 4.5) / 0.5))); }
        } else {
          const fy = roadY(rx);
          const S0 = stand(rx, fy), K = Object.assign(stand(rx, fy), { lean: 0.85, neck: 0.3, lL: [0.25, -0.35], lR: [0.1, -0.4], hipY: fy - LEGH + 10 }); K.aR = armTo(K, [rx + 62, fy - 72], 1); K.aL = armTo(K, [rx + 48, fy - 64], 1);
          const SH = stand(rx, fy); SH.lean = -0.12; SH.aR = armTo(SH, [rx + 60, fy - LEGH - 165], 1); SH.aL = [0.3, 0.6];
          const UP = stand(rx, fy); UP.neck = -0.05;
          P = mixP(mixP(mixP(S0, K, sstep((t - 6.6) / 0.5)), SH, sstep((t - BOOM - 0.05) / 0.25) * (1 - sstep((t - 9.5) / 0.5))), UP, sstep((t - 9.5) / 0.5));
        }
        if (truckX(t) < 1400) { dust(t); truck(T, t, t > 1.4 && t < 5.0 ? [rx + 170, roadY(rx) - LEGH - 110] : null); }
        const R = fig(Object.assign({ col: "#ffffff", glowCol: "rgba(255,201,74,0.9)" }, P));
        if (t >= BOOM) { const u = t - BOOM; g.fillStyle = "rgba(255,235,200," + 0.5 * Math.exp(-u * 8) + ")"; g.fillRect(-40, 400, 1160, 1500); }
        g.restore();
        const h = R.head; bubble("WAIT!", h[0] + 50, h[1] - 90, showFor(t, 4.4, 5.9));
        bubble("...", h[0] + 50, h[1] - 90, showFor(t, 7.2, 8.4));
        title("TRUST THE TIMING", "OF YOUR LIFE.", 46, 54, 1);
      };

      // ================= SCENE 2: BEGINNER vs MASTER =================
      const PS = 0.95, PH = 680, TOPY = 430, BOTY = 1170, CAM = 700, FLW = 1240;
      const panel = (y0, fn) => { g.save(); g.beginPath(); g.rect(0, y0, 1080, PH); g.clip(); g.translate(0, y0); g.scale(PS, PS); g.translate(0, -CAM); fn(); g.restore(); };
      const toScr = (y0, p) => [p[0] * PS, y0 + (p[1] - CAM) * PS];
      const PX = 250, RIM = [905, 945], RIMF = [878, 945];
      const gym = () => {
        g.fillStyle = "#08080a"; g.fillRect(0, 600, 1140, 900);
        const sp = g.createRadialGradient(560, 700, 10, 560, 1150, 620); sp.addColorStop(0, "rgba(255,255,255,0.14)"); sp.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = sp; g.beginPath(); g.moveTo(470, 700); g.lineTo(650, 700); g.lineTo(980, FLW); g.lineTo(140, FLW); g.closePath(); g.fill();
        g.fillStyle = "#111114"; g.fillRect(0, FLW, 1140, 300); g.fillStyle = "rgba(255,255,255,0.3)"; g.fillRect(0, FLW, 1140, 3);
        // hoop
        g.fillStyle = "#3a3c42"; g.fillRect(1000, 880, 12, FLW - 880); g.fillRect(950, 880, 56, 8);
        g.fillStyle = "#e8e9ec"; g.fillRect(946, 830, 10, 140);
        g.strokeStyle = "#ff6a2a"; g.lineWidth = 6; g.beginPath(); g.moveTo(RIMF[0], RIM[1]); g.lineTo(946, RIM[1]); g.stroke();
        g.strokeStyle = "rgba(255,255,255,0.7)"; g.lineWidth = 2; g.beginPath(); for (let i = 0; i <= 4; i++) { const x = RIMF[0] + i * 17; g.moveTo(x, RIM[1]); g.lineTo(892 + i * 10, RIM[1] + 50); } g.moveTo(884, RIM[1] + 25); g.lineTo(938, RIM[1] + 25); g.moveTo(892, RIM[1] + 50); g.lineTo(932, RIM[1] + 50); g.stroke();
      };
      const ball = (x, y, r) => { g.save(); g.fillStyle = "#ff7a2e"; g.shadowColor = "rgba(255,122,46,0.6)"; g.shadowBlur = 10; g.beginPath(); g.arc(x, y, r || 17, 0, 7); g.fill(); g.shadowBlur = 0; g.strokeStyle = "#5a2208"; g.lineWidth = 2; g.beginPath(); g.moveTo(x - (r || 17), y); g.lineTo(x + (r || 17), y); g.moveTo(x, y - (r || 17)); g.lineTo(x, y + (r || 17)); g.stroke(); g.restore(); };
      const REL = [PX + 40, FLW - LEGH - 150];
      // a ball's position u seconds after release (null when gone); hit = swish
      const flight = (u, hit, sd) => {
        const D = 0.85;
        if (u < 0) return null;
        if (u < D) { const k = u / D; return [lerp(REL[0], hit ? RIM[0] : RIMF[0] + 6, k), lerp(REL[1], RIM[1] - 18, k) - 330 * 4 * k * (1 - k)]; }
        const v = u - D;
        if (hit) { if (v > 0.7) return [RIM[0], FLW - 17]; return [RIM[0], Math.min(FLW - 17, RIM[1] - 18 + 900 * v * v + 120 * v)]; }
        const dx = -(120 + 160 * hash(sd)), tt = Math.min(v, 1.2);
        const yy = RIM[1] - 18 - 220 * tt + 900 * tt * tt; return [RIMF[0] + dx * tt, Math.min(FLW - 17, yy)];
      };
      const shooter = (t, shots, col, glowCol, extra) => {
        // shots: release times; pose follows the latest
        let last = -9, next = 99; for (const s of shots) { if (s <= t) last = s; else { next = s; break; } }
        const S0 = stand(PX, FLW); S0.aR = armTo(S0, [PX + 40, FLW - LEGH - 70], 1); S0.aL = armTo(S0, [PX + 26, FLW - LEGH - 64], 1);
        const W = Object.assign(stand(PX, FLW), { hipY: FLW - LEGH + 14, lL: [0.3, -0.6], lR: [0.15, -0.6], lean: 0.1 }); W.aR = armTo(W, [PX + 44, FLW - LEGH - 30], 1); W.aL = armTo(W, [PX + 30, FLW - LEGH - 26], 1);
        const U = Object.assign(stand(PX, FLW), { hipY: FLW - LEGH - 10, lean: -0.05 }); U.aR = armTo(U, [PX + 80, FLW - LEGH - 250], 1); U.aL = armTo(U, [PX + 66, FLW - LEGH - 238], 1);
        const gap = Math.min(0.55, (next - last) * 0.45), wind = next - t < gap ? 1 - (next - t) / gap : 0, fol = 1 - at(t, last, Math.min(0.5, (next - last) * 0.5));
        let P = mixP(mixP(S0, W, sstep(wind)), U, last > -9 ? fol : 0);
        if (extra) P = extra(P);
        const F = fig(Object.assign({ col, glowCol }, P));
        if (t >= next - gap || last < 0 || t - last > 0.35) { if (!(extra && extra.noBall)) ball(F.hR[0] + 8, F.hR[1] - 14); }
        return F;
      };
      const counter = (label, v, col, flash) => {
        g.save(); g.fillStyle = "#050506"; g.strokeStyle = flash > 0 ? GOLD : "rgba(255,255,255,0.25)"; g.lineWidth = 3; g.beginPath(); g.roundRect(470, 760, 190, 92, 8); g.fill(); g.stroke(); g.restore();
        txt(label, 565, 782, 16, "#9a9ca3", { ls: 4 });
        txt(v, 565, 822, 40, col, { ls: 2, glow: 10 });
      };
      const B0 = CUT;
      const BSH = [B0 + 0.7, B0 + 2.7, B0 + 4.7];
      const MSH = (() => { const a = []; let s = B0 + 0.5, dt = 0.8; while (s < 19.6) { a.push(s); s += dt; dt = Math.max(0.22, dt * 0.86); } a.push(19.9, 20.6, 21.3); return a; })();
      const FINAL = 21.3;
      const missedAt = (t) => t < MSH[0] ? 0 : t >= FINAL ? 10000 : Math.round(10000 * Math.pow(clamp((t - MSH[0]) / (20.65 - MSH[0]), 0, 1), 2.6));
      const scene2 = (t) => {
        const tries = BSH.filter((s) => s <= t).length;
        let A, Bf;
        panel(TOPY, () => {
          gym();
          // beginner's missed balls
          BSH.forEach((s, i) => { const p = flight(t - s, false, i + 1); if (p) ball(p[0], p[1]); });
          const leave = at(t, 17.8, 1.9);
          const ex = (P) => leave > 0 ? Object.assign(run(lerp(PX, -140, leave), FLW, t * 8, 0.8, -1), { lean: 0.15 }) : P; ex.noBall = leave > 0;
          if (leave < 1) A = shooter(t, BSH, "#eef0f4", "rgba(255,255,255,0.45)", ex);
          counter("TRIES", String(tries), "#ff4a4a", 0);
        });
        panel(BOTY, () => {
          gym();
          // a floor full of misses
          const n = Math.min(46, Math.floor(missedAt(t) / 180));
          for (let i = 0; i < n; i++) ball(560 + (hash(i + 3) - 0.5) * 560 + 120 * (hash(i + 8) - 0.5), FLW - 17 - (i > 30 ? 26 * hash(i) : 0), 15);
          MSH.forEach((s, i) => { if (t - s < 2.0) { const p = flight(t - s, s === FINAL, i + 9); if (p && t >= s) ball(p[0], p[1]); } });
          // speed blur ghosts while it is a time-lapse
          const fast = clamp((t - 13) / 2, 0, 1) * (1 - at(t, 19.4, 0.4));
          if (fast > 0) for (let k = 1; k <= 2; k++) { const P = stand(PX, FLW); P.aR = armTo(P, [PX + 80, FLW - LEGH - 250 + 60 * k], 1); P.aL = [0.3 * k, 0.3]; fig(Object.assign({ col: GOLD, glowCol: "rgba(255,201,74,0.3)", a: 0.18 * fast / k }, P)); }
          const mx = (P) => P; mx.noBall = t > FINAL; Bf = shooter(t, MSH, "#ffffff", "rgba(255,201,74,0.9)", mx);
          const sw = t >= FINAL + 0.85 ? 1 - at(t, FINAL + 0.85, 1.2) : 0;
          if (sw > 0) { const r = g.createRadialGradient(RIM[0], RIM[1], 5, RIM[0], RIM[1], 260); r.addColorStop(0, "rgba(255,210,110," + 0.7 * sw + ")"); r.addColorStop(1, "rgba(255,210,110,0)"); g.fillStyle = r; g.fillRect(RIM[0] - 270, RIM[1] - 270, 540, 540); }
          if (t >= FINAL + 0.85) txt("MADE IT.", 565, 890, 30, GOLD, { ls: 4, glow: 14, a: at(t, FINAL + 0.85, 0.2) });
          counter("MISSED", missedAt(t).toLocaleString("en-US"), t >= FINAL + 0.85 ? GOLD : "#ff4a4a", t >= FINAL + 0.85 ? 1 : 0);
        });
        g.save(); g.strokeStyle = "rgba(255,255,255,0.12)"; g.lineWidth = 2; g.strokeRect(1, TOPY, 1078, PH); g.strokeRect(1, BOTY, 1078, PH); g.restore();
        txt("BEGINNER", 150, TOPY + 44, 26, "#eef0f4", { ls: 5, box: "rgba(0,0,0,0.55)" });
        txt("MASTER", 130, BOTY + 44, 26, GOLD, { ls: 5, glow: 10, box: "rgba(0,0,0,0.55)" });
        if (A) { const h = toScr(TOPY, A.head); bubble("THIS IS HARD.", h[0] + 60, h[1] - 80, showFor(t, 14.0, 15.1)); bubble("I'M NOT TALENTED.", h[0] + 80, h[1] - 80, showFor(t, 16.2, 17.7)); }
        title("THE MASTER HAS FAILED MORE TIMES", "THAN THE BEGINNER HAS EVEN TRIED.", 36, 36, sstep((t - CUT) / 0.25));
      };

      // ================= SCENE 3: I HAVE TO WIN vs I NEED TO WIN =================
      const CUT2 = 24.0, END = 34.4, TY = 1530, FIN = 5190;
      // slow motion around the dive: local time u -> story time
      const warp = (u) => u < 7.6 ? u : u < 8.8 ? 7.6 + 0.4 * (u - 7.6) : 8.08 + (u - 8.8);
      const greyX = (s) => s < 8.2 ? 300 + 600 * s : 300 + 600 * 8.2 + 600 * (1 - Math.exp(-(s - 8.2) * 2.2)) / 2.2;
      const DIVE = 7.55, LANDS = 7.95;
      const heroX = (s) => {
        const gap = 175 - 150 * eio(clamp((s - 3.6) / 3.95, 0, 1));
        if (s < DIVE) return greyX(s) - gap;
        const x0 = greyX(DIVE) - 25, d = s - DIVE;
        return x0 + 980 * (1 - Math.exp(-d * 2.6)) / 2.6 * (1 + 0.2 * Math.exp(-d));
      };
      const stadium = (cam, s) => {
        const sk = g.createLinearGradient(0, 430, 0, TY); sk.addColorStop(0, "#040405"); sk.addColorStop(1, "#141518"); g.fillStyle = sk; g.fillRect(0, 430, 1080, TY - 430);
        // floodlights
        for (let i = 0; i < 4; i++) { const x = ((i * 420 - cam * 0.08) % 1680 + 1680) % 1680 - 200, y = 560; const r = g.createRadialGradient(x, y, 2, x, y, 170); r.addColorStop(0, "rgba(255,255,255,0.75)"); r.addColorStop(0.08, "rgba(255,255,255,0.28)"); r.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = r; g.fillRect(x - 170, y - 170, 340, 340); }
        // the crowd on the stands
        g.fillStyle = "#0c0c0e"; g.fillRect(0, 760, 1080, 520);
        for (let row = 0; row < 9; row++) for (let i = 0; i < 46; i++) {
          const wx = i * 26 + (row % 2) * 13, x = ((wx - cam * 0.35) % 1196 + 1196) % 1196 - 58, y = 790 + row * 52 + 4 * Math.sin(s * 9 + i + row);
          g.fillStyle = "rgba(200,202,208," + (0.12 + 0.1 * hash(i * 9 + row)) + ")"; g.beginPath(); g.arc(x, y, 8, 0, 7); g.fill(); g.fillRect(x - 9, y + 8, 18, 22);
        }
        g.fillStyle = "#1d1e23"; g.fillRect(0, 1280, 1080, TY - 1280);
        // the track
        g.fillStyle = "#24252b"; g.fillRect(0, TY, 1080, 1850 - TY);
        g.fillStyle = "rgba(255,255,255,0.35)"; for (const y of [TY, TY + 90, TY + 200]) g.fillRect(0, y, 1080, 3);
        for (let k = Math.floor(cam / 300); k < cam / 300 + 5; k++) { const x = k * 300 - cam; g.fillStyle = "rgba(255,255,255,0.12)"; g.fillRect(x, TY + 30, 40, 4); g.fillRect(x + 60, TY + 140, 40, 4); }
        // finish line
        const fx = FIN - cam; if (fx > -80 && fx < 1160) {
          for (let i = 0; i < 10; i++) for (let j = 0; j < 2; j++) { g.fillStyle = (i + j) % 2 ? "#ffffff" : "#16171b"; g.fillRect(fx - 12 + j * 12, TY + i * 32, 12, 32); }
          g.fillStyle = "rgba(255,60,60,0.9)"; g.shadowColor = RED; g.shadowBlur = 16; g.fillRect(fx - 2, TY - 330, 4, 330); g.shadowBlur = 0;
          g.fillStyle = "#e8e9ec"; g.fillRect(fx - 4, TY - 346, 8, 18);
        }
      };
      const sprinter = (x, s, col, glowCol, mode, d, FY) => {
        let P;
        if (mode === "run") { P = run(x, FY, s * 13, 1.5, 1); P.lean = 0.3; P.hipY -= 6; }
        else if (mode === "dive") {
          const k = clamp(d / 0.3, 0, 1), fly = Math.sin(Math.PI * clamp(d / (LANDS - DIVE), 0, 1));
          const D = { x, hipY: FY - 60 - 70 * fly, f: 1, s: SC, lean: 1.45, neck: 0.1, lL: [-1.25, 0.1], lR: [-1.45, -0.05], aL: [-1.55, 0.05], aR: [-1.4, 0.1] };
          if (d > LANDS - DIVE) { D.hipY = FY - 20; D.lean = 1.52; }
          P = mixP(Object.assign(run(x, FY, s * 13, 1.5, 1), { lean: 0.3 }), D, eo(k));
        } else { // ease to a stop and stand
          const S0 = stand(x, FY); S0.lean = 0.25; S0.neck = 0.25; S0.aL = [0.3, 0.4]; S0.aR = [-0.2, 0.4];
          P = mixP(Object.assign(run(x, FY, s * 13, 1.5 * (1 - clamp(d, 0, 1)), 1), { lean: 0.3 * (1 - clamp(d, 0, 1)) }), S0, eio(clamp(d, 0, 1)));
        }
        return fig(Object.assign({ col, glowCol }, P));
      };
      const scene3 = (T) => {
        const u = T - CUT2, s = warp(u);
        const gx = greyX(s), hx = heroX(s), cam = Math.min((gx + hx) / 2 - 470, FIN - 560);
        const zoom = 1 + 0.06 * eio(clamp((u - 6.8) / 1.0, 0, 1)) - 0.06 * eio(clamp((u - 9.0) / 0.8, 0, 1));
        g.save(); g.beginPath(); g.rect(0, 430, 1080, 1420); g.clip();
        g.translate(560, TY - 150); g.scale(zoom, zoom); g.translate(-560, -(TY - 150));
        stadium(cam, s);
        const G = sprinter(gx - cam, s, "#9a9ca3", "rgba(150,150,160,0.25)", s < 8.25 ? "run" : "stop", s - 8.25, TY + 45);
        const H = sprinter(hx - cam, s, "#ffffff", "rgba(255,201,74,0.9)", s < DIVE ? "run" : "dive", s - DIVE, TY + 160);
        // sliding sparks after the landing
        if (s > LANDS && s < LANDS + 1.2) for (let i = 0; i < 12; i++) { const a = s - LANDS, px = hx - cam - 60 - 120 * a * hash(i), py = TY + 154 - 40 * a * hash(i + 4) + 60 * a * a; g.fillStyle = "rgba(255,226,160," + (1 - a / 1.2) + ")"; g.beginPath(); g.arc(px, py, 3, 0, 7); g.fill(); }
        // the photo-finish flash when the hero's hands cross the line
        const cross = 7.82; if (s > cross) { const f = Math.exp(-(s - cross) * 5); g.fillStyle = "rgba(255,255,255," + 0.55 * f + ")"; g.fillRect(0, 430, 1080, 1420); }
        g.restore();
        // labels above them while they run
        const la = (1 - sstep((u - 6.4) / 0.4)) * sstep((u - 0.2) / 0.3);
        if (la > 0) { txt("HAVE TO", G.head[0], G.head[1] - 70, 20, "#b9bbc1", { ls: 4, a: la, box: "rgba(0,0,0,0.6)" }); txt("NEED TO", H.head[0], H.head[1] - 70, 20, GOLD, { ls: 4, a: la, glow: 8, box: "rgba(0,0,0,0.6)" }); }
        if (s > 8.4) { txt("0.01 S", 540, 760, 64, GOLD, { ls: 6, glow: 16, a: sstep((s - 8.4) / 0.3) * (1 - sstep((T - END + 0.4) / 0.4)) }); }
        bubble("SO CLOSE...", G.head[0] + 40, G.head[1] - 90, showFor(s, 8.9, 10.6));
        title("THE DIFFERENCE BETWEEN I HAVE TO WIN", "AND I NEED TO WIN.", 32, 44, sstep((u) / 0.25));
      };

      // ================= THE END: just the message =================
      const endCard = (T) => {
        const word = (s, y, size, col, t0) => {
          const k = clamp((T - t0) / 1.1, 0, 1), e = eo(k);
          if (k <= 0) return;
          g.save(); g.filter = "blur(" + (14 * (1 - e)).toFixed(2) + "px)";
          g.translate(MID, y); g.scale(1.12 - 0.12 * e, 1.12 - 0.12 * e);
          txt(s, 0, 0, size, col, { ls: 10 + 8 * (1 - e), a: e, glow: col === GOLD ? 26 * (0.75 + 0.25 * Math.sin((T - t0) * 2.4)) : 10 });
          g.restore();
        };
        word("YOUR TIME", 900, 92, WHITE, END + 0.35);
        word("WILL COME.", 1030, 104, GOLD, END + 1.25);
      };

      const scene = (t) => {
        g.fillStyle = "#050506"; g.fillRect(0, 0, 1080, 1920);
        if (t < CUT) scene1(t); else if (t < CUT2) scene2(t); else if (t < END) scene3(t); else endCard(t);
        for (const c of [CUT, CUT2]) { const bl = Math.max(0, 1 - Math.abs(t - c) / 0.14); if (bl > 0) { g.fillStyle = "rgba(0,0,0," + bl + ")"; g.fillRect(0, 0, 1080, 1920); } }
        if (t > END - 0.6 && t < END) { g.fillStyle = "rgba(0,0,0," + sstep((t - END + 0.6) / 0.6) + ")"; g.fillRect(0, 0, 1080, 1920); }
      };

      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        scene(t);
        drawLogo(g, 1, MID, 1000, 0.7, 0.5 * (1 - sstep((t - END + 0.6) / 0.6))); // QUICK WHY watermark, centred (gone for the end card)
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
