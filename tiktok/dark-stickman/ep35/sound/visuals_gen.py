"""Dark Stickman 35 "Rent vs Own", 24 s.
Two homes side by side: RENTS and OWNS (gold). Every pay day both take a coin from the screen. The renter drops his
into a basket that the LANDLORD (grey, top hat) pulls up onto his growing coin tower; the owner drops his into the
BANK slot and one more pane of his house lights up (YOURS: n%). A storm: both roofs leak; the owner pays his own fix,
the landlord patches the rental and raises the rent (+10%). The rental is SOLD; the renter moves into a smaller place
with his boxes ("NOT AGAIN..."). Year 25: the owner's roof turns gold (PAID OFF) and he sits down; the renter is still
paying. "ONE PAYS RENT. / ONE PAYS HIMSELF." -> "RENT PAYS FOR SOMEONE'S HOUSE. / A MORTGAGE PAYS FOR YOURS."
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
      const at = (t, t0, d) => clamp((t - t0) / (d || 0.3), 0, 1);

      // ---------------- the street ----------------
      const DY = 170, FL = 1440, SC = 0.85, LEGH = (LEN.th + LEN.sh) * SC + 9 * SC, HIP = FL - LEGH;
      const WT = 1120;                                       // wall top
      const RH = { x0: 215, x1: 505 }, OH = { x0: 600, x1: 930 };
      const TX = 108, COIN = 9;                              // landlord's coin tower
      const BANK = [560, 1235];                              // the mortgage slot
      // pay days (both pay at the same time) and the story beats
      const PAY = [1.0, 2.6, 4.2, 5.8, 10.6, 12.2, 16.6, 18.0, 19.4, 21.2, 22.6];
      const STORM0 = 6.6, STORM1 = 10.2, HOLE = 7.3, FIX_O = 8.5, FIX_R = 9.5, RAISE = 10.6;
      const SOLD = 13.2, MOVE0 = 14.3, MOVE1 = 15.6, PAIDOFF = 20.2, SIT = 20.7;
      const OWNPAYS = PAY.filter((p) => p < PAIDOFF);         // owner stops paying once it is his
      const tilesLit = (t) => { let n = 0; OWNPAYS.forEach((p, i) => { if (t >= p + 0.35) n = Math.round(12 * (i + 1) / OWNPAYS.length); }); return n; };
      const towerN = (t) => { let n = 26; PAY.forEach((p) => { if (t >= p + 1.15) n += p >= RAISE ? 4 : 3; }); if (t >= FIX_R + 0.1) n += 0; return n; };
      const lastPay = (t) => { let k = -1; PAY.forEach((p, i) => { if (t >= p - 0.6) k = i; }); return k; };
      const mScale = (t) => 1 - 0.22 * eio(at(t, MOVE0, MOVE1 - MOVE0));   // the renter's next, smaller place
      const rX = (x) => RH.x0 + (x - RH.x0) * 1;                              // (house anchor)

      const house = (H, t, own, k) => {
        // k = scale around the bottom-left of the house
        const x0 = H.x0, w = (H.x1 - H.x0) * k, x1 = x0 + w, wt = FL - (FL - WT) * k, cx = (x0 + x1) / 2, rf = 110 * k;
        g.save();
        // light inside
        const lit = own ? tilesLit(t) : 0, glow = own ? lit / 12 : 0;
        if (own && glow > 0) { const r = g.createRadialGradient(cx, FL - 140, 20, cx, FL - 140, 420); r.addColorStop(0, "rgba(255,214,140," + 0.22 * glow + ")"); r.addColorStop(1, "rgba(255,214,140,0)"); g.fillStyle = r; g.fillRect(cx - 450, FL - 600, 900, 620); }
        g.fillStyle = "#121317"; g.fillRect(x0, wt, w, FL - wt);
        // wall panes, 4 x 3; the owner's light up one by one as he pays
        const cw = w / 4, ch = (FL - wt) / 3;
        for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) {
          const idx = (2 - r) * 4 + c, on = own && idx < lit;
          const born = own ? OWNPAYS[Math.max(0, Math.ceil((idx + 1) * OWNPAYS.length / 12) - 1)] + 0.35 : 0, fl = own && on ? 1 - at(t, born, 0.5) : 0;
          g.fillStyle = on ? "rgba(255,232,186," + (0.82 + 0.18 * fl) + ")" : "rgba(255,255,255,0.035)";
          if (on && fl > 0) { g.shadowColor = GOLD; g.shadowBlur = 30 * fl; }
          g.fillRect(x0 + c * cw + 4, wt + r * ch + 4, cw - 8, ch - 8); g.shadowBlur = 0;
        }
        // monitor and armchair
        g.fillStyle = "#2a2d34"; g.fillRect(x1 - 92 * k, wt + 40 * k, 70 * k, 46 * k); g.strokeStyle = "#7fb0ff"; g.lineWidth = 3; g.beginPath(); g.moveTo(x1 - 86 * k, wt + 78 * k); g.lineTo(x1 - 66 * k, wt + 62 * k); g.lineTo(x1 - 52 * k, wt + 70 * k); g.lineTo(x1 - 30 * k, wt + 50 * k); g.stroke();
        g.fillStyle = "#7c2430"; g.beginPath(); g.roundRect(x1 - 110 * k, FL - 62 * k, 80 * k, 62 * k, 8 * k); g.fill(); g.fillRect(x1 - 118 * k, FL - 92 * k, 14 * k, 92 * k);
        // frame
        g.strokeStyle = own ? "rgba(255,240,210,0.9)" : "rgba(220,222,228,0.75)"; g.lineWidth = 6; g.strokeRect(x0, wt, w, FL - wt);
        // roof (the owner's turns gold when it is paid off)
        const po = own ? at(t, PAIDOFF, 0.6) : 0;
        g.beginPath(); g.moveTo(x0 - 24 * k, wt + 4); g.lineTo(cx, wt - rf); g.lineTo(x1 + 24 * k, wt + 4); g.closePath();
        g.fillStyle = lerpC([30, 31, 36], [255, 190, 70], po); if (po > 0) { g.shadowColor = GOLD; g.shadowBlur = 40 * po; } g.fill(); g.shadowBlur = 0;
        g.strokeStyle = own ? "rgba(255,240,210,0.9)" : "rgba(220,222,228,0.75)"; g.lineWidth = 6; g.stroke();
        g.restore();
        return { x0, x1, wt, cx, rf, k };
      };
      const patch = (x, y, a, rot) => { if (a <= 0) return; g.save(); g.globalAlpha = a; g.translate(x, y); g.rotate(rot); g.fillStyle = "#8a6a3a"; g.fillRect(-26, -10, 52, 20); g.strokeStyle = "#c9a26a"; g.lineWidth = 2; g.strokeRect(-26, -10, 52, 20); g.restore(); };
      const coin = (x, y, r, a) => { if (a <= 0) return; g.save(); g.globalAlpha = a; g.fillStyle = GOLD; g.shadowColor = GOLD; g.shadowBlur = 14; g.beginPath(); g.arc(x, y, r || 11, 0, 7); g.fill(); g.shadowBlur = 0; g.strokeStyle = "#9a6c12"; g.lineWidth = 2; g.beginPath(); g.arc(x, y, (r || 11) * 0.62, 0, 7); g.stroke(); g.restore(); };
      const tower = (n) => {
        g.save();
        for (let i = 0; i < n; i++) { const y = FL - 6 - i * COIN, dx = Math.sin(i * 1.7) * 2.2; g.fillStyle = i % 2 ? "#e0a93a" : "#f2bf4e"; g.beginPath(); g.ellipse(TX + dx, y, 34, 7, 0, 0, 7); g.fill(); g.strokeStyle = "#8a5f10"; g.lineWidth = 1.5; g.stroke(); }
        g.restore(); return FL - 6 - (n - 1) * COIN - 6;
      };
      const box = (x, y, w, h) => { g.save(); g.fillStyle = "#b98a52"; g.fillRect(x, y - h, w, h); g.strokeStyle = "#6e4f2a"; g.lineWidth = 3; g.strokeRect(x, y - h, w, h); g.beginPath(); g.moveTo(x + w / 2, y - h); g.lineTo(x + w / 2, y - h + 14); g.stroke(); g.restore(); };
      const clouds = (a, t) => {
        if (a <= 0) return; g.save(); g.globalAlpha = a;
        for (let i = 0; i < 9; i++) { const x = -60 + i * 150 + 30 * Math.sin(t * 0.6 + i), y = 830 + 40 * Math.sin(i * 2.1) - 140 * (1 - a), r = 90 + 30 * hash(i); g.fillStyle = i % 2 ? "#2b2e35" : "#34373f"; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); }
        g.strokeStyle = "rgba(170,190,220,0.45)"; g.lineWidth = 2;
        for (let i = 0; i < 70; i++) { const x = (hash(i) * 1100 + t * 60) % 1100, y = 880 + ((hash(i + 50) * 600 + t * 900) % 600); g.beginPath(); g.moveTo(x, y); g.lineTo(x - 6, y + 26); g.stroke(); }
        g.restore();
      };

      // ---------------- the figures ----------------
      const stand = (x) => ({ x, hipY: HIP, f: -1, s: SC, lean: 0.03, neck: 0, lL: [-0.06, -0.04], lR: [0.08, -0.05], aL: [0.15, 0.25], aR: [-0.1, 0.25] });
      const payTarget = (own) => own ? [BANK[0] + 12, BANK[1] - 6] : [RH.x0 - 20, 1250];
      const payPose = (x, t, own) => {
        const P = stand(x); const k = lastPay(t);
        if (k < 0 || (own && PAY[k] >= PAIDOFF)) return P;
        const p = PAY[k], u = t - p, reach = Math.max(0, Math.min(sstep((u + 0.25) / 0.25), 1 - sstep((u - 0.35) / 0.25)));
        const grab = Math.max(0, Math.min(sstep((u + 0.6) / 0.2), 1 - sstep((u + 0.25) / 0.2)));
        const tgt = payTarget(own), Q = Object.assign({}, P, { lean: 0.1 });
        Q.aR = armTo(Q, tgt, 1);
        const G = Object.assign({}, P); G.aR = armTo(G, [x + 30, 1220], 1);
        return mixP(mixP(P, G, grab), Q, reach);
      };
      const coinPath = (t, own, H) => {
        // salary: coin from the monitor into the hand, then to the basket / bank
        const k = lastPay(t); if (k < 0 || (own && PAY[k] >= PAIDOFF)) return null;
        const p = PAY[k], u = t - p, mon = [H.x1 - 57 * H.k, H.wt + 63 * H.k], hand = [(own ? 660 : 290) + 30, 1220], tgt = payTarget(own);
        if (u < -0.6 || u > 0.35) return null;
        if (u < -0.25) { const v = eio((u + 0.6) / 0.35); return [lerp(mon[0], hand[0], v), lerp(mon[1], hand[1], v) - 50 * Math.sin(Math.PI * v)]; }
        if (u < 0.05) return hand;
        const v = eio((u - 0.05) / 0.3); return [lerp(hand[0], tgt[0], v), lerp(hand[1], tgt[1], v)];
      };

      // ---------------- the film ----------------
      const scene = (t) => {
        g.fillStyle = "#050506"; g.fillRect(0, 0, 1080, 1920);
        const bg = g.createRadialGradient(560, 1250, 80, 560, 1250, 900); bg.addColorStop(0, "rgba(70,62,50,0.5)"); bg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
        g.save(); g.translate(0, DY);
        const storm = at(t, STORM0, 0.8) * (1 - at(t, STORM1, 0.8));
        // floor
        const fl = g.createLinearGradient(0, FL, 0, 1920); fl.addColorStop(0, "#17181c"); fl.addColorStop(1, "#050506"); g.fillStyle = fl; g.fillRect(0, FL, 1080, 480);
        g.fillStyle = "rgba(255,255,255,0.25)"; g.fillRect(0, FL, 1080, 3);
        // landlord's tower, landlord, rope and basket
        const top = tower(towerN(t));
        const LL = { x: TX + 4, hipY: top - 12, f: 1, s: 0.75, lean: 0.12, neck: 0.1, lL: [1.55, -1.5], lR: [1.45, -1.55], aL: [0.6, 0.6], aR: [0.9, 0.2] };
        // basket: hangs at the renter's window, goes up after each payment
        const k = lastPay(t); let bu = 0;
        if (k >= 0) { const u = t - PAY[k]; bu = Math.max(0, Math.min(sstep((u - 0.35) / 0.6), 1 - sstep((u - 1.25) / 0.5))); }
        const bLow = [RH.x0 - 20, 1262], bHigh = [TX + 52, top - 34], bp = [lerp(bLow[0], bHigh[0], eio(bu)), lerp(bLow[1], bHigh[1], eio(bu))];
        LL.aR = armTo(LL, [TX + 44, top - 60 + 18 * Math.sin(bu * Math.PI)], 1); LL.aL = armTo(LL, [TX + 40, top - 40], 1);
        const L = fig(Object.assign({ col: "#8d8f94", glowCol: "rgba(150,150,160,0.25)" }, LL));
        // top hat
        g.save(); g.fillStyle = "#111215"; g.fillRect(L.head[0] - 22, L.head[1] - 26 * 0.75 - 8, 44, 6); g.fillRect(L.head[0] - 14, L.head[1] - 26 * 0.75 - 40, 28, 34); g.fillStyle = RED; g.fillRect(L.head[0] - 14, L.head[1] - 26 * 0.75 - 14, 28, 6); g.restore();
        g.save(); g.strokeStyle = "rgba(220,200,160,0.7)"; g.lineWidth = 2.5; g.beginPath(); g.moveTo(L.hR[0], L.hR[1]); g.lineTo(bp[0], bp[1] - 22); g.stroke(); g.restore();
        g.save(); g.fillStyle = "#6b6e76"; g.beginPath(); g.moveTo(bp[0] - 22, bp[1] - 22); g.lineTo(bp[0] + 22, bp[1] - 22); g.lineTo(bp[0] + 16, bp[1]); g.lineTo(bp[0] - 16, bp[1]); g.closePath(); g.fill(); g.restore();
        if (bu > 0.02 && bu < 0.98) coin(bp[0], bp[1] - 26, 10, 1);
        // the two homes
        const rk = mScale(t), Rh = house(RH, t, false, rk), Oh = house(OH, t, true, 1);
        // bank box on its post
        g.save(); g.fillStyle = "#2a2c31"; g.fillRect(BANK[0] - 4, BANK[1], 8, FL - BANK[1]); g.fillStyle = "#1c1d22"; g.strokeStyle = "rgba(255,240,210,0.85)"; g.lineWidth = 3; g.beginPath(); g.roundRect(BANK[0] - 36, BANK[1] - 30, 72, 50, 6); g.fill(); g.stroke(); g.restore();
        txt("BANK", BANK[0], BANK[1] - 10, 14, "#e8e2d4", { ls: 2 }); g.save(); g.fillStyle = "#000"; g.fillRect(BANK[0] - 16, BANK[1] + 6, 32, 4); g.restore();
        // the people
        const rx = 290 * 1 - (290 - RH.x0) * (1 - rk) , ox = 660, seat = at(t, SIT, 0.6);
        let RP = payPose(rx, t, false);
        let OP = payPose(ox, t, true);
        if (t > SIT - 0.1) { const sitP = { x: OH.x1 - 70, hipY: FL - 70, f: -1, s: SC, lean: -0.25, neck: -0.05, lL: sitLegs.lL, lR: sitLegs.lR, aL: [0.4, 1.9], aR: [2.4, 1.6] }; OP = mixP(Object.assign({}, OP, { x: ox }), sitP, eio(seat)); }
        const walk = at(t, MOVE0, MOVE1 - MOVE0);
        if (walk > 0 && walk < 1) Object.assign(RP, { lean: 0.08 });
        RP.s = SC * rk; RP.hipY = FL - LEGH * rk;
        const R = fig(Object.assign({ col: "#eef0f4", glowCol: "rgba(255,255,255,0.45)" }, RP));
        const O = fig(Object.assign({ col: "#ffffff", glowCol: "rgba(255,201,74,0.85)" }, OP));
        // coins on their way
        const cr = coinPath(t, false, Rh), co = coinPath(t, true, Oh);
        if (cr) coin(cr[0], cr[1], 11, 1); if (co) coin(co[0], co[1], 11, 1);
        // storm: leaks, then patches (the owner pays his own fix, the landlord fixes the rental - and raises the rent)
        clouds(storm, t);
        const lk = at(t, HOLE, 0.2) * (1 - at(t, FIX_O, 0.2)), lr = at(t, HOLE + 0.3, 0.2) * (1 - at(t, FIX_R, 0.2));
        for (const [x, a] of [[OH.x0 + 120, lk], [RH.x0 + 90, lr]]) if (a > 0) for (let d = 0; d < 3; d++) { const yy = WT + ((t * 300 + d * 70) % 210); g.save(); g.globalAlpha = a; g.fillStyle = "#9fc3ff"; g.beginPath(); g.ellipse(x, yy, 4, 8, 0, 0, 7); g.fill(); g.restore(); }
        if (t > FIX_O - 0.45 && t < FIX_O + 0.1) { const v = eio(at(t, FIX_O - 0.45, 0.45)); coin(lerp(ox + 30, OH.x0 + 120, v), lerp(1220, WT - 40, v) - 60 * Math.sin(Math.PI * v), 11, 1); }
        patch(Oh.cx - 70, WT - 38, at(t, FIX_O, 0.2), -0.5);
        patch(Rh.x0 + (Rh.cx - Rh.x0) * 0.6, Rh.wt - Rh.rf * 0.55, at(t, FIX_R, 0.2) * 1, -0.6);
        // sold: sign, boxes, a smaller place
        const sa = at(t, SOLD, 0.25);
        if (sa > 0) { g.save(); g.translate(Rh.cx, Rh.wt + 40 * rk); g.rotate(0.12 * Math.sin((t - SOLD) * 6) * Math.exp(-(t - SOLD) * 1.5)); g.globalAlpha = sa; g.strokeStyle = "#cfd2d8"; g.lineWidth = 2; g.beginPath(); g.moveTo(-30, -24); g.lineTo(0, -44); g.lineTo(30, -24); g.stroke(); g.fillStyle = RED; g.beginPath(); g.roundRect(-58, -24, 116, 42, 6); g.fill(); g.restore(); txt("SOLD", Rh.cx, Rh.wt + 37 * rk, 24, "#fff", { a: sa, ls: 3 }); }
        const ba = at(t, SOLD + 0.6, 0.3);
        if (ba > 0) { g.save(); g.globalAlpha = ba; box(Rh.x1 + 8, FL, 54, 44); box(Rh.x1 + 14, FL - 44, 44, 36); g.restore(); }
        // labels and how much each one owns
        const own = Math.round(100 * tilesLit(t) / 12);
        txt("RENTS", Rh.cx, Rh.wt - Rh.rf - 70, 26, "#c9ccd3", { ls: 6 });
        txt("OWNS", Oh.cx, WT - 110 - 70, 26, GOLD, { ls: 6, glow: 8 });
        txt("YOURS: 0%", Rh.cx, Rh.wt - Rh.rf - 34, 20, "#8d8f94", { ls: 3 });
        txt(own >= 100 ? "PAID OFF" : "YOURS: " + own + "%", Oh.cx, WT - 110 - 34, 20, GOLD, { ls: 3, glow: own >= 100 ? 12 : 4 });
        if (t >= RAISE - 0.2 && t < RAISE + 1.6) txt("RENT +10%", 250, Rh.wt - Rh.rf - 112, 26, RED, { a: at(t, RAISE - 0.2, 0.2) * (1 - at(t, RAISE + 1.3, 0.3)), ls: 3, glow: 8 });
        // voices
        const hr = R.head, hb = [hr[0] + 70, hr[1] - 95];
        bubble("IT'S CHEAPER.", hb[0], hb[1], showFor(t, 2.9, 4.3));
        bubble("LANDLORD'S PROBLEM.", hb[0] + 40, hb[1], showFor(t, 8.6, 10.0));
        bubble("NOT AGAIN...", hb[0], hb[1], showFor(t, 13.5, 15.0));
        bubble("I'M FLEXIBLE.", hb[0], hb[1], showFor(t, 17.0, 18.6));
        bubble("I GOT IT.", O.head[0] - 30, O.head[1] - 95, showFor(t, 7.4, 8.4));
        g.restore();
        // the lines on top, close to the picture
        const LINES = [[0, 20.5, "ONE PAYS RENT.", "ONE PAYS HIMSELF."], [20.5, 25, "RENT PAYS FOR SOMEONE'S HOUSE.", "A MORTGAGE PAYS FOR YOURS."]];
        for (const [a, b, l1, l2] of LINES) {
          const al = (a === 0 ? 1 : sstep((t - a) / 0.3)) * (1 - sstep((t - b + 0.25) / 0.25)); if (al <= 0) continue;
          const sz = a === 0 ? 50 : 40;
          txt(l1, 540, 770, sz, WHITE, { ls: a === 0 ? 6 : 3, a: al, glow: 6 });
          txt(l2, 540, 770 + sz * 1.45, sz + (a === 0 ? 8 : 2), GOLD, { ls: a === 0 ? 8 : 3, a: al * (a === 0 ? 1 : sstep((t - 21.1) / 0.3)), glow: 12 });
        }
        // year counter
        const yr = Math.min(25, 1 + Math.floor(24 * clamp(t / PAIDOFF, 0, 1)));
        txt("YEAR " + yr, 540, 690, 22, "#8d8f94", { ls: 5, a: 1 - at(t, 20.5, 0.3) });
      };

      const bubble = (s, x, y, a, size) => {
        if (a <= 0) return; a = Math.min(a, 1); size = size || 22; const k = 0.7 + 0.3 * eo(clamp(a, 0, 1));
        g.save(); g.font = "800 " + size + "px " + FONT; g.letterSpacing = "2px"; const bw = g.measureText(s).width + size * 1.4; g.restore();
        x = clamp(x, bw / 2 + 16, 1080 - bw / 2 - 16);
        g.save(); g.globalAlpha = a; g.translate(x, y); g.scale(k, k); g.fillStyle = "#f4f5f7"; g.shadowColor = "rgba(255,255,255,0.4)"; g.shadowBlur = 10;
        g.beginPath(); g.roundRect(-bw / 2, -size * 1.15, bw, size * 2.3, size * 0.7); g.fill(); g.beginPath(); g.moveTo(-bw / 2 + 12, size * 1.05); g.lineTo(-bw / 2 + 26, size * 1.05); g.lineTo(-bw / 2 + 6, size * 1.9); g.closePath(); g.fill(); g.restore();
        g.save(); g.translate(x, y); g.scale(k, k); txt(s, 0, 0, size, "#0b0c10", { ls: 2, a }); g.restore();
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
