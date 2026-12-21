"""Dark Stickman 25 "The Tower" (three stations side by side: TALENT, MOTIVATION, DISCIPLINE), 24 s.
Each moves bricks from a pile to his own tower. TALENT (a sparkle) is fast, stops after six bricks, sits and holds
his head. MOTIVATION (a flame on his head) starts hot, the flame dies (7 s), he sits. DISCIPLINE moves one brick
every 1.4 s, start to finish; close-up 8.4-13.8 s; a beam of light finds his tower; the last brick goes up at 23.2 s.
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
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const sstep = (x) => { x = clamp(x, 0, 1); return x * x * (3 - 2 * x); };
      const mixA = (a, b, m) => [lerp(a[0], b[0], m), lerp(a[1], b[1], m)];
      const blend = (A, B, m) => Object.assign({}, m < 0.5 ? A : B, { x: lerp(A.x, B.x, m), lean: lerp(A.lean || 0, B.lean || 0, m), neck: lerp(A.neck || 0, B.neck || 0, m), hipY: lerp(A.hipY, B.hipY, m), lL: mixA(A.lL, B.lL, m), lR: mixA(A.lR, B.lR, m), aL: mixA(A.aL, B.aL, m), aR: mixA(A.aR, B.aR, m) });
      const ik2 = (a, b, r1, r2, f, bend) => {
        const vx = b[0] - a[0], vy = b[1] - a[1], d = clamp(Math.hypot(vx, vy), 1, r1 + r2 - 0.5), phi = Math.atan2(f * vx, vy);
        const al = Math.acos(clamp((r1 * r1 + d * d - r2 * r2) / (2 * r1 * d), -1, 1)), A1 = phi + bend * al;
        const e = [a[0] + f * Math.sin(A1) * r1, a[1] + Math.cos(A1) * r1], A2 = Math.atan2(f * (b[0] - e[0]), b[1] - e[1]);
        const r = [A1, A2 - A1]; r.e = e; return r;
      };

      // ---------------- the stage: three stations ----------------
      const SCL = 0.55, GND = 1380, CXS = [180, 540, 900];
      const LTH = LEN.th * SCL, LSH = LEN.sh * SCL, LTO = LEN.to * SCL, LUA = LEN.ua * SCL, LFA = LEN.fa * SCL, LEG = LTH + LSH;
      const BW = 44, BH = 13, PED = 20, PILE = 18;
      const pileX = (cx) => cx - 128, towX = (cx) => cx + 86;
      // pile: 2 columns, filled bottom-up; brick k of r remaining
      const pileBrick = (cx, k) => [pileX(cx) + (k % 2) * (BW + 4), GND - (Math.floor(k / 2) + 0.5) * (BH + 2)];
      const towBrick = (cx, n) => [towX(cx), GND - PED - (n + 0.5) * (BH + 1)]; // centre of tower brick n

      // a pose from targets: hip drop, lean, hands to world points
      const pose = (cx, f, o) => {
        o = o || {}; const drop = o.drop || 0, lean = o.lean || 0;
        const hip = [cx + (o.dx || 0), GND - LEG * 0.97 + drop];
        const fa = [cx - 18 * f + (o.dx || 0) * 0.3, GND - 4], fb = [cx + 20 * f + (o.dx || 0) * 0.3, GND - 4];
        const P = { x: hip[0], hipY: hip[1], f, s: SCL, lean, neck: o.neck || 0, lL: ik2(hip, fb, LTH, LSH, f, 1), lR: ik2(hip, fa, LTH, LSH, f, 1) };
        const sho = [hip[0] + f * Math.sin(lean) * LTO, hip[1] - Math.cos(lean) * LTO];
        const arm = (h, bend) => { const a = ik2(sho, h, LUA, LFA, f, bend); a[0] -= lean; return a; };
        P.aL = o.hL ? arm(o.hL, o.bL || -1) : (o.aL || [0.15, 0.2]);
        P.aR = o.hR ? arm(o.hR, o.bR || -1) : (o.aR || [-0.1, 0.2]);
        P.sho = sho;
        return P;
      };
      const shoAt = (cx, f, drop, lean, dx) => { const hx = cx + (dx || 0), hy = GND - LEG * 0.97 + drop; return [hx + f * Math.sin(lean) * LTO, hy - Math.cos(lean) * LTO]; };
      const neutral = (cx, o) => pose(cx, 1, Object.assign({ lean: 0.03, aL: [0.12, 0.15], aR: [-0.1, 0.15] }, o || {}));

      // one brick move: u = 0..1 within a cycle; n = bricks already on the tower; returns the pose and where the brick is
      const carry = (cx, u, n, taken, st) => {
        st = st || {}; const pk = pileBrick(cx, PILE - 1 - taken), tw = towBrick(cx, n);
        const N = neutral(cx, { lean: st.lean0 || 0.03 });
        // pick: turn to the pile, bend as low as the pile needs, both hands on the brick
        const ph = clamp((GND - pk[1]) / 130, 0, 1), NL = pose(cx, -1, { lean: 0.05, aL: [0.12, 0.15], aR: [-0.1, 0.15] });
        const Pk = pose(cx, -1, { drop: lerp(48, 6, ph), lean: lerp(0.95, 0.3, ph), neck: 0.15, dx: -6, hL: [pk[0] + 14, pk[1] - 2], hR: [pk[0] - 10, pk[1] - 1] });
        // carry at the chest (facing the pile, then turned to the tower)
        const CsL = shoAt(cx, -1, 6, 0.05), Cs = shoAt(cx, 1, 6, 0.05);
        const CrL = pose(cx, -1, { drop: 6, lean: 0.05, neck: -0.05, hL: [CsL[0] - 30, CsL[1] + 30], hR: [CsL[0] - 26, CsL[1] + 32] });
        const Cr = pose(cx, 1, { drop: 6, lean: 0.05, neck: -0.05, hL: [Cs[0] + 30, Cs[1] + 30], hR: [Cs[0] + 26, Cs[1] + 32] });
        // place: reach the top of the tower (arms high once it gets tall)
        const high = tw[1] < GND - 150;
        const Pl = pose(cx, 1, { drop: high ? -4 : 10, lean: high ? 0.05 : 0.32, neck: high ? -0.45 : 0.05, dx: 8, hL: [tw[0] + 10, tw[1] + BH / 2 + 2], hR: [tw[0] - 6, tw[1] + BH / 2 + 3], bL: high ? 1 : -1, bR: high ? 1 : -1 });
        let P, held = false;
        if (u < 0.05) P = N;
        else if (u < 0.28) P = blend(NL, Pk, sstep((u - 0.05) / 0.23));
        else if (u < 0.36) P = Pk;
        else if (u < 0.5) P = blend(Pk, CrL, sstep((u - 0.36) / 0.14));
        else if (u < 0.58) P = Cr;
        else if (u < 0.8) P = blend(Cr, Pl, sstep((u - 0.58) / 0.22));
        else P = blend(Pl, N, sstep((u - 0.8) / 0.2));
        if (u >= 0.33 && u < 0.8) held = true;
        return { P, held, taken: u >= 0.33 ? taken + 1 : taken, placed: u >= 0.8 ? n + 1 : n };
      };

      // a worker: list of [start, period, count] runs; returns {P, n placed, taken, held}
      const worker = (cx, runs, t, n0) => {
        let n = n0, taken = 0;
        for (const [t0, per, cnt] of runs) {
          if (t < t0) break;
          const k = Math.floor((t - t0) / per);
          if (k >= cnt) { n += cnt; taken += cnt; continue; }
          const r = carry(cx, (t - t0) / per - k, n + k, taken + k);
          return Object.assign(r, { busy: true, n: r.placed, taken: r.taken });
        }
        return { busy: false, n, taken, held: false, P: null };
      };

      // TALENT: fast, six bricks, proud, squats, then sits holding his head
      const TA_RUN = [[0.45, 0.62, 6]];
      const talentAt = (t) => {
        const cx = CXS[0], W_ = worker(cx, TA_RUN, t, 1);
        if (W_.busy) return W_;
        const proud = pose(cx, 1, { lean: -0.04, neck: -0.12, hL: [cx + 22, GND - LEG + 2], hR: [cx - 20, GND - LEG + 4], bL: 1, bR: 1 });
        const sq = pose(cx, 1, { drop: 52, lean: 0.35, neck: 0.35, hL: [cx + 34, GND - 60], hR: [cx + 28, GND - 56] });
        // sitting on the floor, knees up, both hands on the head
        const sitP = () => { const hip = [cx - 6, GND - 10]; const P = { x: hip[0], hipY: hip[1], f: 1, s: SCL, lean: 0.62, neck: 0.5 + 0.04 * Math.sin(t * 2), lL: ik2(hip, [cx + 46, GND - 4], LTH, LSH, 1, 1), lR: ik2(hip, [cx + 38, GND - 4], LTH, LSH, 1, 1) };
          const sho = [hip[0] + Math.sin(P.lean) * LTO, hip[1] - Math.cos(P.lean) * LTO], na = P.lean + P.neck, hd = [sho[0] + Math.sin(na) * (LEN.hr + 10) * SCL, sho[1] - Math.cos(na) * (LEN.hr + 10) * SCL];
          P.aL = ik2(sho, [hd[0] + 8, hd[1] + 10], LUA, LFA, 1, -1); P.aL[0] -= P.lean; P.aR = ik2(sho, [hd[0] + 2, hd[1] + 14], LUA, LFA, 1, -1); P.aR[0] -= P.lean; return P; };
        const tEnd = 0.45 + 0.62 * 6, last = carry(cx, 0.999, 6, 6).P;
        let P;
        if (t < 6.0) P = blend(last, proud, sstep(prog(t, tEnd, 0.4)));
        else if (t < 11.0) P = blend(proud, sq, sstep(prog(t, 6.0, 0.5)));
        else P = blend(sq, sitP(), sstep(prog(t, 11.0, 0.6)));
        return { P, n: W_.n, taken: W_.taken, held: false };
      };
      // MOTIVATION: hot start, slows, flame dies, hands on hips, sits
      const MO_RUN = [[0.3, 0.8, 5], [4.3, 1.3, 1]];
      const MO_OUT = 7.0;
      const motivAt = (t) => {
        const cx = CXS[1], W_ = worker(cx, MO_RUN, t, 1);
        if (W_.busy) { W_.P.hipY -= t < 4.3 ? 4 * Math.abs(Math.sin(t * 9)) : 0; return W_; }
        const br = 0.05 * Math.sin(t * 6);
        const hips = pose(cx, 1, { lean: 0.12 + br, neck: 0.2, hL: [cx + 20, GND - LEG + 4], hR: [cx - 18, GND - LEG + 6], bL: 1, bR: 1 });
        const sitP = () => { const hip = [cx, GND - 30]; const P = { x: hip[0], hipY: hip[1], f: 1, s: SCL, lean: 0.38, neck: 0.65, lL: ik2(hip, [cx + 30, GND - 4], LTH, LSH, 1, 1), lR: ik2(hip, [cx + 18, GND - 4], LTH, LSH, 1, 1) };
          const sho = [hip[0] + Math.sin(P.lean) * LTO, hip[1] - Math.cos(P.lean) * LTO];
          P.aL = ik2(sho, [cx + 22, GND - 14], LUA, LFA, 1, -1); P.aL[0] -= P.lean; P.aR = ik2(sho, [cx + 16, GND - 12], LUA, LFA, 1, -1); P.aR[0] -= P.lean; return P; };
        const last = carry(cx, 0.999, 6, 6).P;
        let P;
        if (t < 7.3) P = blend(last, hips, sstep(prog(t, 5.6, 0.4)));
        else P = blend(hips, sitP(), sstep(prog(t, 7.3, 0.6)));
        return { P, n: W_.n, taken: W_.taken, held: false };
      };
      // DISCIPLINE: one brick every 1.4 s, the whole way
      const DI_RUN = [[0.8, 1.4, 16]];
      const disAt = (t) => {
        const cx = CXS[2], W_ = worker(cx, DI_RUN, t, 1);
        if (W_.busy) return W_;
        const look = pose(cx, 1, { lean: -0.06, neck: -0.45, aL: [0.15, 0.15], aR: [-0.05, 0.15] });
        if (t < 0.8) return { P: neutral(cx), n: 1, taken: 0, held: false };
        return { P: blend(carry(cx, 0.999, 16, 16).P, look, sstep(prog(t, 23.2, 0.5))), n: W_.n, taken: W_.taken, held: false };
      };

      // ---------------- drawing ----------------
      let RF = 1;
      const brick = (x, y, col, a) => {
        g.save(); g.globalAlpha = (a == null ? 1 : a) * RF; g.fillStyle = col; g.shadowColor = col === "#ffffff" ? "rgba(255,255,255,0.5)" : "rgba(0,0,0,0)"; g.shadowBlur = col === "#ffffff" ? 10 : 0;
        g.beginPath(); g.roundRect(x - BW / 2, y - BH / 2, BW, BH, 3); g.fill();
        g.fillStyle = "rgba(0,0,0,0.18)"; g.fillRect(x - BW / 2 + 3, y + BH / 2 - 3, BW - 6, 2);
        g.restore();
      };
      const station = (cx, st, lit) => {
        // pile
        const r = PILE - st.taken;
        g.save(); g.fillStyle = "#111318"; g.fillRect(pileX(cx) - BW / 2 - 6, GND - 4, 2 * BW + 16, 6); g.restore();
        for (let k = 0; k < r; k++) { const p = pileBrick(cx, k); brick(p[0], p[1], "#7b8089"); }
        // pedestal + tower
        g.save(); g.fillStyle = "#15171c"; g.strokeStyle = "rgba(255,255,255,0.12)"; g.lineWidth = 2; g.beginPath(); g.rect(towX(cx) - 32, GND - PED, 64, PED); g.fill(); g.stroke(); g.restore();
        for (let n = 0; n < st.n; n++) { const p = towBrick(cx, n); brick(p[0], p[1], "#ffffff"); }
        // top of the tower glows when lit
        if (lit > 0 && st.n > 0) { const p = towBrick(cx, st.n - 1); const rg = g.createRadialGradient(p[0], p[1], 4, p[0], p[1], 90); rg.addColorStop(0, "rgba(255,240,200," + 0.55 * lit + ")"); rg.addColorStop(1, "rgba(255,240,200,0)"); g.fillStyle = rg; g.fillRect(p[0] - 100, p[1] - 100, 200, 200); }
      };
      const flame = (h, k, t) => {
        if (k <= 0.02) return;
        const fl = 1 + 0.12 * Math.sin(t * 23) + 0.08 * Math.sin(t * 37), hgt = 44 * k * fl, wid = 15 * k, x = h[0], y = h[1] - LEN.hr * SCL + 2;
        g.save(); g.shadowColor = "rgba(255,60,20,0.9)"; g.shadowBlur = 30 * k;
        const gr = g.createLinearGradient(0, y - hgt, 0, y); gr.addColorStop(0, "rgba(255,200,60,0.9)"); gr.addColorStop(0.5, "#ff6a1f"); gr.addColorStop(1, "#e8231a");
        g.fillStyle = gr; g.beginPath(); g.moveTo(x, y - hgt); g.bezierCurveTo(x + wid * 0.9 + 3 * Math.sin(t * 17), y - hgt * 0.45, x + wid, y - 2, x, y); g.bezierCurveTo(x - wid, y - 2, x - wid * 0.9, y - hgt * 0.45, x, y - hgt); g.fill();
        g.fillStyle = "rgba(255,240,170,0.9)"; g.beginPath(); g.ellipse(x, y - hgt * 0.28, wid * 0.35, hgt * 0.22, 0, 0, 7); g.fill();
        g.restore();
      };
      const smoke = (h, t) => { const d = t - MO_OUT; if (d < 0 || d > 1.8) return; g.save(); for (let i = 0; i < 5; i++) { const u = clamp((d - i * 0.12) / 1.4, 0, 1); if (u <= 0 || u >= 1) continue; g.globalAlpha = 0.35 * Math.sin(Math.PI * u); g.fillStyle = "#9aa0aa"; g.beginPath(); g.arc(h[0] + 8 * Math.sin(i * 2 + u * 5), h[1] - 22 - 70 * u, 5 + 9 * u, 0, 7); g.fill(); } g.restore(); };
      const sparkle = (h, t, a) => { const k = 0.7 + 0.3 * Math.sin(t * 5.5), x = h[0] + 26, y = h[1] - 26, r = 11 * k; g.save(); g.globalAlpha = a; g.fillStyle = "#ffffff"; g.shadowColor = "#ffffff"; g.shadowBlur = 12; g.beginPath(); g.moveTo(x, y - r); g.quadraticCurveTo(x, y, x + r, y); g.quadraticCurveTo(x, y, x, y + r); g.quadraticCurveTo(x, y, x - r, y); g.quadraticCurveTo(x, y, x, y - r); g.fill(); g.restore(); };

      // ---------------- camera ----------------
      const camAt = (t) => {
        const keys = [[0, 0.01, [540, 1115, 1.0]], [8.2, 0.55, [CXS[2] - 20, GND - 125, 2.45]], [13.6, 0.6, [540, 1115, 1.0]], [19.6, 4.4, [690, 1150, 1.3]]];
        let c = keys[0][2];
        for (const [ts, d, n] of keys) if (t > ts) { const m = sstep((t - ts) / d); c = [lerp(c[0], n[0], m), lerp(c[1], n[1], m), lerp(c[2], n[2], m)]; }
        return c;
      };

      const scene = (t) => {
        const ST = [talentAt(t), motivAt(t), disAt(t)];
        const cam = camAt(t);
        // background
        g.fillStyle = "#050506"; g.fillRect(0, 0, 1080, 1920);
        g.save(); g.translate(540, 960); g.scale(cam[2], cam[2]); g.translate(-cam[0], -cam[1]);
        const dim = [1 - 0.55 * sstep(prog(t, 6.0, 1.2)), 1 - 0.55 * sstep(prog(t, MO_OUT, 1.2)), 1];
        // soft stage lights over each station
        for (let i = 0; i < 3; i++) {
          const cx = CXS[i], a = 0.16 * dim[i];
          const gr = g.createLinearGradient(0, 200, 0, GND); gr.addColorStop(0, "rgba(220,225,235,0)"); gr.addColorStop(0.35, "rgba(220,225,235," + a * 0.6 + ")"); gr.addColorStop(1, "rgba(220,225,235," + a + ")");
          g.fillStyle = gr; g.beginPath(); g.moveTo(cx - 40, 200); g.lineTo(cx + 40, 200); g.lineTo(cx + 175, GND); g.lineTo(cx - 175, GND); g.closePath(); g.fill();
          const pool = g.createRadialGradient(cx, GND, 10, cx, GND, 200); pool.addColorStop(0, "rgba(220,225,235," + a * 1.4 + ")"); pool.addColorStop(1, "rgba(220,225,235,0)"); g.fillStyle = pool; g.beginPath(); g.ellipse(cx, GND, 200, 40, 0, 0, 7); g.fill();
        }
        // the beam that finds DISCIPLINE's tower
        const bm = sstep(prog(t, 14.2, 2.0));
        if (bm > 0) { const top = towBrick(CXS[2], ST[2].n - 1), bx = towX(CXS[2]), wd = 10 + 26 * bm;
          const gr = g.createLinearGradient(0, -200, 0, top[1]); gr.addColorStop(0, "rgba(255,248,225,0)"); gr.addColorStop(1, "rgba(255,248,225," + 0.5 * bm + ")"); g.fillStyle = gr; g.fillRect(bx - wd, -200, 2 * wd, top[1] + 200 - BH / 2);
          g.fillStyle = "rgba(255,255,255," + 0.35 * bm + ")"; g.fillRect(bx - wd * 0.25, -200, wd * 0.5, top[1] + 200 - BH / 2); }
        // floor
        const fl = g.createLinearGradient(-300, 0, 1380, 0); fl.addColorStop(0, "rgba(255,255,255,0)"); fl.addColorStop(0.5, "rgba(255,255,255,0.28)"); fl.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = fl; g.fillRect(-300, GND, 1680, 2);
        const draw = (refl) => {
          for (let i = 0; i < 3; i++) station(CXS[i], ST[i], i === 2 ? bm : 0);
          const cols = [["#e9ebf0", "rgba(255,255,255,0.45)"], ["#e9ebf0", "rgba(255,255,255,0.45)"], ["#ffffff", "rgba(255,201,74,0.75)"]];
          const out = [];
          for (let i = 0; i < 3; i++) {
            const Fg = fig(Object.assign({ col: cols[i][0], glowCol: cols[i][1], a: (0.55 + 0.45 * dim[i]) * RF }, ST[i].P));
            if (ST[i].held) brick((Fg.hL[0] + Fg.hR[0]) / 2, Math.min(Fg.hL[1], Fg.hR[1]) - BH / 2 - 1, "#ffffff");
            out.push(Fg);
          }
          return out;
        };
        // reflection on the floor
        g.save(); g.beginPath(); g.rect(-400, GND + 2, 1880, 600); g.clip(); g.translate(0, 2 * GND); g.scale(1, -1); g.globalAlpha = 0.12; RF = 0.12; draw(true); RF = 1; g.restore();
        const Fs = draw(false);
        // marks: sparkle, flame, smoke
        sparkle(Fs[0].head, t, 0.9 * dim[0]);
        flame(Fs[1].head, 1 - sstep(prog(t, 4.0, MO_OUT - 4.0)), t);
        smoke(Fs[1].head, t);
        // names under the stations
        const names = ["TALENT", "MOTIVATION", "DISCIPLINE"], la = sstep(prog(t, 0.2, 0.4));
        for (let i = 0; i < 3; i++) { const gold = i === 2 && t > 14; txt(names[i], CXS[i] - 20, GND + 52, 26, gold ? GOLD : "#e8eaee", { ls: 4, a: la * (0.4 + 0.6 * dim[i]), glow: gold ? 12 : 0 }); }
        g.restore();
        const vg = g.createRadialGradient(540, 1000, 450, 540, 1000, 1250); vg.addColorStop(0, "rgba(0,0,0,0)"); vg.addColorStop(1, "rgba(0,0,0,0.65)"); g.fillStyle = vg; g.fillRect(0, 0, 1080, 1920);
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
