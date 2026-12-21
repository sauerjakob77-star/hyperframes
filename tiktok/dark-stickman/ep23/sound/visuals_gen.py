"""Dark Stickman 23 "The Bar" (three pull-up bars side by side: HYPE, HABIT, OBSESSION), 24 s.
HYPE does a few sloppy reps, drops and sits on the floor, then says "HELL NAH." and walks off (13.4 s).
HABIT does the same steady rep the whole time. OBSESSION does explosive reps, falls off (8.3 s), gets up,
jumps back and keeps going one-armed with a hurt arm. The camera pushes in (14 s), then a fast montage of
quote cards, and an end card with the logo.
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
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const sstep = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
      const mixA = (a, b, m) => [lerp(a[0], b[0], m), lerp(a[1], b[1], m)];

      // ---------------- the gym: three bars ----------------
      const BAR_Y = 1210, GROUND = 1610, BXS = [195, 540, 885], HALF = 132, SC = 1.0;
      const NAMES = ["HYPE", "HABIT", "OBSESSION"];
      const RE = 0.93 * (LEN.ua + LEN.fa);
      const ik = (sho, h, s, f, lean, bend) => {
        const r1 = LEN.ua * s, r2 = LEN.fa * s, vx = h[0] - sho[0], vy = h[1] - sho[1];
        const d = clamp(Math.hypot(vx, vy), 1, r1 + r2 - 0.5), phi = Math.atan2(f * vx, vy);
        const al = Math.acos(clamp((r1 * r1 + d * d - r2 * r2) / (2 * r1 * d), -1, 1)), A1 = phi + bend * al;
        const e = [sho[0] + f * Math.sin(A1) * r1, sho[1] + Math.cos(A1) * r1], A2 = Math.atan2(f * (h[0] - e[0]), h[1] - e[1]);
        return [A1 - lean, A2 - A1];
      };
      const blend = (A, B, m) => Object.assign({}, B, { x: lerp(A.x, B.x, m), lean: lerp(A.lean || 0, B.lean || 0, m), neck: lerp(A.neck || 0, B.neck || 0, m), hipY: lerp(A.hipY, B.hipY, m), lL: mixA(A.lL, B.lL, m), lR: mixA(A.lR, B.lR, m), aL: mixA(A.aL, B.aL, m), aR: mixA(A.aR, B.aR, m) });
      const shoOf = (P) => [P.x + (P.f || 1) * Math.sin(P.lean || 0) * LEN.to * SC, P.hipY - Math.cos(P.lean || 0) * LEN.to * SC];
      // hanging from the bar; p = 0 arms straight, 1 = chin over the bar, more = chest to the bar
      const pull = (bx, p, o) => {
        o = o || {}; const s = SC, lean = o.lean || 0, gL = o.gL != null ? o.gL : bx - 30 * s, gR = o.gR != null ? o.gR : bx + 30 * s;
        const shoY = BAR_Y + lerp(RE * s * 0.99, 26 * s, clamp(p, 0, 1)) - (p > 1 ? (p - 1) * 60 * s : 0);
        const x = (o.cx != null ? o.cx : bx) - Math.sin(lean) * LEN.to * s;
        const P = { x, f: 1, s, lean, neck: o.neck || 0, hipY: shoY + Math.cos(lean) * LEN.to * s, lL: o.lL || [0.06, -0.1], lR: o.lR || [-0.06, -0.14] };
        const sho = [x + Math.sin(lean) * LEN.to * s, shoY];
        P.aL = o.freeL ? o.freeL : ik(sho, [gL, BAR_Y], s, 1, lean, 1);
        P.aR = o.freeR ? o.freeR : ik(sho, [gR, BAR_Y], s, 1, lean, 1);
        return P;
      };
      // one repetition: up (0-0.4), a short hold, controlled down
      const rep = (ph) => { ph = ph - Math.floor(ph); return ph < 0.4 ? eio(ph / 0.4) : ph < 0.5 ? 1 : 1 - eio((ph - 0.5) / 0.5); };
      const stand = (x, f, o) => Object.assign({ x, f, s: SC, floor: GROUND, lean: 0.02, neck: 0, lL: [0.06, -0.05], lR: [-0.06, -0.05], aL: [0.12, 0.15], aR: [-0.1, 0.15], hipY: GROUND - 152 * SC }, o || {});

      // ---------------- HYPE: sloppy reps, drops, sits, gives up, walks off ----------------
      const HY_DROP = 3.45, HY_LAND = 3.65, HY_UP = 6.4, HY_SAY = 13.0, HY_TURN = 13.4;
      const hypeP = (t) => {
        const bx = BXS[0];
        const hangAt = (tt) => { const ph = tt / 0.95 - 0.02 * tt * tt + 0.5, amp = lerp(1.05, 0.55, clamp(tt / 3.2, 0, 1)); const p = rep(ph) * amp; return pull(bx, p, { lean: 0.06 * Math.sin(tt * 3.1), neck: -0.15 + 0.3 * p, lL: [0.25 * p + 0.1 * Math.sin(tt * 5), -0.4 * p - 0.1], lR: [-0.05 + 0.2 * p, -0.2 - 0.3 * p] }); };
        const sit = (tt) => { const br = 0.04 * Math.sin(tt * 3.6); const P = { x: bx - 60, f: 1, s: SC, lean: -0.22 + br, neck: 1.05 + br, hipY: GROUND - 22 * SC, lL: [2.25, -2.75], lR: [2.15, -2.65] }; const sho = shoOf(P), kn = [P.x + Math.sin(2.25) * 72 * SC, P.hipY + Math.cos(2.25) * 72 * SC]; P.aL = ik(sho, [kn[0] + 30, kn[1] + 40], SC, 1, P.lean, -1); P.aR = ik(sho, [kn[0] + 24, kn[1] + 48], SC, 1, P.lean, -1); return P; };
        if (t < HY_DROP) return hangAt(t);
        const H = hangAt(HY_DROP);
        if (t < HY_LAND) { const m = (t - HY_DROP) / (HY_LAND - HY_DROP); const P = Object.assign({}, H, { hipY: lerp(H.hipY, GROUND - 120 * SC, m * m), aL: mixA(H.aL, [2.7, 0.2], m), aR: mixA(H.aR, [2.6, 0.2], m), lL: [0.3, -0.5], lR: [0.1, -0.4] }); return P; }
        const crouch = { x: bx - 10, f: 1, s: SC, lean: 0.45, neck: 0.3, hipY: GROUND - 95 * SC, lL: [1.1, -1.9], lR: [0.9, -1.8], aL: [0.6, 0.2], aR: [0.4, 0.2] };
        if (t < 3.9) return blend(Object.assign({}, H, { hipY: GROUND - 120 * SC, aL: [2.7, 0.2], aR: [2.6, 0.2], lL: [0.3, -0.5], lR: [0.1, -0.4] }), crouch, sstep(prog(t, HY_LAND, 0.25)));
        if (t < HY_UP) return blend(crouch, sit(t), sstep(prog(t, 3.9, 0.35)));
        const idle = (tt) => stand(bx - 10, 1, { lean: 0.04 + 0.03 * Math.sin(tt * 1.7), neck: 0.15 + 0.1 * Math.sin(tt * 0.9), aL: [0.15 + 0.05 * Math.sin(tt * 1.7), 0.2], aR: [-0.12, 0.2], lL: [0.08 + 0.04 * Math.sin(tt * 1.7), -0.05], lR: [-0.08, -0.06] });
        if (t < 6.85) return blend(sit(HY_UP), idle(6.85), sstep(prog(t, HY_UP, 0.45)));
        if (t < HY_TURN) return idle(t);
        const x = (bx - 10) - 330 * Math.max(0, t - HY_TURN - 0.05);
        return Object.assign(stand(x, -1, { lean: 0.06, neck: 0.1 }), walk(x * 0.05, sstep(prog(t, HY_TURN, 0.15)) * 0.9));
      };

      // ---------------- HABIT: the same steady rep, start to finish ----------------
      const habitP = (t) => { const p = rep(t / 1.0 + 0.45); return pull(BXS[1], p, { neck: -0.05 + 0.1 * p, lL: [0.12, -0.12 - 0.15 * p], lR: [-0.02, -0.2 - 0.15 * p] }); };

      // ---------------- OBSESSION: explosive reps, falls, gets up, one arm ----------------
      const OB_SLIP = 8.3, OB_FLOOR = 8.5, OB_PUSH = 9.4, OB_KNEE = 9.9, OB_STAND = 10.3, OB_JUMP = 10.55, OB_CATCH = 10.8;
      const obsP = (t) => {
        const bx = BXS[2];
        const hard = (tt) => { const p = rep(tt / 0.5 + 0.3) * 1.35; return pull(bx, p, { lean: -0.05 * p, neck: -0.1, lL: [0.55 * Math.min(p, 1), -0.95 * Math.min(p, 1) - 0.1], lR: [0.35 * Math.min(p, 1), -0.75 * Math.min(p, 1) - 0.15] }); };
        if (t < OB_SLIP) return hard(t);
        const H = hard(OB_SLIP);
        const prone = (o) => Object.assign({ x: bx - 70, f: 1, s: SC, lean: 1.52, neck: 0.05, hipY: GROUND - 14 * SC, lL: [-1.53, -0.55], lR: [-1.5, -0.3], aL: [-0.4, 0.3], aR: [-0.3, 0.4] }, o || {});
        if (t < OB_FLOOR) { const m = (t - OB_SLIP) / (OB_FLOOR - OB_SLIP); return blend(Object.assign({}, H, { aL: [2.8, 0.2], aR: [2.6, 0.3] }), prone(), m * m); }
        if (t < OB_PUSH) return prone({ neck: 0.05 + 0.1 * Math.sin((t - OB_FLOOR) * 3) });
        // push up off the floor, hands under the shoulders
        const fours = { x: bx - 5, f: 1, s: SC, lean: 1.3, neck: -0.45, hipY: GROUND - 72 * SC, lL: [0.05, -1.57], lR: [-0.05, -1.57], aL: [-1.25, 0.05], aR: [-1.35, 0.05] };
        const pushP = (m) => { const P = prone({ lean: lerp(1.52, 1.15, m), hipY: GROUND - lerp(14, 40, m) * SC, neck: lerp(0.05, -0.3, m) }); const sho = shoOf(P); const hand = [sho[0] + 6, GROUND]; P.aL = ik(sho, hand, SC, 1, P.lean, -1); P.aR = ik(sho, [hand[0] + 10, GROUND], SC, 1, P.lean, -1); return P; };
        if (t < 9.75) return pushP(sstep(prog(t, OB_PUSH, 0.35)));
        if (t < 10.0) return blend(pushP(1), fours, sstep(prog(t, 9.75, 0.25)));
        const kneel = { x: bx - 20, f: 1, s: SC, lean: 0.5, neck: -0.2, hipY: GROUND - 81 * SC, lL: [1.45, -1.45], lR: [0.05, -1.5], aL: [0.2, 0.4], aR: [-0.1, 0.5] };
        if (t < OB_STAND) return blend(fours, kneel, sstep(prog(t, 10.0, OB_STAND - 10.0)));
        const st = stand(bx, 1, { neck: -0.35, aL: [0.3, 0.3], aR: [0.2, 0.3] });
        if (t < OB_JUMP) return blend(kneel, st, sstep(prog(t, OB_STAND, OB_JUMP - OB_STAND)));
        // one hand: the right arm grips, the left hangs hurt
        const one = (tt) => { const p = rep((tt - OB_CATCH) / 1.05 + 0.6) * 0.85; return pull(bx, p, { cx: bx + 40 * SC, gR: bx + 40 * SC, freeL: [0.15 + 0.05 * Math.sin(tt * 2), 0.1], lean: 0.05 * Math.sin(tt * 2.2), neck: -0.1, lL: [0.3 * p, -0.5 * p - 0.1], lR: [0.15 * p, -0.35 * p - 0.15] }); };
        if (t < OB_CATCH) { const m = sstep(prog(t, OB_JUMP, OB_CATCH - OB_JUMP)); const J = Object.assign({}, st, { aL: [2.9, 0.1], aR: [2.9, 0.1], lL: [0.2, -0.6], lR: [-0.1, -0.4] }); return blend(J, one(OB_CATCH), m); }
        return one(t);
      };

      // ---------------- speech bubble ----------------
      const bubble = (s, hx, hy, d, dur) => {
        const k = d < 0.18 ? bko(d / 0.18) : 1, a = 1 - prog(d, dur - 0.2, 0.2);
        g.save(); g.globalAlpha = a; g.font = "800 30px " + FONT; g.letterSpacing = "1px";
        const w = g.measureText(s).width + 38, h = 58, cx = clamp(hx, w / 2 + 24, 1056 - w / 2), cy = hy - 110;
        g.translate(hx, hy - 50); g.scale(k, k); g.translate(-hx, -(hy - 50));
        g.fillStyle = "#ffffff"; g.shadowColor = "rgba(255,255,255,0.5)"; g.shadowBlur = 14;
        g.beginPath(); g.roundRect(cx - w / 2, cy - h / 2, w, h, 18); g.fill();
        g.beginPath(); g.moveTo(hx - 12, cy + h / 2 - 2); g.lineTo(hx + 14, cy + h / 2 - 2); g.lineTo(hx, hy - 52); g.closePath(); g.fill();
        g.shadowBlur = 0; g.fillStyle = "#0b0d12"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillText(s, cx, cy + 1);
        g.restore();
      };

      // ---------------- the bar scene ----------------
      const CUT = 15.3;
      const gym = (t) => {
        g.fillStyle = "#030304"; g.fillRect(0, 0, 1080, 1920);
        const rg = g.createRadialGradient(540, 1330, 50, 540, 1330, 760); rg.addColorStop(0, "rgba(70,74,84,0.35)"); rg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = rg; g.fillRect(0, 0, 1080, 1920);
        // push-in at the end of the scene
        const z = 1 + 0.75 * Math.pow(sstep(prog(t, 14.0, CUT - 14.0)), 1.6), fx = lerp(540, 712, sstep(prog(t, 14.0, 0.9))), fy = 1330;
        g.save(); g.translate(fx, fy); g.scale(z, z); g.translate(-fx, -fy);
        // floor
        const fl = g.createLinearGradient(0, 0, 1080, 0); fl.addColorStop(0, "rgba(255,255,255,0)"); fl.addColorStop(0.5, "rgba(255,255,255,0.22)"); fl.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = fl; g.fillRect(-200, GROUND, 1480, 3);
        // names over the bars
        for (let i = 0; i < 3; i++) txt(NAMES[i], BXS[i], BAR_Y - 80, 40, i === 2 ? GOLD : "#f4f4f2", { ls: 3, glow: i === 2 ? 12 : 6 });
        // bars
        for (const bx of BXS) {
          g.save(); g.strokeStyle = "#8e939c"; g.lineCap = "round"; g.shadowColor = "rgba(200,210,230,0.35)"; g.shadowBlur = 10;
          g.lineWidth = 9; g.beginPath(); g.moveTo(bx - HALF, GROUND); g.lineTo(bx - HALF, BAR_Y); g.lineTo(bx + HALF, BAR_Y); g.lineTo(bx + HALF, GROUND); g.stroke();
          g.restore();
        }
        const Fh = fig(Object.assign({ col: "#e7e9ee", glowCol: "rgba(255,255,255,0.4)" }, hypeP(t)));
        fig(Object.assign({ col: "#e7e9ee", glowCol: "rgba(255,255,255,0.4)" }, habitP(t)));
        const Fo = fig(Object.assign({ col: "#ffffff", glowCol: "rgba(255,201,74,0.7)" }, obsP(t)));
        // scrapes on the hurt arm after the fall
        if (t > OB_STAND) {
          g.save(); g.strokeStyle = "rgba(220,40,40,0.9)"; g.lineWidth = 5; g.lineCap = "round"; g.shadowColor = "rgba(255,40,40,0.6)"; g.shadowBlur = 8;
          const a = Fo.sho, b = Fo.hL;
          for (const [u, dx] of [[0.35, -5], [0.55, 4], [0.7, -3]]) { const p = mixA(a, b, u); g.beginPath(); g.moveTo(p[0] + dx - 6, p[1] - 4); g.lineTo(p[0] + dx + 6, p[1] + 5); g.stroke(); }
          g.restore();
        }
        g.restore();
        if (t >= HY_SAY && t < 14.0) { const h = Fh.head, sx = (h[0] - fx) * z + fx, sy = (h[1] - fy) * z + fy; bubble("HELL NAH.", sx, sy - 10, t - HY_SAY, 14.0 - HY_SAY); }
      };

      // ---------------- the quote montage ----------------
      const SERIF = "'Liberation Serif', 'DejaVu Serif', serif", SANS = "'Inter', 'Liberation Sans', sans-serif", TYPE = "'Courier 10 Pitch', 'Liberation Mono', monospace";
      const grain = (a, seed) => { g.save(); g.globalAlpha = a; for (let i = 0; i < 900; i++) { const v = hash(i + seed * 13.7); g.fillStyle = v > 0.5 ? "#ffffff" : "#000000"; g.fillRect(hash(i * 3.1 + seed) * 1080, hash(i * 7.3 + seed) * 1920, 2, 2); } g.restore(); };
      const vign = (a) => { const v = g.createRadialGradient(540, 860, 300, 540, 900, 1150); v.addColorStop(0, "rgba(0,0,0,0)"); v.addColorStop(1, "rgba(0,0,0," + a + ")"); g.fillStyle = v; g.fillRect(0, 0, 1080, 1920); };
      const paper = (tone) => { const pg = g.createLinearGradient(0, 0, 0, 1920); pg.addColorStop(0, tone[0]); pg.addColorStop(1, tone[1]); g.fillStyle = pg; g.fillRect(0, 0, 1080, 1920); for (let i = 0; i < 260; i++) { g.fillStyle = "rgba(0,0,0," + (0.025 + 0.04 * hash(i + 4)) + ")"; g.fillRect(hash(i + 9) * 1080, hash(i + 2) * 1920, 3 + 30 * hash(i + 5), 1.5); } };
      const T = (s, x, y, font, col, al) => { g.font = font; g.fillStyle = col; g.textAlign = al || "left"; g.textBaseline = "alphabetic"; g.fillText(s, x, y); return g.measureText(s).width; };
      const mark = (x, y, w, h, col) => { g.save(); g.fillStyle = col || "rgba(214,226,96,0.82)"; g.beginPath(); g.moveTo(x - 8, y + 4); g.lineTo(x + w + 10, y); g.lineTo(x + w + 6, y + h); g.lineTo(x - 6, y + h + 3); g.closePath(); g.fill(); g.restore(); };
      const dict = (word, ipa, pos, lines, sc) => {
        g.fillStyle = "#050505"; g.fillRect(0, 0, 1080, 1920);
        g.save(); g.translate(540, 560); g.scale(sc, sc); g.translate(-540, -700);
        T(word, 110, 560, "400 104px " + SERIF, "#f2f2f2");
        T(ipa + "  " + pos + " • English", 112, 625, "italic 400 34px " + SERIF, "#cfcfcf");
        g.fillStyle = "#e8e8e8"; g.fillRect(112, 668, 250, 2);
        let y = 735; for (const l of lines) { if (l) T(l, 112, y, "400 31px " + SERIF, "#dcdcdc"); y += l ? 42 : 30; }
        g.restore();
      };
      const DEF = ["the word the lazy use to describe the dedicated.", "an intense, unwavering focus on one purpose,", "often mistaken for being unhealthy.", "the key ingredient to success.", "", "obsession beats talent. every time."];
      const CARDS = [
        [CUT, (u) => { dict("obsession", "[əbˈsɛʃən]", "noun", DEF, 1 + 0.03 * u); }],
        [16.0, (u) => { paper(["#e4e2dc", "#cfccc4"]); vign(0.35); g.save(); g.translate(540, 760); g.scale(1 + 0.04 * u, 1 + 0.04 * u); g.translate(-540, -760);
          const f = "700 74px " + SERIF; g.font = f; const w1 = g.measureText("Motivation starts.").width, w2 = g.measureText("Obsession finishes.").width;
          T("Motivation starts.", 540, 700, f, "#3a3a3a", "center"); const ws = g.measureText("starts.").width; g.strokeStyle = "#c2302a"; g.lineWidth = 5; g.beginPath(); g.moveTo(540 + w1 / 2 - ws, 716); g.quadraticCurveTo(540 + w1 / 2 - ws / 2, 724, 540 + w1 / 2, 712); g.stroke();
          mark(540 - w2 / 2, 748, w2 * 0.56, 66); T("Obsession finishes.", 540, 800, f, "#3a3a3a", "center"); g.restore(); }],
        [16.5, (u) => { g.fillStyle = "#050505"; g.fillRect(0, 0, 1080, 1920); vign(0.6); const f = "900 128px " + SANS; let y = 560; for (const l of ["remember", "why", "you", "started."]) { T(l, 80 - 10 * u, y, f, "#ffffff"); y += 122; } }],
        [17.0, (u) => { dict("obsessed", "[əbˈsɛst]", "adj.", DEF, 1.04 + 0.03 * u); }],
        [17.5, (u) => { paper(["#9b9b98", "#6d6d6a"]); vign(0.85); const f = "700 92px " + TYPE, s = ["OBSESSION", "OVER", "PASSION."], n = Math.floor(u * 0.5 * 44) + 4; let c = 0, y = 640;
          for (const l of s) { const k = clamp(n - c, 0, l.length); T(l.slice(0, k), 540 - 0.5 * 55 * l.length, y, f, "#1c1c1c"); c += l.length; y += 110; } }],
        [18.0, (u) => { g.fillStyle = "#020202"; g.fillRect(0, 0, 1080, 1920); const jit = (k) => (hash(Math.floor(u * 12) + k) - 0.5) * 14; const ln = [["let's just say", 62, 660], ["it's an", 62, 750], ["obsession", 118, 880]];
          for (const [s, sz, y] of ln) { const f = "700 " + sz + "px 'DejaVu Sans', sans-serif"; g.globalAlpha = 0.6; T(s, 540 + jit(1) - 4, y, f, "#ff3048", "center"); T(s, 540 + jit(2) + 4, y, f, "#30e0ff", "center"); g.globalAlpha = 1; T(s, 540 + jit(3) * 0.3, y, f, "#f4f4f4", "center"); }
          g.fillStyle = "#020202"; for (let i = 0; i < 5; i++) g.fillRect(0, 600 + 300 * hash(Math.floor(u * 12) * 5 + i), 1080, 4 + 6 * hash(i + Math.floor(u * 12))); }],
        [18.5, (u) => { const bg = g.createLinearGradient(0, 0, 1080, 0); bg.addColorStop(0, "#040508"); bg.addColorStop(1, "#1a2240"); g.fillStyle = bg; g.fillRect(0, 0, 1080, 1920);
          T("obsession", 70 - 20 * u, 640, "400 92px " + SERIF, "#eeeeee"); T("/əbˈsɛʃ.ən/  noun", 72, 700, "400 32px " + SERIF, "#bbbbbb"); T("the state of not being able to stop", 72, 770, "400 34px " + SERIF, "#d4d4d4"); T("thinking about one thing.", 72, 816, "400 34px " + SERIF, "#d4d4d4"); }],
        [19.0, (u) => { paper(["#d9d6cf", "#c3c0b8"]); vign(0.45); const s = 1 + 0.12 * u; g.save(); g.translate(540, 760); g.scale(s, s); g.translate(-540, -760);
          const f = "400 68px " + SERIF; g.font = f; const w1 = g.measureText("If you are tired,").width, w2 = g.measureText("then do it tired.").width;
          mark(540 - w1 / 2, 690, w1, 66); mark(540 - w2 / 2, 772, w2, 66); T("If you are tired,", 540, 742, f, "#2a2a2a", "center"); T("then do it tired.", 540, 824, f, "#2a2a2a", "center"); g.restore(); }],
        [20.0, (u) => { paper(["#d7d4cd", "#bdb9b0"]); g.save(); g.translate(540, 760); g.rotate(-0.07); g.scale(1.1 + 0.15 * u, 1.1 + 0.15 * u); g.translate(-540, -760);
          T("a fixed idea that holds", 120, 600, "400 66px " + SERIF, "rgba(40,40,40,0.55)"); T("Obsession", 110, 730, "700 124px " + SERIF, "#1e1e1e"); T("of the mind, refusing", 120, 830, "400 66px " + SERIF, "rgba(40,40,40,0.55)"); T("to let go of one goal.", 120, 920, "400 66px " + SERIF, "rgba(40,40,40,0.4)"); g.restore(); vign(0.95);
          if (u > 0.5) { const a = sstep((u - 0.5) / 0.1); g.save(); g.globalAlpha = a; g.fillStyle = "#070707"; g.fillRect(150, 560, 780, 400); g.beginPath(); g.restore(); g.save(); g.globalAlpha = a; g.translate(540, 760); g.scale(0.62, 0.62); g.translate(-540, -660); T("obsessed", 110, 560, "400 104px " + SERIF, "#f2f2f2"); T("[əbˈsɛst]  adj. • English", 112, 625, "italic 400 34px " + SERIF, "#cfcfcf"); let y = 735; for (const l of DEF) { if (l) T(l, 112, y, "400 31px " + SERIF, "#dcdcdc"); y += l ? 42 : 30; } g.restore(); } }],
        [21.0, (u) => { dict("obsessed", "[əbˈsɛst]", "adj.", DEF, 1.12 + 0.18 * u); }],
        [22.0, (u) => { paper(["#dcd9d2", "#c6c3bb"]); vign(0.4); const s = 1.05 + 0.3 * u; g.save(); g.translate(540, 760); g.scale(s, s); g.translate(-540, -760);
          const f = "700 76px " + SERIF; g.font = f; const w1 = g.measureText("Focus on yourself.").width, w2 = g.measureText("People come and go.").width;
          mark(540 - w1 / 2, 684, w1, 72); mark(540 - w2 / 2, 772, w2, 72); T("Focus on yourself.", 540, 740, f, "#2a2a2a", "center"); T("People come and go.", 540, 828, f, "#2a2a2a", "center"); g.restore();
          const wa = sstep(prog(u, 0.75, 0.25)); if (wa > 0) { g.fillStyle = "rgba(235,235,232," + wa * 0.85 + ")"; g.fillRect(0, 0, 1080, 1920); } }],
        [23.0, (u) => { g.fillStyle = "#0b0c12"; g.fillRect(0, 0, 1080, 1920); const k = bko(clamp(u / 0.35, 0, 1)); drawLogo(g, 1, MID, 860, 1.25 * k, 1);
          const a = sstep(prog(u, 0.25, 0.3)); g.save(); g.globalAlpha = a; T("Follow for videos like this", 540, 1120, "800 40px " + FONT, "#f4f4f2", "center"); T("every day.", 540, 1172, "800 40px " + FONT, GOLD, "center"); g.restore(); }],
      ];
      const montage = (t) => {
        let i = CARDS.length - 1; while (i > 0 && t < CARDS[i][0]) i--;
        const t0 = CARDS[i][0], t1 = i + 1 < CARDS.length ? CARDS[i + 1][0] : 24, u = (t - t0) / (t1 - t0);
        g.save(); const k = 1 + 0.05 * (1 - eo(clamp((t - t0) / 0.12, 0, 1))); g.translate(540, 900); g.scale(k, k); g.translate(-540, -900); CARDS[i][1](u); g.restore();
        if (i < CARDS.length - 1) grain(0.08, Math.floor(t * 30));
        const fl = 1 - clamp((t - t0) / 0.08, 0, 1); if (fl > 0 && i > 0) { g.fillStyle = "rgba(255,255,255," + 0.35 * fl + ")"; g.fillRect(0, 0, 1080, 1920); }
        return i;
      };

      const scene = (t) => { T_ = t; if (t < CUT) { gym(t); return true; } return montage(t) < CARDS.length - 1; };

      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        const wm = scene(t);
        if (wm) drawLogo(g, 1, MID, 1000, 0.7, 0.5); // QUICK WHY watermark, centred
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
