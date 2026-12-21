"""Dark Stickman 32 "Two Ladders", 24 s.
"SAME START. / TWO WAYS UP." Two walls, a red ladder (left) and a white ladder (right). FAST races up the red
ladder ("EASY.", "FIRST!") - lightning reveals a storm, rain, a dead tree and junk on his wall ("...WHAT?",
"WRONG WALL."). PATIENT (gold) climbs the white ladder slowly ("STEP BY STEP."), the sun rises behind him
("WORTH IT."). FAST climbs down and starts again on the white ladder ("THE RIGHT ONE.").
End: "CHOOSE YOUR WAY / CAREFULLY."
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

      // ---------------- the world ----------------
      const GND = 1650, TOP = 650, WL = 330, WR = 750;        // ground, wall tops, left wall's right face, right wall's left face
      const SC = 0.66, RUNG = 40, ZS = 1.2, ZG = 1760;      // figure scale, rung spacing, scene zoom and where the ground sits on screen
      const LEGH = (LEN.th + LEN.sh) * SC + 9 * SC;
      const LADL = { F: [430, GND], T: [336, 606], col: "#ff3b3b", glow: "rgba(255,59,59,0.55)", f: -1, side: 1 };
      const LADR = { F: [650, GND], T: [744, 606], col: "#e9ebef", glow: "rgba(255,255,255,0.35)", f: 1, side: -1 };
      for (const Ld of [LADL, LADR]) {
        const dx = Ld.T[0] - Ld.F[0], dy = Ld.T[1] - Ld.F[1], len = Math.hypot(dx, dy);
        Ld.len = len; Ld.u = [dx / len, dy / len]; Ld.n = [-Ld.u[1] * Ld.side, Ld.u[0] * Ld.side];
        Ld.lean = Math.asin(Ld.u[0] * Ld.f);
      }
      const HTOP = 958;
      const onL = (Ld, along, off) => [Ld.F[0] + Ld.u[0] * along + Ld.n[0] * off, Ld.F[1] + Ld.u[1] * along + Ld.n[1] * off];
      const stepped = (sv) => { const k = sv / (2 * RUNG), nn = Math.floor(k), fr = k - nn; return 2 * RUNG * nn + 2 * RUNG * sstep((fr - 0.5) * 2); };

      // a climber in profile on a leaning ladder; h = how far up the ladder his feet are
      const climbPose = (Ld, h) => {
        const hip = onL(Ld, h + 40, 30);
        const P = { x: hip[0], hipY: hip[1], f: Ld.f, s: SC, lean: Ld.lean, neck: -0.15 };
        const fA = onL(Ld, Math.max(0, stepped(h)), 0), fB = onL(Ld, Math.max(0, stepped(h + RUNG) - RUNG), 0);
        const hA = onL(Ld, stepped(h + RUNG) - RUNG + 150, 0), hB = onL(Ld, stepped(h) + 150, 0);
        P.lL = ik2(hip, fA, LEN.th * SC, LEN.sh * SC, Ld.f, 1);
        P.lR = ik2(hip, fB, LEN.th * SC, LEN.sh * SC, Ld.f, 1);
        P.aL = armTo(P, hA, 1); P.aR = armTo(P, hB, 1);
        return P;
      };
      const stand = (x, y, f) => ({ x, hipY: y - LEGH, f, s: SC, lean: 0, neck: 0, lL: [0.05, -0.05], lR: [-0.05, -0.05], aL: [0.15, 0.2], aR: [-0.1, 0.2] });
      // getting off the top of a ladder: knee onto the wall, then stand up (k 0..1)
      const crouch = (Ld) => ({ x: Ld.T[0] + Ld.f * 34, hipY: TOP - 52, f: Ld.f, s: SC, lean: 0.5, neck: -0.2, lL: [1.2, -2.0], lR: [0.9, -1.8], aL: [0.9, -0.6], aR: [0.7, -0.5] });
      const mantle = (Ld, xs, k) => k < 0.5 ? mixP(climbPose(Ld, HTOP), crouch(Ld), sstep(k * 2)) : mixP(crouch(Ld), stand(xs, TOP, Ld.f), sstep(k * 2 - 1));
      const walkP = (x, y, f, ph) => Object.assign(stand(x, y, f), { lean: 0.06 }, walk(ph, 0.9));

      // ---------------- the two of them ----------------
      // FAST (white): red ladder, up in 4 s, finds a storm up there, comes back down, takes the other ladder
      const fastAt = (t) => {
        if (t < 0.5) return stand(490, GND, -1);
        if (t < 0.8) return mixP(stand(490, GND, -1), climbPose(LADL, 0), sstep((t - 0.5) / 0.3));
        if (t < 4.8) return climbPose(LADL, HTOP * (t - 0.8) / 4.0);
        if (t < 5.5) return mantle(LADL, 250, (t - 4.8) / 0.7);
        if (t < 7.0) return Object.assign(stand(250, TOP, 1), { aR: [-2.6, -0.4] , aL: [0.15, 0.2], lean: -0.04 });   // arm up: FIRST!
        if (t < 7.6) return Object.assign(stand(250, TOP, 1), { lean: -0.12, neck: -0.4, aL: [-0.6, -1.6], aR: [-0.5, -1.7] }); // flinches at the lightning
        if (t < 11.4) { const k = sstep((t - 7.6) / 0.8); return Object.assign(stand(250, TOP, 1), { lean: 0.18 * k, neck: 0.55 * k, aL: [0.5 * k + 0.1, -2.0 * k], aR: [0.4 * k, -2.1 * k], lL: [0.12, -0.12], lR: [-0.02, -0.12] }); }
        if (t < 12.0) return mantle(LADL, 250, 1 - (t - 11.4) / 0.6);
        if (t < 14.4) return climbPose(LADL, HTOP * (1 - (t - 12.0) / 2.4));
        if (t < 14.8) return mixP(climbPose(LADL, 0), stand(470, GND, 1), sstep((t - 14.4) / 0.4));
        if (t < 15.9) { const x = 470 + 130 * (t - 14.8) / 1.1; return walkP(x, GND, 1, (x - 470) * 0.08); }
        if (t < 16.3) return mixP(stand(600, GND, 1), climbPose(LADR, 0), sstep((t - 15.9) / 0.4));
        return climbPose(LADR, 70 * (t - 16.3));
      };
      // PATIENT (gold): white ladder, slow and steady, the sun comes up when he gets there
      const R_UP = 12.8;
      const patAt = (t) => {
        if (t < 0.7) return stand(600, GND, 1);
        if (t < 1.0) return mixP(stand(600, GND, 1), climbPose(LADR, 0), sstep((t - 0.7) / 0.3));
        if (t < R_UP) return climbPose(LADR, HTOP * (t - 1.0) / (R_UP - 1.0));
        if (t < R_UP + 0.8) return mantle(LADR, 840, (t - R_UP) / 0.8);
        const k = sstep((t - 14.6) / 0.8);
        return Object.assign(stand(840, TOP, 1), { lean: -0.06 * k, neck: -0.25 * k, aL: [0.15 + 0.5 * k, 0.2], aR: [-0.1 - 0.5 * k, 0.2] });
      };

      // ---------------- drawing ----------------
      const wall = (x0, x1) => {
        g.save(); const gr = g.createLinearGradient(0, TOP, 0, GND); gr.addColorStop(0, "#15161a"); gr.addColorStop(1, "#0c0d10"); g.fillStyle = gr; g.fillRect(x0, TOP, x1 - x0, GND - TOP);
        g.strokeStyle = "rgba(255,255,255,0.045)"; g.lineWidth = 2;
        for (let y = TOP + 40, r = 0; y < GND; y += 40, r++) { g.beginPath(); g.moveTo(x0, y); g.lineTo(x1, y); g.stroke(); for (let x = x0 + (r % 2 ? 40 : 0); x < x1; x += 80) { g.beginPath(); g.moveTo(x, y - 40); g.lineTo(x, y); g.stroke(); } }
        g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(x0, TOP - 2, x1 - x0, 4);
        g.restore();
      };
      const ladder = (Ld) => {
        g.save(); g.strokeStyle = Ld.col; g.shadowColor = Ld.glow; g.shadowBlur = 14; g.lineCap = "round";
        const half = 22, px = [-Ld.u[1], Ld.u[0]];
        g.lineWidth = 6;
        for (const sgn of [-1, 1]) { g.beginPath(); g.moveTo(Ld.F[0] + px[0] * half * sgn, Ld.F[1] + px[1] * half * sgn); g.lineTo(Ld.T[0] + px[0] * half * sgn, Ld.T[1] + px[1] * half * sgn); g.stroke(); }
        g.lineWidth = 4;
        for (let a = RUNG * 0.5; a < Ld.len - 10; a += RUNG) { const c = onL(Ld, a, 0); g.beginPath(); g.moveTo(c[0] - px[0] * half, c[1] - px[1] * half); g.lineTo(c[0] + px[0] * half, c[1] + px[1] * half); g.stroke(); }
        g.restore();
      };
      // left: storm cloud, rain, a dead tree and junk, revealed by the first lightning
      const LIGHTNING = [7.0, 9.6, 12.7, 17.4, 21.2];
      const flashAt = (t) => { let f = 0; for (const l of LIGHTNING) { const d = t - l; if (d >= 0 && d < 0.5) f = Math.max(f, d < 0.08 ? 1 : (d < 0.16 ? 0.3 : (d < 0.24 ? 0.8 : 0.8 * (1 - (d - 0.24) / 0.26)))); } return f; };
      const storm = (t) => {
        const rev = sstep((t - 6.95) / 0.15), fl = flashAt(t);
        if (rev <= 0) return;
        g.save();
        // cold grey sky over the left wall
        const sky = g.createLinearGradient(0, 300, 0, TOP); sky.addColorStop(0, "rgba(70,78,92," + 0.25 * rev + ")"); sky.addColorStop(1, "rgba(40,44,52," + 0.15 * rev + ")"); g.fillStyle = sky; g.fillRect(-10, 300, WL + 80, TOP - 300);
        // dead tree
        g.strokeStyle = "rgba(120,112,104," + rev + ")"; g.lineCap = "round"; g.shadowColor = "rgba(0,0,0,0)";
        const br = (x, y, a, l, wd, d) => { if (d > 4) return; const x2 = x + Math.sin(a) * l, y2 = y - Math.cos(a) * l; g.lineWidth = wd; g.beginPath(); g.moveTo(x, y); g.lineTo(x2, y2); g.stroke(); br(x2, y2, a - 0.5 - 0.2 * hash(d * 3 + x), l * 0.68, wd * 0.62, d + 1); br(x2, y2, a + 0.45 + 0.2 * hash(d * 5 + y), l * 0.62, wd * 0.62, d + 1); };
        br(80, TOP, -0.08, 80, 11, 0);
        // junk on the wall top
        g.fillStyle = "rgba(70,66,62," + rev + ")"; g.beginPath(); g.moveTo(140, TOP); g.lineTo(165, TOP - 22); g.lineTo(200, TOP - 14); g.lineTo(215, TOP); g.closePath(); g.fill();
        g.fillStyle = "rgba(90,84,78," + rev + ")"; g.fillRect(300, TOP - 18, 26, 18); g.fillRect(150, TOP - 34, 22, 14);
        // puddle
        g.fillStyle = "rgba(140,160,190," + 0.25 * rev + ")"; g.beginPath(); g.ellipse(200, TOP - 2, 70, 5, 0, 0, 7); g.fill();
        // rain
        g.strokeStyle = "rgba(170,185,210," + 0.45 * rev + ")"; g.lineWidth = 2;
        for (let k = 0; k < 70; k++) { const x0 = -20 + hash(k) * (WL + 60), sp = 900 + 300 * hash(k + 9), y = 430 + ((t * sp + hash(k + 3) * 400) % 240); if (y > TOP - 4) continue; g.beginPath(); g.moveTo(x0 + (y - 430) * 0.12, y); g.lineTo(x0 + (y - 430) * 0.12 + 4, y + 22); g.stroke(); }
        // splashes on the top
        g.fillStyle = "rgba(170,185,210," + 0.5 * rev + ")"; for (let k = 0; k < 10; k++) { const ph = (t * 3 + hash(k + 40)) % 1; g.globalAlpha = 1 - ph; g.beginPath(); g.ellipse(20 + hash(k + 50) * 300, TOP - 3, 4 + 8 * ph, 2, 0, 0, 7); g.fill(); }
        g.globalAlpha = 1;
        // the cloud
        const cy = 400 + 6 * Math.sin(t * 0.8);
        g.fillStyle = "rgba(52,56,66," + rev + ")"; g.shadowColor = "rgba(0,0,0,0.6)"; g.shadowBlur = 20;
        for (const [dx, dy, r] of [[-10, 20, 60], [60, -10, 70], [140, 5, 65], [220, -5, 72], [300, 18, 58], [100, 30, 60], [200, 32, 60]]) { g.beginPath(); g.arc(dx + 10 * Math.sin(t * 0.5 + dx), cy + dy, r, 0, 7); g.fill(); }
        g.restore();
        // lightning bolt down to the tree
        if (fl > 0.5) {
          g.save(); g.strokeStyle = "#e8f0ff"; g.lineWidth = 4; g.shadowColor = "#bcd2ff"; g.shadowBlur = 30; g.beginPath();
          let x = 120 + 40 * hash(Math.floor(t * 2)), y = 450; g.moveTo(x, y);
          for (let k = 0; k < 7; k++) { x += (hash(k + Math.floor(t * 2) * 7) - 0.6) * 40; y += (TOP - 470) / 7; g.lineTo(x, y); }
          g.stroke(); g.restore();
        }
      };
      // right: the sun comes up behind the right wall
      const sunUp = (t) => sstep((t - 13.0) / 2.4);
      const sun = (t) => {
        const k = sunUp(t), cx = 925, cy = 700 - 250 * k;
        g.save();
        const sky = g.createRadialGradient(cx, cy, 20, cx, cy, 700); sky.addColorStop(0, "rgba(255,190,90," + (0.05 + 0.4 * k) + ")"); sky.addColorStop(0.5, "rgba(255,150,60," + (0.02 + 0.12 * k) + ")"); sky.addColorStop(1, "rgba(255,150,60,0)");
        g.fillStyle = sky; g.fillRect(WR - 400, 0, 1080 - WR + 400, TOP);
        if (k > 0) {
          g.translate(cx, cy); g.rotate(t * 0.12);
          g.strokeStyle = "rgba(255,210,120," + 0.35 * k + ")"; g.lineWidth = 6; g.lineCap = "round";
          for (let r = 0; r < 14; r++) { const a = r / 14 * Math.PI * 2, l1 = 120, l2 = 175 + 25 * Math.sin(t * 2 + r); g.beginPath(); g.moveTo(Math.cos(a) * l1, Math.sin(a) * l1); g.lineTo(Math.cos(a) * l2, Math.sin(a) * l2); g.stroke(); }
          g.rotate(-t * 0.12);
          g.shadowColor = "rgba(255,200,90,0.9)"; g.shadowBlur = 70; g.fillStyle = "#ffd36b"; g.beginPath(); g.arc(0, 0, 88, 0, 7); g.fill();
          g.shadowBlur = 0; g.fillStyle = "#fff0b8"; g.beginPath(); g.arc(0, 0, 62, 0, 7); g.fill();
        }
        g.restore();
      };
      const sunLight = (t) => {   // warm light on the right wall top
        const k = sunUp(t); if (k <= 0) return;
        g.save(); g.fillStyle = "rgba(255,201,74," + 0.8 * k + ")"; g.shadowColor = GOLD; g.shadowBlur = 20; g.fillRect(WR, TOP - 2, 1080 - WR, 4);
        const gr = g.createLinearGradient(0, TOP, 0, TOP + 260); gr.addColorStop(0, "rgba(255,190,90," + 0.12 * k + ")"); gr.addColorStop(1, "rgba(255,190,90,0)"); g.fillStyle = gr; g.fillRect(WR, TOP, 1080 - WR, 260);
        // a little grass in the sun
        g.strokeStyle = "rgba(150,200,110," + 0.8 * k + ")"; g.lineWidth = 3; g.shadowBlur = 0;
        for (let k2 = 0; k2 < 26; k2++) { const x = WR + 14 + k2 * 12.5, hgt = 8 + 10 * hash(k2 + 70); g.beginPath(); g.moveTo(x, TOP - 2); g.quadraticCurveTo(x + 3, TOP - hgt * 0.6, x + 2 + 4 * Math.sin(t * 2 + k2), TOP - hgt * k); g.stroke(); }
        g.restore();
      };
      const ground = () => {
        g.save(); const gr = g.createLinearGradient(0, GND, 0, 1920); gr.addColorStop(0, "#101114"); gr.addColorStop(1, "#050506"); g.fillStyle = gr; g.fillRect(0, GND, 1080, 1920 - GND);
        const ln = g.createLinearGradient(0, 0, 1080, 0); ln.addColorStop(0, "rgba(255,255,255,0.05)"); ln.addColorStop(0.5, "rgba(255,255,255,0.35)"); ln.addColorStop(1, "rgba(255,255,255,0.05)"); g.fillStyle = ln; g.fillRect(0, GND, 1080, 3);
        g.restore();
      };

      const scene = (t) => {
        g.fillStyle = "#040405"; g.fillRect(0, 0, 1080, 1920);
        g.save(); g.translate(540, ZG); g.scale(ZS, ZS); g.translate(-540, -GND);
        sun(t);
        storm(t);
        wall(-10, WL); wall(WR, 1090); sunLight(t);
        ground();
        ladder(LADL); ladder(LADR);
        // lightning flash over everything on the left
        const fl = flashAt(t);
        const sr = sunUp(t);
        const PF = fastAt(t), PP = patAt(t);
        const A = fig(Object.assign({ col: "#eef0f4", glowCol: "rgba(255,255,255,0.45)" }, PF));
        const B = fig(Object.assign({ col: "#ffffff", glowCol: "rgba(255,201,74," + (0.75 + 0.2 * sr) + ")" }, PP));
        g.restore();
        if (fl > 0) { g.save(); g.fillStyle = "rgba(200,215,255," + 0.22 * fl + ")"; g.fillRect(0, 0, 1080, 1920); g.restore(); }
        // voices (screen space)
        const bubble = (s, x, y, a) => bubbleS(s, 540 + (x - 540) * ZS, ZG + (y - GND) * ZS, a);
        bubble("EASY.", A.head[0] + 60, A.head[1] - 60, showFor(t, 0.15, 1.6));
        bubble("FIRST!", A.head[0] + 70, A.head[1] - 60, showFor(t, 5.6, 6.9));
        bubble("...WHAT?", A.head[0] + 80, A.head[1] - 60, showFor(t, 7.4, 9.0));
        bubble("WRONG WALL.", A.head[0] + 95, A.head[1] - 60, showFor(t, 10.0, 11.4));
        bubble("THE RIGHT ONE.", A.head[0] + 110, A.head[1] - 60, showFor(t, 16.6, 18.4));
        bubble("STEP BY STEP.", B.head[0] - 40, B.head[1] - 60, showFor(t, 2.6, 4.6));
        bubble("WORTH IT.", B.head[0] - 60, B.head[1] - 70, showFor(t, 15.2, 16.9));
        // hook, then the ending
        const e = sstep((t - 18.8) / 0.35);
        txt("SAME START.", 540, 118, 56, WHITE, { ls: 8, a: 1 - e, glow: 6 });
        txt("TWO WAYS UP.", 540, 190, 62, GOLD, { ls: 8, a: 1 - e, glow: 12 });
        txt("CHOOSE YOUR WAY", 540, 118, 58, WHITE, { ls: 8, a: e, glow: 6 });
        txt("CAREFULLY.", 540, 196, 66, GOLD, { ls: 8, a: sstep((t - 19.6) / 0.35), glow: 14 });
      };

      const bubbleS = (s, x, y, a, size) => {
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
