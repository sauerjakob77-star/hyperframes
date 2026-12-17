"""Dark Stickman 12 "The Shot" (stacked split: top / bottom), 24 s, loops. Close remake, in the Dark Stickman look,
of a viral "overthinker vs doer" flu-shot short the user sent (our own drawing, no creator marks).
Top, OVERTHINKER: on a stool under a spotlight; an injection arm creeps toward his arm the whole time; he dreads it,
  turns green, gets dizzy, says "OW!" - the close-up shows it hasn't touched him.
Bottom, DOER: sits, quick poke, "THANKS.", leaves; at home he dances, then drops into his armchair: "HE WENT HOME."
Ends on Seneca, Letters 13: "We suffer more often in imagination than in reality." Run: python3 visuals_gen.py"""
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
      const hash = (k) => { const s = Math.sin(k * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
      const frac = (x) => x - Math.floor(x);
      const tw = (s, t0, cps) => s.slice(0, Math.max(0, Math.floor((T_ - t0) * (cps || 22))));
      let T_ = 0;

      // ---------------- two stacked panels, each a little stage ----------------
      const PS = 0.95, VW = 1080 / PS;
      const TOPY = 430, BOTY = 1170, PH = 680, FLOOR_TOP = 1040, FLOOR_BOT = 1780;
      const panel = (y0, floorY, fn, zoom) => {
        g.save(); g.beginPath(); g.rect(0, y0, 1080, PH); g.clip();
        g.translate(0, floorY); g.scale(PS, PS); g.translate(0, -FLOOR);
        if (zoom && zoom.z > 1) { g.translate(zoom.x, zoom.y); g.scale(zoom.z, zoom.z); g.translate(-zoom.x, -zoom.y); }
        fn(); g.restore();
      };
      const toScr = (floorY, p) => [p[0] * PS, floorY + (p[1] - FLOOR) * PS];

      // ---------------- props ----------------
      const STX = 320; // stool / seat x
      const stool = (x) => { g.save(); g.fillStyle = "#3a3d44"; g.fillRect(x - 46, FLOOR - 84, 92, 12); g.strokeStyle = "#3a3d44"; g.lineWidth = 8; g.beginPath(); g.moveTo(x - 36, FLOOR - 72); g.lineTo(x - 44, FLOOR); g.moveTo(x + 36, FLOOR - 72); g.lineTo(x + 44, FLOOR); g.moveTo(x - 40, FLOOR - 30); g.lineTo(x + 40, FLOOR - 30); g.stroke(); g.restore(); };
      const floorGlow = () => { g.save(); const gr = g.createLinearGradient(0, 0, VW, 0); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.4, "rgba(255,255,255,0.3)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, FLOOR, VW, 3); g.restore(); };
      const lamp = (x, a) => spot(x, a, 300);
      // the injection arm: a rail from the right wall, a blue clamp, a big syringe aimed down-left at the target
      const DIRX = -0.8, DIRY = 0.6; // the way the needle points
      const syringe = (tip, glint) => {
        const bx = tip[0] - DIRX * 70, by = tip[1] - DIRY * 70; // back of the needle = front of the barrel
        const ex = bx - DIRX * 190, ey = by - DIRY * 190; // back of the barrel
        g.save(); g.lineCap = "round";
        // rail and clamp
        const cx = ex - DIRX * 40, cy = ey - DIRY * 40;
        g.fillStyle = "#555a63"; g.fillRect(cx, cy - 16, VW - cx + 40, 22);
        g.fillStyle = "#2f7fd8"; g.beginPath(); g.roundRect(cx - 34, cy - 30, 68, 60, 10); g.fill();
        g.fillStyle = "#1f5fa8"; g.fillRect(cx - 20, cy + 20, 14, 30); g.fillRect(cx + 8, cy + 20, 14, 30);
        // barrel
        g.translate(bx, by); g.rotate(Math.atan2(DIRY, DIRX));
        g.fillStyle = "rgba(120,190,255,0.9)"; g.strokeStyle = "#cfe8ff"; g.lineWidth = 4;
        g.beginPath(); g.roundRect(-190, -24, 190, 48, 8); g.fill(); g.stroke();
        g.fillStyle = "#4aa3ff"; g.fillRect(-150, -18, 130, 36);
        g.strokeStyle = "#e8f4ff"; g.lineWidth = 3; for (let k = 0; k < 5; k++) { g.beginPath(); g.moveTo(-170 + k * 30, -24); g.lineTo(-170 + k * 30, -8); g.stroke(); }
        g.fillStyle = "#cfe8ff"; g.fillRect(-206, -30, 16, 60); g.fillRect(-240, -6, 36, 12);
        g.fillStyle = "#cfe8ff"; g.fillRect(0, -9, 14, 18);
        g.strokeStyle = "#e9eef3"; g.lineWidth = 3; g.beginPath(); g.moveTo(14, 0); g.lineTo(70, 0); g.stroke();
        if (glint) { g.shadowColor = "#fff"; g.shadowBlur = 12; g.fillStyle = "#fff"; g.beginPath(); g.arc(70, 0, 4, 0, 7); g.fill(); }
        g.restore();
      };
      const room = (T) => { // the doer's home: armchair, window with the moon, a warm lamp
        g.save();
        const glow = g.createRadialGradient(250, FLOOR - 300, 20, 250, FLOOR - 300, 500); glow.addColorStop(0, "rgba(255,200,120,0.16)"); glow.addColorStop(1, "rgba(255,200,120,0)"); g.fillStyle = glow; g.fillRect(0, FLOOR - 700, VW, 700);
        g.fillStyle = "#13243d"; g.fillRect(760, FLOOR - 470, 200, 220); g.strokeStyle = "#2a2d33"; g.lineWidth = 10; g.strokeRect(760, FLOOR - 470, 200, 220); g.beginPath(); g.moveTo(860, FLOOR - 470); g.lineTo(860, FLOOR - 250); g.moveTo(760, FLOOR - 360); g.lineTo(960, FLOOR - 360); g.stroke();
        g.fillStyle = "#e8ecff"; g.beginPath(); g.arc(915, FLOOR - 425, 16, 0, 7); g.fill(); g.fillStyle = "#13243d"; g.beginPath(); g.arc(922, FLOOR - 430, 14, 0, 7); g.fill();
        g.fillStyle = "#3a3d44"; g.beginPath(); g.roundRect(280, FLOOR - 300, 46, 300, 12); g.fill(); g.beginPath(); g.roundRect(300, FLOOR - 120, 220, 60, 12); g.fill(); g.beginPath(); g.roundRect(470, FLOOR - 170, 50, 110, 12); g.fill(); g.fillRect(310, FLOOR - 60, 14, 60); g.fillRect(496, FLOOR - 60, 14, 60);
        g.fillStyle = "#2a2d33"; g.fillRect(140, FLOOR - 330, 8, 330); g.fillStyle = "#ffd89a"; g.shadowColor = "#ffcf80"; g.shadowBlur = 30; g.beginPath(); g.moveTo(110, FLOOR - 330); g.lineTo(178, FLOOR - 330); g.lineTo(162, FLOOR - 380); g.lineTo(126, FLOOR - 380); g.closePath(); g.fill();
        g.restore();
      };

      // ---------------- poses ----------------
      const SIT_HIP = FLOOR - 81;
      const sitPose = (x) => ({ x, f: 1, hipY: SIT_HIP, lean: 0, neck: 0, lL: [1.5, -1.5], lR: [1.4, -1.45], aL: [0.55, -0.5], aR: [0.4, -0.45] });
      const headOf = (o) => { const l = o.lean || 0, n = l + (o.neck || 0); const sx = o.x + Math.sin(l) * LEN.to, sy = o.hipY - Math.cos(l) * LEN.to; return { sho: [sx, sy], head: [sx + Math.sin(n) * 40, sy - Math.cos(n) * 40] }; };

      // ---------------- the OVERTHINKER (top) ----------------
      const OT_TIP = (T) => { // the needle creeps closer and closer, never quite there
        const o = otPose(T), h = headOf(o), target = [h.sho[0] + 26, h.sho[1] + 34];
        const d = T < 1.2 ? lerp(700, 330, eo(T / 1.2)) : lerp(330, 22, 1 - Math.pow(1 - prog(T, 1.2, 15.0), 2.2));
        return [target[0] - DIRX * d, target[1] - DIRY * d];
      };
      const green = (T) => prog(T, 5.5, 9.0);
      const otPose = (T) => {
        const o = sitPose(STX), sh = T > 2.8 ? (1.5 + 3 * green(T)) * Math.sin(T * 43) : 0;
        const back = eo(prog(T, 2.8, 2.0)) * 0.18 + 0.2 * prog(T, 9, 7);
        o.lean = -back; o.x += sh;
        if (T > 1.3 && T < 2.8) { const k = eo(prog(T, 1.3, 0.3)); o.aR = [lerp(0.4, 1.1, k), lerp(-0.45, 2.0, k)]; o.neck = 0.15; }
        if (T >= 2.8) { const k = eo(prog(T, 2.8, 0.4)); o.aL = [lerp(0.55, 1.35, k), lerp(-0.5, 2.0, k)]; o.aR = [lerp(1.1, 1.2, k), lerp(2.0, 2.1, k)]; o.neck = -0.15 + 0.25 * Math.sin(T * 1.7) * prog(T, 12, 2); }
        const gr = green(T);
        if (gr > 0) { o.col = "rgb(" + Math.round(lerp(244, 175, gr)) + "," + Math.round(lerp(244, 230, gr)) + "," + Math.round(lerp(242, 165, gr)) + ")"; o.glowCol = "rgba(150,230,140," + (0.3 + 0.4 * gr) + ")"; }
        return o;
      };
      const overthinker = (T) => {
        lamp(STX, 1); floorGlow(); stool(STX);
        const o = otPose(T), P = fig(o), tip = OT_TIP(T);
        // sweat and, later, dizzy stars
        if (T > 3.5) { g.save(); g.fillStyle = "rgba(150,210,255,0.85)"; for (let i = 0; i < 3; i++) { const q = frac(T * 1.1 + i / 3); g.beginPath(); g.ellipse(P.head[0] + [-30, 26, 6][i], P.head[1] - 20 + q * 60, 4, 6, 0, 0, 7); g.fill(); } g.restore(); }
        if (T > 12.5) { const a = prog(T, 12.5, 0.6); g.save(); g.globalAlpha = a; g.fillStyle = "#e9f7a6"; for (let i = 0; i < 4; i++) { const ang = T * 3 + i * Math.PI / 2; const x = P.head[0] + Math.cos(ang) * 52, y = P.head[1] - 46 + Math.sin(ang) * 12; g.beginPath(); for (let k = 0; k < 10; k++) { const r = k % 2 ? 4 : 10, aa = k * Math.PI / 5; g.lineTo(x + Math.cos(aa) * r, y + Math.sin(aa) * r); } g.closePath(); g.fill(); } g.restore(); }
        syringe(tip, true);
        return { P, tip };
      };

      // ---------------- the DOER (bottom) ----------------
      const HOME = 5.0;
      const doer = (T) => {
        if (T < HOME) {
          lamp(STX, 1); floorGlow(); stool(STX);
          let o;
          if (T < 1.1) { o = Object.assign({ x: lerp(-80, STX - 20, eo(T / 1.1)), f: 1, lean: 0.06, neck: 0 }, walk(T * 13, 1)); }
          else if (T < 1.4) { const k = eo(prog(T, 1.1, 0.3)), s = sitPose(STX); o = { x: lerp(STX - 20, STX, k), f: 1, hipY: lerp(FLOOR - 153, SIT_HIP, k), lean: 0, neck: 0, lL: [lerp(0.05, 1.5, k), lerp(-0.05, -1.5, k)], lR: [lerp(-0.05, 1.4, k), lerp(-0.05, -1.45, k)], aL: s.aL, aR: s.aR }; }
          else if (T < 3.0) { o = sitPose(STX); if (T > 2.5) o.aR = [0.4 + 0.9 * prog(T, 2.5, 0.2), -0.45 + 1.2 * prog(T, 2.5, 0.2)]; }
          else if (T < 3.3) { const k = eo(prog(T, 3.0, 0.3)); o = { x: STX, f: -1, hipY: lerp(SIT_HIP, FLOOR - 153, k), lean: 0.05, neck: 0, lL: [lerp(1.5, 0.05, k), lerp(-1.5, -0.05, k)], lR: [lerp(1.4, -0.05, k), lerp(-1.45, -0.05, k)], aL: [0.2, 0.2], aR: [0.2, 0.2] }; }
          else { o = Object.assign({ x: lerp(STX, -120, eio(prog(T, 3.3, 1.3))), f: -1, lean: 0.06, neck: 0 }, walk(T * 13, 1)); }
          const P = fig(o);
          // the arm: comes in fast, one poke, gone
          const target = (() => { const h = headOf(sitPose(STX)); return [h.sho[0] + 26, h.sho[1] + 34]; })();
          const d = T < 1.4 ? 1300 : T < 1.9 ? lerp(1300, 0, eio(prog(T, 1.4, 0.5))) : T < 2.15 ? 0 : lerp(0, 1300, eio(prog(T, 2.15, 0.7)));
          syringe([target[0] - DIRX * d, target[1] - DIRY * d], false);
          if (T > 1.9 && T < 2.2) { g.save(); g.strokeStyle = "rgba(255,255,255,0.9)"; g.lineWidth = 3; for (let i = 0; i < 6; i++) { const a = i * Math.PI / 3; g.beginPath(); g.moveTo(target[0] + Math.cos(a) * 14, target[1] + Math.sin(a) * 14); g.lineTo(target[0] + Math.cos(a) * 26, target[1] + Math.sin(a) * 26); g.stroke(); } g.restore(); }
          return { P };
        }
        // at home: stretches, dances, then drops into the armchair
        room(T); floorGlow();
        let o;
        const sitT = 15.2;
        if (T < sitT) {
          const t = T - HOME, b = Math.abs(Math.sin(t * 5)), k = Math.sin(t * 5);
          o = { x: 640 + 30 * Math.sin(t * 1.3), f: 1, floor: FLOOR, lean: 0.05 * k, neck: -0.2, lL: [0.25 * k, -0.25 * b], lR: [-0.25 * k, -0.25 * (1 - b)], aL: [2.6 + 0.4 * k, 0.4], aR: [-2.6 + 0.4 * k, -0.4] };
          if (t < 1.5) { const s = eo(t / 1.5); o.aL = [lerp(0.2, 2.9, s), 0.2]; o.aR = [lerp(-0.2, -2.9, s), -0.2]; o.lL = [0.05, -0.05]; o.lR = [-0.05, -0.05]; o.lean = 0; }
        } else {
          const k = eio(prog(T, sitT, 0.7));
          o = { x: lerp(640, 420, k), f: -1, hipY: lerp(FLOOR - 153, FLOOR - 120, k), lean: lerp(0, -0.35, k), neck: lerp(-0.2, 0.15, k), lL: [lerp(0.05, 1.3, k), lerp(-0.05, -1.2, k)], lR: [lerp(-0.05, 1.5, k), lerp(-0.05, -1.4, k)], aL: [lerp(2.6, 2.7, k), lerp(0.4, 2.2, k)], aR: [lerp(-2.6, 2.5, k), lerp(-0.4, 2.3, k)] };
          if (k < 1) { o.f = 1; }
        }
        return { P: fig(o) };
      };

      // ---------------- one frame ----------------
      const scene = (T) => {
        T_ = T;
        // the close-up on the overthinker: needle and face
        const zin = eio(prog(T, 16.4, 0.6)) * (1 - eio(prog(T, 19.4, 0.6)));
        let zoom = null;
        if (zin > 0) { const o = otPose(T), h = headOf(o), tip = OT_TIP(T); zoom = { x: (h.head[0] + tip[0]) / 2, y: (h.head[1] + tip[1]) / 2 + 20, z: 1 + 1.7 * zin }; }
        let O, D;
        panel(TOPY, FLOOR_TOP, () => { O = overthinker(T); }, zoom);
        // fade the home scene in
        panel(BOTY, FLOOR_BOT, () => { D = doer(T); });
        if (T > HOME - 0.3 && T < HOME + 0.3) { g.save(); g.fillStyle = "rgba(0,0,0," + (1 - Math.abs(T - HOME) / 0.3) + ")"; g.fillRect(0, BOTY, 1080, PH); g.restore(); }
        // separators and labels (like a split stage)
        const la = (1 - prog(T, 19.6, 0.3)) * (1 - zin);
        g.save(); g.globalAlpha = la; g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(140, 1130, 800, 2); g.restore();
        txt("OVERTHINKER", MID, 1106, 22, "#d9dbe0", { ls: 6, a: la }); txt("DOER", MID, 1156, 22, "#d9dbe0", { ls: 6, a: la });
        // speech
        const say = (s, t0, dur, p, col) => { const k = prog(T, t0, dur); if (k > 0 && k < 1) txt(s, p[0], p[1], 20, col || "#e2e4e8", { ls: 1, box: "rgba(58,61,68,0.95)", a: Math.min(1, k * 8) * (1 - prog(k, 0.85, 0.15)) }); };
        if (zin < 0.05) {
          const oh = toScr(FLOOR_TOP, O.P.head);
          if (T < 1.6) { const k = eo(prog(T, 0.15, 0.3)) * (1 - prog(T, 1.4, 0.2)); txt("FLU SHOT", 300, 500, 26, "#ffffff", { ls: 5, a: k, box: "rgba(0,0,0,0.6)" }); }
          say("IS THAT FOR ME?", 1.3, 1.6, [oh[0] + 10, oh[1] - 70]);
          say("IT'S HUGE.", 4.3, 1.6, [oh[0] + 10, oh[1] - 70]);
          say("I FEEL DIZZY.", 7.6, 1.8, [oh[0] + 10, oh[1] - 70]);
          say("I CAN'T FEEL MY ARM.", 10.4, 1.8, [oh[0] + 20, oh[1] - 70]);
          say("OW!", 14.6, 1.3, [oh[0] + 10, oh[1] - 70], "#ffffff");
        }
        if (T < HOME) { const dh = toScr(FLOOR_BOT, D.P.head); say("THANKS.", 2.4, 1.2, [dh[0] - 10, dh[1] - 70]); }
        // the reveal lines
        if (T > 16.8 && T < 19.6) txt(tw("IT HASN'T TOUCHED HIM.", 16.8), MID, 520, 34, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.7)" });
        if (T > 17.6 && T < 19.6) txt(tw("HE WENT HOME.", 17.6), MID, 1260, 34, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.7)" });
        // the lesson
        const lesson = (s, t0, y, col, size) => txt(s, MID, y, size || 30, col || "#ffffff", { a: eo(prog(T, t0, 0.4)), ls: 2, glow: col ? 12 : 0, box: "rgba(0,0,0,0.8)" });
        if (T > 19.8) { lesson("WE SUFFER MORE IN IMAGINATION", 19.8, 1096, null, 30); lesson("THAN IN REALITY.", 20.1, 1150, GOLD, 34); txt("— SENECA", MID, 1200, 18, GREY, { ls: 4, a: eo(prog(T, 20.6, 0.4)) }); }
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
