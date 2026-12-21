"""Dark Stickman 31 "The Quicksand", 24 s.
"LIFE IS QUICKSAND." Four lanes of quicksand, firm ground and a lamp on the right. EGO crosses his arms
and sinks ("I'M FINE." ... "I'M... FINE."). TALENT sprints three times and rests in between ("I'LL CATCH UP."),
falls asleep stuck. MOTIVATION thrashes and sinks fastest ("HELP!"). DISCIPLINE (gold) takes slow, steady
steps ("ONE STEP." / "AGAIN."), stays shallow and walks out under the lamp: DEPTH -> "OUT."
End: "STAND STILL, / YOU SINK."
"""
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
      const GOLD = "#ffc94a", RED = "#ff3b3b";
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const sstep = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
      const showFor = (t, t0, t1) => sstep((t - t0) / 0.15) * (1 - sstep((t - t1 + 0.2) / 0.2));

      // ---------------- the field ----------------
      const LY = [560, 880, 1200, 1520];                    // sand surface per lane: EGO, TALENT, MOTIVATION, DISCIPLINE
      const NAMES = ["EGO", "TALENT", "MOTIVATION", "DISCIPLINE"];
      const QS = 0.62, EDGE = 760, LAMP = 960, BAND = 70;    // figure scale, end of the sand, lamp, sand depth drawn
      const LEGH = (LEN.th + LEN.sh) * QS + 9 * QS;          // hip height when standing on the surface
      const NECK = LEGH + LEN.to * QS;                       // depth at which the shoulders go under

      // ---------------- who does what ----------------
      // EGO: full throttle from the start, burns out just before the edge, then sinks
      const EGO_V = 80, EGO_A = 0.3, EGO_B = 5.5, EGO_STOP = 8.3;
      const egoX = (t) => { const u = clamp(t, EGO_A, EGO_B) - EGO_A, w = clamp(t, EGO_B, EGO_STOP) - EGO_B, T = EGO_STOP - EGO_B; return 170 + EGO_V * u + EGO_V * (w - w * w / (2 * T)); };
      const egoD = (t) => t < EGO_B ? 10 : t < EGO_STOP ? 10 + 6 * (t - EGO_B) : Math.min(NECK - 6, 26.8 + 13 * (t - EGO_STOP));
      // TALENT: three quick sprints, long rests in between
      const SPR = [[1.0, 2.0], [6.0, 6.8], [11.6, 12.1]];
      const talX = (t) => { let x = 170; for (const [a, b] of SPR) x += 120 * clamp(t - a, 0, b - a); return x; };
      const talD = (t) => { let d = 0, last = 0; const step = 0.02; for (let u = 0; u < t; u += step) { const run = SPR.some(([a, b]) => u >= a && u < b); d += run ? -26 * step : 9.5 * step; d = Math.max(4, d); } return Math.min(d, NECK - 20); };
      // MOTIVATION: thrashes, sinks fastest
      const motD = (t) => t < 1.8 ? 6 * t : Math.min(NECK + 70, 10.8 + 15 * (t - 1.8));
      // DISCIPLINE: slow, steady steps; stays shallow; walks out
      const OUT0 = 17.3;
      const disX = (t) => t < OUT0 ? 170 + (EDGE - 170) * t / OUT0 : Math.min(900, EDGE + 150 * (t - OUT0));
      const disD = (t) => t < OUT0 ? 22 + 6 * Math.sin(t * 6.3) : 22 * (1 - sstep((t - OUT0) / 0.6));
      const depthOf = [egoD, talD, motD, disD];

      const pose = (i, t) => {
        const d = depthOf[i](t), base = { f: 1, s: QS, hipY: -LEGH + d };
        if (i === 0) {
          const x = egoX(t);
          if (t < EGO_STOP) { const tired = sstep((t - EGO_B) / (EGO_STOP - EGO_B)); return Object.assign(base, { x, lean: 0.28 - 0.1 * tired, neck: 0.05 + 0.25 * tired }, walk(x * 0.16, 1.25 - 0.45 * tired)); }
          const reach = sstep((t - 12.5) / 1.2), bob = 0.05 * Math.sin(t * 9) * (1 - reach);
          return Object.assign(base, { x, lean: 0.32 - 0.2 * reach + bob, neck: 0.35 - 0.3 * reach, lL: [0.05, -0.05], lR: [-0.05, -0.05], aL: [0.35 + 1.6 * reach, 0.25 - 0.15 * reach], aR: [0.25 + 1.3 * reach, 0.3 - 0.2 * reach] });
        }
        if (i === 1) {
          const x = talX(t), run = SPR.some(([a, b]) => t >= a && t < b);
          if (run) return Object.assign(base, { x, lean: 0.2, neck: 0 }, walk(t * 14, 1.2));
          const sleepy = sstep((t - 13.5) / 1.5);
          return Object.assign(base, { x, lean: 0.06 + 0.1 * sleepy, neck: 0.2 + 0.5 * sleepy, lL: [0.05, -0.05], lR: [-0.05, -0.05], aL: [0.1, 0.1], aR: [-0.1, 0.1] });
        }
        if (i === 2) {
          const k = t > 1.8 ? 1 : 0, w = t * 13;
          return Object.assign(base, { x: 230 + 4 * Math.sin(t * 9) * k, lean: 0.12 * Math.sin(t * 7) * k, neck: -0.3 * k, lL: [0.4 * Math.sin(w) * k, -0.4], lR: [-0.4 * Math.sin(w) * k, -0.4], aL: [2.4 + 0.6 * Math.sin(w) * k, 0.3 * Math.sin(w * 1.3)], aR: [2.6 - 0.6 * Math.sin(w + 1) * k, 0.3 * Math.cos(w)] });
        }
        const x = disX(t);
        if (t < OUT0 + 1.0) return Object.assign(base, { x, lean: 0.12, neck: 0.05 }, walk(t * 6.3, 0.75));
        return Object.assign(base, { x, lean: -0.02, neck: -0.12, lL: [0.05, -0.05], lR: [-0.05, -0.05], aL: [0.12, 0.15], aR: [-0.1, 0.15] });
      };

      // ---------------- drawing bits ----------------
      const sandBack = (lit) => {
        // the pit, seen from the side: a band of dark sand, then firm ground
        const gr = g.createLinearGradient(0, 0, 0, BAND); gr.addColorStop(0, "#4a3b24"); gr.addColorStop(1, "#1a140c");
        g.fillStyle = gr; g.fillRect(-40, 0, EDGE + 40, BAND);
      };
      const sandFront = (t, i) => {
        const gr = g.createLinearGradient(0, 0, 0, BAND); gr.addColorStop(0, "#5c4a2d"); gr.addColorStop(1, "#140f08");
        g.fillStyle = gr; g.beginPath(); g.moveTo(-40, 0);
        for (let x = -40; x <= EDGE; x += 20) g.lineTo(x, 2 * Math.sin(x * 0.05 + t * 1.5 + i));
        g.lineTo(EDGE, BAND); g.lineTo(-40, BAND); g.closePath(); g.fill();
        // grains
        g.fillStyle = "rgba(255,220,160,0.12)"; for (let k = 0; k < 60; k++) { const x = hash(k + i * 100) * EDGE, y = 6 + hash(k * 3 + i) * (BAND - 10); g.fillRect(x, y, 2, 2); }
        // glowing surface line
        g.save(); g.strokeStyle = "rgba(255,210,140,0.45)"; g.lineWidth = 2.5; g.shadowColor = "rgba(255,190,110,0.6)"; g.shadowBlur = 10; g.beginPath(); for (let x = -40; x <= EDGE; x += 20) { const y = 2 * Math.sin(x * 0.05 + t * 1.5 + i); x === -40 ? g.moveTo(x, y) : g.lineTo(x, y); } g.stroke(); g.restore();
        // firm ground
        g.fillStyle = "#2b2d33"; g.fillRect(EDGE, 0, 400, BAND); g.fillStyle = "rgba(255,255,255,0.45)"; g.fillRect(EDGE, -1, 400, 3);
        g.fillStyle = "rgba(255,255,255,0.08)"; for (let x = EDGE + 30; x < 1080; x += 60) g.fillRect(x, 3, 2, BAND - 3);
      };
      const ripples = (x, t, a, fast) => { if (a <= 0) return; g.save(); g.strokeStyle = "rgba(255,210,150,0.5)"; g.lineWidth = 2; for (let k = 0; k < 3; k++) { const ph = (t * (fast ? 1.6 : 0.6) + k / 3) % 1; g.globalAlpha = a * (1 - ph); g.beginPath(); g.ellipse(x, 2, 18 + 60 * ph, 4 + 4 * ph, 0, 0, 7); g.stroke(); } g.restore(); };
      const splash = (x, t, a) => { if (a <= 0) return; g.save(); g.fillStyle = "#8a6f45"; for (let k = 0; k < 8; k++) { const ph = (t * 2.2 + hash(k)) % 1, vx = (hash(k + 7) - 0.5) * 140; g.globalAlpha = a * (1 - ph); g.beginPath(); g.arc(x + vx * ph, -70 * ph + 160 * ph * ph, 3.5, 0, 7); g.fill(); } g.restore(); };
      const lamp = (lit) => {
        g.save(); g.strokeStyle = "#8d929c"; g.lineWidth = 5; g.beginPath(); g.moveTo(LAMP, 0); g.lineTo(LAMP, -175); g.lineTo(LAMP - 40, -175); g.stroke();
        const a = 0.25 + 0.75 * lit, bulb = g.createRadialGradient(LAMP - 40, -165, 2, LAMP - 40, -165, 40 + 30 * lit); bulb.addColorStop(0, "rgba(255,215,130," + a + ")"); bulb.addColorStop(1, "rgba(255,215,130,0)"); g.fillStyle = bulb; g.beginPath(); g.arc(LAMP - 40, -165, 70, 0, 7); g.fill();
        if (lit > 0) { const cone = g.createLinearGradient(0, -165, 0, 0); cone.addColorStop(0, "rgba(255,201,74," + 0.0 + ")"); cone.addColorStop(1, "rgba(255,201,74," + 0.16 * lit + ")"); g.fillStyle = cone; g.beginPath(); g.moveTo(LAMP - 50, -165); g.lineTo(LAMP - 30, -165); g.lineTo(LAMP + 60, 0); g.lineTo(LAMP - 150, 0); g.closePath(); g.fill(); }
        g.restore();
      };
      const bubble = (s, x, y, a, size) => {
        if (a <= 0) return; size = size || 20; const k = 0.7 + 0.3 * eo(clamp(a, 0, 1));
        g.save(); g.font = "800 " + size + "px " + FONT; g.letterSpacing = "2px"; const w = g.measureText(s).width + size * 1.4; g.restore();
        g.save(); g.globalAlpha = a; g.translate(x, y); g.scale(k, k); g.fillStyle = "#f4f5f7"; g.shadowColor = "rgba(255,255,255,0.4)"; g.shadowBlur = 10;
        g.beginPath(); g.roundRect(-w / 2, -size * 1.15, w, size * 2.3, size * 0.7); g.fill(); g.beginPath(); g.moveTo(-w / 2 + 12, size * 1.05); g.lineTo(-w / 2 + 26, size * 1.05); g.lineTo(-w / 2 + 6, size * 1.9); g.closePath(); g.fill(); g.restore();
        g.save(); g.translate(x, y); g.scale(k, k); txt(s, 0, 0, size, "#0b0c10", { ls: 2, a }); g.restore();
      };
      const zzz = (x, y, t, a) => { if (a <= 0) return; for (let k = 0; k < 3; k++) { const ph = (t * 0.5 + k / 3) % 1; txt("z", x + 20 + 22 * ph, y - 10 - 40 * ph, 16 + 8 * ph, "#c9ccd3", { a: a * Math.sin(Math.PI * ph) }); } };

      const lane = (i, t) => {
        g.save(); g.translate(0, LY[i]);
        const out = i === 3 && t > OUT0;
        const lit = i === 3 ? sstep((t - OUT0 - 0.4) / 0.8) : 0;
        lamp(lit);
        sandBack();
        const P = pose(i, t), d = depthOf[i](t);
        const gold = i === 3;
        g.save(); g.beginPath(); g.rect(-100, -400, 1300, out || P.x > EDGE ? 403 : 401); g.clip();
        const F = fig(Object.assign({ col: gold ? "#ffffff" : "#eef0f4", glowCol: gold ? "rgba(255,201,74," + (0.75 + 0.2 * lit) + ")" : "rgba(255,255,255,0.45)" }, P));
        g.restore();
        sandFront(t, i);
        // what the sand does around each of them
        if (!out) ripples(P.x, t, Math.min(1, d / 40), i === 2);
        if (i === 2) splash(P.x, t, t > 1.8 && d < NECK + 40 ? 1 : 0.3 * (1 - sstep((t - 14) / 2)));
        // labels, depth readout
        const ly = Math.min(F.head[1] - 40, -14);
        txt(NAMES[i], P.x, ly - 4, 17, gold ? GOLD : "#c9ccd3", { ls: 4, glow: gold ? 8 : 0 });
        const dd = out ? 0 : Math.max(0, d) / 100;
        txt("DEPTH", 60, 44, 14, "#8a8f99", { ls: 4, al: "left", w: 700 });
        txt(out ? "OUT." : dd.toFixed(1) + " M", 150, 44, 22, out ? GOLD : (dd > 1.3 ? RED : WHITE), { ls: 2, al: "left", glow: out ? 10 : 0 });
        // voices
        if (i === 0) bubble("EASY.", F.head[0] + 60, F.head[1] - 55, showFor(t, 1.0, 2.8));
        if (i === 0) bubble("ALMOST...", F.head[0] + 75, F.head[1] - 55, showFor(t, 6.8, 8.4));
        if (i === 0) bubble("I CAN'T.", F.head[0] + 70, F.head[1] - 55, showFor(t, 9.2, 11.2));
        if (i === 0) bubble("I'M... FINE.", F.head[0] - 40, Math.min(F.head[1], -10) - 55, showFor(t, 15.0, 17.4));
        if (i === 1) bubble("I'LL CATCH UP.", F.head[0] + 90, F.head[1] - 55, showFor(t, 7.4, 9.6));
        if (i === 1) zzz(F.head[0], F.head[1], t, sstep((t - 14) / 1.0));
        if (i === 2) bubble("HELP!", Math.min(F.head[0], 600) + 55, Math.min(F.head[1], -20) - 55, showFor(t, 9.0, 11.4));
        if (i === 3) bubble("ONE STEP.", F.head[0] + 75, F.head[1] - 55, showFor(t, 5.4, 7.2));
        if (i === 3) bubble("AGAIN.", F.head[0] + 65, F.head[1] - 55, showFor(t, 10.6, 12.2));
        g.restore();
      };

      const scene = (t) => {
        g.fillStyle = "#040405"; g.fillRect(0, 0, 1080, 1920);
        const rg = g.createRadialGradient(540, 1100, 200, 540, 1100, 1200); rg.addColorStop(0, "rgba(40,34,26,0.5)"); rg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = rg; g.fillRect(0, 0, 1080, 1920);
        for (let i = 0; i < 4; i++) lane(i, t);
        // the hook, then the ending
        const e = sstep((t - 19.0) / 0.35);
        txt("LIFE IS", 540, 118, 54, WHITE, { ls: 8, a: 1 - e, glow: 6 });
        txt("QUICKSAND.", 540, 190, 62, GOLD, { ls: 8, a: 1 - e, glow: 12 });
        txt("STAND STILL,", 540, 118, 60, WHITE, { ls: 8, a: e, glow: 6 });
        txt("YOU SINK.", 540, 196, 64, GOLD, { ls: 8, a: sstep((t - 20.0) / 0.35), glow: 14 });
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
