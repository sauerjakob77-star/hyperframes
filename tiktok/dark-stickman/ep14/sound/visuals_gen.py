"""Dark Stickman 14 "The Shadow" (stacked split: top / bottom), 24 s.
Top, OVERTHINKER: a huge spider shadow on his bedroom wall at 2 AM; he freezes, hides under the blanket all night;
  at dawn the shadow fades and there is only a tiny spider on the night-light.
Bottom, DOER: same shadow; he flips the light switch, finds the tiny spider, carries it out of the window in a glass,
  sleeps, wakes rested. Ends on Seneca, Letters 13: "There are more things likely to frighten us than to crush us."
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

      // ---------------- two stacked panels ----------------
      const PS = 0.95, VW = 1080 / PS;
      const TOPY = 430, BOTY = 1170, PH = 680, FLOOR_TOP = 1040, FLOOR_BOT = 1780;
      const panel = (y0, floorY, fn, zoom) => {
        g.save(); g.beginPath(); g.rect(0, y0, 1080, PH); g.clip();
        g.translate(0, floorY); g.scale(PS, PS); g.translate(0, -FLOOR);
        if (zoom && zoom.z > 1) { g.translate(lerp(zoom.x, 568, zoom.k), lerp(zoom.y, FLOOR - 284, zoom.k)); g.scale(zoom.z, zoom.z); g.translate(-zoom.x, -zoom.y); }
        fn(); g.restore();
      };
      const toScr = (floorY, p) => [p[0] * PS, floorY + (p[1] - FLOOR) * PS];
      const floorGlow = () => { g.save(); const gr = g.createLinearGradient(0, 0, VW, 0); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.4, "rgba(255,255,255,0.3)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, FLOOR, VW, 3); g.restore(); };

      // ---------------- the room: bed, window, a night-light by the wall, a light switch ----------------
      const BX = 330, NLX = 790, NLY = FLOOR - 66, SWX = 650, SWY = FLOOR - 226;
      const room = (o) => { // o: moonU, dawn 0..1, lit 0..1 (ceiling light)
        g.save();
        // dawn and room light fill the room
        if (o.dawn > 0) { g.fillStyle = "rgba(255,170,110," + 0.10 * o.dawn + ")"; g.fillRect(0, FLOOR - 700, VW, 700); }
        if (o.lit > 0) { const gr = g.createRadialGradient(560, FLOOR - 640, 20, 560, FLOOR - 640, 900); gr.addColorStop(0, "rgba(255,225,170," + 0.30 * o.lit + ")"); gr.addColorStop(1, "rgba(255,225,170," + 0.08 * o.lit + ")"); g.fillStyle = gr; g.fillRect(0, FLOOR - 700, VW, 700); }
        // window
        const sky = o.dawn > 0 ? "rgb(" + Math.round(lerp(15, 255, o.dawn)) + "," + Math.round(lerp(29, 170, o.dawn)) + "," + Math.round(lerp(51, 110, o.dawn)) + ")" : "#0f1d33";
        g.fillStyle = sky; g.fillRect(110, FLOOR - 560, 200, 190);
        g.save(); g.beginPath(); g.rect(110, FLOOR - 560, 200, 190); g.clip();
        if (o.dawn < 1) { const mx = lerp(130, 290, o.moonU), my = FLOOR - 470 - 50 * Math.sin(o.moonU * Math.PI); g.globalAlpha = 1 - o.dawn; g.fillStyle = "#e8ecff"; g.shadowColor = "#e8ecff"; g.shadowBlur = 20; g.beginPath(); g.arc(mx, my, 16, 0, 7); g.fill(); g.shadowBlur = 0; g.fillStyle = "#0f1d33"; g.beginPath(); g.arc(mx + 7, my - 5, 14, 0, 7); g.fill(); g.globalAlpha = 1; }
        if (o.dawn > 0) { g.fillStyle = "rgba(255,230,150," + o.dawn + ")"; g.shadowColor = "#ffd27a"; g.shadowBlur = 30; g.beginPath(); g.arc(250, FLOOR - 380 - 60 * o.dawn, 30, 0, 7); g.fill(); }
        g.restore();
        g.strokeStyle = "#2a2d33"; g.lineWidth = 10; g.strokeRect(110, FLOOR - 560, 200, 190);
        g.beginPath(); g.moveTo(210, FLOOR - 560); g.lineTo(210, FLOOR - 370); g.stroke();
        // ceiling lamp (only shows when on)
        g.fillStyle = "#2a2d33"; g.fillRect(558, FLOOR - 700, 4, 90);
        g.fillStyle = o.lit > 0 ? "rgba(255,226,160," + (0.3 + 0.7 * o.lit) + ")" : "#3a3d44"; if (o.lit > 0) { g.shadowColor = "#ffdca0"; g.shadowBlur = 30 * o.lit; }
        g.beginPath(); g.moveTo(520, FLOOR - 600); g.quadraticCurveTo(560, FLOOR - 650, 600, FLOOR - 600); g.closePath(); g.fill(); g.shadowBlur = 0;
        // light switch
        g.fillStyle = "#3a3d44"; g.beginPath(); g.roundRect(SWX - 14, SWY - 22, 28, 44, 5); g.fill(); g.fillStyle = "#c9ccd2"; g.fillRect(SWX - 4, SWY - (o.lit > 0.5 ? 12 : 0), 8, 12);
        // bed
        g.fillStyle = "#2a2d33"; g.beginPath(); g.roundRect(70, FLOOR - 250, 24, 250, 8); g.fill();
        g.fillStyle = "#30343d"; g.beginPath(); g.roundRect(84, FLOOR - 96, 370, 30, 10); g.fill();
        g.fillStyle = "#3d424d"; g.beginPath(); g.roundRect(100, FLOOR - 118, 110, 26, 12); g.fill();
        g.fillStyle = "#24272d"; g.fillRect(90, FLOOR - 66, 360, 22); g.fillRect(430, FLOOR - 44, 14, 44);
        // night-light
        const nl = 1 - 0.7 * Math.max(o.lit, o.dawn);
        const glow = g.createRadialGradient(NLX, NLY - 200, 10, NLX, NLY - 200, 560); glow.addColorStop(0, "rgba(200,210,255," + 0.34 * nl + ")"); glow.addColorStop(1, "rgba(190,200,255,0)"); g.fillStyle = glow; g.fillRect(NLX - 600, FLOOR - 700, 1200, 700);
        g.fillStyle = "#e9e3d0"; g.shadowColor = "#fff2c8"; g.shadowBlur = 24 * nl; g.beginPath(); g.roundRect(NLX - 18, NLY - 16, 36, 32, 8); g.fill(); g.shadowBlur = 0;
        g.restore();
      };
      // the tiny spider sitting on the night-light
      const SPX = NLX + 4, SPY = NLY - 8;
      const tinySpider = (x, y, a) => {
        if (a <= 0) return; g.save(); g.globalAlpha = a; g.strokeStyle = "#111"; g.fillStyle = "#111"; g.lineWidth = 1.4; g.lineCap = "round";
        for (let i = 0; i < 4; i++) for (const s of [-1, 1]) { const ph = Math.sin(T_ * 7 + i) * 0.3; g.beginPath(); g.moveTo(x, y); g.lineTo(x + s * (4 + i * 0.6), y - 3 + i * 1.6 + ph); g.lineTo(x + s * (7 + i * 0.8), y + 1 + i * 1.8); g.stroke(); }
        g.beginPath(); g.ellipse(x, y, 2.6, 2.1, 0, 0, 7); g.fill(); g.beginPath(); g.arc(x, y - 2.8, 1.5, 0, 7); g.fill();
        g.restore();
      };
      // its huge shadow on the wall
      const bigShadow = (cx, cy, sc, a, T) => {
        if (a <= 0) return; g.save(); g.globalAlpha = a; g.strokeStyle = "rgba(4,4,8,0.92)"; g.fillStyle = "rgba(4,4,8,0.92)"; g.lineCap = "round"; g.lineJoin = "round";
        g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 18;
        g.lineWidth = 13 * sc;
        for (let i = 0; i < 4; i++) for (const s of [-1, 1]) {
          const ph = Math.sin(T * 2.3 + i * 1.3 + (s > 0 ? 0.7 : 0)) * 0.12 + Math.sin(T * 9 + i) * 0.03;
          const hx = cx + s * 34 * sc, hy = cy - 20 * sc + i * 16 * sc;
          const ang = (-0.95 + i * 0.55) + ph; // spread from up-out to down-out
          const kx = hx + s * Math.cos(ang) * 120 * sc, ky = hy + Math.sin(ang) * 120 * sc - 70 * sc;
          const fx = kx + s * 60 * sc, fy = ky + 150 * sc;
          g.beginPath(); g.moveTo(hx, hy); g.lineTo(kx, ky); g.lineTo(fx, fy); g.stroke();
        }
        g.beginPath(); g.ellipse(cx, cy + 40 * sc, 52 * sc, 64 * sc, 0, 0, 7); g.fill();
        g.beginPath(); g.ellipse(cx, cy - 30 * sc, 36 * sc, 32 * sc, 0, 0, 7); g.fill();
        g.restore();
      };

      // ---------------- poses ----------------
      const SIT_HIP = FLOOR - 81, STAND_HIP = FLOOR - 153;
      const sitPose = (x) => ({ x, f: 1, hipY: SIT_HIP, lean: 0, neck: 0, lL: [1.5, -1.5], lR: [1.4, -1.45], aL: [0.3, 0.3], aR: [0.2, 0.3] });
      const lump = (T, a, peek) => { // him hiding under the blanket, shaking
        if (a <= 0) return; const sh = 2.5 * Math.sin(T * 41);
        g.save(); g.globalAlpha = a; g.translate(sh, 0);
        g.fillStyle = "#4b5161"; g.beginPath(); g.moveTo(110, FLOOR - 92); g.bezierCurveTo(130, FLOOR - 200, 250, FLOOR - 190, 300, FLOOR - 150); g.bezierCurveTo(360, FLOOR - 140, 430, FLOOR - 130, 450, FLOOR - 92); g.closePath(); g.fill();
        g.strokeStyle = "#5c6374"; g.lineWidth = 3; g.beginPath(); g.moveTo(200, FLOOR - 176); g.quadraticCurveTo(260, FLOOR - 140, 320, FLOOR - 148); g.stroke();
        const ey = FLOOR - 150 + 6 * (1 - peek), blink = frac(T * 0.35) < 0.04 ? 0.2 : 1;
        g.fillStyle = "#fff"; g.shadowColor = "#fff"; g.shadowBlur = 10; [180, 206].forEach((x) => { g.beginPath(); g.ellipse(x + 40 * peek, ey, 6, 7 * blink, 0, 0, 7); g.fill(); });
        g.restore();
      };
      const clock = (T) => { const m = T < 5 ? 9 * T / 5 : 9 + 215 * Math.min(1, (T - 5) / 9); const tot = 2 * 60 + 14 + Math.floor(m); const h = Math.floor(tot / 60), mm = tot % 60; return h + ":" + String(mm).padStart(2, "0") + " AM"; };

      // ---------------- shadow path (same in both rooms until someone acts) ----------------
      const shadowOf = (T, grow) => ({ x: lerp(840, 760, grow), y: FLOOR - 360 + 20 * grow, s: 0.92 + 0.42 * grow });
      const DAWN = 14.0;

      // ---------------- top: the OVERTHINKER stays in the dark ----------------
      const HIDE = 5.4, OUT = 14.9;
      const overthinker = (T) => {
        const dawn = eio(prog(T, DAWN, 1.2));
        room({ moonU: prog(T, 0, 15), dawn, lit: 0 }); floorGlow();
        const grow = eo(prog(T, 1.0, 12)), sh = shadowOf(T, grow);
        bigShadow(sh.x, sh.y, sh.s, eo(prog(T, 0.2, 0.8)) * (1 - dawn), T);
        tinySpider(SPX, SPY, dawn);
        // sitting up, frozen, then under the blanket, then peeks out at dawn
        const hide = eio(prog(T, HIDE, 0.35)) * (1 - eio(prog(T, OUT, 0.35)));
        let P = null;
        if (hide < 1) {
          const o = sitPose(BX), fear = eo(prog(T, 1.2, 1.0));
          o.x += (T < OUT ? 1.5 + 2 * fear : 0) * Math.sin(T * 43); o.lean = -0.25 * fear; o.neck = -0.1 * fear;
          o.aL = [lerp(0.3, 1.3, fear), lerp(0.3, 1.9, fear)]; o.aR = [lerp(0.2, 1.2, fear), lerp(0.3, 2.0, fear)];
          if (T > OUT) { const k = eo(prog(T, OUT + 0.3, 0.6)); o.lean = lerp(-0.25, 0.25, k); o.neck = lerp(-0.1, 0.5, k); o.aL = [0.2, 0.3]; o.aR = [lerp(1.2, 0.9, k), lerp(2.0, 0.9, k)]; }
          o.a = 1 - hide; P = fig(o);
        }
        lump(T, hide, 0.5 + 0.5 * Math.sin(T * 0.9));
        return { P, hide };
      };

      // ---------------- bottom: the DOER turns on the light ----------------
      const ON = 3.4, OFF = 8.3;
      const holding = (h, a) => { if (a <= 0) return; g.save(); g.globalAlpha = a; g.strokeStyle = "rgba(220,235,255,0.8)"; g.lineWidth = 3; g.strokeRect(h[0] - 12, h[1] - 26, 24, 30); g.restore(); tinySpider(h[0], h[1] - 8, a); };
      const doer = (T) => {
        const lit = eo(prog(T, ON, 0.12)) * (1 - prog(T, OFF, 0.4)), dawn = eio(prog(T, DAWN, 1.2));
        room({ moonU: prog(T, 0, 15), dawn, lit }); floorGlow();
        const grow = eo(prog(T, 1.0, 12)), sh = shadowOf(T, grow);
        bigShadow(sh.x, sh.y, sh.s, eo(prog(T, 0.2, 0.8)) * (T < ON ? 1 : 0), T);
        const released = T > 6.3;
        tinySpider(SPX, SPY, T > ON && T < 4.55 ? 1 : 0);
        let o, carry = 0;
        if (T < 1.6) { o = sitPose(BX); o.neck = 0.1; }
        else if (T < 1.9) { const k = eo(prog(T, 1.6, 0.3)); o = { x: BX, f: 1, hipY: lerp(SIT_HIP, STAND_HIP, k), lean: 0, neck: 0, lL: [lerp(1.5, 0.05, k), lerp(-1.5, -0.05, k)], lR: [lerp(1.4, -0.05, k), lerp(-1.45, -0.05, k)], aL: [0.2, 0.2], aR: [0.2, 0.2] }; }
        else if (T < 2.9) o = Object.assign({ x: lerp(BX, 540, eio(prog(T, 1.9, 1.0))), f: 1, lean: 0.05, neck: 0 }, walk(T * 12, 1));
        else if (T < 3.7) { const k = Math.sin(Math.PI * prog(T, 2.95, 0.7)); o = { x: 540, f: 1, lean: 0, neck: -0.1, aL: [0.2, 0.2], aR: [lerp(0.2, 1.35, k), lerp(0.2, 0.1, k)] }; }
        else if (T < 4.2) o = Object.assign({ x: lerp(540, 712, eio(prog(T, 3.7, 0.5))), f: 1, lean: 0.05, neck: 0 }, walk(T * 12, 1));
        else if (T < 4.9) { const k = Math.sin(Math.PI * prog(T, 4.2, 0.7)); o = { x: 712, f: 1, hipY: lerp(STAND_HIP, FLOOR - 100, k), lean: 0.5 * k, neck: 0.4 * k, lL: [lerp(0.05, 1.2, k), lerp(-0.05, -2.0, k)], lR: [lerp(-0.05, 0.9, k), lerp(-0.05, -1.7, k)], aL: [0.2, 0.2], aR: [lerp(0.2, 0.9, k), lerp(0.2, 0.2, k)] }; carry = T > 4.55 ? 1 : 0; }
        else if (T < 5.9) { o = Object.assign({ x: lerp(712, 290, eio(prog(T, 4.9, 1.0))), f: -1, lean: 0.05, neck: 0 }, walk(T * 12, 1)); o.aR = [1.2, 0.3]; carry = 1; }
        else if (T < 7.2) { const k = eo(prog(T, 5.9, 0.4)) * (1 - eo(prog(T, 6.8, 0.4))); o = { x: 290, f: -1, lean: 0, neck: -0.2 * k, aL: [0.2, 0.2], aR: [lerp(1.2, 2.6, k), lerp(0.3, 0.1, k)] }; carry = T < 6.3 ? 1 : 0; }
        else if (T < 7.8) o = Object.assign({ x: lerp(290, BX, eio(prog(T, 7.2, 0.6))), f: 1, lean: 0.05, neck: 0 }, walk(T * 12, 0.6));
        else if (T < 8.2) { const k = eo(prog(T, 7.8, 0.4)); o = { x: BX, f: 1, hipY: lerp(STAND_HIP, SIT_HIP, k), lean: 0, neck: 0, lL: [lerp(0.05, 1.5, k), lerp(-0.05, -1.5, k)], lR: [lerp(-0.05, 1.4, k), lerp(-0.05, -1.45, k)], aL: [0.2, 0.3], aR: [0.2, 0.3] }; }
        else {
          // lies down and sleeps; wakes at dawn and stretches
          const lie = eio(prog(T, 8.2, 0.6)) * (1 - eio(prog(T, 15.0, 0.6)));
          o = sitPose(BX); o.lean = -1.36 * lie; o.aL = [0.3, 0.3]; o.aR = [0.2, 0.3];
          const st = eo(prog(T, 15.6, 0.6)); o.aL = [lerp(0.3, 2.9, st), lerp(0.3, 0.1, st)]; o.aR = [lerp(0.2, 2.7, st), lerp(0.3, 0.1, st)]; o.neck = -0.25 * st;
        }
        const P = fig(o);
        if (carry) holding(P.hR, 1);
        if (T > 6.3 && T < 8.0) { const q = prog(T, 6.3, 1.7); tinySpider(lerp(P.hR[0], 140, q), lerp(P.hR[1], FLOOR - 420, q) + 6 * Math.sin(q * 20), 1 - q); }
        if (T > 8.9 && T < 15.0) { for (let i = 0; i < 3; i++) { const q = frac(T * 0.4 + i / 3); txt("Z", P.head[0] + 30 + q * 50, P.head[1] - 40 - q * 90, 22 + q * 14, "#c9d4ff", { a: Math.sin(q * Math.PI) * 0.9, ls: 0 }); } }
        return { P };
      };

      // ---------------- one frame ----------------
      const REV = 16.4;
      const scene = (T) => {
        T_ = T;
        const zin = eio(prog(T, REV, 0.8)) * (1 - eio(prog(T, 19.4, 0.6)));
        let O, D;
        panel(TOPY, FLOOR_TOP, () => { O = overthinker(T); }, zin > 0 ? { x: SPX, y: SPY - 6, z: 1 + 5 * zin, k: zin } : null);
        panel(BOTY, FLOOR_BOT, () => { D = doer(T); });
        // clock over the top room
        if (zin < 0.05) txt(clock(T), 210, FLOOR_TOP - 590 * PS, 28, "#c9ccd2", { ls: 3, a: 0.9 });
        const la = (1 - prog(T, 19.6, 0.3)) * (1 - zin);
        g.save(); g.globalAlpha = la; g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(140, 1130, 800, 2); g.restore();
        txt("OVERTHINKER", MID, 1106, 22, "#d9dbe0", { ls: 6, a: la }); txt("DOER", MID, 1156, 22, "#d9dbe0", { ls: 6, a: la });
        const say = (s, t0, dur, p) => { const k = prog(T, t0, dur); if (k > 0 && k < 1) txt(s, p[0], p[1], 22, "#e2e4e8", { ls: 1, box: "rgba(58,61,68,0.95)", a: Math.min(1, k * 8) * (1 - prog(k, 0.85, 0.15)) }); };
        if (zin < 0.05) {
          const lumpHead = toScr(FLOOR_TOP, [200, FLOOR - 200]);
          const oh = O.P ? toScr(FLOOR_TOP, O.P.head) : lumpHead;
          say("WHAT IS THAT?", 1.3, 1.7, [oh[0] + 20, oh[1] - 70]);
          say("IT'S HUGE.", 3.4, 1.6, [oh[0] + 20, oh[1] - 70]);
          say("IT'S COMING.", 7.2, 1.8, [lumpHead[0] + 40, lumpHead[1] - 40]);
          say("DON'T. MOVE.", 10.6, 1.8, [lumpHead[0] + 40, lumpHead[1] - 40]);
          say("...THAT'S IT?", 15.4, 1.0, [oh[0] + 40, oh[1] - 70]);
        }
        const dh = toScr(FLOOR_BOT, D.P.head);
        say("HM.", 1.0, 0.9, [dh[0] + 10, dh[1] - 70]);
        say("OH. HI.", 4.4, 1.1, [dh[0], dh[1] - 70]);
        say("BYE, LITTLE GUY.", 6.0, 1.4, [dh[0] + 40, dh[1] - 80]);
        // the reveal
        if (T > 16.9 && T < 19.6) txt(tw("IT WAS THIS BIG.", 16.9), MID, 400, 34, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        if (T > 17.8 && T < 19.6) txt(tw("HE TURNED ON THE LIGHT.", 17.8), MID, 1240, 34, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        const lesson = (s, t0, y, col, size) => txt(s, MID, y, size || 30, col || "#ffffff", { a: eo(prog(T, t0, 0.4)), ls: 2, glow: col ? 12 : 0, box: "rgba(0,0,0,0.8)" });
        if (T > 19.8) { lesson("MORE THINGS FRIGHTEN US", 19.8, 1096, null, 30); lesson("THAN CRUSH US.", 20.1, 1150, GOLD, 34); txt("— SENECA", MID, 1200, 18, GREY, { ls: 4, a: eo(prog(T, 20.6, 0.4)) }); }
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
