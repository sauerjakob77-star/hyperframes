"""Dark Stickman 21 "The Ice" (one side-view scene on a frozen lake, three depth lanes), 24 s.
The ice cracks from frame 0. TALENT sprints ("TOO EASY.") and breaks through near the far shore (4.45 s).
EGO swaggers, says "WATCH THIS.", stomps and breaks through (8.25 s). OBSESSION taps the ice, steps carefully,
freezes when it cracks under him (10 s), lies flat and crawls to the far shore as the sun comes up.
Ends: "THEY RUSHED. / HE READ THE ICE."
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
      const GOLD = "#ffc94a";
      let T_ = 0;
      const tw = (s, t0, cps) => s.slice(0, Math.max(0, Math.floor((T_ - t0) * (cps || 22))));
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const sstep = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
      const mixA = (a, b, m) => [lerp(a[0], b[0], m), lerp(a[1], b[1], m)];

      // ---------------- the frozen lake ----------------
      const ICE_TOP = 1120, ICE_FRONT = 1420, SHORE_L = 0, SHORE_R = 1700;
      const LANES = [{ y: 1175, s: 0.78 }, { y: 1255, s: 0.88 }, { y: 1345, s: 1 }]; // TALENT back, EGO middle, OBSESSION front
      const DAWN0 = 17.2;
      const sky = (t) => {
        const d = sstep(prog(t, DAWN0, 3.5));
        const gr = g.createLinearGradient(0, 0, 0, 1300);
        gr.addColorStop(0, "#04060c"); gr.addColorStop(0.6, "rgb(" + Math.round(lerp(10, 60, d)) + "," + Math.round(lerp(16, 40, d)) + "," + Math.round(lerp(30, 40, d)) + ")");
        gr.addColorStop(1, "rgb(" + Math.round(lerp(22, 190, d)) + "," + Math.round(lerp(32, 110, d)) + "," + Math.round(lerp(48, 50, d)) + ")");
        g.fillStyle = gr; g.fillRect(0, 0, 1080, 1920);
        g.save(); g.globalAlpha = 1 - d * 0.8;
        for (let i = 0; i < 60; i++) { g.fillStyle = "rgba(255,255,255," + (0.3 + 0.6 * hash(i)) + ")"; g.fillRect(hash(i + 7) * 1080, hash(i + 3) * 900, 2, 2); }
        g.fillStyle = "#e8ecff"; g.shadowColor = "#e8ecff"; g.shadowBlur = 30; g.beginPath(); g.arc(200, 560, 34, 0, 7); g.fill();
        g.restore();
      };
      const shoreAndIce = (t, cx) => {
        const d = sstep(prog(t, DAWN0, 3.5));
        // the sun comes up behind the far shore
        if (t > DAWN0) { g.save(); const sx = 2000, sy = lerp(ICE_TOP + 60, ICE_TOP - 160, d); const rg = g.createRadialGradient(sx, sy, 10, sx, sy, 900); rg.addColorStop(0, "rgba(255,214,130," + 0.7 * d + ")"); rg.addColorStop(1, "rgba(255,180,90,0)"); g.fillStyle = rg; g.fillRect(sx - 900, sy - 900, 1800, 1800); g.fillStyle = "#ffe3a0"; g.shadowColor = "#ffcf70"; g.shadowBlur = 60; g.beginPath(); g.arc(sx, sy, 70, 0, 7); g.fill(); g.restore(); }
        // tree line on the far side
        g.save(); g.fillStyle = "#070a10"; g.beginPath(); g.moveTo(-2500, ICE_TOP + 2);
        for (let x = -2500; x <= 4500; x += 34) { const h = 60 + 90 * hash(Math.floor(x / 34) + 500); g.lineTo(x, ICE_TOP - h * 0.35); g.lineTo(x + 17, ICE_TOP - h); g.lineTo(x + 34, ICE_TOP - h * 0.35); }
        g.lineTo(4500, ICE_TOP + 2); g.closePath(); g.fill(); g.restore();
        // ice sheet
        const ig = g.createLinearGradient(0, ICE_TOP, 0, ICE_FRONT);
        ig.addColorStop(0, "rgb(" + Math.round(lerp(40, 120, d)) + "," + Math.round(lerp(58, 100, d)) + "," + Math.round(lerp(76, 80, d)) + ")"); ig.addColorStop(1, "#22313f");
        g.fillStyle = ig; g.fillRect(SHORE_L - 60, ICE_TOP, SHORE_R - SHORE_L + 120, ICE_FRONT - ICE_TOP);
        g.save(); g.globalAlpha = 0.18; g.strokeStyle = "#cfe3f2"; g.lineWidth = 2;
        for (let i = 0; i < 26; i++) { const y = ICE_TOP + 12 + (ICE_FRONT - ICE_TOP - 20) * hash(i + 90), x = SHORE_L + (SHORE_R - SHORE_L) * hash(i + 120); g.beginPath(); g.moveTo(x, y); g.lineTo(x + 60 + 120 * hash(i + 3), y + 4); g.stroke(); }
        g.restore();
        // front cut: ice slab and dark water below
        g.fillStyle = "rgba(170,205,230,0.55)"; g.fillRect(SHORE_L - 60, ICE_FRONT, SHORE_R - SHORE_L + 120, 24);
        const wg = g.createLinearGradient(0, ICE_FRONT + 24, 0, ICE_FRONT + 900); wg.addColorStop(0, "#0b1a28"); wg.addColorStop(1, "#02050a");
        g.fillStyle = wg; g.fillRect(SHORE_L - 60, ICE_FRONT + 24, SHORE_R - SHORE_L + 120, 1400);
        // snowy banks
        const bank = (x0, x1, side) => {
          // the shore is ground at the same depth as the ice: a snowy flat that the ice runs up against
          const edge = side < 0 ? x1 : x0, far = side < 0 ? x0 : x1, eF = edge - side * 30, Y0 = ICE_TOP - 6, Y1 = ICE_FRONT;
          const snow = (k) => "rgb(" + Math.round(lerp(96, 200, d) * k) + "," + Math.round(lerp(108, 184, d) * k) + "," + Math.round(lerp(126, 168, d) * k) + ")";
          g.save();
          const sg = g.createLinearGradient(0, Y0, 0, Y1); sg.addColorStop(0, snow(0.78)); sg.addColorStop(1, snow(1.0));
          g.fillStyle = sg; g.beginPath(); g.moveTo(edge, Y0); g.lineTo(eF, Y1); g.lineTo(far, Y1); g.lineTo(far, Y0); g.closePath(); g.fill();
          g.strokeStyle = snow(1.12); g.lineWidth = 1.5; g.globalAlpha = 0.5;
          for (let i = 0; i < 14; i++) { const y = Y0 + 14 + (Y1 - Y0 - 24) * hash(i + 300), x = lerp(edge, eF, (y - Y0) / (Y1 - Y0)) + side * (40 + 700 * hash(i + 320)); g.beginPath(); g.moveTo(x, y); g.lineTo(x + side * (50 + 90 * hash(i + 5)), y + 3); g.stroke(); }
          g.globalAlpha = 1;
          g.strokeStyle = snow(1.25); g.lineWidth = 7; g.lineCap = "round"; g.beginPath(); g.moveTo(edge, Y0 + 2); g.lineTo(eF, Y1 - 2); g.stroke();   // snow lip
          g.fillStyle = "#0d1015"; g.beginPath(); g.moveTo(eF - side * 4, Y1); g.quadraticCurveTo(eF + side * 10, Y1 + 200, eF + side * 4, Y1 + 1400); g.lineTo(far, Y1 + 1400); g.lineTo(far, Y1); g.closePath(); g.fill();
          g.fillStyle = snow(0.85); g.fillRect(Math.min(eF, far), Y1, Math.abs(far - eF), 10);
          g.restore();
        };
        bank(-2500, SHORE_L, -1); bank(SHORE_R, 4500, 1);
      };
      // cracks: star-shaped, squashed for the ice plane's perspective
      const crack = (x, y, sz, seed, grow, a, hot) => {
        if (grow <= 0 || a <= 0) return;
        g.save(); g.globalAlpha = a; g.strokeStyle = hot ? "#ffffff" : "rgba(225,240,250,0.85)"; g.shadowColor = "#bfe6ff"; g.shadowBlur = hot ? 16 : 6; g.lineCap = "round";
        const n = 6 + Math.floor(hash(seed) * 4);
        for (let i = 0; i < n; i++) {
          let ang = (i / n) * Math.PI * 2 + hash(seed + i) * 0.6, px = x, py = y, L = sz * (0.5 + 0.7 * hash(seed + i * 3)) * grow;
          g.lineWidth = 2.6; g.beginPath(); g.moveTo(px, py);
          for (let k = 0; k < 4; k++) { ang += (hash(seed + i * 7 + k) - 0.5) * 0.9; px += Math.cos(ang) * L / 4; py += Math.sin(ang) * L / 4 * 0.28; g.lineTo(px, py); }
          g.stroke();
        }
        g.restore();
      };
      // holes in the ice
      const hole = (x, L, t0, t, part, tb2) => {
        if (t < t0) return; const gr = 1 + 0.4 * eo(prog(t, tb2 || 1e9, 0.2)), s = L.s, rx = 95 * s * gr, ry = 24 * s * gr, u = eo(prog(t, t0, 0.25));
        g.save();
        if (part === "back") {
          g.fillStyle = "#03080e"; g.beginPath();
          for (let i = 0; i <= 24; i++) { const a = (i / 24) * Math.PI * 2, j = 0.8 + 0.35 * hash(i + x); g.lineTo(x + Math.cos(a) * rx * j * u, L.y + Math.sin(a) * ry * j * u); }
          g.closePath(); g.fill();
          g.strokeStyle = "rgba(140,190,220,0.5)"; g.lineWidth = 2; g.beginPath(); g.ellipse(x, L.y, rx * 0.6 * (1 + 0.2 * Math.sin(t * 3)), ry * 0.5, 0, 0, 7); g.stroke();
        } else {
          // the near lip: a bright jagged edge
          g.strokeStyle = "rgba(230,245,255,0.7)"; g.lineWidth = 2.5; g.beginPath();
          for (let i = 0; i <= 12; i++) { const a = (i / 12) * Math.PI, j = 0.8 + 0.35 * hash(Math.round(a / (Math.PI * 2) * 24) + x); g.lineTo(x + Math.cos(a) * rx * j * u, L.y + Math.sin(a) * ry * j * u); }
          g.stroke();
        }
        g.restore();
      };
      const splash = (x, L, t0, t) => {
        const d = t - t0; if (d < 0 || d > 1.4) return;
        g.save(); g.fillStyle = "rgba(210,235,250," + (1 - d / 1.4) + ")";
        for (let i = 0; i < 26; i++) { const vx = (hash(i + x) - 0.5) * 520 * L.s, vy = -(300 + 500 * hash(i * 3 + x)) * L.s, px = x + vx * d, py = L.y + vy * d + 900 * d * d; if (py > L.y + 10) continue; g.beginPath(); g.arc(px, py, (3 + 5 * hash(i)) * L.s, 0, 7); g.fill(); }
        // ice shards
        g.fillStyle = "rgba(190,220,240," + (1 - d / 1.4) + ")";
        for (let i = 0; i < 8; i++) { const vx = (hash(i + 40 + x) - 0.5) * 340, vy = -(160 + 260 * hash(i + 70)), px = x + vx * d, py = L.y + vy * d + 1100 * d * d; if (py > L.y + 6) continue; g.save(); g.translate(px, py); g.rotate(d * 6 * (hash(i) - 0.5)); g.fillRect(-12 * L.s, -4 * L.s, 24 * L.s, 8 * L.s); g.restore(); }
        g.restore();
      };
      const bubbles = (x, L, t0, t) => { const d = t - t0; if (d < 0.6 || d > 3.5) return; g.save(); g.strokeStyle = "rgba(200,230,250,0.6)"; g.lineWidth = 2; for (let i = 0; i < 3; i++) { const k = (d * 1.6 + i / 3) % 1; g.beginPath(); g.arc(x + (hash(i + x) - 0.5) * 50, L.y - 2, 4 + 14 * k, 0, 7); g.globalAlpha = (1 - k) * (1 - prog(d, 2.8, 0.7)); g.stroke(); } g.restore(); };

      // ---------------- the three ----------------
      const TAL_B = 4.45, EGO_STOMP = 7.88, EGO_B = 8.25, CRK_OBS = 10.0;
      const TAL_X = (t) => 300 + 186 * Math.min(t, TAL_B), EGO_X = (t) => 200 + 72 * Math.min(t, 6.95);
      const TAL_BR = TAL_B + 1.32, EGO_BR = EGO_B + 1.22; // the hole's edge breaks under their hands
      // keyframes: [[time, value]...], value a number or a pair; smooth between keys
      const kf = (d, K) => {
        if (d <= K[0][0]) return K[0][1];
        for (let i = 1; i < K.length; i++) if (d <= K[i][0]) { const m = sstep((d - K[i - 1][0]) / (K[i][0] - K[i - 1][0])), A = K[i - 1][1], B = K[i][1]; return Array.isArray(A) ? mixA(A, B, m) : lerp(A, B, m); }
        return K[K.length - 1][1];
      };
      // falling through: grab the edge, try to pull out, the edge breaks, one more reach, gone
      const STRUGGLE = {
        hip: [[0, -150], [0.3, 45], [0.8, 32], [1.12, -10], [1.3, -10], [1.45, 75], [1.9, 48], [2.4, 215], [3.0, 340]],
        lean: [[0, 0.3], [0.3, 0.45], [0.8, 0.4], [1.12, 0.55], [1.3, 0.55], [1.45, -0.12], [1.9, 0.25], [2.4, 0]],
        aL: [[0, [2.7, 0.2]], [0.3, [1.0, 0.1]], [0.8, [1.05, 0.1]], [1.12, [0.55, 1.05]], [1.3, [0.55, 1.05]], [1.45, [2.8, 0.3]], [1.9, [1.25, 0.1]], [2.4, [2.9, 0.2]]],
        aR: [[0, [2.5, 0.3]], [0.3, [0.95, 0.15]], [0.8, [1.0, 0.15]], [1.12, [0.5, 1.1]], [1.3, [0.5, 1.1]], [1.45, [2.6, 0.4]], [1.9, [2.7, 0.3]], [2.4, [2.7, 0.3]]],
      };
      const struggle = (x, L, d, k) => {
        const sh = (K) => K.map(([tt, vv]) => [tt * k, vv]); // k stretches the timing per person
        const fl = Math.sin(d * 13);
        return { x, f: 1, s: L.s, floor: L.y, hipY: L.y + kf(d, sh(STRUGGLE.hip)) * L.s + 4 * Math.sin(d * 7), lean: kf(d, sh(STRUGGLE.lean)),
          lL: [0.35 * fl, -0.6], lR: [-0.35 * fl, -0.5],
          aL: add2(kf(d, sh(STRUGGLE.aL)), d > 1.45 * k && d < 1.9 * k ? [0.25 * fl, 0] : [0, 0]), aR: add2(kf(d, sh(STRUGGLE.aR)), d > 1.45 * k ? [0.3 * Math.sin(d * 11), 0] : [0, 0]) };
      };
      const add2 = (a, b) => [a[0] + b[0], a[1] + b[1]];
      const talP = (t) => {
        const L = LANES[0];
        if (t < TAL_B) {
          const x = TAL_X(t), ph = x * 0.055, c = Math.sin(ph), slip = Math.exp(-Math.pow((t - 3.35) / 0.12, 2));
          return Object.assign({ x, f: 1, s: L.s, floor: L.y }, walk(ph, 1.55), { hipY: L.y - 148 * L.s + 9 * L.s * Math.abs(Math.cos(ph)), lean: 0.33 - 0.25 * slip, aL: [-0.95 * c + 2.2 * slip, 1.5 - slip], aR: [0.95 * c + 1.6 * slip, 1.5 - slip] });
        }
        return struggle(TAL_X(TAL_B) + 10, L, t - TAL_B, 1);
      };
      const egoP = (t) => {
        const L = LANES[1], x = EGO_X(t), base = { x, f: 1, s: L.s, floor: L.y };
        if (t < 6.95) { const ph = x * 0.045, c = Math.sin(ph); return Object.assign({}, base, walk(ph, 1.0), { lean: -0.07 + 0.03 * Math.sin(ph * 2), neck: -0.12, aL: [-0.5 * c + 0.15, 0.35], aR: [0.5 * c - 0.15, 0.35] }); }
        const st = Object.assign({}, base, { lean: -0.1, neck: -0.15, lL: [0.08, -0.04], lR: [-0.08, -0.04], aL: [0.35, 0.4], aR: [-0.35, 0.4] });
        if (t < 7.45) return st;
        if (t < EGO_STOMP) { const m = sstep(prog(t, 7.45, 0.35)); return Object.assign({}, st, { lL: mixA(st.lL, [1.35, -1.5], m), aL: mixA(st.aL, [1.1, 0.7], m), aR: mixA(st.aR, [-1.0, 0.6], m), lean: lerp(-0.1, 0.05, m) }); }
        if (t < EGO_B) { const m = sstep(prog(t, EGO_STOMP + 0.08, 0.25)); return Object.assign({}, st, { lL: [0.18, -0.05], lR: mixA([-0.08, -0.04], [-0.45, -0.2], m), neck: lerp(-0.15, 0.7, m), lean: lerp(0.05, -0.15, m), aL: mixA([1.1, 0.7], [1.3, 0.1], m), aR: mixA([-1.0, 0.6], [-1.3, 0.1], m) }); }
        return struggle(x + 6, L, t - EGO_B, 0.93);
      };
      // OBSESSION: knocks and listens, tests every step, goes down to his knees, then flat, crawls in pulls
      const OBS_X0 = 40, OBS_W1 = 560, CRAWL0 = 11.4, CRAWL1 = 18.2, OBS_SHORE = 1725, STEP_T = 1.0, NSTEP = 7, NPULL = 9;
      const obsLinX = (t) => t < 3 ? OBS_X0 : t < CRK_OBS ? lerp(OBS_X0, OBS_W1, (t - 3) / 7) : t < CRAWL0 ? OBS_W1 : t < CRAWL1 ? lerp(OBS_W1, OBS_SHORE, (t - CRAWL0) / (CRAWL1 - CRAWL0)) : lerp(OBS_SHORE + 10, 1830, prog(t, 19.5, 0.8));
      const obsP = (t) => {
        const L = LANES[2], base = { f: 1, s: L.s, floor: L.y };
        const kneel = (x, knock, listen) => Object.assign({ x, lean: 0.55 + 0.3 * listen, neck: 0.2 + 0.5 * listen, lL: [1.45, -1.45], lR: [0.05, -1.5], aL: [-0.05 + 0.35 * knock, 0.15 + 0.4 * knock], aR: [0.3, 1.2] }, base);
        const careful = (x, lead, trail, kn) => { const P = Object.assign({ x, lean: 0.1, neck: 0.4, aL: [1.05 + 0.08 * Math.sin(t * 2.3), 0.25], aR: [-0.95 + 0.08 * Math.sin(t * 2.9), 0.3] }, base); P.lL = lead; P.lR = trail; return P; };
        if (t < 2.6) { const d = (t - 0.35) % 0.6, knock = t > 0.35 ? Math.max(0, Math.sin(d / 0.6 * Math.PI * 2)) : 0, listen = sstep(prog(t, 0.2, 0.4)) * (0.6 + 0.4 * Math.sin(t * 1.5)); return kneel(OBS_X0, knock, listen); }
        if (t < 3.0) { const k = kneel(OBS_X0, 0, 0), w = careful(OBS_X0, [0.05, -0.05], [-0.05, -0.05]), m = sstep(prog(t, 2.6, 0.4)); return Object.assign({}, w, { lean: lerp(k.lean, w.lean, m), neck: lerp(k.neck, w.neck, m), lL: mixA(k.lL, w.lL, m), lR: mixA(k.lR, w.lR, m), aL: mixA(k.aL, w.aL, m), aR: mixA(k.aR, w.aR, m) }); }
        if (t < CRK_OBS) {
          // each step: the front foot reaches and taps (0-0.4), then the weight goes over it (0.4-1)
          const n = (t - 3) / STEP_T, k = Math.min(NSTEP - 1, Math.floor(n)), f = n - k, SL = (OBS_W1 - OBS_X0) / NSTEP;
          const m = sstep((f - 0.4) / 0.6), tap = f < 0.4 ? sstep(f / 0.25) - 0.25 * Math.max(0, Math.sin((f - 0.2) / 0.2 * Math.PI)) * (f > 0.2 ? 1 : 0) : 1;
          const lead = [lerp(0.45 * tap, -0.28, m), -0.12 - 0.15 * Math.sin(Math.PI * Math.min(1, f / 0.4)) * (f < 0.4 ? 1 : 0)], trail = [lerp(-0.28, 0.0, m), -0.55 * Math.sin(Math.PI * m)];
          const x = OBS_X0 + SL * (k + m);
          return k % 2 ? careful(x, trail, lead) : careful(x, lead, trail);
        }
        const freeze = Object.assign(careful(OBS_W1, [0.18, -0.05], [-0.18, -0.05]), { aL: [1.45, 0.1], aR: [-1.35, 0.1], neck: 0.75 + 0.05 * Math.sin(t * 19) });
        const prone = (x, reachL, reachR, kL, kR) => Object.assign({ x, lean: 1.42, neck: -0.75, hipY: L.y - 26, lL: [-1.42, -1.0 * kL], lR: [-1.42, -1.0 * kR], aL: [lerp(-0.6, 0.3, reachL), lerp(1.4, 0.1, reachL)], aR: [lerp(-0.6, 0.3, reachR), lerp(1.4, 0.1, reachR)] }, base);
        const blend = (A, B, m) => Object.assign({}, B, { x: lerp(A.x, B.x, m), lean: lerp(A.lean, B.lean, m), neck: lerp(A.neck || 0, B.neck || 0, m), hipY: lerp(A.hipY != null ? A.hipY : L.y - 150, B.hipY != null ? B.hipY : L.y - 150, m), lL: mixA(A.lL, B.lL, m), lR: mixA(A.lR, B.lR, m), aL: mixA(A.aL, B.aL, m), aR: mixA(A.aR, B.aR, m) });
        const kn = Object.assign(kneel(OBS_W1, 0, 0.3), { hipY: L.y - 81 });
        if (t < 10.25) return freeze;
        if (t < 10.85) return blend(freeze, kn, sstep(prog(t, 10.25, 0.6)));
        if (t < CRAWL0) return blend(kn, prone(OBS_W1, 1, 0, 0, 0), sstep(prog(t, 10.85, 0.55)));
        if (t < CRAWL1) {
          // army crawl: one arm reaches (0-0.4), then he pulls himself forward over it (0.4-1)
          const n = (t - CRAWL0) / ((CRAWL1 - CRAWL0) / NPULL), k = Math.floor(n), f = n - k, SL = (OBS_SHORE - OBS_W1) / NPULL;
          const reach = f < 0.4 ? sstep(f / 0.4) : 1 - sstep((f - 0.4) / 0.6), m = sstep((f - 0.4) / 0.6), knee = Math.sin(Math.PI * clamp((f - 0.3) / 0.7, 0, 1));
          const x = OBS_W1 + SL * (k + m);
          return k % 2 ? prone(x, reach * 0.3 + (k === 0 ? 0 : 0), reach, knee, 0) : prone(x, reach, reach * 0.3, 0, knee);
        }
        const kn2 = Object.assign(kneel(OBS_SHORE, 0, 0), { hipY: L.y - 81, neck: 0 }), st = Object.assign({ x: OBS_SHORE, lean: 0.05, neck: -0.1, lL: [0.1, -0.04], lR: [-0.1, -0.04], aL: [0.2, 0.25], aR: [-0.1, 0.25], hipY: L.y - 152 }, base);
        const fours = Object.assign({ x: OBS_SHORE + 10, lean: 1.3, neck: -0.5, hipY: L.y - 72, lL: [0.05, -1.57], lR: [-0.05, -1.57], aL: [-1.25, 0.05], aR: [-1.35, 0.05] }, base);
        if (t < 18.65) return blend(prone(OBS_SHORE, 0, 0, 0, 0), fours, sstep(prog(t, CRAWL1, 0.45)));
        if (t < 19.05) return blend(fours, Object.assign({}, kn2, { x: OBS_SHORE + 10 }), sstep(prog(t, 18.65, 0.4)));
        if (t < 19.5) return blend(Object.assign({}, kn2, { x: OBS_SHORE + 10 }), Object.assign({}, st, { x: OBS_SHORE + 10 }), sstep(prog(t, 19.05, 0.45)));
        const x = obsLinX(t), moving = t < 20.3;
        return Object.assign({ x, f: t > 20.7 ? -1 : 1, lean: 0.04 + 0.03 * Math.sin(t * 2), neck: t > 20.7 ? 0.25 : 0 }, walk(x * 0.045, moving ? 0.8 : 0), base);
      };
      // every crack, in order of appearance
      const CRACKS = (() => {
        const c = [];
        for (let k = 0; ; k++) { const t0 = k * 0.27 - 0.27; if (t0 >= TAL_B) break; const x = TAL_X(t0), near = clamp((x - 600) / 530, 0, 1); c.push({ t0, x, lane: 0, sz: 50 + 130 * near, seed: k + 1 }); }
        for (let k = 1; k < 8; k++) { const t0 = k * 0.85; c.push({ t0, x: EGO_X(t0), lane: 1, sz: 40 + 20 * k / 8, seed: k + 50 }); }
        c.push({ t0: EGO_STOMP, x: EGO_X(EGO_STOMP), lane: 1, sz: 230, seed: 77, hot: 1 });
        c.push({ t0: CRK_OBS, x: OBS_W1 + 40, lane: 2, sz: 320, seed: 91, hot: 1 });
        for (const [t0, k] of [[13.2, 1], [15.5, 2], [17.4, 3]]) c.push({ t0, x: lerp(OBS_W1, OBS_SHORE, (t0 - CRAWL0) / (CRAWL1 - CRAWL0)) + 60, lane: 2, sz: 200, seed: 100 + k, hot: 1 });
        return c;
      })();

      // ---------------- speech bubbles (screen space) ----------------
      const SAYS = [["tal", 1.6, 2.9, "TOO EASY."], ["ego", 6.4, 7.6, "WATCH THIS."]];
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
        let cx = lerp(560, 700, sstep(prog(t, 0, TAL_B))), z = 0.85;
        cx = lerp(cx, 560, sstep(prog(t, 4.8, 3.2)));
        const fo = clamp(obsLinX(Math.max(t, 9)) + 90, 0, 1720), m = sstep(prog(t, 8.8, 2.6));
        cx = lerp(cx, fo, m); z = lerp(z, 1.0, m);
        const m2 = sstep(prog(t, 18.0, 2.6)); cx = lerp(cx, 1460, m2); z = lerp(z, 0.8, m2);
        let sh = 0; for (const b of [TAL_B, EGO_STOMP, EGO_B, CRK_OBS, TAL_BR, EGO_BR]) if (t >= b) sh = Math.max(sh, 10 * Math.exp(-(t - b) * 7));
        return [cx + sh * Math.sin(t * 97), 1250 + sh * Math.cos(t * 83), z];
      };

      // ---------------- one frame ----------------
      const scene = (t) => {
        T_ = t;
        const [cx, cy, z] = camAt(t);
        sky(t);
        g.save(); g.translate(540, 1380); g.scale(z, z); g.translate(-cx, -cy);
        const S2 = (p) => [(p[0] - cx) * z + 540, (p[1] - cy) * z + 1380];
        shoreAndIce(t, cx);
        for (const c of CRACKS) { const L = LANES[c.lane]; crack(c.x, L.y + 4, c.sz * L.s, c.seed, eo(prog(t, c.t0, c.hot ? 0.35 : 0.15)), 1 - 0.5 * prog(t, c.t0 + 2, 3), c.hot && t - c.t0 < 0.3); }
        const lab = (s, F, col, a) => txt(s, F.head[0], F.head[1] - 60 * F.s, 22 * F.s, col, { ls: 4, a: a == null ? 1 : a });
        const drawSinker = (P, L, hx, tb, col, glow, name, tb2) => {
          hole(hx, L, tb, t, "back", tb2);
          g.save(); if (t >= tb) { g.beginPath(); g.rect(-5000, -5000, 10000, 5000 + L.y + 2); g.clip(); }
          const a = 1 - prog(t, tb + 2.6, 0.4), F = fig(Object.assign({ col, glowCol: glow, a }, P)); g.restore();
          hole(hx, L, tb, t, "front", tb2); splash(hx, L, tb, t); splash(hx + 60 * L.s, L, tb2, t); bubbles(hx, L, tb + 2.2, t);
          lab(name, F, "#c9cdd6", a * (1 - prog(t, tb + 2.0, 0.4)));
          return F;
        };
        const Ft = drawSinker(talP(t), LANES[0], TAL_X(TAL_B) + 10, TAL_B, "#e7e9ee", "rgba(255,255,255,0.4)", "TALENT", TAL_BR);
        const Fe = drawSinker(egoP(t), LANES[1], EGO_X(EGO_B) + 6, EGO_B, "#e7e9ee", "rgba(255,255,255,0.4)", "EGO", EGO_BR);
        const Fo = fig(Object.assign({ col: "#ffffff", glowCol: "rgba(255,201,74,0.7)" }, obsP(t)));
        lab("OBSESSION", Fo, GOLD);
        g.restore();
        const who = { tal: Ft, ego: Fe };
        // who is who: name tags under the feet for the first seconds
        const ia = sstep(prog(t, 0.15, 0.3)) * (1 - prog(t, 3.3, 0.4));
        if (ia > 0) for (const [P, Li, nm, col] of [[talP(t), 0, "TALENT", "#ffffff"], [egoP(t), 1, "EGO", "#ffffff"], [obsP(t), 2, "OBSESSION", GOLD]]) {
          const q = S2([P.x, LANES[Li].y]); txt(nm, clamp(q[0], 24 + nm.length * 9, 1056 - nm.length * 9), q[1] + 30 * z, 24, col, { ls: 3, a: ia, box: "rgba(0,0,0,0.7)", glow: col === GOLD ? 10 : 0 });
        }
        for (const [k, t0, t1, s] of SAYS) if (t >= t0 && t < t1) { const h = S2(who[k].head); bubble(s, h[0], h[1] - 30 * z, t - t0, t1 - t0); }
        // words
        const ta = 1 - prog(t, 3.4, 0.4);
        if (ta > 0) txt(tw("THIN ICE.", 0.0), MID, 330, 48, "#ffffff", { ls: 5, a: ta });
        if (t > 0.6 && ta > 0) txt(tw("ONE WRONG STEP.", 0.6), MID, 400, 40, GOLD, { ls: 5, a: ta, glow: 12 });
        if (t > 19.6) txt(tw("THEY RUSHED.", 19.6), MID, 330, 44, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        if (t > 20.5) txt(tw("HE READ THE ICE.", 20.5), MID, 404, 50, GOLD, { ls: 4, glow: 14, box: "rgba(0,0,0,0.78)" });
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
