"""Dark Stickman 20 "The Wall" (one side-view street scene), 24 s, timed to the reference.
MOTIVATION, EGO and OBSESSION walk up to a huge brick wall under a street lamp. Motivation pushes, says "I CAN'T." and walks off.
Ego ("STOP." / "LET ME SHOW YOU.") punches the wall and hurts himself. Obsession ("WATCH, KID.") hits it again and again
until it cracks (15 s) and bursts into light (18.4 s), then walks into the light. Ends: "OBSESSION / DOESN'T KNOCK."
Run: python3 visuals_gen.py"""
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
      const GOLD = "#ffc94a", GREY = "#8a8f99";
      let T_ = 0;
      const tw = (s, t0, cps) => s.slice(0, Math.max(0, Math.floor((T_ - t0) * (cps || 22))));
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const sstep = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
      const mixA = (a, b, m) => [lerp(a[0], b[0], m), lerp(a[1], b[1], m)];

      // ---------------- the street and the wall ----------------
      const WALLX = 900, CONTACT = 745, XT = 18.4;
      const LAMPX = 480;
      const street = (t) => {
        // floor
        const fg = g.createLinearGradient(0, FLOOR, 0, FLOOR + 900); fg.addColorStop(0, "#1a1e26"); fg.addColorStop(1, "#07080b");
        g.fillStyle = fg; g.fillRect(-3000, FLOOR, 7000, 4000);
        g.fillStyle = "rgba(190,200,215,0.35)"; g.fillRect(-3000, FLOOR - 1, 7000, 2);
        // a far lamp and the near lamp with their cones
        const lamp = (px, hx, top, a) => {
          g.save(); g.globalAlpha = a;
          const cg = g.createLinearGradient(0, top, 0, FLOOR); cg.addColorStop(0, "rgba(255,246,225,0.30)"); cg.addColorStop(1, "rgba(255,246,225,0.06)");
          g.fillStyle = cg; g.beginPath(); g.moveTo(hx - 30, top + 8); g.lineTo(hx + 30, top + 8); g.lineTo(hx + 230, FLOOR); g.lineTo(hx - 200, FLOOR); g.closePath(); g.fill();
          const pool = g.createRadialGradient(hx + 10, FLOOR, 10, hx + 10, FLOOR, 260); pool.addColorStop(0, "rgba(255,246,225,0.25)"); pool.addColorStop(1, "rgba(255,246,225,0)");
          g.fillStyle = pool; g.beginPath(); g.ellipse(hx + 10, FLOOR + 6, 260, 30, 0, 0, 7); g.fill();
          g.strokeStyle = "#2b303a"; g.lineWidth = 12; g.lineCap = "round"; g.beginPath(); g.moveTo(px, FLOOR); g.lineTo(px, top - 30); g.quadraticCurveTo(px, top - 60, px + 40, top - 60); g.lineTo(hx, top - 60); g.stroke();
          g.fillStyle = "#3a3f4a"; g.fillRect(hx - 40, top - 64, 80, 18);
          g.shadowColor = "#fff2d0"; g.shadowBlur = 30; g.fillStyle = "#fff4dc"; g.fillRect(hx - 30, top - 48, 60, 7);
          g.restore();
        };
        lamp(-760, -640, FLOOR - 560, 0.9);
        lamp(LAMPX, 640, FLOOR - 640, 1);
      };
      // crack network: branching random walks from the point he hits
      const CRACKS = (() => {
        const segs = []; let id = 0;
        const grow = (x, y, a, n, depth, order) => {
          for (let i = 0; i < n; i++) {
            const L = 40 + 40 * hash(id * 3.1 + 1), na = a + (hash(id * 7.7 + 2) - 0.5) * 0.9;
            const x2 = x + Math.cos(na) * L, y2 = y + Math.sin(na) * L;
            segs.push([x, y, x2, y2, order + i, depth]); id++;
            if (depth < 2 && hash(id * 5.3) < 0.3) grow(x2, y2, na + (hash(id * 2.9) < 0.5 ? -0.8 : 0.8), Math.floor(n * 0.5), depth + 1, order + i + 1);
            x = x2; y = y2; a = na;
          }
        };
        for (let b = 0; b < 13; b++) grow(WALLX + 4, FLOOR - 250 + (hash(b + 40) - 0.5) * 40, -1.35 + 2.7 * (b / 12) + (hash(b) - 0.5) * 0.2, 11 + Math.floor(hash(b + 9) * 7), 0, 0);
        return segs;
      })();
      const HITS = [13.0, 13.7, 14.4, 15.0, 15.6, 16.2, 16.8, 17.3, 17.8, 18.3];
      const crackGrow = (t) => { let k = 0; for (let i = 3; i < HITS.length; i++) if (t >= HITS[i]) k = i - 2; return k === 0 ? 0 : k * 2.6 + 3 * prog(t, HITS[k + 2], 0.25); };
      const wall = (t) => {
        if (t >= XT) return;
        g.save();
        g.fillStyle = "#151920"; g.fillRect(WALLX, FLOOR - 3400, 2200, 3400);
        g.strokeStyle = "#222833"; g.lineWidth = 3; g.beginPath();
        for (let r = 0; r < 52; r++) { const y = FLOOR - r * 64; g.moveTo(WALLX, y); g.lineTo(WALLX + 2200, y); const o = r % 2 ? 0 : 70; for (let x = WALLX + o; x < WALLX + 2200; x += 140) { g.moveTo(x, y); g.lineTo(x, y - 64); } }
        g.stroke();
        // lamp light on the wall's edge
        const eg = g.createRadialGradient(WALLX, FLOOR - 200, 10, WALLX, FLOOR - 200, 420); eg.addColorStop(0, "rgba(255,246,225,0.16)"); eg.addColorStop(1, "rgba(255,246,225,0)");
        g.fillStyle = eg; g.fillRect(WALLX, FLOOR - 620, 420, 620);
        g.fillStyle = "rgba(210,215,225,0.25)"; g.fillRect(WALLX - 1, FLOOR - 3400, 3, 3400);
        // cracks
        const G = crackGrow(t);
        if (G > 0) {
          g.beginPath(); g.rect(WALLX, FLOOR - 3400, 2200, 3400); g.clip();
          const hot = Math.max(...HITS.map((h) => (t >= h ? Math.exp(-(t - h) * 5) : 0)));
          g.lineCap = "round"; g.strokeStyle = "rgba(255,238,205," + (0.55 + 0.45 * hot) + ")"; g.shadowColor = "#ffd98a"; g.shadowBlur = 14 + 30 * hot;
          for (const [x1, y1, x2, y2, o, d] of CRACKS) {
            if (o > G) continue; const m = clamp(G - o, 0, 1);
            g.lineWidth = d === 0 ? 4 : 2.5; g.beginPath(); g.moveTo(x1, y1); g.lineTo(lerp(x1, x2, m), lerp(y1, y2, m)); g.stroke();
          }
        }
        g.restore();
      };
      // after the wall: light, rays and falling blocks
      const LC = [WALLX + 330, FLOOR - 380];
      const burst = (t) => {
        if (t < XT) return;
        const u = prog(t, XT, 1.2);
        g.save();
        const rg = g.createRadialGradient(LC[0], LC[1], 30, LC[0], LC[1], 1500);
        rg.addColorStop(0, "#fffdf6"); rg.addColorStop(0.12, "rgba(255,246,226,0.98)"); rg.addColorStop(0.4, "rgba(240,220,190,0.55)"); rg.addColorStop(1, "rgba(120,110,100,0)");
        g.globalAlpha = 0.6 + 0.4 * u; g.fillStyle = rg; g.fillRect(LC[0] - 1600, LC[1] - 1600, 3200, 3200);
        g.globalAlpha = 0.14; g.fillStyle = "#fff6e0";
        for (let i = 0; i < 22; i++) { const a = (i / 22) * Math.PI * 2 + 0.05 * t, w = 0.06; g.beginPath(); g.moveTo(LC[0], LC[1]); g.lineTo(LC[0] + Math.cos(a - w) * 2400, LC[1] + Math.sin(a - w) * 2400); g.lineTo(LC[0] + Math.cos(a + w) * 2400, LC[1] + Math.sin(a + w) * 2400); g.closePath(); g.fill(); }
        g.globalAlpha = 1; g.shadowColor = "#fff"; g.shadowBlur = 80; g.fillStyle = "#ffffff"; g.beginPath(); g.arc(LC[0], LC[1], 150 + 20 * Math.sin(t * 3), 0, 7); g.fill();
        g.restore();
      };
      const debris = (t) => {
        if (t < XT) return;
        const dt = t - XT;
        g.save();
        for (let i = 0; i < 80; i++) {
          const s = 22 + 46 * hash(i + 3), x0 = WALLX + 20 + 700 * hash(i + 11), y0 = FLOOR - 60 - 1500 * hash(i + 23);
          const vx = (hash(i + 31) - 0.42) * 1300, vy = -150 - 900 * hash(i + 47), G2 = 1500, fl = FLOOR - s * 0.4;
          // land time: y0 + vy t + G2/2 t^2 = fl
          const A = G2 / 2, B = vy, C = y0 - fl, tl = (-B + Math.sqrt(B * B - 4 * A * C)) / (2 * A), tt = Math.min(dt, tl);
          const x = x0 + vx * tt, y = y0 + vy * tt + A * tt * tt, r = (hash(i + 59) - 0.5) * 9 * tt;
          g.save(); g.translate(x, y); g.rotate(r); g.fillStyle = "#2a2f39"; g.strokeStyle = "#454c59"; g.lineWidth = 2; g.fillRect(-s / 2, -s * 0.35, s, s * 0.7); g.strokeRect(-s / 2, -s * 0.35, s, s * 0.7); g.restore();
        }
        g.restore();
      };
      const sparks = (x, y, d, n) => {
        if (d < 0 || d > 0.22) return;
        g.save(); g.strokeStyle = "rgba(255,240,210," + (1 - d / 0.22) + ")"; g.lineWidth = 3; g.shadowColor = "#ffd98a"; g.shadowBlur = 12; g.beginPath();
        for (let i = 0; i < n; i++) { const a = Math.PI * (0.55 + hash(i * 3 + n) * 0.9), r0 = 10 + 60 * d / 0.22, r1 = r0 + 22; g.moveTo(x + Math.cos(a) * r0, y + Math.sin(a) * r0); g.lineTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1); }
        g.stroke(); g.restore();
      };

      // ---------------- poses (fig: angles from straight down, + toward facing) ----------------
      const walkAt = (x, f, amp) => Object.assign({ x, f, lean: 0.04 }, walk(x * 0.045 * f, amp == null ? 1 : amp));
      const stand = (x, f) => ({ x, f, lean: 0.02, lL: [0.08, -0.04], lR: [-0.08, -0.04], aL: [0.12, 0.15], aR: [-0.08, 0.15] });
      const strike = (x, ext, both) => { const lean = 0.25 + 0.15 * ext; return { x, f: 1, lean, lL: [0.35, -0.25], lR: [-0.4, -0.08], aL: mixA([-0.45, 2.3], [1.5 - lean, 0.02], ext), aR: both ? mixA([-0.35, 2.2], [1.45 - lean, 0.05], ext) : [0.25, 2.1] }; };
      const pushPose = (x, strain) => { const lean = 0.45; return { x, f: 1, lean, lL: [0.25, -0.35], lR: [-0.55 - 0.05 * strain, -0.02], aL: [1.5 - lean, -0.05 * strain], aR: [1.42 - lean, -0.05] }; };
      const extAt = (t, times) => { let e = 0; for (const p of times) { const d = t - p; if (d > -0.14 && d <= 0) e = Math.max(e, eo(1 + d / 0.14)); else if (d > 0 && d < 0.3) e = Math.max(e, 1 - eio(d / 0.3)); } return e; };
      const mixPose = (A, B, m) => { const r = Object.assign({}, B); r.x = lerp(A.x, B.x, m); r.lean = lerp(A.lean || 0, B.lean || 0, m); ["lL", "lR", "aL", "aR"].forEach((k) => (r[k] = mixA(A[k], B[k], m))); r.f = m < 0.5 ? A.f : B.f; return r; };

      // MOTIVATION: first at the wall, pushes, gives up, walks back
      const motP = (t) => {
        if (t < 2.0) return walkAt(lerp(200, CONTACT - 8, prog(t, 0, 2.0)), 1);
        if (t < 2.3) return mixPose(walkAt(CONTACT - 8, 1), pushPose(CONTACT - 8, 0), sstep(prog(t, 2.0, 0.3)));
        if (t < 3.4) { const P = pushPose(CONTACT - 8, 1); P.x += 3 * Math.sin(t * 40) * prog(t, 2.6, 0.3); return P; }
        const slump = { x: CONTACT - 20, f: 1, lean: 0.22, neck: 0.5, lL: [0.12, -0.1], lR: [-0.15, -0.05], aL: [0.15, 0.1], aR: [0.05, 0.1] };
        if (t < 4.7) return mixPose(pushPose(CONTACT - 8, 1), slump, sstep(prog(t, 3.4, 0.4)));
        if (t < 5.5) { const P = Object.assign({}, slump); P.x = lerp(CONTACT - 20, CONTACT - 60, eo(prog(t, 4.75, 0.4))); P.lean = 0.22 - 0.3 * eo(prog(t, 4.75, 0.3)); return P; }
        if (t < 7.1) return walkAt(lerp(CONTACT - 60, 60, prog(t, 5.5, 1.6)), -1);
        if (t < 7.4) return mixPose(walkAt(60, -1, 0), stand(60, 1), prog(t, 7.1, 0.3));
        return stand(60, 1);
      };
      // EGO: stops him, punches, hurts himself, gets moved aside
      const EGO_PUNCH = [7.2, 7.75, 8.3, 8.85, 9.3];
      const egoP = (t) => {
        if (t < 2.0) return walkAt(lerp(50, 560, prog(t, 0, 2.0)), 1);
        if (t < 4.0) return stand(560, 1);
        if (t < 4.45) return walkAt(lerp(560, 615, prog(t, 4.0, 0.45)), 1);
        const shove = { x: 615, f: 1, lean: 0.3, lL: [0.35, -0.2], lR: [-0.4, -0.05], aL: [1.2, 0.15], aR: [1.1, 0.25] };
        if (t < 5.3) return mixPose(stand(615, 1), shove, sstep(prog(t, 4.45, 0.3)) * (1 - sstep(prog(t, 5.0, 0.3))));
        if (t < 5.7) return stand(615, 1);
        if (t < 6.6) return walkAt(lerp(615, CONTACT, prog(t, 5.7, 0.9)), 1);
        if (t < 6.9) return mixPose(stand(CONTACT, 1), strike(CONTACT, 0), prog(t, 6.6, 0.3));
        if (t < 9.6) return strike(CONTACT, extAt(t, EGO_PUNCH));
        const hurt = { x: CONTACT - 20, f: 1, lean: 0.45, neck: 0.3, lL: [0.95, -1.7], lR: [0.55, -1.4], aL: [0.55, 1.6], aR: [0.75, 1.3] };
        if (t < 11.5) return mixPose(strike(CONTACT, 0), hurt, sstep(prog(t, 9.45, 0.4)));
        if (t < 11.85) return mixPose(hurt, stand(CONTACT - 20, 1), sstep(prog(t, 11.5, 0.35)));
        if (t < 12.7) { const x = lerp(CONTACT - 20, 470, sstep(prog(t, 11.85, 0.85))); return Object.assign(walkAt(x, 1, 0.7), { f: 1 }); }
        const P = stand(470, 1); if (t > XT) { P.lean = -0.15 * (1 - prog(t, XT + 0.4, 1)); P.aL = mixA([0.12, 0.15], [1.9, 1.6], 1 - prog(t, XT + 0.5, 1)); } return P;
      };
      // OBSESSION: waits, then hits the wall until it breaks
      const obsP = (t) => {
        if (t < 2.0) return walkAt(lerp(-100, 300, prog(t, 0, 2.0)), 1);
        if (t < 10.2) return stand(300, 1);
        if (t < 10.9) return walkAt(lerp(300, 615, prog(t, 10.2, 0.7)), 1);
        const hand = { x: 615, f: 1, lean: 0.1, lL: [0.1, -0.04], lR: [-0.1, -0.04], aL: [1.15, 0.35], aR: [-0.05, 0.15] };
        if (t < 11.85) return mixPose(stand(615, 1), hand, sstep(prog(t, 10.9, 0.3)) * (1 - sstep(prog(t, 11.6, 0.25))));
        if (t < 12.55) return walkAt(lerp(615, CONTACT, prog(t, 11.85, 0.7)), 1);
        if (t < XT) return mixPose(stand(CONTACT, 1), strike(CONTACT, extAt(t, HITS), true), sstep(prog(t, 12.55, 0.3)));
        if (t < 20.0) return mixPose(strike(CONTACT, 0, true), stand(CONTACT, 1), sstep(prog(t, XT + 0.2, 0.6)));
        return walkAt(lerp(CONTACT, 1260, prog(t, 20.0, 3.0)), 1, 0.9);
      };

      // ---------------- speech bubbles (screen space) ----------------
      const SAYS = [["mot", 3.5, 4.8, "I CAN'T."], ["ego", 4.4, 5.25, "STOP."], ["ego", 5.35, 6.6, "LET ME SHOW YOU."], ["obs", 11.0, 12.3, "WATCH, KID."]];
      const bubble = (s, hx, hy, d, dur) => {
        const k = d < 0.18 ? bko(d / 0.18) : 1, a = 1 - prog(d, dur - 0.25, 0.25);
        g.save(); g.globalAlpha = a; g.font = "800 30px " + FONT; g.letterSpacing = "1px";
        const w = g.measureText(s).width + 38, h = 58, cx = clamp(hx, w / 2 + 24, 1056 - w / 2), cy = hy - 110;
        g.translate(hx, hy - 50); g.scale(k, k); g.translate(-hx, -(hy - 50));
        g.fillStyle = "#ffffff"; g.shadowColor = "rgba(255,255,255,0.5)"; g.shadowBlur = 14;
        g.beginPath(); g.roundRect(cx - w / 2, cy - h / 2, w, h, 18); g.fill();
        g.beginPath(); g.moveTo(hx - 12, cy + h / 2 - 2); g.lineTo(hx + 14, cy + h / 2 - 2); g.lineTo(hx, hy - 52); g.closePath(); g.fill();
        g.shadowBlur = 0; g.fillStyle = "#0b0d12"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s, cx, cy + 1);
        g.restore();
      };

      // ---------------- camera ----------------
      const camAt = (t) => {
        const m0 = eio(prog(t, 0, 2.3)), m1 = eio(prog(t, 12.3, 2.8)), m2 = eio(prog(t, XT, 4));
        let z = lerp(0.42, 1, m0), cx = lerp(640, 560, m0), cy = lerp(1060, 1000, m0);
        z = lerp(z, 0.6, m1); cx = lerp(cx, 780, m1); cy = lerp(cy, 1000, m1);
        z = lerp(z, 0.52, m2); cx = lerp(cx, 860, m2);
        let sh = 0; for (const h of HITS) if (h >= 15 && t >= h) sh = Math.max(sh, 7 * Math.exp(-(t - h) * 9));
        if (t >= XT) sh = Math.max(sh, 26 * Math.exp(-(t - XT) * 3));
        return [cx + sh * Math.sin(t * 91), cy + sh * Math.cos(t * 77), z];
      };

      // ---------------- one frame ----------------
      const scene = (t) => {
        T_ = t;
        const [cx, cy, z] = camAt(t);
        g.fillStyle = "#0a0c11"; g.fillRect(0, 0, 1080, 1920);
        g.save(); g.translate(540, 1000); g.scale(z, z); g.translate(-cx, -cy);
        const S2 = (p) => [(p[0] - cx) * z + 540, (p[1] - cy) * z + 1000];
        burst(t); street(t); wall(t);
        const lab = (s, F, col, a) => txt(s, F.head[0], F.head[1] - 62, 22, col, { ls: 4, a: a == null ? 1 : a });
        const PM = motP(t), PE = egoP(t), PO = obsP(t);
        const Fm = fig(Object.assign({ col: "#e7e9ee", glowCol: "rgba(255,255,255,0.4)" }, PM));
        const Fe = fig(Object.assign({ col: "#e7e9ee", glowCol: "rgba(255,255,255,0.4)" }, PE));
        const oa = 1 - prog(t, 22.2, 1.0);
        const Fo = fig(Object.assign({ col: "#ffffff", glowCol: "rgba(255,201,74,0.7)", a: oa }, PO));
        lab("MOTIVATION", Fm, "#c9cdd6"); lab("EGO", Fe, "#c9cdd6"); lab("OBSESSION", Fo, GOLD, oa);
        // impacts
        for (const p of EGO_PUNCH) sparks(WALLX, Fe.sho[1] + 10, t - p, 7);
        for (const p of HITS) sparks(WALLX, Fo.sho[1] + 10, t - p, p >= 15 ? 12 : 8);
        if (t > 2.3 && t < 3.4) sparks(WALLX, Fm.sho[1] + 10, (t - 2.3) % 0.35, 5);
        debris(t);
        g.restore();
        // the crack glow lights the whole street before it breaks
        if (t > 15 && t < XT) { g.fillStyle = "rgba(255,236,200," + 0.12 * prog(t, 15, XT - 15) + ")"; g.fillRect(0, 0, 1080, 1920); }
        if (t >= XT - 0.1) { const a = t < XT ? prog(t, XT - 0.1, 0.1) : 1 - eo(prog(t, XT, 0.9)); g.fillStyle = "rgba(255,250,238," + a + ")"; g.fillRect(0, 0, 1080, 1920); }
        // what they say
        const who = { mot: Fm, ego: Fe, obs: Fo };
        for (const [k, t0, t1, s] of SAYS) if (t >= t0 && t < t1) { const h = S2(who[k].head); bubble(s, h[0], h[1] - 30 * z, t - t0, t1 - t0); }
        // words
        const ta = 1 - prog(t, 3.2, 0.4);
        if (ta > 0) txt(tw("EVERYONE HITS A WALL.", 0.0), MID, 330, 42, "#ffffff", { ls: 4, a: ta });
        if (t > 19.0) txt("OBSESSION", MID, 320, 30, GOLD, { ls: 10, a: eo(prog(t, 19.0, 0.4)), glow: 12, box: "rgba(0,0,0,0.7)" });
        if (t > 19.4) txt(tw("DOESN'T KNOCK.", 19.4), MID, 400, 56, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.78)" });
      };

      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        scene(t);
        drawLogo(g, 1, MID, 1000, 0.7, 0.5); // QUICK WHY watermark, centred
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
