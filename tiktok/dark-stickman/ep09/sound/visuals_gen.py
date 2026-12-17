"""Dark Stickman 09 "The Roots" (split screen), 24 s, one story in three 8 s acts, no flash-forward, loops.
Left, DIGS IT UP: plants a seed, then digs it up again and again to check; every dig tears off the new root,
  two seeds die. In act 3 he sits and waits, then stares at the other side.
Right, LETS IT GROW: plants the same seed and waters it every day. Above ground almost nothing happens;
  below ground (cross-section) a root system grows. Day ~127 the tree shoots up.
The day numbers are plainly symbolic. Style: see ../../STYLE.md. Run from the sound folder: python3 visuals_gen.py"""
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
      const GOLD = "#ffc94a", RED = "#ff5a4e", GREY = "#8a8f99", GREEN = "#7dd67a";
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const frac = (x) => x - Math.floor(x);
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

      // ---------------- split screen: each half drawn in a 675-wide virtual space ----------------
      const SC = 0.8, VW = 540 / SC, GY = 1120;
      let SX0 = 0;
      const toScreen = (vx, vy) => [SX0 + vx * SC, GY + (vy - FLOOR) * SC];
      const half = (x0, fn) => { g.save(); g.beginPath(); g.rect(x0, 0, 540, 1920); g.clip(); SX0 = x0; g.translate(x0, GY); g.scale(SC, SC); g.translate(0, -FLOOR); fn(); g.restore(); };
      const vtxt = (s, vx, vy, size, col, o) => { const p = toScreen(vx, vy); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); txt(s, p[0], p[1], size, col, o); g.restore(); };

      // ---------------- the soil, seen in cross-section ----------------
      const SOIL = 560, SEEDX = 400, SEEDY = FLOOR + 70, SEEDX0 = SEEDX;
      const soil = () => {
        g.save();
        const gr = g.createLinearGradient(0, FLOOR, 0, FLOOR + SOIL); gr.addColorStop(0, "#3a2a1d"); gr.addColorStop(0.5, "#241a12"); gr.addColorStop(1, "rgba(0,0,0,1)");
        g.fillStyle = gr; g.fillRect(-20, FLOOR, VW + 40, SOIL);
        for (let i = 0; i < 140; i++) { const x = hash(i + 11) * VW, y = FLOOR + 14 + hash(i + 71) * (SOIL - 60); g.fillStyle = "rgba(255,230,200," + (0.04 + 0.06 * hash(i + 5)) + ")"; g.beginPath(); g.arc(x, y, 1.5 + 2.5 * hash(i + 3), 0, 7); g.fill(); }
        for (let i = 0; i < 7; i++) { const x = 40 + hash(i + 200) * (VW - 80), y = FLOOR + 160 + hash(i + 300) * 320; g.fillStyle = "#3d3832"; g.beginPath(); g.ellipse(x, y, 16 + 14 * hash(i), 10 + 6 * hash(i + 1), hash(i + 2), 0, 7); g.fill(); }
        g.fillStyle = "#4f7a36"; g.fillRect(-20, FLOOR - 4, VW + 40, 8);
        g.strokeStyle = "#5f9142"; g.lineWidth = 3; g.lineCap = "round";
        for (let i = 0; i < 70; i++) { const x = hash(i + 400) * VW; if (Math.abs(x - SEEDX) < 40) continue; const h = 8 + 10 * hash(i + 401); g.beginPath(); g.moveTo(x, FLOOR - 2); g.lineTo(x + 3 * (hash(i + 402) - 0.5), FLOOR - 2 - h); g.stroke(); }
        g.restore();
      };
      const seed = (x, y, rot, dead, cracked) => {
        g.save(); g.translate(x, y); g.rotate(rot || 0); g.fillStyle = dead ? "#55504a" : "#b08848"; g.beginPath(); g.ellipse(0, 0, 13, 9, 0, 0, 7); g.fill();
        if (cracked && !dead) { g.strokeStyle = "#5a3e1e"; g.lineWidth = 2; g.beginPath(); g.moveTo(-8, -2); g.lineTo(0, 2); g.lineTo(8, -2); g.stroke(); }
        g.restore();
      };
      // a little hole and dirt pile while he digs
      const hole = (a, sx) => {
        if (a <= 0) return; { const SEEDX = sx == null ? SEEDX0 : sx;
        g.save(); g.globalAlpha = a;
        g.fillStyle = "#120c08"; g.beginPath(); g.ellipse(SEEDX, FLOOR + 2, 40, 14, 0, 0, 7); g.fill();
        g.fillRect(SEEDX - 30, FLOOR, 60, SEEDY - FLOOR + 16);
        g.fillStyle = "#5a4130"; g.beginPath(); g.ellipse(SEEDX + 78, FLOOR - 4, 36, 16, 0, Math.PI, 0); g.fill();
        g.restore(); }
      };

      // ---------------- the root system (right): a fixed tree of segments that grows with G 0..1 ----------------
      const ROOTS = [];
      (() => {
        let rs = 7; const rnd = () => { rs = (rs * 16807) % 2147483647; return rs / 2147483647; };
        const gen = (x, y, ang, len, w, depth, b) => {
          let a = ang;
          for (let k = 0; k < 3; k++) {
            a += (rnd() - 0.5) * 0.55;
            let nx = x + Math.cos(a) * len / 3, ny = y + Math.sin(a) * len / 3;
            if (ny > FLOOR + SOIL - 40) { a = a < Math.PI / 2 ? 0.2 : Math.PI - 0.2; ny = Math.min(ny, FLOOR + SOIL - 40); }
            nx = clamp(nx, 20, VW - 20);
            ROOTS.push({ x1: x, y1: y, x2: nx, y2: ny, w, b0: b + k / 3, b1: b + (k + 1) / 3 });
            x = nx; y = ny;
          }
          if (depth >= 5) return;
          const n = depth < 2 ? 3 : 2;
          for (let i = 0; i < n; i++) gen(x, y, a + (i - (n - 1) / 2) * 0.8 + (rnd() - 0.5) * 0.4, len * 0.74, w * 0.66, depth + 1, b + 1);
        };
        gen(SEEDX, SEEDY + 6, Math.PI / 2, 130, 10, 0, 0);
        const mx = Math.max(...ROOTS.map((r) => r.b1)); ROOTS.forEach((r) => { r.b0 /= mx; r.b1 /= mx; });
      })();
      const roots = (G, glow) => {
        if (G <= 0) return;
        g.save(); g.lineCap = "round";
        for (const pass of [0, 1]) {
          for (const r of ROOTS) {
            if (G <= r.b0) continue; const u = clamp((G - r.b0) / (r.b1 - r.b0), 0, 1);
            g.strokeStyle = pass ? "rgba(246,236,210,0.95)" : "rgba(255,214,140," + (0.10 + 0.25 * glow) + ")";
            g.lineWidth = pass ? Math.max(1.5, r.w) : Math.max(1.5, r.w) + 8;
            g.beginPath(); g.moveTo(r.x1, r.y1); g.lineTo(lerp(r.x1, r.x2, u), lerp(r.y1, r.y2, u)); g.stroke();
          }
        }
        g.restore();
      };
      // a young root; dry 0..1 turns it grey and shrivelled once nobody waters it
      const babyRoot = (x, y, len, dry) => {
        if (len <= 0) return; const d = dry || 0;
        g.save(); g.lineCap = "round";
        const col = "rgba(" + Math.round(lerp(246, 120, d)) + "," + Math.round(lerp(236, 104, d)) + "," + Math.round(lerp(210, 90, d)) + "," + lerp(0.95, 0.8, d) + ")";
        if (d < 1) { g.strokeStyle = "rgba(255,214,140," + 0.18 * (1 - d) + ")"; g.lineWidth = 10; g.beginPath(); g.moveTo(x, y + 6); g.quadraticCurveTo(x - 4, y + 6 + len * 0.5, x + 3, y + 6 + len); g.stroke(); }
        g.strokeStyle = col; g.lineWidth = 3;
        g.beginPath(); g.moveTo(x, y + 6); g.quadraticCurveTo(x - 4 - 3 * d, y + 6 + len * 0.5, x + 3 + 4 * d, y + 6 + len); g.stroke();
        if (len > 16) { const b = len - 16; g.lineWidth = 2; g.beginPath(); g.moveTo(x - 2, y + 6 + len * 0.45); g.lineTo(x - 2 - b * 0.7, y + 6 + len * 0.45 + b * 0.6); g.moveTo(x + 1, y + 6 + len * 0.7); g.lineTo(x + 1 + b * 0.6, y + 6 + len * 0.7 + b * 0.5); g.stroke(); }
        g.restore();
      };

      // ---------------- the plant above ground: a sprout, then a tree ----------------
      const CROWN = Array.from({ length: 16 }, (_, i) => ({ dx: (hash(i + 900) - 0.5) * 300, dy: (hash(i + 950) - 0.5) * 170, r: 60 + 45 * hash(i + 990), c: i % 3 }));
      const plant = (h, tg, T) => {
        g.save(); g.lineCap = "round";
        if (tg <= 0) {
          if (h <= 0) { g.restore(); return; }
          g.strokeStyle = "#6fbf5a"; g.lineWidth = 4; g.beginPath(); g.moveTo(SEEDX, FLOOR); g.quadraticCurveTo(SEEDX - 4, FLOOR - h / 2, SEEDX, FLOOR - h); g.stroke();
          if (h > 10) { g.fillStyle = "#7fd46a"; const k = Math.min(1, (h - 10) / 12); g.beginPath(); g.ellipse(SEEDX - 9 * k, FLOOR - h, 10 * k, 5 * k, -0.5, 0, 7); g.fill(); g.beginPath(); g.ellipse(SEEDX + 9 * k, FLOOR - h - 2, 10 * k, 5 * k, 0.5, 0, 7); g.fill(); }
          g.restore(); return;
        }
        const e = eo(tg), TH = lerp(Math.max(h, 30), 430, e), tw = lerp(5, 38, e), top = FLOOR - TH;
        g.fillStyle = "#6b4a2c"; g.beginPath(); g.moveTo(SEEDX - tw / 2, FLOOR); g.quadraticCurveTo(SEEDX - tw * 0.3, FLOOR - TH * 0.5, SEEDX - tw * 0.18, top); g.lineTo(SEEDX + tw * 0.18, top); g.quadraticCurveTo(SEEDX + tw * 0.3, FLOOR - TH * 0.5, SEEDX + tw / 2, FLOOR); g.closePath(); g.fill();
        const bk = eo(prog(tg, 0.3, 0.5));
        g.strokeStyle = "#6b4a2c";
        for (let i = 0; i < 5; i++) { const by = FLOOR - TH * (0.55 + 0.09 * i), sgn = i % 2 ? 1 : -1, L = (70 + 30 * hash(i + 60)) * bk; g.lineWidth = tw * 0.32; g.beginPath(); g.moveTo(SEEDX, by); g.lineTo(SEEDX + sgn * L, by - L * 0.6); g.stroke(); }
        const ck = eo(prog(tg, 0.35, 0.65));
        if (ck > 0) {
          const cols = ["#3f8a4a", "#58a858", "#76c46a"];
          for (const c of CROWN) { g.fillStyle = cols[c.c]; g.beginPath(); g.arc(SEEDX + c.dx * ck, top + 30 + c.dy * ck, c.r * ck, 0, 7); g.fill(); }
          // gold fruit / glints once it is full grown
          const gl = prog(tg, 0.85, 0.15);
          if (gl > 0) { g.globalCompositeOperation = "lighter"; for (let i = 0; i < 14; i++) { const x = SEEDX + (hash(i + 500) - 0.5) * 280, y = top + 30 + (hash(i + 530) - 0.5) * 150, tw2 = 0.6 + 0.4 * Math.sin(T * 6 + i); g.fillStyle = "rgba(255,206,90," + gl * tw2 + ")"; g.beginPath(); g.arc(x, y, 7, 0, 7); g.fill(); } }
        }
        g.restore();
      };

      // ---------------- the watering can ----------------
      const can = (hx, hy, tilt, pour, T, sx) => { const SEEDX = sx == null ? SEEDX0 : sx;
        g.save(); g.translate(hx, hy); g.rotate(tilt);
        g.fillStyle = "#7f8c99"; g.strokeStyle = "#5b6570"; g.lineWidth = 3;
        g.beginPath(); g.roundRect(-6, -6, 46, 34, 5); g.fill(); g.stroke();
        g.lineWidth = 6; g.lineCap = "round"; g.beginPath(); g.moveTo(38, 4); g.lineTo(70, -18); g.stroke();
        g.lineWidth = 5; g.beginPath(); g.arc(14, -6, 14, Math.PI, 0); g.stroke();
        g.restore();
        const tip = [hx + Math.cos(tilt) * 72 - Math.sin(tilt) * -20, hy + Math.sin(tilt) * 72 + Math.cos(tilt) * -20];
        if (pour > 0) {
          g.save(); g.fillStyle = "rgba(140,200,255,0.85)";
          for (let i = 0; i < 12; i++) { const p = frac(T * 2.2 + i / 12), x = lerp(tip[0], SEEDX + (hash(i) - 0.5) * 16, p), y = lerp(tip[1], FLOOR - 4, p * p); g.globalAlpha = pour * (1 - 0.4 * p); g.beginPath(); g.ellipse(x, y, 3, 5, 0, 0, 7); g.fill(); }
          g.restore();
        }
      };

      // ---------------- the shared clock ----------------
      const PLANT = 1.0, DP = 0.68;
      const day = (T) => {
        if (T < 1.2) return 1;
        if (T < 8) return 1 + (T - 1.2) / DP;
        if (T < 16) { const u = (T - 8) / 8; return 11 + 109 * (0.6 * u + 0.4 * u * u); }
        return Math.min(127, 120 + (T - 16) * 2);
      };
      const TREE = 19.6, SAG = [17.3, 18.4];
      const rootG = (T) => T < 2.2 ? 0 : T < 8 ? 0.12 * prog(T, 2.2, 5.8) : T < 16 ? 0.12 + 0.63 * prog(T, 8, 8) : 0.75 + 0.25 * prog(T, 16, 4.2);
      const sproutH = (T) => 22 * eo(prog(T, 6.0, 2.0)) + 10 * prog(T, 8, 8);
      const treeG = (T) => prog(T, TREE, 1.5);

      // both start kneeling at the hole, the seed already dropping in
      const kneelPose = (x, hand2) => ({ x, f: 1, lean: 0.42, neck: 0.4, hipY: FLOOR - 78, lL: [1.57, -1.57], lR: [0.12, -1.72] });
      const planting = (x, T0, sx, t0, dur) => {
        const SEEDX = sx == null ? SEEDX0 : sx, T = ((T0 - (t0 || 0)) * PLANT) / (dur || PLANT);
        const o = kneelPose(x), p = prog(T, 0, PLANT);
        const hx = lerp(SEEDX - 6, SEEDX - 20, eo(prog(p, 0.4, 0.5))), hy = FLOOR - 30 + 18 * Math.sin(p * 18) * prog(p, 0.4, 0.6);
        o.aR = reach(x, 1, 0.42, hx, hy, o.hipY); o.aL = reach(x, 1, 0.42, SEEDX - 40, FLOOR - 8, o.hipY);
        // the seed falls from the hand into the hole
        const sp = prog(T, 0, 0.35); seed(SEEDX, lerp(FLOOR - 40, SEEDY, sp * sp), 0.3, false, false);
        hole(1 - prog(T, 0.55, 0.4), SEEDX);
        return o;
      };
      const standUp = (o, x, u) => { // u 0 kneel -> 1 stand
        o.x = x; o.hipY = lerp(FLOOR - 78, HIP_Y, u); o.lean = lerp(0.42, 0.05, u); o.neck = lerp(0.4, 0.2, u);
        o.lL = [lerp(1.57, 0.08, u), lerp(-1.57, -0.05, u)]; o.lR = [lerp(0.12, -0.08, u), lerp(-1.72, -0.05, u)];
      };

      // ---------------- right: waters every day ----------------
      const HX = 250;
      const waterer = (T) => {
        let o;
        if (T < PLANT + 0.2) { o = planting(HX + 70, T); const P = fig(o); return P; }
        const su = eo(prog(T, PLANT + 0.2, 0.4)); o = {}; standUp(o, lerp(HX + 70, HX, su), su);
        const d = day(T), lapse = T >= 8 && T < 16;
        const ph = frac(d), pourK = T >= TREE ? 0 : lapse ? 0.6 + 0.4 * Math.abs(Math.sin(T * 9)) : Math.sin(Math.PI * clamp((ph - 0.1) / 0.6, 0, 1));
        const sag = prog(T, SAG[0], 0.25) * (1 - prog(T, SAG[1], 0.25));
        const pour = pourK * (1 - sag) * su;
        const hand = [lerp(HX + 40, HX + 70, pour), lerp(FLOOR - 120, FLOOR - 150, pour) + 70 * sag];
        o.aR = reach(o.x, 1, o.lean, hand[0], hand[1]); o.aL = [0.3, 0.4];
        if (sag > 0) { o.lean = 0.05 + 0.3 * sag; o.neck = 0.2 + 0.45 * sag; o.col = "rgb(255," + Math.round(lerp(244, 110, sag)) + "," + Math.round(lerp(242, 100, sag)) + ")"; o.glowCol = "rgba(255,80,70," + 0.8 * sag + ")"; }
        // the tree: he steps back and throws his arms up
        const back = eo(prog(T, TREE + 0.2, 0.6)), ch = eo(prog(T, TREE + 1.2, 0.4));
        if (back > 0) { o.x = lerp(HX, HX - 90, back); if (back < 1) Object.assign(o, walk(-T * 12, 0.7)); o.neck = lerp(0.2, -0.5, back); o.lean = -0.1 * back; o.aR = [lerp(0.3, 2.8, ch), 0.15]; o.aL = [lerp(0.3, -2.6, ch), -0.15]; }
        const P = fig(o);
        if (back < 0.6) can(P.hR[0] - 6, P.hR[1] - 6, lerp(0.1, 0.75, pour), pour > 0.25 && !sag ? pour : 0, T);
        else can(HX + 40, FLOOR - 26, 0, 0, T);
        return P;
      };

      // ---------------- left: never waits - plants, waters once, sees nothing, starts over somewhere else ----------------
      // each cycle: walk to a new spot, kneel and plant, stand, water once, wait (impatiently), leave
      const SPOTS = [400, 260, 580, 330, 500, 270, 615, 380, 545];
      const CYC = SPOTS.map((sx, i) => {
        const s0 = i === 0 ? 0 : i < 3 ? [0, 3.2, 6.2][i] : 9.0 + 1.15 * (i - 3);
        const D = i < 3 ? { walk: i ? 0.7 : 0, plant: 1.0, stand: 0.3, water: 0.6 } : { walk: 0.4, plant: 0.4, stand: 0.1, water: 0.25 };
        const pS = s0 + D.walk, pE = pS + D.plant, wS = pE + D.stand, wE = wS + D.water;
        return { sx, s0, pS, pE, wS, wE, D };
      });
      CYC.forEach((c, i) => { c.leave = i + 1 < CYC.length ? CYC[i + 1].s0 : 16.1; c.inGround = c.pS + 0.35 * c.D.plant; });
      const GIVEUP = 16.1;
      const kneelX = (sx) => sx - 80, standX = (sx) => sx - 150;
      // what the viewer sees underground at each of his spots: roots start while it is watered, dry up once he leaves
      const leftRoots = (T) => {
        for (const c of CYC) {
          if (T < c.pE) continue;
          if (T > TREE + 1.0) { const k = eo(prog(T, TREE + 1.0, 0.5)) * (1 - prog(T, 22.0, 0.4)); if (k > 0) { g.save(); g.strokeStyle = "rgba(255,138,128," + 0.8 * k + ")"; g.lineWidth = 3; g.setLineDash([6, 6]); g.beginPath(); g.arc(c.sx, SEEDY + 16, 22, 0, 7); g.stroke(); g.restore(); } }
          const grow = Math.max(0, Math.min(T, c.leave) - (c.wS + 0.2)), len = Math.min(46, grow * 26);
          const dry = prog(T, c.leave + 0.3, 1.6);
          seed(c.sx, SEEDY, 0.3, dry > 0.6, len > 0);
          babyRoot(c.sx, SEEDY, len * (1 - 0.25 * dry), dry);
        }
      };
      const digger = (T) => {
        let ci = 0; for (let i = 0; i < CYC.length; i++) if (T >= CYC[i].s0) ci = i;
        const c = CYC[ci], restarts = CYC.filter((q, i) => i > 0 && T >= q.s0).length;
        let o = {}, P, canAt = null, pour = 0;
        if (T >= GIVEUP) {
          // gives up: sits down where he is
          const sitK = eo(prog(T, GIVEUP, 0.4)) * (1 - eo(prog(T, TREE + 0.6, 0.5)));
          const x0 = standX(CYC[CYC.length - 1].sx);
          standUp(o, x0, 1); o.aL = [0.3, 0.4]; o.aR = [-0.2, 0.4];
          const SEAT = { lL: [2.6, -2.45], lR: [2.5, -2.35] };
          o.hipY = lerp(HIP_Y, FLOOR - 20, sitK); o.lL = [lerp(0.05, SEAT.lL[0], sitK), lerp(-0.05, SEAT.lL[1], sitK)]; o.lR = [lerp(-0.05, SEAT.lR[0], sitK), lerp(-0.05, SEAT.lR[1], sitK)];
          o.lean = lerp(0.05, 0.15, sitK); o.neck = lerp(0.2, 0.5, sitK); if (sitK > 0.3) { o.aL = [1.25, 1.9]; o.aR = [1.15, 2.05]; }
          if (T > TREE + 0.6) { o.x = lerp(x0, x0 + 40, eo(prog(T, TREE + 0.6, 0.5))); o.neck = -0.35; o.aL = [0.1, 0.2]; o.aR = [-0.1, 0.2]; }
          P = fig(o); can(x0 + 60, FLOOR - 26, 0, 0, T);
          return { P, restarts };
        }
        if (T < c.pS) {
          // walking from the last spot to the new one
          const prevX = standX(CYC[ci - 1].sx), x1 = kneelX(c.sx), u = eio(prog(T, c.s0, c.D.walk));
          o.x = lerp(prevX, x1, u); o.f = x1 >= prevX ? 1 : -1; o.hipY = HIP_Y; o.lean = 0.12; o.neck = 0.15;
          Object.assign(o, walk(T * 22, 0.9)); o.hipY = HIP_Y;
          P = fig(o); canAt = [P.hR[0], P.hR[1], o.f];
        } else if (T < c.pE) {
          o = planting(kneelX(c.sx), T, c.sx, c.pS, c.D.plant);
          const k = 1 - eo(prog(T, c.pS, 0.15 * c.D.plant)); if (k > 0) { const t2 = {}; standUp(t2, o.x, k); Object.assign(o, { hipY: t2.hipY, lean: t2.lean, neck: t2.neck, lL: t2.lL, lR: t2.lR }); }
          P = fig(o); can(standX(c.sx) + 20, FLOOR - 26, 0, 0, T);
        } else {
          const su = eo(prog(T, c.pE, c.D.stand)); standUp(o, lerp(kneelX(c.sx), standX(c.sx), su), su);
          pour = T < c.wE ? Math.sin(Math.PI * prog(T, c.wS, c.D.water)) : 0;
          const hand = [lerp(o.x + 40, o.x + 70, pour), lerp(FLOOR - 120, FLOOR - 150, pour)];
          o.aR = reach(o.x, 1, o.lean, hand[0], hand[1]); o.aL = [0.3, 0.4];
          // waiting: stares at the spot, impatient
          const wait = prog(T, c.wE, 0.2);
          if (wait > 0) { o.neck = lerp(0.2, 0.6, wait); o.lean = 0.05 + 0.1 * wait; if (ci < 3) o.aL = [lerp(0.3, -0.9, wait), lerp(0.4, 2.2, wait)]; }
          P = fig(o); canAt = [P.hR[0] - 6, P.hR[1] - 6, 1];
        }
        if (canAt) {
          if (canAt[2] < 0) { g.save(); g.translate(canAt[0], 0); g.scale(-1, 1); g.translate(-canAt[0], 0); }
          can(canAt[0], canAt[1], lerp(0.1, 0.75, pour), pour > 0.25 ? pour : 0, T, c.sx);
          if (canAt[2] < 0) g.restore();
        }
        // pouring onto the right spot: the can's drops aim at SEEDX, so draw them at this spot instead
        return { P, restarts, ci };
      };

      // ---------------- one frame ----------------
      const sky = (T) => { g.save(); for (let i = 0; i < 70; i++) { const x = hash(i + 1) * 1080, y = 380 + hash(i + 50) * 700, tw = 0.35 + 0.35 * Math.sin(T * 2 + i); g.fillStyle = "rgba(255,255,255," + 0.3 * tw + ")"; g.fillRect(x, y, 2, 2); } g.restore(); };
      const LEFT_SAY = [[2.3, "…NOTHING?"], [5.7, "BAD SPOT."], [9.4, "WHY ISN'T IT GROWING?"], [11.8, "TRY OVER HERE"], [14.0, "THIS ONE WILL WORK"]];
      const scene = (T) => {
        sky(T);
        const d = day(T), lapse = T >= 8 && T < 16;
        if (lapse) {
          const an = frac(d) * Math.PI, isSun = frac(d / 2) < 0.5, x = 540 - 400 * Math.cos(an), y = 560 - 110 * Math.sin(an);
          g.save(); g.shadowColor = isSun ? "#ffd76a" : "#cfd8ff"; g.shadowBlur = 30; g.fillStyle = isSun ? "#fff0b8" : "#e8ecff"; g.beginPath(); g.arc(x, y, 20, 0, 7); g.fill();
          if (!isSun) { g.globalCompositeOperation = "destination-out"; g.beginPath(); g.arc(x + 8, y - 5, 17, 0, 7); g.fill(); }
          g.restore();
        }
        const tg = treeG(T), lit = prog(tg, 0.7, 0.3);
        if (lit > 0) { g.save(); g.globalCompositeOperation = "lighter"; const gl = g.createRadialGradient(540 + SEEDX * SC, GY - 300, 20, 540 + SEEDX * SC, GY - 300, 700 * lit); gl.addColorStop(0, "rgba(255,206,90," + 0.3 * lit + ")"); gl.addColorStop(1, "rgba(255,190,60,0)"); g.fillStyle = gl; g.fillRect(0, 0, 1080, 1920); g.restore(); }
        let L, R;
        half(0, () => {
          soil();
          leftRoots(T);
          L = digger(T);
        });
        half(540, () => {
          soil();
          if (T >= 0.35) seed(SEEDX, SEEDY, 0.3, false, T > 2.2);
          roots(rootG(T), lit);
          plant(sproutH(T), tg, T);
          R = waterer(T);
        });
        // divider, labels, counters
        g.save(); const dg = g.createLinearGradient(0, 600, 0, 1700); dg.addColorStop(0, "rgba(255,255,255,0)"); dg.addColorStop(0.5, "rgba(255,255,255,0.16)"); dg.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = dg; g.fillRect(MID - 1, 600, 2, 1100); g.restore();
        txt("STARTS OVER", 270, 640, 30, "#d9dbe0", { ls: 5 }); txt("KEEPS WATERING", 810, 640, 30, "#d9dbe0", { ls: 5 });
        const nr = L.restarts || 0;
        txt("NEW SPOT " + nr + "×", 270, 690, 22, nr ? "#ff8a80" : GREY, { ls: 2 });
        txt("WATERED " + Math.max(1, Math.floor(d)) + "×", 810, 690, 22, "#9fd4ff", { ls: 2, a: 1 - lit });
        txt("DAY " + Math.floor(d), MID, 790, 30, "#ffffff", { ls: 4, box: "rgba(20,22,26,0.9)" });
        if (lapse) txt("TIME-LAPSE ▸▸", MID, 838, 17, "#9aa0aa", { ls: 3, a: 0.6 + 0.4 * Math.abs(Math.sin(T * 4)) });
        // what he says on the left; at 17.3 he tells the other one to give up
        for (const [t0, s] of LEFT_SAY) { const p = prog(T, t0, 1.4); if (p > 0 && p < 1 && L.P) txt(s, clamp(L.P.head[0] + 20, 150, 400), L.P.head[1] - 90 - 20 * p, 17, "#e2e4e8", { ls: 1, box: "rgba(58,61,68,0.95)", a: Math.min(1, p * 6) * (1 - prog(p, 0.8, 0.2)) }); }
        { const p = prog(T, 17.3, 1.4); if (p > 0 && p < 1 && L.P && R) { const x = lerp(L.P.head[0] + 60, R.head[0] - 40, eo(p)), y = lerp(L.P.head[1] - 90, R.head[1] - 110, eo(p)) - 60 * Math.sin(Math.PI * p); txt("STILL NOTHING? GIVE UP.", x, y, 18, "#e2e4e8", { ls: 1, box: "rgba(58,61,68,0.95)", a: Math.min(1, p * 6) * (1 - prog(p, 0.85, 0.15)) }); } }
        { const k = eo(prog(T, TREE + 1.0, 0.5)) * (1 - prog(T, 22.0, 0.4)); if (k > 0) txt("EVERY ONE HAD STARTED.", 270, GY + 230 * SC, 19, "#ff8a80", { ls: 2, a: k, box: "rgba(0,0,0,0.8)" }); }
        if (tg > 0.2) txt("WHAT…?", 270, L.P.head[1] - 80, 22, "#ffffff", { ls: 3, a: eo(prog(T, TREE + 0.8, 0.3)) });
        const lesson = (s, t0, y, col, size) => txt(s, MID, y, size || 30, col || "#ffffff", { a: eo(prog(T, t0, 0.4)), ls: 2, glow: col ? 12 : 0, box: "rgba(0,0,0,0.75)" });
        if (T > 6.3 && T < 8) lesson("NOTHING TO SEE. YET.", 6.3, 1400);
        if (T > 14.2 && T < 16) lesson("NOTHING ABOVE. EVERYTHING BELOW.", 14.2, 1400, null, 27);
        if (T > 22.2) { lesson("ROOTS FIRST.", 22.2, 1380, null, 36); lesson("THEN GROWTH.", 22.45, 1432, GOLD, 36); }
      };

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
