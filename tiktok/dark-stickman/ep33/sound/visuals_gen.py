"""Dark Stickman 33 "Overthinker vs Doer", 24 s.
Diving tower: the OVERTHINKER walks to the edge of his board and backs off ("TOO HIGH.", "WHAT IF I FAIL?",
"MAYBE TOMORROW."). The DOER (gold) jumps: belly flop, back flop (FAILS 1, 2), climbs back up each time, then a
clean dive ("YES!"). Ice rink: the OVERTHINKER clings to the boards ("I'LL FALL.", "NOT TODAY."), the DOER falls
twice (FAILS 3, 4), gets up, glides, spins, arms up. Lines: "DON'T BE AFRAID / TO FAIL." - "IT'S THE ONLY WAY /
TO GROW." - "TAKE THE RISK / OTHERS WON'T." - end "NO FAILS, / NO PROGRESS."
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
      const legH = (s) => (LEN.th + LEN.sh) * s + 9 * s;
      const stand = (x, y, f, s) => ({ x, hipY: y - legH(s), f, s, lean: 0, neck: 0, lL: [0.05, -0.05], lR: [-0.05, -0.05], aL: [0.15, 0.2], aR: [-0.1, 0.2] });
      // a straight body tilted by lean (arms overhead, legs in line)
      const straight = (P, lean, spread) => Object.assign(P, { lean, neck: 0, lL: [-lean + 0.05, 0], lR: [-lean - 0.05, 0], aL: [Math.PI - 2 * lean + (spread || 0), 0.1], aR: [Math.PI - 2 * lean - (spread || 0), 0.1] });

      // ================= SCENE 1: the diving tower =================
      const SD = 0.8, BOARD = 700, WATER = 1450;
      const LH1 = legH(SD);
      const TIPL = 345, TIPR = 755;                  // board tips
      const LADX = 935, HTOP = WATER + 2 - BOARD;                  // doer's ladder on the inside of his tower
      const LAD = { F: [LADX, WATER + 40], u: [0, -1], n: [-1, 0], f: 1 };
      const RUNG = 40;
      const onL = (along, off) => [LAD.F[0] + LAD.n[0] * off, LAD.F[1] - along];
      const stepped = (sv) => { const k = sv / (2 * RUNG), nn = Math.floor(k), fr = k - nn; return 2 * RUNG * nn + 2 * RUNG * sstep((fr - 0.5) * 2); };
      const climbPose = (h) => {
        const hip = onL(h + 40, 30);
        const P = { x: hip[0], hipY: hip[1], f: 1, s: SD, lean: 0, neck: -0.15 };
        const fA = onL(Math.max(0, stepped(h)), 0), fB = onL(Math.max(0, stepped(h + RUNG) - RUNG), 0);
        const hA = onL(stepped(h + RUNG) - RUNG + 150, 0), hB = onL(stepped(h) + 150, 0);
        P.lL = ik2(hip, fA, LEN.th * SD, LEN.sh * SD, 1, 1); P.lR = ik2(hip, fB, LEN.th * SD, LEN.sh * SD, 1, 1);
        P.aL = armTo(P, hA, 1); P.aR = armTo(P, hB, 1);
        return P;
      };
      const crouch = () => ({ x: LADX + 34, hipY: BOARD - 60, f: 1, s: SD, lean: 0.5, neck: -0.2, lL: [1.2, -2.0], lR: [0.9, -1.8], aL: [0.9, -0.6], aR: [0.7, -0.5] });
      const mantle = (k) => k < 0.5 ? mixP(climbPose(HTOP), crouch(), sstep(k * 2)) : mixP(crouch(), stand(985, BOARD, 1, SD), sstep(k * 2 - 1));

      // jumps: kind 0 belly flop, 1 back flop, 2 clean dive
      const VX = -220, VY = -520, GR = 1600;
      const FLY = (VY * -1 + Math.sqrt(VY * VY + 4 * (GR / 2) * (WATER - (BOARD - LH1)))) / GR;   // time to reach the water
      const JUMPS = [1.0, 6.5, 12.0];
      const ENTRY = JUMPS.map((j) => j + FLY);
      const ENTRY_X = TIPR + VX * FLY;
      const runTo = (t, t0, t1, x0, x1, y, f, s) => { const k = clamp((t - t0) / (t1 - t0), 0, 1), x = x0 + (x1 - x0) * k; return Object.assign(stand(x, y, f, s), { lean: 0.16 }, walk(Math.abs(x - x0) * 0.06, 1.1)); };
      const doerDive = (t) => {
        let k = 0; while (k < 2 && t >= JUMPS[k + 1] - 0.6) k++;
        const J = JUMPS[k], E = ENTRY[k];
        if (k === 0 && t < 0.4) return stand(860, BOARD, -1, SD);
        const runStart = k === 0 ? 0.4 : J - 0.6, runX = k === 0 ? 860 : 985;
        if (t < J) return runTo(t, runStart, J, runX, TIPR, BOARD, -1, SD);
        if (t < E) {
          const u = t - J, x = TIPR + VX * u, y = BOARD - LH1 + VY * u + GR / 2 * u * u, p = u / FLY;
          const P = { x, hipY: y, f: -1, s: SD };
          if (k === 0) return straight(P, 1.57 * sstep(p * 1.3), 0.9 + 0.5 * Math.sin(u * 20));
          if (k === 1) { const o = straight(P, -1.5 * sstep(p * 1.2), 1.0 + 0.5 * Math.sin(u * 22)); return o; }
          // the good one: a back somersault in a tuck, opening up for a clean feet-first entry
          const rot = sstep((p - 0.06) / 0.8), lean = -2 * Math.PI * rot, tk = Math.sin(Math.PI * clamp((p - 0.1) / 0.7, 0, 1));
          const beta = Math.PI * (1 - tk) + 1.3 * tk;
          return Object.assign(P, { lean, neck: 0.35 * tk, lL: [-lean + 2.3 * tk + 0.04, -2.45 * tk], lR: [-lean + 2.15 * tk - 0.04, -2.35 * tk], aL: [-2 * lean + beta + 0.08, 0.9 * tk + 0.05], aR: [-2 * lean + beta - 0.08, 0.9 * tk + 0.05] });
        }
        const u = t - E;
        if (u < 0.9) {   // under, then up to tread water
          const d = u < 0.35 ? 150 * sstep(u / 0.35) : 150 - 50 * sstep((u - 0.35) / 0.55);
          const lean0 = k === 0 ? 1.57 : k === 1 ? -1.5 : 0;
          const P = straight({ x: ENTRY_X, hipY: WATER + 30 + d, f: -1, s: SD }, lean0 * (1 - sstep(u / 0.8)), k === 2 ? 0.4 * sstep(u / 0.4) : 0.4);
          return P;
        }
        if (k === 2) {   // comes up and throws an arm in the air
          const under = straight({ x: ENTRY_X, hipY: WATER + 130, f: -1, s: SD }, 0, 0.4);
          const tread = { x: ENTRY_X, hipY: WATER + 100, f: -1, s: SD, lean: 0, neck: -0.2, lL: [0.3 * Math.sin(t * 12), 0], lR: [-0.3 * Math.sin(t * 12), 0], aL: [2.9, 0.1], aR: [1.3, 0.4] };
          return mixP(under, tread, sstep((u - 0.9) / 0.35));
        }
        if (u < 1.0) return Object.assign({ x: ENTRY_X, hipY: WATER + 100, f: -1, s: SD, lean: 0, neck: -0.1 }, { lL: [0.3 * Math.sin(t * 12), 0], lR: [-0.3 * Math.sin(t * 12), 0], aL: [1.4, 0.4], aR: [1.3, 0.4] });
        if (u < 1.9) {   // swim to the ladder
          const q = (u - 1.0) / 0.9, x = ENTRY_X + (LADX - 30 - ENTRY_X) * sstep(q), w2 = t * 11;
          const P = { x, hipY: WATER + 55, f: 1, s: SD, lean: 1.15, neck: -0.5, lL: [-1.15 + 0.25 * Math.sin(w2 * 2), 0], lR: [-1.15 - 0.25 * Math.sin(w2 * 2), 0], aL: [w2 % (2 * Math.PI), 0], aR: [(w2 + Math.PI) % (2 * Math.PI), 0] };
          if (q > 0.85) return mixP(P, climbPose(0), (q - 0.85) / 0.15);
          return P;
        }
        if (u < 3.0) return climbPose(HTOP * (u - 1.9) / 1.1);
        if (u < 3.5) return mantle((u - 3.0) / 0.5);
        return stand(985, BOARD, -1, SD);
      };
      const failsDive = (t) => (t >= ENTRY[0] ? 1 : 0) + (t >= ENTRY[1] ? 1 : 0);

      // the overthinker on the left board: walks up to the edge, looks down, backs off
      // the overthinker on the left board, move for move like the reference: peers down, hands to his mouth,
      // scratches his head, winds up to jump, arms up... and gives up; backs off, comes back, peers again
      const onFloor = (P, y) => {   // put the feet on the floor y
        const s = P.s, d = (l) => LEN.th * Math.cos(l[0]) + LEN.sh * Math.cos(l[0] + l[1]);
        P.hipY = y - Math.max(d(P.lL), d(P.lR)) * s - 9 * s; return P;
      };
      const OTP = {
        stand: { lean: 0.06, neck: 0.4, lL: [0.1, -0.15], lR: [-0.05, -0.12], aL: [0.12, 0.1], aR: [-0.05, 0.12] },
        peer: { lean: 0.62, neck: 0.45, lL: [0.65, -0.95], lR: [0.5, -0.9], aL: [0.35, 0.1], aR: [0.2, 0.15] },
        mouth: { lean: -0.04, neck: 0.15, lL: [0.08, -0.12], lR: [-0.06, -0.1], aL: [0.75, 2.3], aR: [0.55, 2.4] },
        scratch: { lean: 0.0, neck: 0.25, lL: [0.08, -0.12], lR: [-0.06, -0.1], aL: [2.3, 1.5], aR: [0.5, 2.0] },
        look: { lean: 0.0, neck: -0.05, lL: [0.06, -0.06], lR: [-0.06, -0.06], aL: [0.12, 0.1], aR: [-0.08, 0.1] },
        wind: { lean: 0.5, neck: -0.1, lL: [0.95, -1.55], lR: [0.85, -1.5], aL: [-1.25, 0.15], aR: [-1.1, 0.15] },
        up: { lean: -0.02, neck: -0.2, lL: [0.02, -0.02], lR: [-0.04, -0.02], aL: [3.0, 0.05], aR: [2.9, 0.05], toes: 8 },
        reach: { lean: 0.18, neck: 0.1, lL: [0.15, -0.2], lR: [0.0, -0.15], aL: [1.65, 0.1], aR: [1.5, 0.15] },
        slump: { lean: -0.07, neck: 0.55, lL: [0.06, -0.08], lR: [-0.08, -0.08], aL: [0.05, 0.05], aR: [-0.05, 0.05] },
        back: { lean: 0.35, neck: 0.2, lL: [0.55, -0.9], lR: [0.15, -0.8], aL: [1.3, 0.25], aR: [1.1, 0.3] },
      };
      const XE = TIPL - 30;
      const OTK = [   // [time, pose, x]
        [0.0, "stand", XE], [1.2, "stand", XE], [1.5, "peer", XE], [2.0, "peer", XE], [2.4, "mouth", XE], [3.2, "mouth", XE],
        [3.6, "scratch", XE], [4.2, "scratch", XE], [4.6, "look", XE], [5.2, "look", XE], [5.6, "wind", XE], [5.9, "wind", XE],
        [6.2, "up", XE], [6.5, "up", XE], [6.8, "reach", XE], [7.0, "reach", XE], [7.4, "slump", XE], [9.0, "slump", XE],
        [9.5, "back", 250], [10.2, "back", 250], [10.7, "slump", 250], [11.0, "slump", 250], [11.6, "look", XE], [12.0, "peer", XE],
        [12.6, "peer", XE], [13.0, "mouth", XE], [99, "mouth", XE],
      ];
      const otDive = (t) => {
        let i = 0; while (i < OTK.length - 2 && t >= OTK[i + 1][0]) i++;
        const [t0, n0, x0] = OTK[i], [t1, n1, x1] = OTK[i + 1], k = sstep((t - t0) / (t1 - t0));
        const mk = (n, x) => { const q = OTP[n], P = Object.assign({ x, f: 1, s: SD, hipY: 0 }, q, { lL: q.lL.slice(), lR: q.lR.slice(), aL: q.aL.slice(), aR: q.aR.slice() }); onFloor(P, BOARD); P.hipY -= (q.toes || 0); return P; };
        const P = mixP(mk(n0, x0), mk(n1, x1), k);
        // little nervous details
        if (n0 === "mouth" && n1 === "mouth") { P.aL[1] += 0.12 * Math.sin(t * 16); P.aR[1] += 0.12 * Math.sin(t * 16 + 1.5); }
        if (n0 === "scratch" && n1 === "scratch") P.aL[1] += 0.25 * Math.sin(t * 22);
        if (n0 === "slump" && n1 === "slump") P.lean += 0.03 * Math.sin(t * 2.2);
        if (x0 !== x1) Object.assign(P, { lL: [P.lL[0] + 0.25 * Math.sin(t * 18), P.lL[1]], lR: [P.lR[0] - 0.25 * Math.sin(t * 18), P.lR[1]] });
        return P;
      };

      const tower = (x0, x1) => {
        g.save(); g.strokeStyle = "rgba(200,205,215,0.55)"; g.lineWidth = 4;
        for (const x of [x0 + 12, x1 - 12]) { g.beginPath(); g.moveTo(x, BOARD); g.lineTo(x, WATER + 60); g.stroke(); }
        g.lineWidth = 2.5; g.strokeStyle = "rgba(200,205,215,0.35)";
        for (let y = BOARD; y < WATER + 40; y += 90) { g.beginPath(); g.moveTo(x0 + 12, y); g.lineTo(x1 - 12, y + 90); g.moveTo(x1 - 12, y); g.lineTo(x0 + 12, y + 90); g.moveTo(x0 + 12, y); g.lineTo(x1 - 12, y); g.stroke(); }
        // railing on top
        g.strokeStyle = "rgba(200,205,215,0.5)"; g.lineWidth = 3; g.beginPath(); g.moveTo(x0 + 8, BOARD - 70); g.lineTo(x1 - 8, BOARD - 70); g.stroke();
        for (let x = x0 + 8; x <= x1 - 8; x += 24) { g.beginPath(); g.moveTo(x, BOARD - 70); g.lineTo(x, BOARD); g.stroke(); }
        g.restore();
      };
      const board = (x0, x1, tip) => {
        g.save(); g.fillStyle = "#d9dce2"; g.shadowColor = "rgba(255,255,255,0.35)"; g.shadowBlur = 10; g.fillRect(x0, BOARD - 2, x1 - x0, 12);
        g.fillStyle = RED; g.shadowColor = RED; g.fillRect(tip === "r" ? x1 - 22 : x0, BOARD - 2, 22, 12); g.restore();
      };
      const ladderV = () => {
        g.save(); g.strokeStyle = "#e9ebef"; g.shadowColor = "rgba(255,255,255,0.3)"; g.shadowBlur = 10; g.lineWidth = 5;
        for (const dx of [-18, 18]) { g.beginPath(); g.moveTo(LADX + dx, WATER + 80); g.lineTo(LADX + dx, BOARD - 30); g.stroke(); }
        g.lineWidth = 3.5; for (let y = WATER + 60; y > BOARD; y -= RUNG) { g.beginPath(); g.moveTo(LADX - 18, y); g.lineTo(LADX + 18, y); g.stroke(); }
        g.restore();
      };
      const splashes = (t) => {
        for (let k = 0; k < 3; k++) {
          const u = t - ENTRY[k]; if (u < 0 || u > 1.6) continue;
          const big = k === 2 ? 0.35 : 1;
          g.save(); g.fillStyle = k === 2 ? "rgba(255,225,150,0.9)" : "rgba(210,230,255,0.9)";
          for (let p = 0; p < 40 * big + 6; p++) { const vx = (hash(p + k * 50) - 0.5) * 520 * big, vy = -(300 + 600 * hash(p * 3 + k)) * big, x = ENTRY_X + vx * u, y = WATER + vy * u + 1400 * u * u; if (y > WATER + 4) continue; g.globalAlpha = clamp(1 - u / 1.4, 0, 1); g.beginPath(); g.arc(x, y, 3 + 3 * hash(p + 9), 0, 7); g.fill(); }
          g.restore();
          // rings on the surface
          g.save(); g.strokeStyle = k === 2 ? "rgba(255,201,74,0.8)" : "rgba(210,230,255,0.6)"; g.lineWidth = 3;
          for (let r = 0; r < 3; r++) { const q = u - r * 0.18; if (q < 0) continue; g.globalAlpha = clamp(1 - q / 1.2, 0, 1); g.beginPath(); g.ellipse(ENTRY_X, WATER + 2, 30 + 220 * q, 6 + 14 * q, 0, 0, 7); g.stroke(); }
          g.restore();
        }
      };
      const water = (t) => {
        g.save();
        const gr = g.createLinearGradient(0, WATER, 0, 1920); gr.addColorStop(0, "rgba(28,52,84,0.86)"); gr.addColorStop(1, "rgba(6,12,22,0.97)"); g.fillStyle = gr;
        g.beginPath(); g.moveTo(0, WATER); for (let x = 0; x <= 1080; x += 20) g.lineTo(x, WATER + 2.5 * Math.sin(x * 0.03 + t * 2)); g.lineTo(1080, 1920); g.lineTo(0, 1920); g.closePath(); g.fill();
        g.strokeStyle = "rgba(170,205,255,0.55)"; g.lineWidth = 2.5; g.shadowColor = "rgba(150,190,255,0.6)"; g.shadowBlur = 10; g.beginPath(); for (let x = 0; x <= 1080; x += 20) { const y = WATER + 2.5 * Math.sin(x * 0.03 + t * 2); x ? g.lineTo(x, y) : g.moveTo(x, y); } g.stroke();
        g.shadowBlur = 0; g.fillStyle = "rgba(170,205,255,0.06)"; for (let k = 0; k < 16; k++) { const y = WATER + 40 + k * 26, x = (hash(k) * 1080 + t * 20 * (k % 2 ? 1 : -1)) % 1180 - 50; g.fillRect(x, y, 80 + 80 * hash(k + 3), 2); }
        g.restore();
      };

      // ================= SCENE 2: the ice rink =================
      const SI = 1.0, ICE = 1330, RAIL = 1140;
      const otIce = (t) => {   // like the reference: frozen in an A-stance, both arms out to the rail, trembling
        const sh = 0.025 * Math.sin(t * 37), lookAt = sstep((t - 15.2) / 0.4);
        const P = Object.assign(stand(150, ICE, 1, SI), { lean: -0.04 + sh * 0.5, neck: 0.15 + 0.15 * lookAt + 0.05 * Math.sin(t * 1.3), lL: [0.24 + sh, -0.03], lR: [-0.24 - sh, -0.03] });
        onFloor(P, ICE);
        P.aL = armTo(P, [150 + 92, RAIL + 4 + 3 * Math.sin(t * 29)], 1); P.aR = armTo(P, [150 - 92, RAIL + 4 - 3 * Math.sin(t * 31)], -1);
        return P;
      };
      const ICE_FALLS = [15.4, 16.9], X_STOP = 700;
      const skate = (x, f, ph, amp) => { const c = Math.sin(ph); return Object.assign(stand(x, ICE, f, SI), { lean: 0.28, neck: -0.1, lL: [0.15 + 0.1 * c, -0.35], lR: [-0.25 - 0.55 * Math.max(0, c) * amp, -0.1], aL: [0.6 * c * amp + 0.2, 0.3], aR: [-0.6 * c * amp - 0.1, 0.3] }); };
      const sitIce = (x, f) => Object.assign(stand(x, ICE, f, SI), { hipY: ICE - 14, lean: -0.35, neck: 0.1, lL: [1.45, -0.05], lR: [1.3, 0.05], aL: [-0.7, 0.15], aR: [-0.5, 0.15] });
      const flatBack = (x, f) => Object.assign(stand(x, ICE, f, SI), { hipY: ICE - 14, lean: -1.45, neck: -0.1, lL: [1.5, 0], lR: [1.4, 0], aL: [-1.6, 0.2], aR: [-1.2, 0.3] });
      const kneel = (x, f) => Object.assign(stand(x, ICE, f, SI), { hipY: ICE - 60, lean: 0.7, neck: -0.4, lL: [1.45, -1.55], lR: [1.3, -1.5], aL: [0.25, 0.05], aR: [0.15, 0.05] });
      const doerIce = (t) => {
        if (t < 15.0) return stand(400, ICE, 1, SI);
        if (t < 15.4) { const x = 400 + 120 * (t - 15.0) / 0.4; return Object.assign(skate(x, 1, t * 9, 0.6), { lean: 0.1 + 0.25 * Math.sin(t * 17) }); }
        if (t < 15.6) return mixP(skate(520, 1, 0, 0.5), flatBack(560, 1), sstep((t - 15.4) / 0.2));
        if (t < 15.9) return flatBack(560 + 20 * sstep((t - 15.6) / 0.3), 1);
        if (t < 16.1) return mixP(flatBack(580, 1), sitIce(580, 1), sstep((t - 15.9) / 0.2));
        if (t < 16.5) return mixP(sitIce(580, 1), stand(580, ICE, 1, SI), sstep((t - 16.1) / 0.4));
        if (t < 16.9) { const x = 580 + 110 * (t - 16.5) / 0.4; return Object.assign(skate(x, 1, t * 10, 0.7), { lean: 0.15 - 0.3 * Math.sin(t * 15) }); }
        if (t < 17.1) return mixP(skate(690, 1, 0, 0.5), kneel(720, 1), sstep((t - 16.9) / 0.2));
        if (t < 17.5) return kneel(720 + 10 * sstep((t - 17.1) / 0.4), 1);
        if (t < 17.9) return mixP(kneel(730, 1), stand(730, ICE, 1, SI), sstep((t - 17.5) / 0.4));
        if (t < 19.0) { const q = (t - 17.9) / 1.1, x = 730 + 230 * (0.35 * q + 0.65 * q * q); return Object.assign(skate(x, 1, (x - 730) * 0.045, 1), { lean: 0.3 + 0.08 * q }); }
        // hop turn in the air
        const hop = (f, x, lift) => Object.assign(stand(x, ICE, f, SI), { hipY: ICE - legH(SI) - lift + 30, lean: 0.05, neck: 0, lL: [0.55, -1.1], lR: [0.35, -1.0], aL: [0.9, 1.9], aR: [0.75, 2.0] });
        const arab = (x, lift2) => Object.assign(stand(x, ICE, -1, SI), { lean: 0.6, neck: -0.25, lL: [0.04, -0.04], lR: [-1.75 - 0.35 * lift2, -0.05], aL: [1.05, 0.08], aR: [-2.05, -0.08] });
        if (t < 19.4) {
          const k = (t - 19.0) / 0.4, x = 960 + 25 * k, lift = 70 * Math.sin(Math.PI * k);
          if (k < 0.35) return mixP(skate(960, 1, 0, 1), hop(1, x, lift), sstep(k / 0.35));
          if (k < 0.5) return hop(1, x, lift);
          if (k < 0.65) return hop(-1, x, lift);
          return mixP(hop(-1, x, lift), arab(x, 0), sstep((k - 0.65) / 0.35));
        }
        const X_END = 700;
        if (t < 20.35) { const q = (t - 19.4) / 0.95, x = 985 - (985 - X_END - 20) * (1 - (1 - q) * (1 - q)); return arab(x, sstep(q * 1.5)); }
        const stopP = Object.assign(stand(X_END, ICE, -1, SI), { lean: -0.22, neck: -0.1, lL: [0.55, -0.35], lR: [-0.15, -0.25], aL: [1.3, 0.2], aR: [-1.4, 0.2] });
        if (t < 20.55) return mixP(arab(X_END + 20 * (1 - sstep((t - 20.35) / 0.2)), 1), stopP, sstep((t - 20.35) / 0.2));
        const k = sstep((t - 20.55) / 0.3), bounce = 8 * Math.abs(Math.sin((t - 20.55) * 5)) * sstep((t - 20.7) / 0.3) * (1 - sstep((t - 22.6) / 0.6));
        const win = Object.assign(stand(X_END, ICE, -1, SI), { hipY: ICE - legH(SI) - bounce, lean: -0.08, neck: -0.3, lL: [0.18, -0.03], lR: [-0.18, -0.03], aL: [2.55, 0.25], aR: [3.55, -0.25] });
        return mixP(stopP, win, k);
      };
      const rink = (t) => {
        g.save();
        const bg = g.createLinearGradient(0, 520, 0, RAIL); bg.addColorStop(0, "#07080a"); bg.addColorStop(1, "#16181d"); g.fillStyle = bg; g.fillRect(0, 520, 1080, RAIL - 520);
        // spot lights from above
        for (const x of [200, 540, 880]) { const sp = g.createRadialGradient(x, 600, 10, x, 600, 380); sp.addColorStop(0, "rgba(255,255,255,0.08)"); sp.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = sp; g.fillRect(x - 400, 520, 800, RAIL - 520); }
        // boards
        const bd = g.createLinearGradient(0, RAIL, 0, ICE); bd.addColorStop(0, "#3a3e47"); bd.addColorStop(1, "#24272e"); g.fillStyle = bd; g.fillRect(0, RAIL, 1080, ICE - RAIL);
        g.fillStyle = "#e9ecf2"; g.shadowColor = "rgba(255,255,255,0.6)"; g.shadowBlur = 12; g.fillRect(0, RAIL - 5, 1080, 9); g.shadowBlur = 0;
        g.fillStyle = "rgba(255,255,255,0.05)"; for (let x = 60; x < 1080; x += 180) g.fillRect(x, RAIL + 4, 2, ICE - RAIL - 4);
        // ice
        const ic = g.createLinearGradient(0, ICE, 0, 1920); ic.addColorStop(0, "#2b313d"); ic.addColorStop(1, "#0b0d12"); g.fillStyle = ic; g.fillRect(0, ICE, 1080, 1920 - ICE);
        g.fillStyle = "rgba(255,255,255,0.25)"; g.fillRect(0, ICE, 1080, 2);
        g.strokeStyle = "rgba(255,59,59,0.55)"; g.lineWidth = 8; g.shadowColor = RED; g.shadowBlur = 10; g.beginPath(); g.moveTo(300, ICE + 4); g.lineTo(250, 1920); g.stroke(); g.shadowBlur = 0;
        g.strokeStyle = "rgba(255,255,255,0.07)"; g.lineWidth = 2; for (let k = 0; k < 14; k++) { const x = hash(k) * 1080, y = ICE + 30 + hash(k + 5) * 400; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + 80, y + 20 * hash(k + 2), x + 200 * hash(k + 7) + 40, y + 10); g.stroke(); }
        g.restore();
      };
      const reflect = (P, col, glowCol) => {   // faint mirror image in the ice
        g.save(); g.beginPath(); g.rect(0, ICE, 1080, 600); g.clip(); g.translate(0, 2 * ICE); g.scale(1, -1);
        fig(Object.assign({ col, glowCol, a: 0.14 }, P)); g.restore();
      };

      // ================= labels, voices, text =================
      const label = (name, cnt, head, gold, a) => {
        const y = Math.min(head[1] - 80, 1300);
        txt(name, head[0], y, 20, gold ? GOLD : "#c9ccd3", { ls: 4, a, glow: gold ? 8 : 0 });
        txt("FAILS: " + cnt, head[0], y + 30, 16, cnt > 0 ? RED : "#8a8f99", { ls: 3, a, w: 700 });
      };
      const SW = 14.7;   // switch from the tower to the rink
      const scene = (t) => {
        g.fillStyle = "#040405"; g.fillRect(0, 0, 1080, 1920);
        let A, B, doerFails;
        if (t < SW) {
          const top = g.createRadialGradient(540, 700, 50, 540, 700, 900); top.addColorStop(0, "rgba(40,50,70,0.35)"); top.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = top; g.fillRect(0, 0, 1080, 1920);
          tower(-20, 125); tower(955, 1100); ladderV();
          board(100, TIPL, "r"); board(TIPR, 975, "l");
          const PO = otDive(t), PD = doerDive(t);
          A = fig(Object.assign({ col: "#eef0f4", glowCol: "rgba(255,255,255,0.45)" }, PO));
          B = fig(Object.assign({ col: "#ffffff", glowCol: "rgba(255,201,74,0.8)" }, PD));
          water(t); splashes(t);
          doerFails = failsDive(t);
          const dHead = [clamp(B.head[0], 120, 960), Math.min(B.head[1], WATER - 60)];
          label("OVERTHINKER", 0, [PO.x + 10, BOARD - 244], false, 1);
          label("DOER", doerFails, [clamp(PD.x, 700, 960), Math.min(B.head[1], BOARD - 230)], true, 1);
          bubble("TOO HIGH.", A.head[0] + 125, BOARD - 255, showFor(t, 1.9, 3.5));
          bubble("WHAT IF I FAIL?", A.head[0] + 175, BOARD - 255, showFor(t, 7.2, 8.9));
          bubble("MAYBE TOMORROW.", A.head[0] + 185, BOARD - 255, showFor(t, 9.7, 11.5));
          bubble("OUCH. AGAIN.", dHead[0] - 40, dHead[1] - 70, showFor(t, ENTRY[0] + 0.9, ENTRY[0] + 2.4));
          bubble("AGAIN.", dHead[0] - 30, dHead[1] - 70, showFor(t, ENTRY[1] + 0.9, ENTRY[1] + 2.2));
          bubble("YES!", dHead[0] - 20, dHead[1] - 70, showFor(t, ENTRY[2] + 0.7, SW - 0.1));
        } else {
          const zk = 0.12 * sstep((t - 20.3) / 0.8);
          g.save(); g.translate(700, 1150); g.scale(1 + zk, 1 + zk); g.translate(-700, -1150);
          rink(t);
          const PO = otIce(t), PD = doerIce(t);
          // gold spotlight on him when he finally gets it
          const win = sstep((t - 20.4) / 0.5);
          if (win > 0) { g.save(); const cone = g.createLinearGradient(0, 520, 0, ICE); cone.addColorStop(0, "rgba(255,201,74,0)"); cone.addColorStop(1, "rgba(255,201,74," + 0.22 * win + ")"); g.fillStyle = cone; g.beginPath(); g.moveTo(PD.x - 30, 520); g.lineTo(PD.x + 30, 520); g.lineTo(PD.x + 190, ICE + 20); g.lineTo(PD.x - 190, ICE + 20); g.closePath(); g.fill(); const pool = g.createRadialGradient(PD.x, ICE + 10, 5, PD.x, ICE + 10, 220); pool.addColorStop(0, "rgba(255,201,74," + 0.35 * win + ")"); pool.addColorStop(1, "rgba(255,201,74,0)"); g.fillStyle = pool; g.beginPath(); g.ellipse(PD.x, ICE + 12, 220, 40, 0, 0, 7); g.fill(); g.restore(); }
          reflect(PO, "#eef0f4", "rgba(255,255,255,0.3)"); reflect(PD, "#ffffff", "rgba(255,201,74,0.5)");
          A = fig(Object.assign({ col: "#eef0f4", glowCol: "rgba(255,255,255,0.45)" }, PO));
          B = fig(Object.assign({ col: "#ffffff", glowCol: "rgba(255,201,74," + (0.75 + 0.2 * sstep((t - 20.6) / 0.4)) + ")" }, PD));
          // ice spray when he falls
          for (const tf of ICE_FALLS) { const u = t - tf - 0.15; if (u < 0 || u > 0.8) continue; g.save(); g.fillStyle = "rgba(220,235,255,0.8)"; for (let p = 0; p < 18; p++) { const x = (tf < 16 ? 560 : 720) + (hash(p) - 0.3) * 260 * u, y = ICE - (80 + 120 * hash(p + 4)) * u + 500 * u * u; if (y > ICE) continue; g.globalAlpha = 1 - u / 0.8; g.fillRect(x, y, 4, 4); } g.restore(); }
          // ice spray: a trail while he glides, a burst when he stops
          if (t > 19.4 && t < 20.4) { g.save(); g.fillStyle = "rgba(220,235,255,0.7)"; for (let p = 0; p < 10; p++) { const age = ((t * 3 + hash(p)) % 1) * 0.5, x = PD.x + 40 + age * 260 + hash(p + 2) * 20, y = ICE - 4 - 40 * age * hash(p + 6); g.globalAlpha = 0.8 * (1 - age * 2); g.fillRect(x, y, 3, 3); } g.restore(); }
          { const u = t - 20.4; if (u > 0 && u < 0.9) { g.save(); g.fillStyle = "rgba(225,240,255,0.9)"; for (let p = 0; p < 34; p++) { const vx = -(120 + 380 * hash(p + 11)), vy = -(120 + 300 * hash(p + 17)), x = X_STOP - 10 + vx * u, y = ICE - 6 + vy * u + 700 * u * u; if (y > ICE) continue; g.globalAlpha = 1 - u / 0.9; g.fillRect(x, y, 4, 4); } g.restore(); } }
          // gold burst when he raises his arms
          { const u = t - 20.6; if (u > 0 && u < 1.6) { g.save(); g.strokeStyle = GOLD; g.shadowColor = GOLD; g.shadowBlur = 16; g.lineWidth = 4; for (let r = 0; r < 2; r++) { const q = u - r * 0.25; if (q < 0) continue; g.globalAlpha = clamp(1 - q / 1.0, 0, 1); g.beginPath(); g.arc(PD.x, ICE - 170, 60 + 260 * q, 0, 7); g.stroke(); } g.fillStyle = GOLD; for (let p = 0; p < 22; p++) { const a = hash(p) * 6.28, sp = 160 + 260 * hash(p + 5), x = PD.x + Math.cos(a) * sp * u, y = ICE - 170 + Math.sin(a) * sp * u + 120 * u * u; g.globalAlpha = clamp(1 - u / 1.4, 0, 1); g.beginPath(); g.arc(x, y, 3 + 2 * hash(p + 9), 0, 7); g.fill(); } g.restore(); } }
          doerFails = 2 + ICE_FALLS.filter((tf) => t >= tf + 0.15).length;
          label("OVERTHINKER", 0, [A.head[0] + 30, 880], false, 1);
          label("DOER", doerFails, [clamp(PD.x, 120, 960), 880], true, 1);
          bubble("I'LL FALL.", A.head[0] + 90, 916, showFor(t, 15.7, 17.3));
          bubble("NOT TODAY.", A.head[0] + 100, 916, showFor(t, 18.6, 20.4));
          bubble("AGAIN.", B.head[0] + 70, 916, showFor(t, 16.15, 16.9));
          bubble("I CAN SKATE!", PD.x + 40, 916, showFor(t, 20.75, 23.9));
          g.restore();
        }
        // fade between the two places
        const fb = Math.max(0, 1 - Math.abs(t - SW) / 0.3);
        if (fb > 0) { g.save(); g.fillStyle = "rgba(0,0,0," + fb + ")"; g.fillRect(0, 0, 1080, 1920); g.restore(); }
        // the lines on top
        const LINES = [[0, 7.0, "DON'T BE AFRAID", "TO FAIL."], [7.0, SW, "IT'S THE ONLY WAY", "TO GROW."], [SW, 21.0, "TAKE THE RISK", "OTHERS WON'T."], [21.0, 25, "NO FAILS,", "NO PROGRESS."]];
        for (const [a, b, l1, l2] of LINES) {
          const al = (a === 0 ? 1 : sstep((t - a) / 0.3)) * (1 - sstep((t - b + 0.25) / 0.25));
          if (al <= 0) continue;
          const ty = t < SW ? 215 : 640;   // the lines sit right above the picture (readable under the app's top bar)
          txt(l1, 540, ty, 56, WHITE, { ls: 8, a: al, glow: 6 });
          txt(l2, 540, ty + 74, 64, GOLD, { ls: 8, a: al * (a === 21.0 ? sstep((t - 21.6) / 0.3) : 1), glow: 12 });
        }
      };

      const bubble = (s, x, y, a, size) => {
        if (a <= 0) return; size = size || 22; const k = 0.7 + 0.3 * eo(clamp(a, 0, 1));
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
