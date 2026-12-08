"""Dark Stickman 16 "The Domino" (stacked split: top / bottom), 24 s, almost no words.
Top, OVERTHINKER: pushes a 110 m domino with everything he has (MOVED 0 CM), slides down; a 5 cm domino stands
  unnoticed by his feet - the reveal zooms back to it.
Bottom, DOER: flicks the 5 cm domino; each one topples the next, 1.5x bigger (20 dominoes, 5 cm -> 110 m), the camera
  pulls out to the giant crash. Fact: Lorne Whitehead (Am. J. Phys., 1983) - a domino can topple one about 1.5x its size.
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

      // ---------------- two stacked panels; inside each, a camera in millimetres (y negative = up) ----------------
      const PS = 0.95, VW = 1080 / PS;
      const TOPY = 430, BOTY = 1170, PH = 680, FLOOR_TOP = 1040, FLOOR_BOT = 1780;
      const panel = (y0, floorY, cam, fn) => {
        g.save(); g.beginPath(); g.rect(0, y0, 1080, PH); g.clip();
        g.translate(0, floorY); g.scale(PS, PS); g.translate(0, -FLOOR);
        // ground line across the whole panel
        g.save(); const gr = g.createLinearGradient(0, 0, VW, 0); gr.addColorStop(0, "rgba(255,255,255,0.05)"); gr.addColorStop(0.5, "rgba(255,255,255,0.35)"); gr.addColorStop(1, "rgba(255,255,255,0.05)"); g.fillStyle = gr; g.fillRect(0, FLOOR, VW, 3); g.restore();
        g.translate(VW / 2 + (cam.dx || 0), FLOOR + (cam.dy || 0)); g.scale(cam.s, cam.s); g.translate(-cam.x, 0);
        fn(cam); g.restore();
      };
      const MAN = 6; // stick-figure scale in mm units (about 1.9 m tall)

      // ---------------- the chain: each domino 1.5x the one before ----------------
      const N = 20, H0 = 50, RATIO = 1.5, TH = 0.17, GAP = 0.55, TC = Math.asin(GAP), TREST = 1.2;
      const DH = [], DW = [], DX = [], ST = [], DUR = [];
      (() => { let x = 0, t = 0.6; for (let k = 0; k < N; k++) { DH[k] = H0 * Math.pow(RATIO, k); DW[k] = TH * DH[k]; DX[k] = x; x += DW[k] + GAP * DH[k]; ST[k] = t; DUR[k] = k < N - 1 ? 0.25 + 0.04 * k : 2.0; t += DUR[k]; } })();
      const CRASH = ST[N - 1] + DUR[N - 1];
      const angles = (T) => {
        const A = new Array(N).fill(0);
        for (let k = N - 1; k >= 0; k--) {
          const p = prog(T, ST[k], DUR[k]);
          if (k === N - 1) { const q = p * p; A[k] = q * Math.PI / 2 - (T > CRASH ? 0.05 * Math.exp(-(T - CRASH) * 6) * Math.sin((T - CRASH) * 30) : 0); }
          else if (T < ST[k + 1]) A[k] = TC * p * p;
          else { const nxt = A[k + 1] / (k + 1 === N - 1 ? Math.PI / 2 : TREST); A[k] = TC + (TREST - TC) * clamp(nxt, 0, 1); }
        }
        return A;
      };
      const domino = (k, th, cam, glow) => {
        const h = DH[k], w = DW[k], px = DX[k] + w;
        g.save(); g.translate(px, 0); g.rotate(th);
        g.fillStyle = "#121419"; g.strokeStyle = glow ? "rgba(255,214,120,0.95)" : "rgba(235,238,245,0.9)"; g.lineWidth = 3 / cam.s; g.shadowColor = glow ? "#ffc94a" : "rgba(255,255,255,0.5)"; g.shadowBlur = glow ? 24 : 10;
        g.beginPath(); g.rect(-w, -h, w, h); g.fill(); g.stroke(); g.shadowBlur = 0;
        g.strokeStyle = "rgba(235,238,245,0.55)"; g.lineWidth = 2 / cam.s; g.beginPath(); g.moveTo(-w, -h / 2); g.lineTo(0, -h / 2); g.stroke();
        g.fillStyle = "rgba(240,242,248,0.85)"; [0.18, 0.32, 0.68, 0.82].forEach((f) => { g.beginPath(); g.arc(-w / 2, -h * f, Math.max(w * 0.16, 1.2 / cam.s), 0, 7); g.fill(); });
        g.restore();
      };
      const fmtH = (mm) => mm < 1000 ? Math.round(mm / 10) + " CM" : (mm < 10000 ? (mm / 1000).toFixed(1) : Math.round(mm / 1000)) + " M";
      const camBottom = (T) => {
        // continuous index of the domino now falling
        let a = 0; for (let k = 0; k < N; k++) if (T >= ST[k]) a = k + Math.min(1, (T - ST[k]) / DUR[k]);
        a = Math.min(a, N - 0.2) + eo(prog(T, CRASH, 2.5)) * 0.4;
        const ha = H0 * Math.pow(RATIO, a), k0 = Math.min(N - 1, Math.floor(a)), xa = DX[k0] + (a - k0) * (k0 < N - 1 ? DX[k0 + 1] - DX[k0] : DW[k0] + DH[k0] * 0.5);
        const s = Math.min(0.3, 716 / (1.7 * ha));
        const near = clamp((0.3 - s) / 0.25, 0, 1);
        const x = lerp(-250, xa + 0.45 * ha, eo(near) * 0.85 + 0.15 * Math.min(1, a / 3));
        const sh = T > CRASH && T < CRASH + 0.8 ? 10 * (1 - (T - CRASH) / 0.8) : 0;
        return { s, x, dx: sh * Math.sin(T * 70), dy: sh * Math.cos(T * 57), a };
      };

      // ---------------- bottom: the DOER flicks the smallest one ----------------
      const doer = (T, cam) => {
        const A = angles(T);
        for (let k = 0; k < N; k++) domino(k, A[k], cam, T > CRASH && k === N - 1);
        // him: crouched at the first domino, a flick, then he stands and watches; arms up at the crash
        const up = eo(prog(T, 1.3, 0.5));
        const flick = Math.sin(Math.PI * prog(T, 0.35, 0.35));
        const cheer = eo(prog(T, CRASH + 0.2, 0.5));
        const o = { x: lerp(-750, -560, up), f: 1, s: MAN, hipY: lerp(-300, -918, up), lean: lerp(1.0, 0.05, up), neck: lerp(0.35, 0, up) - 0.25 * cheer,
          lL: [lerp(1.9, 0.05, up), lerp(-1.9, -0.05, up)], lR: [lerp(1.75, -0.05, up), lerp(-1.95, -0.05, up)],
          aL: [lerp(-0.4, 0.2, up) + 2.6 * cheer, lerp(0.3, 0.3, up)], aR: [lerp(-0.75 + 0.15 * flick, 0.2, up) - 2.8 * cheer, lerp(0.0, 0.3, up)] };
        fig(o);
        // dust at the crash
        if (T > CRASH) { const u = T - CRASH, k = N - 1, x0 = DX[k] + DW[k], hit = x0 + DH[k]; g.save(); for (let i = 0; i < 40; i++) { const r = hash(i), q = hash(i + 50), d = (0.2 + r) * DH[k] * 0.5 * eo(Math.min(1, u / 1.6)); g.globalAlpha = 0.35 * Math.max(0, 1 - u / 3.5); g.fillStyle = "#c9ccd2"; g.beginPath(); g.arc(lerp(x0, hit, q) + (r - 0.5) * d, -d * 0.35 * q, DH[k] * (0.03 + 0.05 * r) * (1 + u), 0, 7); g.fill(); } g.restore(); }
        return A;
      };

      // ---------------- top: the OVERTHINKER pushes the biggest one, alone ----------------
      const GH = DH[N - 1], GW = DW[N - 1], TINY = -1700;
      const camTop = (T) => {
        const z = eio(prog(T, 3.0, 12.0)), back = eio(prog(T, 16.4, 0.9)) * (1 - eio(prog(T, 19.4, 0.6)));
        let s = Math.exp(lerp(Math.log(0.24), Math.log(716 / (1.6 * GH)), z)), x = lerp(-500, GW / 2 - 0.1 * GH, z);
        // the reveal: rush back down to the tiny domino by his feet
        s = Math.exp(lerp(Math.log(s), Math.log(2.2), back)); x = lerp(x, TINY + 180, back);
        return { s, x, dy: back * 0 };
      };
      const overthinker = (T, cam) => {
        // the giant: never moves
        g.save(); g.fillStyle = "#121419"; g.strokeStyle = "rgba(235,238,245,0.9)"; g.lineWidth = 3 / cam.s; g.shadowColor = "rgba(255,255,255,0.5)"; g.shadowBlur = 10;
        g.beginPath(); g.rect(0, -GH, GW, GH); g.fill(); g.stroke(); g.shadowBlur = 0; g.strokeStyle = "rgba(235,238,245,0.55)"; g.lineWidth = 2 / cam.s; g.beginPath(); g.moveTo(0, -GH / 2); g.lineTo(GW, -GH / 2); g.stroke();
        g.fillStyle = "rgba(240,242,248,0.85)"; [0.18, 0.32, 0.68, 0.82].forEach((f) => { g.beginPath(); g.arc(GW / 2, -GH * f, GW * 0.16, 0, 7); g.fill(); }); g.restore();
        // the tiny one he never looks at
        const glow = T > 16.6;
        g.save(); g.translate(TINY, 0); g.fillStyle = "#121419"; g.strokeStyle = glow ? "rgba(255,214,120,0.95)" : "rgba(235,238,245,0.9)"; g.lineWidth = 3 / cam.s; g.shadowColor = glow ? "#ffc94a" : "rgba(255,255,255,0.5)"; g.shadowBlur = glow ? 30 : 10;
        g.beginPath(); g.rect(-DW[0], -DH[0], DW[0], DH[0]); g.fill(); g.stroke(); g.shadowBlur = 0; g.fillStyle = "rgba(240,242,248,0.85)"; [0.18, 0.32, 0.68, 0.82].forEach((f) => { g.beginPath(); g.arc(-DW[0] / 2, -DH[0] * f, DW[0] * 0.16, 0, 7); g.fill(); }); g.restore();
        // him: pushing with everything, then sliding down to sit against it
        const tired = eio(prog(T, 10.0, 1.2)), sh = (1 - tired) * 18 * Math.sin(T * 47);
        const o = { x: lerp(-960, -620, tired) + sh, f: 1, s: MAN, floor: -0.001, lean: lerp(0.55, -0.15, tired), neck: lerp(0.1, 0.5, tired),
          lL: [lerp(-0.55, 1.45, tired), lerp(0.1, -0.05, tired)], lR: [lerp(0.15, 1.35, tired), lerp(-0.35, 0.05, tired)],
          aL: [lerp(1.5, 0.6, tired), lerp(0.1, 0.4, tired)], aR: [lerp(1.6, 0.5, tired), lerp(0.0, 0.5, tired)] };
        if (tired > 0) { o.hipY = lerp(-918, -70, tired); o.floor = undefined; }
        fig(o);
        // sweat
        if (T > 2 && T < 11) { g.save(); g.fillStyle = "rgba(150,210,255,0.85)"; for (let i = 0; i < 2; i++) { const q = frac(T * 1.1 + i / 2); g.beginPath(); g.ellipse(o.x + 300 + i * 120, -1500 + q * 400, 22, 32, 0, 0, 7); g.fill(); } g.restore(); }
      };

      // ---------------- one frame ----------------
      const scene = (T) => {
        T_ = T;
        const ct = camTop(T), cb = camBottom(T);
        panel(TOPY, FLOOR_TOP, ct, (cam) => overthinker(T, cam));
        panel(BOTY, FLOOR_BOT, cb, (cam) => doer(T, cam));
        if (T > CRASH && T < CRASH + 0.25) { g.save(); g.fillStyle = "rgba(255,240,200," + 0.35 * (1 - (T - CRASH) / 0.25) + ")"; g.fillRect(0, BOTY, 1080, PH); g.restore(); }
        // the only words: two numbers
        const la = 1 - prog(T, 19.6, 0.3), lb = la * (1 - eio(prog(T, 16.4, 0.4)));
        txt("MOVED  0 CM", 40, TOPY + 44, 30, RED, { al: "left", ls: 4, a: lb });
        let ai = 0; for (let k = 0; k < N; k++) if (T >= ST[k]) ai = k;
        txt("HEIGHT  " + fmtH(DH[ai]), 40, BOTY + 44, 30, ai === N - 1 && T > CRASH ? GOLD : "#e4e6ea", { al: "left", ls: 4, a: la });
        g.save(); g.globalAlpha = la; g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(140, 1130, 800, 2); g.restore();
        txt("OVERTHINKER", MID, 1106, 22, "#d9dbe0", { ls: 6, a: la }); txt("DOER", MID, 1156, 22, "#d9dbe0", { ls: 6, a: la });
        // the reveal and the fact
        if (T > 17.0 && T < 19.6) txt(tw("IT STARTS SMALL.", 17.0), MID, 400, 36, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        const lesson = (s, t0, y, col, size) => txt(s, MID, y, size || 30, col || "#ffffff", { a: eo(prog(T, t0, 0.4)), ls: 2, glow: col ? 12 : 0, box: "rgba(0,0,0,0.8)" });
        if (T > 19.8) { lesson("EVERY DOMINO CAN TOPPLE", 19.8, 1096, null, 30); lesson("ONE 1.5x ITS SIZE.", 20.1, 1150, GOLD, 34); txt("— LORNE WHITEHEAD, 1983", MID, 1200, 18, GREY, { ls: 4, a: eo(prog(T, 20.6, 0.4)) }); }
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
