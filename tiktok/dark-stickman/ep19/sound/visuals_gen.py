"""Dark Stickman 19 "The Void" (one wide side-view scene), 24 s, timed to the reference.
TALENT, MOTIVATION and OBSESSION walk to the edge (wide shot, then close) and jump onto an overhead lit bar above a void.
Motivation slips and falls (6.1 s). Obsession loses an arm (7.3 s, red stump) and keeps swinging one-handed,
lunges three times, passes Talent, who lets go (16.9 s), lands on the far platform (18 s) and walks into a glowing door.
Ends: "THEY HAD TWO ARMS. / HE HAD ONE REASON."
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
      const GOLD = "#ffc94a", RED = "#ff4a3d", GREY = "#8a8f99";
      const frac = (x) => x - Math.floor(x);
      let T_ = 0;
      const tw = (s, t0, cps) => s.slice(0, Math.max(0, Math.floor((T_ - t0) * (cps || 22))));
      const sstep = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
      const mixP = (a, b, m) => [lerp(a[0], b[0], m), lerp(a[1], b[1], m)];
      const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
      const dir = (a, r) => [Math.sin(a) * r, Math.cos(a) * r]; // 0 = straight down, + = forward (right)

      // ---------------- the world ----------------
      const PLATY = 1250, BARY = 700, FAR = 1680, DOORX = 2040;
      const rung = (i) => 80 + 80 * i;
      const BAR0 = 40, BAR1 = 1580;

      // two-bone limb: root a, target b; out = which way the joint bends
      const ik = (a, b, L1, L2, out) => {
        let dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy); const mx = L1 + L2 - 0.5;
        if (d > mx) { b = [a[0] + dx / d * mx, a[1] + dy / d * mx]; dx = b[0] - a[0]; dy = b[1] - a[1]; d = mx; }
        d = Math.max(d, 1e-3); const al = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1)) * out, base = Math.atan2(dy, dx);
        return [[a[0] + Math.cos(base + al) * L1, a[1] + Math.sin(base + al) * L1], b];
      };

      // ---------------- a stick figure seen from the side, facing right ----------------
      // P = { hip, sho, hands: [..], feet: [a, b], aOut, stump }
      const side = (P, col, glow, alpha) => {
        const up = [P.sho[0] - P.hip[0], P.sho[1] - P.hip[1]], ul = Math.hypot(up[0], up[1]) || 1, u = [up[0] / ul, up[1] / ul];
        const head = [P.sho[0] + u[0] * 40 + 6, P.sho[1] + u[1] * 40];
        g.save(); g.globalAlpha = alpha == null ? 1 : alpha; g.strokeStyle = col; g.fillStyle = col; g.lineCap = "round"; g.lineJoin = "round"; g.lineWidth = 17; g.shadowColor = glow; g.shadowBlur = 22;
        const pl = (pts) => { g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]))); g.stroke(); };
        const legs = P.feet.map((f) => ik(P.hip, f, 72, 72, -1));
        const arms = P.hands.map((h) => ik(P.sho, h, 58, 56, P.aOut || -1));
        g.globalAlpha *= 0.82; pl([P.hip, legs[1][0], legs[1][1]]); if (arms[1]) pl([P.sho, arms[1][0], arms[1][1]]); g.globalAlpha /= 0.82;
        pl([P.hip, P.sho]); pl([P.hip, legs[0][0], legs[0][1]]);
        if (P.stump) {
          const sd = [-u[0] * 0.35 - u[1] * 0.25, -u[1] * 0.35 + u[0] * 0.25], sl = Math.hypot(sd[0], sd[1]);
          g.save(); g.strokeStyle = RED; g.shadowColor = RED; g.shadowBlur = 18; g.lineWidth = 15; pl([P.sho, [P.sho[0] + sd[0] / sl * 26, P.sho[1] + sd[1] / sl * 26]]); g.restore();
        }
        if (arms[0]) pl([P.sho, arms[0][0], arms[0][1]]);
        g.beginPath(); g.arc(head[0], head[1], 28, 0, 7); g.fill();
        g.restore();
        return { head, arms };
      };

      // ---------------- poses ----------------
      const walkPose = (x, amp, lean, oneArm) => {
        const ph = x / 32;
        const hip = [x, PLATY - 150 + 4 * Math.abs(Math.sin(ph)) * amp], sho = add(hip, dir(Math.PI - (lean || 0.06), 112));
        const feet = [[x + 34 * Math.sin(ph) * amp + 4, PLATY - Math.max(0, 26 * Math.cos(ph)) * amp], [x - 34 * Math.sin(ph) * amp - 4, PLATY - Math.max(0, -26 * Math.cos(ph)) * amp]];
        const hands = [[sho[0] + 6 - 22 * Math.sin(ph) * amp, sho[1] + 106], [sho[0] + 6 + 22 * Math.sin(ph) * amp, sho[1] + 106]];
        return { hip, sho, feet, hands: oneArm ? [hands[0]] : hands, aOut: 1 };
      };
      const crouchAt = (x, arms) => { const hip = [x, PLATY - 92], sho = add(hip, dir(Math.PI - 0.55, 112)); return { hip, sho, feet: [[x + 34, PLATY], [x - 24, PLATY]], hands: arms === 1 ? [[x + 74, PLATY - 30]] : [[x - 40, sho[1] + 70], [x - 60, sho[1] + 64]], aOut: 1 }; };
      // hanging below pivot H at swing angle th (one hand or two)
      const hangPose = (H, th, hands, arm) => {
        const sho = add(H, dir(th, arm || 104)), hip = add(sho, dir(th * 0.85, 112));
        return { hip, sho, feet: [add(hip, dir(th * 1.15 + 0.16, 138)), add(hip, dir(th * 1.0 - 0.06, 141))], hands, aOut: -1 };
      };
      const mixPose = (A, B, m, lift) => {
        const L = (p, q) => { const r = mixP(p, q, m); r[1] -= (lift || 0) * Math.sin(Math.PI * m); return r; };
        return { hip: L(A.hip, B.hip), sho: L(A.sho, B.sho), feet: [L(A.feet[0], B.feet[0]), L(A.feet[1], B.feet[1])], hands: A.hands.map((h, i) => L(h, B.hands[i] || h)), aOut: m < 0.5 ? A.aOut : B.aOut };
      };
      const shift = (P, d, handsUp) => ({ hip: add(P.hip, d), sho: add(P.sho, d), feet: P.feet.map((f) => add(f, d)), hands: P.hands.map((h, i) => add(add(P.sho, d), handsUp ? [(i ? -40 : 46), -96] : [h[0] - P.sho[0], h[1] - P.sho[1]])), aOut: P.aOut, stump: P.stump });
      // two-handed brachiation: c counts cycles, each hand jumps two rungs, never both at once
      const handAt = (b, f) => { const m = f > 0.6 ? sstep((f - 0.6) / 0.4) : 0; return [lerp(rung(b), rung(b + 2), m), BARY - 30 * Math.sin(Math.PI * m)]; };
      const twoHang = (c, sway) => {
        const h0 = handAt(2 * Math.floor(c), frac(c)), c1 = c + 0.5, h1 = handAt(2 * Math.floor(c1) - 1, frac(c1));
        return hangPose(mixP(h0, h1, 0.5), 0.14 * Math.sin(2 * Math.PI * c) + (sway || 0), [h0, h1], 100);
      };
      const walkJump = (t, x0, tj, c, oneArm) => { // walk at 330 px/s to the edge, jump at tj (0.3 s) onto the bar
        if (t < tj) return walkPose(x0 + 330 * t, 1, 0.08, oneArm);
        return mixPose(walkPose(x0 + 330 * tj, 1, 0.08, oneArm), twoHang(c), sstep(prog(t, tj, 0.3)), 70);
      };

      // ---------------- OBSESSION: two arms, loses one at 7.3 s, never lets go ----------------
      const OBS_C0 = 2.5, LOSS = 7.3, OSPD = 2.5 / (LOSS - OBS_C0);
      const CATCH = [LOSS, 12.45, 14.75, 16.75], RELS = [12.0, 14.3, 16.3, 17.5], RUNGS = [6, 9, 13, 18], AMP = [0.55, 0.6, 0.62, 0.78];
      const LAND = 18.0, STAND = 19.0, WALK0 = 19.3, DOOR_T = 21.9, LANDX = 1770;
      const obsTwo = (t) => twoHang(0.5 + OSPD * (t - OBS_C0));
      const obsOne = (t) => {
        let i = 0; while (i < 3 && t >= RELS[i]) i++;
        if (t >= CATCH[i] || i === 0) { // hanging from RUNGS[i], swinging up to a forward peak at RELS[i]
          const c0 = CATCH[i], r1 = RELS[i], n = i === 0 ? 2 : i === 3 ? 0 : 1, w = (2 * n + 1) * Math.PI / (r1 - c0), u = prog(t, c0, r1 - c0);
          const A = i === 0 ? lerp(0.15, AMP[0], u * u) : lerp(AMP[i - 1], AMP[i], u), H = [rung(RUNGS[i]), BARY];
          return hangPose(H, -A * Math.cos(w * (t - c0)), [H]);
        }
        // in flight from RUNGS[i-1] to RUNGS[i]
        const m = sstep(prog(t, RELS[i - 1], CATCH[i] - RELS[i - 1])), H = [lerp(rung(RUNGS[i - 1]), rung(RUNGS[i]), m), BARY - 60 * Math.sin(Math.PI * m)];
        return hangPose(H, lerp(AMP[i - 1], -AMP[i - 1], m), [H]);
      };
      const obsPose = (t) => {
        let P;
        if (t < 1.9) P = walkPose(-697 + 330 * t, 1, 0.08);
        else if (t < 2.2) P = mixPose(walkPose(-70, 1, 0.08), crouchAt(-60, 2), sstep(prog(t, 1.9, 0.25)));
        else if (t < OBS_C0) P = mixPose(crouchAt(-60, 2), obsTwo(OBS_C0), sstep(prog(t, 2.2, 0.3)), 90);
        else if (t < LOSS) P = obsTwo(t);
        else if (t < RELS[3]) { P = obsOne(t); if (t < LOSS + 0.35) { const B = obsTwo(LOSS); P = mixPose({ ...B, hands: [B.hands[0]] }, P, sstep(prog(t, LOSS, 0.35))); } }
        else if (t < LAND) { const H = [rung(RUNGS[3]), BARY]; P = mixPose(hangPose(H, AMP[3], [H]), crouchAt(LANDX, 1), eio(prog(t, RELS[3], LAND - RELS[3])), 110); P.hands = [add(P.sho, [80, -40])]; }
        else if (t < WALK0) P = mixPose(crouchAt(LANDX, 1), walkPose(LANDX, 0, 0.18, true), sstep(prog(t, 18.5, STAND - 18.5)));
        else { const u = prog(t, WALK0, DOOR_T + 0.7 - WALK0), x = lerp(LANDX, DOORX + 10, u); P = walkPose(x, t < DOOR_T + 0.7 ? 1 : 0, 0.16 - 0.08 * u, true); }
        P.stump = t >= LOSS; return P;
      };
      // the arm he loses at 7.3 s drops into the void
      const lostArm = (t) => {
        if (t < LOSS || t > LOSS + 1.4) return;
        const B = obsTwo(LOSS), e = ik(B.sho, B.hands[1], 58, 56, -1), dt = t - LOSS, d = [25 * dt, 1500 * dt * dt], rot = 2.2 * dt, c = add(B.sho, d);
        const R = (p) => { const x = p[0] - B.sho[0], y = p[1] - B.sho[1]; return [c[0] + x * Math.cos(rot) - y * Math.sin(rot), c[1] + x * Math.sin(rot) + y * Math.cos(rot)]; };
        g.save(); g.globalAlpha = 1 - prog(dt, 0.8, 0.6); g.strokeStyle = "#ffffff"; g.shadowColor = "rgba(255,201,74,0.6)"; g.shadowBlur = 18; g.lineWidth = 17; g.lineCap = "round"; g.lineJoin = "round";
        g.beginPath(); const a = R(B.sho), b = R(e[0]), h = R(e[1]); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.lineTo(h[0], h[1]); g.stroke();
        g.strokeStyle = RED; g.shadowColor = RED; g.lineWidth = 15; g.beginPath(); g.moveTo(a[0], a[1]); const k = mixP(a, b, 0.3); g.lineTo(k[0], k[1]); g.stroke(); g.restore();
      };

      // ---------------- TALENT and MOTIVATION ----------------
      const FALLG = 1700;
      const fallPose = (P0, dt) => shift(P0, [36 * dt, FALLG * dt * dt], true);
      const TAL_F = 16.9, MOT_F = 6.1;
      const talC = (t) => Math.min(8.5, 2 + 1.4 * (t - 1.5));
      const talHang = (t) => twoHang(talC(t), t > 5.5 ? 0.07 * Math.sin(2.4 * (t - 5.5)) : 0);
      const talPose = (t) => {
        if (t < 1.5) return walkJump(t, -400, 1.0, 2);
        if (t < TAL_F) { const P = talHang(t); if (t > TAL_F - 0.4) P.hands[1] = mixP(P.hands[1], add(P.sho, [-30, 70]), sstep(prog(t, TAL_F - 0.4, 0.35))); return P; }
        const P0 = talHang(TAL_F); P0.hands[1] = add(P0.sho, [-30, 70]); return fallPose(P0, t - TAL_F);
      };
      const motC = (t) => Math.min(3.5, 1.5 + 0.571 * (t - 1.9));
      const motPose = (t) => {
        if (t < 1.9) return walkJump(t, -548, 1.45, 1.5);
        if (t < 5.6) return twoHang(motC(t));
        const H = [rung(6), BARY], slip = (tt) => { const P = hangPose(H, 0.2 * Math.sin(8 * (tt - 5.6)), [H, null], 106); P.hands[1] = add(P.sho, [26, 64]); return P; };
        if (t < MOT_F) return mixPose(twoHang(3.5), slip(t), sstep(prog(t, 5.6, 0.15)));
        return fallPose(slip(MOT_F), t - MOT_F);
      };

      // ---------------- camera: wide, then close on the walkers, then follows OBSESSION ----------------
      const followX = (t) => { let s = 0; for (let i = 0; i < 12; i++) s += obsPose(Math.max(OBS_C0, t - i * 0.1)).sho[0]; return clamp(s / 12 - 430, -400, 1240) + 540; };
      const camAt = (t) => {
        const wide = [-548, 1060, 0.62], close = [-294 + 118 * t, 1090, 1.45], fol = [followX(t), 960, 1];
        const m1 = eo(prog(t, 0.05, 0.4)), m2 = eio(prog(t, 2.05, 0.7));
        const A = [lerp(wide[0], close[0], m1), lerp(wide[1], close[1], m1), lerp(wide[2], close[2], m1)];
        return [lerp(A[0], fol[0], m2), lerp(A[1], fol[1], m2), lerp(A[2], fol[2], m2)];
      };

      // ---------------- the hall ----------------
      const bg = (cx, t) => {
        g.fillStyle = "#0a0b0f"; g.fillRect(0, 0, 1080, 1920);
        // far trusses (slow parallax)
        const px = cx * 0.45, TS = 380;
        g.save(); g.strokeStyle = "#191b22"; g.lineWidth = 4;
        for (let i = Math.floor((px - 100) / TS); i <= Math.floor((px + 1180) / TS); i++) {
          const x = i * TS - px;
          g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 1500); g.moveTo(x + 40, 0); g.lineTo(x + 40, 1500);
          for (let y = 0; y < 1500; y += 60) { g.moveTo(x, y); g.lineTo(x + 40, y + 30); g.lineTo(x, y + 60); }
          g.stroke();
        }
        g.fillStyle = "#15171d"; g.fillRect(0, 150, 1080, 16); g.fillRect(0, 236, 1080, 10);
        g.restore();
        // spotlight cones (mid parallax)
        const sx = cx * 0.7, SP = 620;
        for (let i = Math.floor((sx - 400) / SP); i <= Math.floor((sx + 1500) / SP); i++) {
          const x = i * SP - sx + 200;
          g.save(); const gr = g.createLinearGradient(0, 160, 0, PLATY); gr.addColorStop(0, "rgba(255,246,225,0.13)"); gr.addColorStop(1, "rgba(255,246,225,0.02)");
          g.fillStyle = gr; g.beginPath(); g.moveTo(x - 24, 170); g.lineTo(x + 24, 170); g.lineTo(x + 230, PLATY + 60); g.lineTo(x - 230, PLATY + 60); g.closePath(); g.fill();
          g.shadowColor = "#fff2d0"; g.shadowBlur = 24; g.fillStyle = "#fff2d0"; g.beginPath(); g.ellipse(x, 168, 22, 6, 0, 0, 7); g.fill(); g.restore();
        }
      };
      const world = (t) => {
        // hanger rods
        g.save(); g.strokeStyle = "#2a2d36"; g.lineWidth = 4; g.beginPath();
        for (let x = 140; x <= BAR1; x += 400) { g.moveTo(x, -1500); g.lineTo(x, BARY - 46); }
        g.stroke();
        // upper rail with lights over every rung
        g.fillStyle = "#3a3e48"; g.fillRect(BAR0, BARY - 50, BAR1 - BAR0, 6);
        g.fillStyle = "#fff4d6"; g.shadowColor = "#ffe7b0"; g.shadowBlur = 14;
        for (let i = 0; i <= 18; i++) { g.beginPath(); g.arc(rung(i), BARY - 36, 4, 0, 7); g.fill(); }
        // the bar they hang from
        g.shadowColor = "rgba(255,255,255,0.4)"; g.shadowBlur = 10; g.fillStyle = "#c9cdd6"; g.fillRect(BAR0, BARY - 4, BAR1 - BAR0, 7);
        g.restore();
        // platforms
        const plat = (x0, x1) => {
          const gr = g.createLinearGradient(0, PLATY, 0, PLATY + 520); gr.addColorStop(0, "#1d2027"); gr.addColorStop(1, "#0a0b0f");
          g.fillStyle = gr; g.fillRect(x0, PLATY, x1 - x0, 520);
          g.fillStyle = "#a9afba"; g.fillRect(x0, PLATY - 2, x1 - x0, 4);
        };
        plat(-3000, 0); plat(FAR, 4200);
        // the door
        const L = 0.2 + 0.55 * sstep(prog(t, 17.6, 2.0)) + 0.25 * sstep(prog(t, DOOR_T, 1.2)), dx0 = DOORX - 70, dh = 340;
        g.save();
        const rg = g.createRadialGradient(DOORX, PLATY - dh / 2, 40, DOORX, PLATY - dh / 2, 620); rg.addColorStop(0, "rgba(255,226,170," + 0.34 * L + ")"); rg.addColorStop(1, "rgba(255,226,170,0)");
        g.fillStyle = rg; g.fillRect(DOORX - 700, PLATY - dh / 2 - 620, 1400, 1240);
        g.fillStyle = "rgba(255,236,196," + 0.22 * L + ")"; g.beginPath(); g.moveTo(dx0, PLATY); g.lineTo(dx0 + 140, PLATY); g.lineTo(dx0 - 160, PLATY + 120); g.lineTo(dx0 - 520, PLATY + 120); g.closePath(); g.fill();
        g.shadowColor = "#ffe2a8"; g.shadowBlur = 60 * L; g.fillStyle = "rgba(255,244,222," + (0.35 + 0.65 * L) + ")"; g.fillRect(dx0, PLATY - dh, 140, dh);
        g.restore();
      };

      // ---------------- one frame ----------------
      const scene = (t) => {
        T_ = t;
        const [ccx, ccy, z] = camAt(t);
        bg(ccx - 540, t);
        g.save(); g.translate(540, 960); g.scale(z, z); g.translate(-ccx, -ccy);
        world(t);
        const fa = (t0) => 1 - prog(t, t0 + 0.35, 0.6), la = prog(t, 0.35, 0.25);
        const label = (s, P, col, a) => { if (a > 0.01 && (P.sho[1] < BARY + 220 || Math.abs(P.sho[0] - ccx) < 110 / z)) txt(s, P.sho[0], P.sho[1] > BARY + 140 ? P.sho[1] - 100 : BARY - 76, 19, col, { ls: 5, a }); };
        const PM = motPose(t), PT = talPose(t), PO = obsPose(t);
        side(PT, "#d4d7dd", "rgba(255,255,255,0.35)", fa(TAL_F)); label("TALENT", PT, "#aeb3bc", la * fa(TAL_F) * (1 - prog(t, TAL_F, 0.2)));
        side(PM, "#bfc3cb", "rgba(255,255,255,0.3)", fa(MOT_F)); label("MOTIVATION", PM, "#aeb3bc", la * fa(MOT_F) * (1 - prog(t, MOT_F, 0.2)));
        lostArm(t);
        const oa = 1 - prog(t, DOOR_T + 0.3, 0.8);
        side(PO, "#ffffff", "rgba(255,201,74,0.65)", oa); label("OBSESSION", PO, GOLD, la * oa);
        // the void swallows what falls
        const vg = g.createLinearGradient(0, PLATY + 20, 0, PLATY + 380); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,1)");
        g.fillStyle = vg; g.fillRect(-3000, PLATY + 20, 7000, 1400);
        g.restore();
        // words
        const ta = 1 - prog(t, 3.6, 0.4);
        if (ta > 0) txt(tw("CROSS THE VOID.", 0.0), MID, 330, 40, "#ffffff", { ls: 5, a: ta });
        if (t > 2.3 && ta > 0) txt(tw("DON'T LET GO.", 2.3), MID, 396, 40, GOLD, { ls: 5, a: ta, glow: 12 });
        if (t > 18.3) txt(tw("THEY HAD TWO ARMS.", 18.3), MID, 330, 40, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        if (t > 19.2) txt(tw("HE HAD ONE REASON.", 19.2), MID, 400, 44, GOLD, { ls: 4, glow: 14, box: "rgba(0,0,0,0.75)" });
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
