"""Dark Stickman 17 "The Wave" (stacked split: top / bottom), 24 s, almost no words.
Top, OVERTHINKER: sits on the sand next to his dry board, watching wave after wave (WAVES WATCHED n); night falls.
Bottom, DOER: wiped out on frame 0; paddles back out every time (WIPEOUTS n, time-lapse), then rides the big one in.
Ends on Jon Kabat-Zinn (Wherever You Go, There You Are, 1994): "You can't stop the waves, but you can learn to surf."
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
      const GOLD = "#ffc94a", RED = "#ff5a4e", GREY = "#8a8f99";
      const frac = (x) => x - Math.floor(x);
      let T_ = 0;
      const tw = (s, t0, cps) => s.slice(0, Math.max(0, Math.floor((T_ - t0) * (cps || 22))));
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

      // ---------------- two stacked panels ----------------
      const PS = 0.95, VW = 1080 / PS;
      const TOPY = 430, BOTY = 1170, PH = 680, FLOOR_TOP = 1040, FLOOR_BOT = 1780;
      const panel = (y0, floorY, fn) => { g.save(); g.beginPath(); g.rect(0, y0, 1080, PH); g.clip(); g.translate(0, floorY); g.scale(PS, PS); g.translate(0, -FLOOR); fn(); g.restore(); };
      const toScr = (floorY, p) => [p[0] * PS, floorY + (p[1] - FLOOR) * PS];

      // ---------------- the sea: same waves in both worlds ----------------
      const SEA = FLOOR - 150, HX = 700, V = 400, PER = 2.3, T00 = -1.3;
      // internal sea clock: normal, then a fast time-lapse, then normal again
      const L0 = 5.6, L1 = 10.4, LS = 8;
      const tau = (t) => t < L0 ? t : t < L1 ? L0 + LS * (t - L0) : L0 + LS * (L1 - L0) + (t - L1);
      const NW = 19; // normal waves before the big one
      const crest = (i, u) => 1250 - V * (u - (T00 + i * PER));
      const hitTau = (i) => T00 + i * PER + (1250 - HX) / V;
      const RIDE0 = 12.5, RIDE1 = 16.0, RLEN = RIDE1 - RIDE0;
      // the big wave carries him toward the shore; he carves up and down its face, then airs off the lip
      const rideC = (t) => lerp(HX + 110, 460, eio(prog(t, RIDE0, RLEN)));
      const PHI = Math.acos(35 / 75);
      const rideD = (p) => p < 0.75 ? -145 + 75 * Math.cos(PHI + (4 * Math.PI - PHI) * (p / 0.75)) : p < 0.9 ? lerp(-70, -110, (p - 0.75) / 0.15) : lerp(-110, -160, (p - 0.9) / 0.1);
      const rideX = (t) => rideC(t) + rideD(prog(t, RIDE0, RLEN));
      const giant = (t) => { const c = t < RIDE0 ? lerp(1550, HX + 110, eio(prog(t, 10.3, RIDE0 - 10.3))) : rideC(t); const A = 250 * eo(prog(t, 10.3, 1.2)) * (1 - eio(prog(t, RIDE1, 0.9))); return { c, A }; };
      const surf = (x, t) => {
        const u = tau(t); let y = SEA - 5 * Math.sin(x * 0.02 + u * 2.2) - 3 * Math.sin(x * 0.051 - u * 1.3);
        for (let i = 0; i < NW; i++) { const c = crest(i, u); if (c < -300 || c > 1700) continue; const d = x - c, sg = d < 0 ? 70 : 170; y -= 105 * Math.exp(-(d / sg) * (d / sg)); }
        const G = giant(t); if (G.A > 0) { const d = x - G.c, sg = d < 0 ? 120 : 280; y -= G.A * Math.exp(-(d / sg) * (d / sg)); }
        return y;
      };
      const sky = (t, night) => {
        const u = prog(t, 0, 15.5), sx = 960, sy = lerp(SEA - 360, SEA + 40, u);
        const warm = Math.min(1, u * 1.3) * (1 - night);
        const gr = g.createLinearGradient(0, FLOOR - 700, 0, SEA); gr.addColorStop(0, "#03050a"); gr.addColorStop(1, "rgb(" + Math.round(lerp(16, 120, warm)) + "," + Math.round(lerp(22, 52, warm)) + "," + Math.round(lerp(40, 30, warm)) + ")");
        g.fillStyle = gr; g.fillRect(0, FLOOR - 700, VW, 700 - 150);
        if (night < 1) { g.save(); g.globalAlpha = 1 - night; g.fillStyle = "rgb(255," + Math.round(lerp(240, 170, u)) + "," + Math.round(lerp(200, 90, u)) + ")"; g.shadowColor = "#ffb060"; g.shadowBlur = 60; g.beginPath(); g.arc(sx, sy, 44, 0, 7); g.fill(); g.restore(); }
        if (night > 0) { g.save(); g.globalAlpha = night; g.fillStyle = "#e8ecff"; g.shadowColor = "#e8ecff"; g.shadowBlur = 24; g.beginPath(); g.arc(880, SEA - 420, 22, 0, 7); g.fill(); g.shadowBlur = 0; g.fillStyle = "#03050a"; g.beginPath(); g.arc(890, SEA - 427, 19, 0, 7); g.fill(); for (let i = 0; i < 30; i++) { g.fillStyle = "rgba(255,255,255," + (0.4 + 0.5 * hash(i)) + ")"; g.fillRect(hash(i + 7) * VW, FLOOR - 690 + hash(i + 3) * 380, 2, 2); } g.restore(); }
      };
      const water = (t) => {
        g.save(); g.beginPath(); g.moveTo(0, FLOOR + 100); for (let x = 0; x <= VW + 12; x += 12) g.lineTo(x, surf(x, t)); g.lineTo(VW + 12, FLOOR + 100); g.closePath();
        const gr = g.createLinearGradient(0, SEA - 300, 0, FLOOR + 100); gr.addColorStop(0, "#14406b"); gr.addColorStop(1, "#04101c"); g.fillStyle = gr; g.fill();
        g.beginPath(); for (let x = 0; x <= VW + 12; x += 12) { const y = surf(x, t); x ? g.lineTo(x, y) : g.moveTo(x, y); } g.strokeStyle = "rgba(170,215,255,0.75)"; g.lineWidth = 3; g.shadowColor = "#9fd0ff"; g.shadowBlur = 12; g.stroke(); g.shadowBlur = 0;
        // foam on breaking crests
        const u = tau(t); g.fillStyle = "rgba(240,248,255,0.85)";
        for (let i = 0; i < NW; i++) { const c = crest(i, u); if (c < 380 || c > 1000) continue; for (let k = 0; k < 7; k++) { const x = c - 30 + k * 10 + 8 * Math.sin(u * 9 + k), y = surf(x, t) - 4; g.beginPath(); g.arc(x, y, 6 + 4 * hash(k + i), 0, 7); g.fill(); } }
        const G = giant(t); if (G.A > 120) { for (let k = 0; k < 16; k++) { const x = G.c - 120 + k * 9 + 10 * Math.sin(t * 8 + k), y = surf(x, t) - 6 - 10 * hash(k); g.beginPath(); g.arc(x, y, 7 + 6 * hash(k + 9), 0, 7); g.fill(); } }
        g.restore();
      };
      const SAND = (x) => x < 520 ? SEA - 46 + (x / 520) * 70 : SEA + 24 + (x - 520) * 0.5;
      const beach = () => { g.save(); g.beginPath(); g.moveTo(0, FLOOR + 100); g.lineTo(0, SAND(0)); for (let x = 0; x <= 2300; x += 20) g.lineTo(x, SAND(x)); g.lineTo(2300, FLOOR + 100); g.closePath(); g.fillStyle = "#2b2721"; g.fill(); g.beginPath(); for (let x = 0; x <= 520; x += 20) { x ? g.lineTo(x, SAND(x)) : g.moveTo(x, SAND(x)); } g.strokeStyle = "rgba(255,230,190,0.35)"; g.lineWidth = 3; g.stroke(); g.restore(); };
      const board = (x, y, ang, len, glow) => { g.save(); g.translate(x, y); g.rotate(ang); g.fillStyle = "#ece6d4"; if (glow) { g.shadowColor = GOLD; g.shadowBlur = 24; } g.beginPath(); g.ellipse(0, 0, len / 2, 9, 0, 0, 7); g.fill(); g.fillStyle = "#e05a3a"; g.fillRect(-len / 2 + 30, -2, len - 60, 4); g.restore(); };
      const wipeouts = (t) => { const u = tau(t); let n = 0; for (let i = 0; i < NW; i++) if (u >= hitTau(i)) n++; return n; };

      // ---------------- bottom: the DOER paddles out, again and again ----------------
      const doer = (t) => {
        const u = tau(t), sunset = 0;
        sky(t, 0); water(t); beach();
        let last = -1; for (let i = 0; i < NW; i++) if (u >= hitTau(i)) last = i;
        const d = last >= 0 ? u - hitTau(last) : 9;
        const y0 = surf(HX, t);
        if (t >= RIDE0 - 0.1) {
          // riding the big one: carves, spray off the lip, a spinning air, then stepping onto the sand
          const p = prog(t, RIDE0, RLEN), dd = rideD(p), dv = rideD(Math.min(1, p + 0.01)) - dd;
          const xEnd = rideX(RIDE1);
          const x = t < RIDE1 ? rideX(t) : lerp(xEnd, 230, eo(prog(t, RIDE1, 0.6))), on = t < RIDE1 + 0.05;
          const sy = on ? surf(x, t) : SAND(x);
          const slope = on ? clamp(Math.atan2(surf(x + 24, t) - surf(x - 24, t), 48), -0.8, 0.8) : 0;
          const q = prog(p, 0.75, 0.15), air = on && q > 0 && q < 1, lift = air ? 120 * Math.sin(Math.PI * q) : 0, spin = air ? -2 * Math.PI * eio(q) : 0;
          const comp = on ? clamp((-dd - 70) / 150, 0, 1) : 0; // low on the face = compressed, high = extended
          const carve = on ? clamp(dv * 0.06, -0.35, 0.35) : 0;
          // spray fan off the lip at each top turn, and a burst as he launches
          const lip = on && !air ? clamp((dd + 100) / 30, 0, 1) : 0;
          if (lip > 0 || (q > 0 && q < 0.4)) { const s = Math.max(lip, q > 0 && q < 0.4 ? 1 - q / 0.4 : 0); g.save(); g.fillStyle = "rgba(240,248,255,0.9)"; for (let k = 0; k < 30; k++) { const u = frac(t * 2.6 + k / 30); g.globalAlpha = s * (1 - u); g.beginPath(); g.arc(x + 30 + u * (90 + 160 * hash(k)), sy - 20 - u * (60 + 190 * hash(k + 3)) + u * u * 140, 3 + 6 * hash(k + 1) * (1 - u), 0, 7); g.fill(); } g.restore(); }
          const cy = sy - 14 - lift;
          if (on) { g.save(); g.translate(x, cy); g.rotate(slope * 0.75 + carve + spin); g.translate(-x, -cy); board(x, cy + 6, 0, 180, true); g.restore(); }
          g.save(); g.translate(x, cy); g.rotate(slope * 0.15 + carve * 0.5 + spin); g.translate(-x, -cy);
          const cheer = eo(prog(t, RIDE1 + 0.5, 0.5));
          const k1 = 0.3 + 0.5 * comp + (air ? 0.5 : 0);
          const o = { x, f: -1, s: 0.8, floor: on ? cy : sy, lean: on ? 0.1 + 0.12 * comp : 0, neck: -0.1 - 0.2 * cheer,
            lL: on ? [0.3 + 0.35 * comp, -k1] : [0.05, -0.05], lR: on ? [-0.3 - 0.1 * comp, -k1] : [-0.05, -0.05],
            aL: on ? [1.25 - 0.5 * carve * 3, 0.35] : [lerp(1.6, 2.8, cheer), lerp(0.2, 0.1, cheer)], aR: on ? [-0.9 - 0.5 * carve * 3, -0.35] : [lerp(-1.4, -2.8, cheer), lerp(-0.2, -0.1, cheer)],
            col: "#fff6dc", glowCol: "rgba(255,201,74,0.7)" };
          fig(o);
          g.restore();
          // white water trailing the board
          if (on && !air) { g.save(); g.fillStyle = "rgba(240,248,255,0.8)"; for (let k = 0; k < 14; k++) { const u = frac(t * 2 + k / 14); g.globalAlpha = 1 - u; g.beginPath(); g.arc(x + 110 + u * 120 * hash(k), sy - 10 - u * 70 * hash(k + 3), 4 + 5 * hash(k + 1), 0, 7); g.fill(); } g.restore(); }
          return { head: null };
        }
        if (d < 0.75) {
          // wiped out: tumbling under the foam
          const q = d / 0.75;
          g.save(); g.translate(HX, y0 + 70 + 30 * Math.sin(q * 3)); g.rotate(q * 7); g.translate(-HX, -(y0 + 70));
          fig({ x: HX, f: 1, hipY: y0 + 70, lean: 0.4, neck: 0.3, lL: [0.6, -0.8], lR: [-0.5, -0.4], aL: [2.4, 0.4], aR: [-2.0, 0.6], col: "#a9c8ee", glowCol: "rgba(120,170,230,0.4)", a: 0.75 });
          g.restore();
          board(HX + 140 * q, y0 - 60 * Math.sin(q * Math.PI), q * 9, 230, false);
          g.save(); for (let k = 0; k < 18; k++) { const r = (0.3 + 0.7 * hash(k + last * 3)) * (60 + 140 * eo(q)); const a = hash(k + 11) * Math.PI * 2; g.globalAlpha = 0.85 * (1 - q); g.fillStyle = "#f2f8ff"; g.beginPath(); g.arc(HX + Math.cos(a) * r, y0 - 10 + Math.sin(a) * r * 0.5 - 30 * eo(q), 12 + 14 * hash(k + 5), 0, 7); g.fill(); } g.restore();
          return { head: null };
        }
        // back on the board, paddling out (or, before the big one, turning to the shore)
        const turn = eo(prog(t, 11.4, 0.4)), f = turn > 0.5 ? -1 : 1, up = Math.min(1, (d - 0.75) / 0.4);
        const sp = t > L0 && t < L1 ? LS : 1, ph = u * 4.2;
        const ang = clamp(Math.atan2(surf(HX + 20, t) - surf(HX - 20, t), 40), -0.45, 0.45);
        board(HX, y0 - 6, ang, 230, false);
        const o = { x: HX - f * 20, f, hipY: y0 - 20 + 30 * (1 - up), lean: 1.42, neck: -0.75, lL: [-1.5, 0.05], lR: [-1.45, -0.05],
          aL: [(0.8 + 0.8 * Math.sin(ph)) - 1.42, 0.2], aR: [(0.8 + 0.8 * Math.sin(ph + Math.PI)) - 1.42, 0.2] };
        g.save(); g.translate(HX, y0); g.rotate(ang); g.translate(-HX, -y0); const P = fig(o); g.restore();
        return { head: P.head };
      };

      // ---------------- top: the OVERTHINKER waits on the sand for the perfect wave ----------------
      const MX = 250;
      const overthinker = (t) => {
        const night = eio(prog(t, 15.4, 1.6));
        sky(t, night); water(t); beach();
        // his board, stuck in the sand, dry
        g.save(); g.translate(150, SAND(150) - 100); g.rotate(-0.12); g.fillStyle = "#ece6d4"; g.beginPath(); g.ellipse(0, 0, 11, 120, 0, 0, 7); g.fill(); g.fillStyle = "#e05a3a"; g.fillRect(-2, -90, 4, 180); g.restore();
        const big = Math.sin(Math.PI * prog(t, 11.8, 2.2)), hug = eo(prog(t, 8.0, 1.0));
        const watchX = (() => { const u = tau(t); let best = 1250; for (let i = 0; i < NW; i++) { const c = crest(i, u); if (c > 420 && c < best) best = c; } const G = giant(t); if (G.A > 80) best = G.c; return best; })();
        const look = clamp((watchX - 700) / 900, -0.3, 0.5);
        const o = { x: MX, f: 1, hipY: SAND(MX) - 12, lean: -0.1 - 0.35 * big, neck: 0.15 - look * 0.5 + 0.35 * hug * (1 - big), lL: [1.25, -1.9], lR: [1.15, -1.8], aL: [lerp(0.4, 1.1, hug), lerp(0.4, 1.3, hug)], aR: [lerp(0.3, 1.0, hug), lerp(0.4, 1.4, hug)] };
        const P = fig(o);
        return { head: P.head };
      };

      // ---------------- one frame ----------------
      const scene = (t) => {
        T_ = t;
        let O, D;
        panel(TOPY, FLOOR_TOP, () => { O = overthinker(t); });
        panel(BOTY, FLOOR_BOT, () => { D = doer(t); });
        const la = 1 - prog(t, 19.6, 0.3), lb = la * (1 - eio(prog(t, 16.4, 0.4)));
        const n = wipeouts(t), lapse = t > L0 && t < L1;
        txt("WAVES WATCHED  " + (n + (t > 12.6 ? 1 : 0)), 40, TOPY + 44, 30, RED, { al: "left", ls: 3, a: lb });
        txt("WIPEOUTS  " + n, 40, BOTY + 44, 30, "#e4e6ea", { al: "left", ls: 3, a: lb });
        if (t > RIDE0 + 0.3) txt("RIDDEN  1", 40, BOTY + 88, 30, GOLD, { al: "left", ls: 3, a: lb * eo(prog(t, RIDE0 + 0.3, 0.3)), glow: 12 });
        if (lapse) { txt("TIME-LAPSE ▸▸", 1040, TOPY + 44, 18, GREY, { al: "right", ls: 3, a: 0.8 }); txt("TIME-LAPSE ▸▸", 1040, BOTY + 44, 18, GREY, { al: "right", ls: 3, a: 0.8 }); }
        g.save(); g.globalAlpha = la; g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(140, 1130, 800, 2); g.restore();
        txt("OVERTHINKER", MID, 1106, 22, "#d9dbe0", { ls: 6, a: la }); txt("DOER", MID, 1156, 22, "#d9dbe0", { ls: 6, a: la });
        if (t > 16.9 && t < 19.6) txt(tw("HE WAITED.", 16.9), MID, 400, 36, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        if (t > 17.7 && t < 19.6) txt(tw("HE PADDLED OUT.", 17.7), MID, 1240, 36, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        const lesson = (s, t0, y, col, size) => txt(s, MID, y, size || 30, col || "#ffffff", { a: eo(prog(t, t0, 0.4)), ls: 2, glow: col ? 12 : 0, box: "rgba(0,0,0,0.8)" });
        if (t > 19.8) { lesson("YOU CAN'T STOP THE WAVES,", 19.8, 1096, null, 30); lesson("BUT YOU CAN LEARN TO SURF.", 20.1, 1150, GOLD, 32); txt("— JON KABAT-ZINN", MID, 1200, 18, GREY, { ls: 4, a: eo(prog(t, 20.6, 0.4)) }); }
      };

      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        scene(t);
        drawLogo(g, 1, MID, 1000, 0.7, 0.5); // QUICK WHY watermark, centred
        txt("WHICH ONE ARE YOU?", MID, 300, 46, "#ffffff", { ls: 5 });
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
