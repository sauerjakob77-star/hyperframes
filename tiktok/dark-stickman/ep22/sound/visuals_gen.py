"""Dark Stickman 22 "The Rope" (one side-view scene over a gorge, three ropes in depth lanes), 24 s.
Three ropes over a gorge at night. TALENT tightrope-walks ("NO HANDS NEEDED."), loses balance, hangs one-handed
and drops (5.6 s). EGO swings hand over hand, says "WATCH THIS.", lets go one hand, jumps for the rope and misses (8 s).
OBSESSION tests the knot, clips a safety line, goes hand over hand; his grip slips (11.6 s) and the line catches him.
He reaches the far cliff as the sun comes up. Ends: "THEY HOPED IT WOULD HOLD. / HE MADE SURE IT WOULD."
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

      // ---------------- the gorge ----------------
      const G_BACK = 1060, G_FRONT = 1290, RX0 = -75, RX1 = 1410;
      const LANES = [{ g: 1110, s: 0.78 }, { g: 1180, s: 0.88 }, { g: 1255, s: 1 }]; // TALENT back, EGO middle, OBSESSION front
      for (const L of LANES) L.ay = L.g - 50 * L.s;
      const edgeL = (y) => lerp(0, 22, (y - G_BACK) / (G_FRONT - G_BACK)), edgeR = (y) => lerp(1345, 1325, (y - G_BACK) / (G_FRONT - G_BACK));
      const DAWN0 = 17.0;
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
      const world = (t) => {
        const d = sstep(prog(t, DAWN0, 3.5));
        if (t > DAWN0) { g.save(); const sx = 1650, sy = lerp(G_BACK + 60, G_BACK - 170, d); const rg = g.createRadialGradient(sx, sy, 10, sx, sy, 900); rg.addColorStop(0, "rgba(255,214,130," + 0.7 * d + ")"); rg.addColorStop(1, "rgba(255,180,90,0)"); g.fillStyle = rg; g.fillRect(sx - 900, sy - 900, 1800, 1800); g.fillStyle = "#ffe3a0"; g.shadowColor = "#ffcf70"; g.shadowBlur = 60; g.beginPath(); g.arc(sx, sy, 70, 0, 7); g.fill(); g.restore(); }
        // tree line on the far side
        g.save(); g.fillStyle = "#070a10"; g.beginPath(); g.moveTo(-2500, G_BACK + 2);
        for (let x = -2500; x <= 4500; x += 34) { const h = 60 + 90 * hash(Math.floor(x / 34) + 500); g.lineTo(x, G_BACK - h * 0.35); g.lineTo(x + 17, G_BACK - h); g.lineTo(x + 34, G_BACK - h * 0.35); }
        g.lineTo(4500, G_BACK + 2); g.closePath(); g.fill(); g.restore();
        // the gorge: a dark drop between the cliffs, fading into mist far below
        g.save();
        const gg = g.createLinearGradient(0, G_BACK, 0, G_BACK + 1300); gg.addColorStop(0, "#111826"); gg.addColorStop(0.35, "#070a11"); gg.addColorStop(1, "#010203");
        g.fillStyle = gg; g.fillRect(-100, G_BACK, 1900, 3000);
        // far gorge walls narrowing into the dark
        g.strokeStyle = "rgba(120,140,170,0.10)"; g.lineWidth = 2;
        for (let i = 0; i < 18; i++) { const y = G_BACK + 40 + 760 * hash(i + 40), side = i % 2, x = side ? 1330 - 120 * hash(i + 9) : 20 + 120 * hash(i + 9); g.beginPath(); g.moveTo(x, y); g.lineTo(x + (side ? -1 : 1) * (40 + 80 * hash(i)), y + 14); g.stroke(); }
        const mg = g.createLinearGradient(0, G_BACK + 650, 0, G_BACK + 1000); mg.addColorStop(0, "rgba(150,170,200,0)"); mg.addColorStop(1, "rgba(150,170,200,0.10)");
        g.fillStyle = mg; g.fillRect(-100, G_BACK + 650, 1900, 1200);
        g.restore();
        // the two cliffs: a rocky, snow-dusted top at the same depth as the ropes, and a rock face below
        const cliff = (side) => {
          const top = (k) => "rgb(" + Math.round(lerp(84, 196, d) * k) + "," + Math.round(lerp(94, 178, d) * k) + "," + Math.round(lerp(112, 160, d) * k) + ")";
          const far = side < 0 ? -2500 : 4500, e0 = side < 0 ? edgeL(G_BACK) : edgeR(G_BACK), e1 = side < 0 ? edgeL(G_FRONT) : edgeR(G_FRONT);
          g.save();
          const sg = g.createLinearGradient(0, G_BACK, 0, G_FRONT); sg.addColorStop(0, top(0.75)); sg.addColorStop(1, top(1));
          g.fillStyle = sg; g.beginPath(); g.moveTo(e0, G_BACK); g.lineTo(e1, G_FRONT); g.lineTo(far, G_FRONT); g.lineTo(far, G_BACK); g.closePath(); g.fill();
          g.strokeStyle = top(1.15); g.globalAlpha = 0.45; g.lineWidth = 1.5;
          for (let i = 0; i < 14; i++) { const y = G_BACK + 14 + (G_FRONT - G_BACK - 24) * hash(i + 300 + side), x = lerp(e0, e1, (y - G_BACK) / (G_FRONT - G_BACK)) - side * (40 + 700 * hash(i + 320)); g.beginPath(); g.moveTo(x, y); g.lineTo(x - side * (50 + 90 * hash(i + 5)), y + 3); g.stroke(); }
          g.globalAlpha = 1; g.strokeStyle = top(1.3); g.lineWidth = 6; g.lineCap = "round"; g.beginPath(); g.moveTo(e0, G_BACK + 2); g.lineTo(e1, G_FRONT - 2); g.stroke();
          // rock face, with the inner wall of the gorge visible as a darker sliver
          g.fillStyle = "#0d1015"; g.beginPath(); g.moveTo(e1, G_FRONT); g.lineTo(e1 + side * 8, G_FRONT + 1500); g.lineTo(far, G_FRONT + 1500); g.lineTo(far, G_FRONT); g.closePath(); g.fill();
                    g.fillStyle = top(0.8); g.fillRect(Math.min(e1, far), G_FRONT, Math.abs(far - e1), 8);
          g.restore();
        };
        cliff(-1); cliff(1);
        // posts the ropes are tied to
        for (const L of LANES) for (const x of [RX0, RX1]) {
          g.save(); g.fillStyle = "#2c2118"; g.strokeStyle = "#4a3828"; g.lineWidth = 2 * L.s;
          g.fillRect(x - 8 * L.s, L.g - 66 * L.s, 16 * L.s, 66 * L.s); g.strokeRect(x - 8 * L.s, L.g - 66 * L.s, 16 * L.s, 66 * L.s);
          g.restore();
        }
      };

      // ---------------- ropes ----------------
      // a rope sags a little on its own; a body on it pulls it down into a V
      const dipFor = (L, bx) => L.s * (25 + 60 * Math.sin(Math.PI * clamp((bx - RX0) / (RX1 - RX0), 0, 1)));
      const ropeY = (L, x, bx, D) => {
        const u = clamp((x - RX0) / (RX1 - RX0), 0, 1);
        let y = L.ay + 20 * L.s * Math.sin(Math.PI * u);
        if (bx != null && D) { const b = clamp(bx, RX0 + 1, RX1 - 1); y += x < b ? D * (x - RX0) / (b - RX0) : D * (RX1 - x) / (RX1 - b); }
        return y;
      };
      const drawRope = (L, bx, D) => {
        g.save(); g.lineCap = "round"; g.lineJoin = "round";
        const pts = []; for (let i = 0; i <= 80; i++) { const x = lerp(RX0, RX1, i / 80); pts.push([x, ropeY(L, x, bx, D)]); }
        if (bx != null && D) { pts.push([bx, ropeY(L, bx, bx, D)]); pts.sort((a, b) => a[0] - b[0]); }
        const path = () => { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); for (const p of pts) g.lineTo(p[0], p[1]); };
        g.strokeStyle = "#7d6646"; g.lineWidth = 6 * L.s; g.shadowColor = "rgba(255,220,160,0.25)"; g.shadowBlur = 6; path(); g.stroke();
        g.shadowBlur = 0; g.strokeStyle = "#b39568"; g.lineWidth = 2 * L.s; g.setLineDash([7 * L.s, 7 * L.s]); path(); g.stroke();
        g.restore();
      };
      // rope springing back after someone lets go
      const recoil = (D0, dt) => D0 * Math.exp(-3.2 * dt) * Math.cos(15 * dt);

      // ---------------- body helpers ----------------
      const RE = 0.93 * (LEN.ua + LEN.fa);
      // two-bone arm reaching for a point: returns [upper, lower] in fig()'s convention
      const ik = (sho, h, s, f, lean, bend) => {
        const r1 = LEN.ua * s, r2 = LEN.fa * s, vx = h[0] - sho[0], vy = h[1] - sho[1];
        const d = clamp(Math.hypot(vx, vy), 1, r1 + r2 - 0.5), phi = Math.atan2(f * vx, vy);
        const al = Math.acos(clamp((r1 * r1 + d * d - r2 * r2) / (2 * r1 * d), -1, 1)), A1 = phi + bend * al;
        const e = [sho[0] + f * Math.sin(A1) * r1, sho[1] + Math.cos(A1) * r1], A2 = Math.atan2(f * (h[0] - e[0]), h[1] - e[1]);
        return [A1 - lean, A2 - A1];
      };
      // hang from one or two points on the rope; the body sits as high as the hands allow
      const hang = (L, bx, hL, hR, o) => {
        o = o || {}; const s = L.s, f = 1, lean = o.lean || 0;
        const shoX = bx + f * Math.sin(lean) * LEN.to * s;
        let shoY = Infinity;
        for (const h of [hL, hR]) if (h && h.grip !== false) shoY = Math.min(shoY, h[1] + Math.sqrt(Math.max(0, (RE * s) ** 2 - (h[0] - shoX) ** 2)));
        if (o.shoY != null) shoY = o.shoY;
        const hipY = shoY + Math.cos(lean) * LEN.to * s, sho = [shoX, shoY];
        const P = { x: bx, f, s, lean, neck: o.neck || 0, hipY, lL: o.lL || [0.08, -0.12], lR: o.lR || [-0.1, -0.3] };
        P.aL = hL ? ik(sho, hL, s, f, lean, -1) : o.aL || [0.2, 0.2];
        P.aR = hR ? ik(sho, hR, s, f, lean, -1) : o.aR || [-0.1, 0.2];
        return P;
      };
      // hand over hand along the rope: a hand reaches (0-0.45), then the body pulls through (0.35-1)
      const hoh = (L, t, x0, t0, per, St, sty) => {
        const n = Math.max(0, (t - t0) / per), k = Math.floor(n), fr = n - k;
        const G = (j) => x0 + (j + 0.5) * St, bx = x0 + St * (k + fr - 0.07 * Math.sin(2 * Math.PI * fr)), D = dipFor(L, bx);
        const hm = eio(clamp(fr / 0.45, 0, 1)), mx = lerp(G(k - 1), G(k + 1), hm);
        const mv = [mx, ropeY(L, mx, bx, D) + 20 * L.s * Math.sin(Math.PI * hm)], st = [G(k), ropeY(L, G(k), bx, D)];
        const sw = Math.sin(2 * Math.PI * n - 1.2);
        const o = { lean: sty.lean * Math.sin(2 * Math.PI * n + 0.4), neck: sty.neck || 0, lL: [sty.leg * sw + 0.05, -0.15 - sty.knee * Math.max(0, sw)], lR: [sty.leg * sw * 0.7 - 0.12, -0.3 - sty.knee * Math.max(0, -sw)] };
        const P = k % 2 ? hang(L, bx, st, mv, o) : hang(L, bx, mv, st, o);
        return { P, bx, D };
      };
      const blend = (A, B, m, L) => Object.assign({}, B, { x: lerp(A.x, B.x, m), lean: lerp(A.lean || 0, B.lean || 0, m), neck: lerp(A.neck || 0, B.neck || 0, m), hipY: lerp(A.hipY != null ? A.hipY : L.g - 150 * L.s, B.hipY != null ? B.hipY : L.g - 150 * L.s, m), lL: mixA(A.lL, B.lL, m), lR: mixA(A.lR, B.lR, m), aL: mixA(A.aL, B.aL, m), aR: mixA(A.aR, B.aR, m) });

      // ---------------- TALENT: tightrope walk, wobble, one-hand hang, drop ----------------
      const TAL_F = 4.55, TAL_G = 4.8, TAL_S = 5.6;
      const talX = (t) => 100 + 150 * t + 8 * t * t;
      const talOn = (t) => {
        const L = LANES[0], x = talX(t), D = dipFor(L, x), ph = x * 0.055, c = Math.sin(ph);
        const wob = (0.05 + 0.4 * sstep(prog(t, 3.2, 1.3))) * Math.sin(t * 7.5) + 0.5 * sstep(prog(t, 4.25, 0.3)) * Math.sin(t * 19);
        const P = { x, f: 1, s: L.s, floor: ropeY(L, x, x, D), lean: 0.05 + wob * 0.7, neck: -0.1 - wob * 0.4, lL: [0.32 * c, -0.1 - 0.3 * Math.max(0, -c)], lR: [-0.32 * c, -0.1 - 0.3 * Math.max(0, c)], aL: [1.45 - wob * 1.8, 0.1 + wob], aR: [-1.5 - wob * 1.8, -0.1 + wob] };
        if (t > 4.3) { const m = sstep(prog(t, 4.3, 0.25)); P.lR = mixA(P.lR, [-0.7, -0.05], m); }
        return { P, bx: x, D };
      };
      const talP = (t) => {
        const L = LANES[0];
        if (t < TAL_F) return talOn(t);
        const xf = talX(TAL_F), gx = xf + 24, D0 = dipFor(L, xf);
        const hangAt = (tt) => {
          const sw = 0.35 * Math.exp(-(tt - TAL_G) * 1.6) * Math.sin((tt - TAL_G) * 6.5), D = D0 * (1.35 + 0.25 * Math.exp(-(tt - TAL_G) * 4) * Math.cos((tt - TAL_G) * 16));
          const grip = [gx, ropeY(L, gx, xf, D)];
          // the free hand claws for the rope twice and misses
          const r = (k) => Math.max(0, Math.sin(Math.PI * clamp((tt - k) / 0.32, 0, 1)));
          const reach = Math.max(r(4.95), r(5.3)), free = [gx + 46 * L.s, ropeY(L, gx + 46 * L.s, xf, D) + lerp(70, 14, reach) * L.s];
          free.grip = false;
          const P = hang(L, xf - 10 + 30 * Math.sin(sw), grip, free, { lean: -sw, neck: -0.35, lL: [0.5 * Math.sin(tt * 9), -0.6], lR: [-0.4 * Math.sin(tt * 9 + 1), -0.4] });
          return { P, bx: xf, D };
        };
        if (t < TAL_G) { const A = talOn(TAL_F), B = hangAt(TAL_G), m = sstep(prog(t, TAL_F, TAL_G - TAL_F)); return { P: blend(A.P, B.P, m, L), bx: xf, D: lerp(A.D, B.D, m) }; }
        if (t < TAL_S) return hangAt(t);
        const B = hangAt(TAL_S), dt = t - TAL_S, P = Object.assign({}, B.P);
        P.hipY += 1300 * dt * dt; P.x += 40 * dt; P.lean = B.P.lean + 1.8 * dt;
        P.aL = [2.6 + 0.6 * Math.sin(dt * 14), 0.3]; P.aR = [2.2 + 0.6 * Math.sin(dt * 12 + 1), -0.2]; P.lL = [0.6 * Math.sin(dt * 11), -0.5]; P.lR = [-0.5, -0.9];
        P.a = 1 - prog(t, TAL_S + 0.45, 0.45);
        return { P, bx: xf, D: recoil(B.D, dt) };
      };

      // ---------------- EGO: big swinging hand over hand, one arm, jump, miss ----------------
      const EGO_STOP = 6.0, EGO_ONE = 6.6, EGO_SW = 7.25, EGO_J = 8.0;
      const EGO_STY = { lean: 0.16, leg: 0.55, knee: 0.5, neck: -0.15 };
      const egoP = (t) => {
        const L = LANES[1], s = L.s;
        if (t < EGO_STOP) return hoh(L, t, 140, 0, 0.5, 55, EGO_STY);
        const A = hoh(L, EGO_STOP, 140, 0, 0.5, 55, EGO_STY), bx = A.bx, D = A.D, gl = [bx - 28, ropeY(L, bx - 28, bx, D)];
        // one-handed pendulum under the left hand
        const pend = (th, armR) => {
          const shoX = gl[0] + Math.sin(th) * RE * s, shoY = gl[1] + Math.cos(th) * RE * s, x = shoX + Math.sin(th) * LEN.to * s;
          return hang(L, x, gl, null, { lean: -th, shoY, neck: -0.2, aR: armR, lL: [-th * 0.5 + 0.15, -0.2 - 0.3 * Math.max(0, th)], lR: [-th * 0.5 - 0.1, -0.35] });
        };
        if (t < EGO_ONE) { const two = hang(L, bx, gl, [bx + 28, ropeY(L, bx + 28, bx, D)], { neck: -0.2, lL: [0.1, -0.1], lR: [-0.1, -0.3] }); return { P: two, bx, D }; }
        if (t < EGO_SW) {
          const th0 = 0.12 * Math.sin((t - EGO_ONE) * 5), P = pend(th0, [1.7 + 0.3 * Math.sin(t * 13), -2.1]);
          const two = hang(L, bx, gl, [bx + 28, ropeY(L, bx + 28, bx, D)], { neck: -0.2 });
          return { P: blend(two, P, sstep(prog(t, EGO_ONE, 0.25)), L), bx, D: D * 1.05 };
        }
        const ampAt = (tt) => lerp(0.15, 0.62, prog(tt, EGO_SW, EGO_J - EGO_SW)), thAt = (tt) => ampAt(tt) * Math.sin((tt - EGO_SW) * 2 * Math.PI / 0.75 * 1.0 + 0.0);
        if (t < EGO_J) { const th = thAt(t); return { P: pend(th, [2.2 + 0.4 * th, 0.3]), bx, D: D * (1.1 + 0.3 * Math.abs(th)) }; }
        // lets go at the forward swing and flies for the rope: it has already sprung up out of reach
        const th = thAt(EGO_J), B = pend(th, [2.2, 0.3]), dt = t - EGO_J, P = Object.assign({}, B);
        P.x = B.x + 330 * dt; P.hipY = B.hipY - 240 * dt + 1500 * dt * dt; P.lean = lerp(B.lean, 0.25, sstep(dt / 0.3)) + (dt > 0.35 ? 1.4 * (dt - 0.35) : 0);
        P.aL = [2.35, 0.15]; P.aR = [2.15, 0.25];
        if (dt > 0.3) { const k = dt - 0.3; P.aL = [2.6 + 0.6 * Math.sin(k * 14), 0.3]; P.aR = [2.0 + 0.6 * Math.sin(k * 12), -0.3]; P.lL = [0.6 * Math.sin(k * 11), -0.5]; P.lR = [-0.5, -0.9]; P.hipY += 900 * k * k; }
        P.a = 1 - prog(t, EGO_J + 0.75, 0.45);
        return { P, bx, D: recoil(D * 1.3, dt) - 26 * s * Math.exp(-dt * 3) * Math.sin(Math.min(dt * 9, Math.PI)) };
      };

      // ---------------- OBSESSION: tests the knot, clips in, slow hand over hand, slips, the line holds ----------------
      const OBS_K = -40, HANG0 = 3.6, OBS_X0 = 30, PER = 0.62, OST = 62, SLIP = 11.6, CATCH = 11.87, REGRAB = 12.45, RESUME = 13.4, ARRIVE = 17.5, TETHER = 300;
      const OBS_STY = { lean: 0.04, leg: 0.12, knee: 0.2, neck: 0.25 };
      const seg1 = (t) => hoh(LANES[2], t, OBS_X0, HANG0, PER, OST, OBS_STY);
      const XS = seg1(SLIP).bx;
      const seg2 = (t) => hoh(LANES[2], t, XS, RESUME, PER, OST, OBS_STY);
      const XA = seg2(ARRIVE).bx;
      const obsLinX = (t) => t < HANG0 ? OBS_K : t < SLIP ? seg1(t).bx : t < RESUME ? XS : t < ARRIVE ? seg2(t).bx : lerp(XA, 1490, prog(t, ARRIVE, 2.7));
      const obsP = (t) => {
        const L = LANES[2], s = L.s, base = { f: 1, s, floor: L.g };
        const knP = (lean, hands, neck) => { const P = Object.assign({ x: OBS_K, lean, neck: neck || 0.3, lL: [1.45, -1.45], lR: [0.05, -1.5], hipY: L.g - 81 }, base); const sho = [P.x + Math.sin(lean) * LEN.to, P.hipY - Math.cos(lean) * LEN.to]; P.aL = ik(sho, hands[0], s, 1, lean, 1); P.aR = ik(sho, hands[1], s, 1, lean, 1); return P; };
        if (t < 3.0) {
          // three hard tugs on the rope, then the safety line goes on
          const tug = (k) => Math.max(0, Math.sin(Math.PI * clamp((t - k) / 0.45, 0, 1)));
          const pull = Math.max(tug(0.35), tug(1.0), tug(1.65)), D = -22 * pull;
          const hx = [OBS_K + 75 - 30 * pull, OBS_K + 105 - 30 * pull];
          let hands = [[hx[0], ropeY(L, hx[0], null, 0) + 0], [hx[1], ropeY(L, hx[1], null, 0)]];
          const clip = Math.max(0, Math.sin(Math.PI * clamp((t - 2.15) / 0.7, 0, 1)));
          if (t > 2.15) hands = [mixA(hands[0], [OBS_K + 20, L.g - 95], clip), mixA(hands[1], [OBS_K + 60, ropeY(L, OBS_K + 60, null, 0)], clip)];
          return { P: knP(0.55 - 0.3 * pull, hands, 0.3 + 0.2 * clip), bx: OBS_K + 90, D: D, tether: t > 2.55 ? "on" : null };
        }
        if (t < HANG0) { const A = knP(0.55, [[OBS_K + 75, ropeY(L, OBS_K + 75, null, 0)], [OBS_K + 105, ropeY(L, OBS_K + 105, null, 0)]]), B = seg1(HANG0), m = sstep(prog(t, 3.0, HANG0 - 3.0)); return { P: blend(A, B.P, m, L), bx: lerp(OBS_K + 90, B.bx, m), D: B.D * m, tether: "on" }; }
        if (t < SLIP) return Object.assign(seg1(t), { tether: "on" });
        if (t < RESUME) {
          const A = seg1(SLIP), D = A.D, bx = XS, ry = ropeY(L, bx, bx, D * 1.4);
          // drop until the line goes tight, bounce, then hang folded at the hip
          const dropTo = ry + TETHER, y0 = A.P.hipY;
          let hipY, lean, aL, aR;
          if (t < CATCH) { const m = (t - SLIP) / (CATCH - SLIP); hipY = lerp(y0, dropTo, m * m); lean = 0.1 * m; aL = [2.9, 0.1]; aR = [2.7, 0.2]; }
          else { const dt = t - CATCH; hipY = dropTo - 26 * Math.exp(-dt * 6) * Math.abs(Math.cos(dt * 14)); lean = 0.12 + 0.15 * Math.exp(-dt * 3) * Math.sin(dt * 9); aL = [2.75 + 0.35 * Math.sin(dt * 11) * Math.exp(-dt), 0.15]; aR = [2.6 + 0.35 * Math.sin(dt * 9 + 1) * Math.exp(-dt), 0.2]; }
          let P = Object.assign({ x: bx - 4, lean, neck: -0.45, hipY, lL: [0.3 + 0.2 * Math.sin(t * 7), -0.4], lR: [-0.15, -0.25], aL, aR }, base);
          if (t > REGRAB) { const B = seg2(RESUME), m = sstep(prog(t, REGRAB, RESUME - REGRAB)); P = blend(P, B.P, m, L); }
          const Dn = t < CATCH ? D * 0.7 : D * (1.5 + 0.35 * Math.exp(-(t - CATCH) * 4) * Math.cos((t - CATCH) * 18));
          return { P, bx, D: Dn, tether: t < CATCH ? "slack" : "taut" };
        }
        if (t < ARRIVE) return Object.assign(seg2(t), { tether: "on" });
        // over the edge: hands on the cliff, pull up, all fours, kneel, stand, walk on, look back
        const ex = edgeR(L.g), A = seg2(ARRIVE);
        const up = (() => { const x = ex - 30, sho = [x + Math.sin(0.35) * LEN.to, L.g + 20 - Math.cos(0.35) * LEN.to]; const P = Object.assign({ x, lean: 0.35, neck: 0.2, hipY: L.g + 20, lL: [0.3, -0.6], lR: [-0.1, -0.3] }, base); P.aL = ik(sho, [ex + 30, L.g], s, 1, 0.35, 1); P.aR = ik(sho, [ex + 55, L.g], s, 1, 0.35, 1); return P; })();
        const fours = Object.assign({ x: ex + 70, lean: 1.3, neck: -0.5, hipY: L.g - 72, lL: [0.05, -1.57], lR: [-0.05, -1.57], aL: [-1.25, 0.05], aR: [-1.35, 0.05] }, base);
        const kn = Object.assign({ x: ex + 80, lean: 0.55, neck: 0, lL: [1.45, -1.45], lR: [0.05, -1.5], aL: [-0.05, 0.15], aR: [0.3, 1.2], hipY: L.g - 81 }, base);
        const st = Object.assign({ x: ex + 80, lean: 0.05, neck: -0.1, lL: [0.1, -0.04], lR: [-0.1, -0.04], aL: [0.2, 0.25], aR: [-0.1, 0.25], hipY: L.g - 152 }, base);
        const rel = { bx: A.bx, D: recoil(A.D, t - 17.9) };
        if (t < 17.9) return { P: blend(A.P, up, sstep(prog(t, ARRIVE, 0.4)), L), bx: A.bx, D: A.D * (1 - prog(t, ARRIVE, 0.4)) };
        if (t < 18.4) return Object.assign({ P: blend(up, fours, sstep(prog(t, 17.9, 0.5)), L) }, rel);
        if (t < 18.9) return Object.assign({ P: blend(fours, kn, sstep(prog(t, 18.4, 0.5)), L) }, rel);
        if (t < 19.4) return Object.assign({ P: blend(kn, st, sstep(prog(t, 18.9, 0.5)), L) }, rel);
        const x = lerp(ex + 80, 1490, prog(t, 19.4, 0.8)), moving = t < 20.2;
        return Object.assign({ P: Object.assign({ x, f: t > 20.6 ? -1 : 1, lean: 0.04 + 0.03 * Math.sin(t * 2), neck: t > 20.6 ? 0.25 : 0 }, walk(x * 0.045, moving ? 0.8 : 0), base) }, rel);
      };

      // ---------------- speech bubbles (screen space) ----------------
      const SAYS = [["tal", 1.4, 2.8, "NO HANDS NEEDED."], ["ego", 6.3, 7.4, "WATCH THIS."]];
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
        let cx = lerp(400, 560, sstep(prog(t, 0, TAL_S))), z = 0.85;
        const fo = clamp(obsLinX(Math.max(t, 8.6)) + 70, 0, 1400), m = sstep(prog(t, 8.6, 2.6));
        cx = lerp(cx, fo, m); z = lerp(z, 1.0, m);
        const m2 = sstep(prog(t, 17.6, 2.8)); cx = lerp(cx, 1180, m2); z = lerp(z, 0.82, m2);
        let sh = 0; for (const [b, k] of [[TAL_F, 5], [EGO_J, 4], [CATCH, 12]]) if (t >= b) sh = Math.max(sh, k * Math.exp(-(t - b) * 7));
        const dy = 130 * sstep(prog(t, 11.5, 0.5)) * (1 - sstep(prog(t, 13.2, 0.8)));
        return [cx + sh * Math.sin(t * 97), 1180 + dy + sh * Math.cos(t * 83), z];
      };

      // ---------------- one frame ----------------
      const scene = (t) => {
        T_ = t;
        const [cx, cy, z] = camAt(t);
        sky(t);
        g.save(); g.translate(540, 1300); g.scale(z, z); g.translate(-cx, -cy);
        const S2 = (p) => [(p[0] - cx) * z + 540, (p[1] - cy) * z + 1300];
        world(t);
        const T = talP(t), E = egoP(t), O = obsP(t);
        drawRope(LANES[0], T.bx, T.D);
        const Ft = fig(Object.assign({ col: "#e7e9ee", glowCol: "rgba(255,255,255,0.4)" }, T.P));
        drawRope(LANES[1], E.bx, E.D);
        const Fe = fig(Object.assign({ col: "#e7e9ee", glowCol: "rgba(255,255,255,0.4)" }, E.P));
        drawRope(LANES[2], O.bx, O.D);
        const Fo = fig(Object.assign({ col: "#ffffff", glowCol: "rgba(255,201,74,0.7)" }, O.P));
        // the safety line: hip to a ring that rides the rope
        if (O.tether) {
          const L = LANES[2], a = 1 - prog(t, 17.6, 0.3);
          if (a > 0) {
            const hp = Fo.hip, rx = hp[0] + 6, ry = ropeY(L, rx, O.bx, O.D) + 6 * L.s;
            g.save(); g.globalAlpha = a; g.strokeStyle = "#e09a2c"; g.lineWidth = 4; g.lineCap = "round"; g.shadowColor = "rgba(255,180,60,0.6)"; g.shadowBlur = 8;
            g.beginPath(); g.moveTo(hp[0], hp[1]);
            if (O.tether === "taut") g.lineTo(rx, ry);
            else { const slack = O.tether === "slack" ? 0.3 : 1, my = Math.max(hp[1], ry) + 70 * slack; g.quadraticCurveTo(lerp(hp[0], rx, 0.5) - 30, my, rx, ry); }
            g.stroke(); g.shadowBlur = 0; g.strokeStyle = "#d8dce4"; g.lineWidth = 3; g.beginPath(); g.arc(rx, ry, 7, 0, 7); g.stroke(); g.restore();
          }
        }
        g.restore();
        // who is who: name tags under the feet for the first seconds
        const ia = sstep(prog(t, 0.15, 0.3)) * (1 - prog(t, 3.3, 0.4));
        if (ia > 0) for (const [F, nm, col] of [[Ft, "TALENT", "#ffffff"], [Fe, "EGO", "#ffffff"], [Fo, "OBSESSION", GOLD]]) {
          const q = S2([F.hip[0], Math.max(F.fL[1], F.hip[1]) + 34]); txt(nm, clamp(q[0], 24 + nm.length * 9, 1056 - nm.length * 9), q[1], 24, col, { ls: 3, a: ia, box: "rgba(0,0,0,0.7)", glow: col === GOLD ? 10 : 0 });
        }
        const who = { tal: Ft, ego: Fe };
        for (const [k, t0, t1, s] of SAYS) if (t >= t0 && t < t1) { const h = S2(who[k].head); bubble(s, h[0], h[1] - 30 * z, t - t0, t1 - t0); }
        // words
        const ta = 1 - prog(t, 3.4, 0.4);
        if (ta > 0) txt(tw("ONE ROPE.", 0.0), MID, 330, 48, "#ffffff", { ls: 5, a: ta });
        if (t > 0.6 && ta > 0) txt(tw("NO SECOND TRY.", 0.6), MID, 400, 40, GOLD, { ls: 5, a: ta, glow: 12 });
        if (t > 19.6) txt(tw("THEY HOPED IT WOULD HOLD.", 19.6), MID, 330, 40, "#ffffff", { ls: 3, box: "rgba(0,0,0,0.75)" });
        if (t > 20.7) txt(tw("HE MADE SURE IT WOULD.", 20.7), MID, 404, 46, GOLD, { ls: 3, glow: 14, box: "rgba(0,0,0,0.78)" });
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
