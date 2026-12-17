"""Dark Stickman 15 "The Interview" (stacked split: top / bottom), 24 s.
Top, OVERTHINKER: rehearses his intro in front of the mirror, line after line struck out, REHEARSAL 1..47 while the
  clock runs past 10:00; then he texts "sorry, something came up. can we reschedule?" and sits down.
Bottom, DOER: walks into the interview, stammers ("UH- HI. I'M SAM."), "I'M NERVOUS. BUT I LEARN FAST.", gets hired,
  then DAY 1 at his own desk. Ends on Woody Allen: "Showing up is 80 percent of life."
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
      const GOLD = "#ffc94a", RED = "#ff5a4e", GREY = "#8a8f99", BLUE = "#2f7fd8";
      const frac = (x) => x - Math.floor(x);
      let T_ = 0;
      const tw = (s, t0, cps) => s.slice(0, Math.max(0, Math.floor((T_ - t0) * (cps || 22))));
      const wrap = (s, n) => { const w = s.split(" "), L = []; let cur = ""; for (const x of w) { if ((cur + " " + x).trim().length > n) { L.push(cur); cur = x; } else cur = (cur + " " + x).trim(); } if (cur) L.push(cur); return L; };

      // ---------------- two stacked panels ----------------
      const PS = 0.95, VW = 1080 / PS;
      const TOPY = 430, BOTY = 1170, PH = 680, FLOOR_TOP = 1040, FLOOR_BOT = 1780;
      const panel = (y0, floorY, fn) => {
        g.save(); g.beginPath(); g.rect(0, y0, 1080, PH); g.clip();
        g.translate(0, floorY); g.scale(PS, PS); g.translate(0, -FLOOR);
        fn(); g.restore();
      };
      const toScr = (floorY, p) => [p[0] * PS, floorY + (p[1] - FLOOR) * PS];
      const floorGlow = () => { g.save(); const gr = g.createLinearGradient(0, 0, VW, 0); gr.addColorStop(0, "rgba(255,255,255,0)"); gr.addColorStop(0.4, "rgba(255,255,255,0.3)"); gr.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = gr; g.fillRect(0, FLOOR, VW, 3); g.restore(); };
      const SIT_HIP = FLOOR - 81, STAND_HIP = FLOOR - 153;
      const sitPose = (x, f) => ({ x, f: f || 1, hipY: SIT_HIP, lean: 0, neck: 0, lL: [1.5, -1.5], lR: [1.4, -1.45], aL: [0.3, 0.3], aR: [0.2, 0.3] });
      const bed = () => { g.save(); g.fillStyle = "#2a2d33"; g.beginPath(); g.roundRect(70, FLOOR - 250, 24, 250, 8); g.fill(); g.fillStyle = "#30343d"; g.beginPath(); g.roundRect(84, FLOOR - 96, 370, 30, 10); g.fill(); g.fillStyle = "#3d424d"; g.beginPath(); g.roundRect(100, FLOOR - 118, 110, 26, 12); g.fill(); g.fillStyle = "#24272d"; g.fillRect(90, FLOOR - 66, 360, 22); g.fillRect(430, FLOOR - 44, 14, 44); g.restore(); };

      // ---------------- top: the OVERTHINKER rehearses in front of the mirror ----------------
      const MX0 = 690, MX1 = 880, MY0 = FLOOR - 430, MY1 = FLOOR - 16; // mirror; the glass plane is its left edge
      const mirror = () => { g.save(); const gr = g.createLinearGradient(MX0, MY0, MX1, MY1); gr.addColorStop(0, "#1a2233"); gr.addColorStop(1, "#0d121c"); g.fillStyle = gr; g.beginPath(); g.roundRect(MX0, MY0, MX1 - MX0, MY1 - MY0, 14); g.fill(); g.strokeStyle = "#4a4f5a"; g.lineWidth = 10; g.stroke(); g.strokeStyle = "rgba(255,255,255,0.12)"; g.lineWidth = 6; g.beginPath(); g.moveTo(MX0 + 30, MY0 + 40); g.lineTo(MX0 + 80, MY0 + 10); g.stroke(); g.beginPath(); g.moveTo(MX0 + 30, MY0 + 90); g.lineTo(MX0 + 120, MY0 + 30); g.stroke(); g.restore(); };
      const reflect = (o) => { g.save(); g.beginPath(); g.roundRect(MX0 + 5, MY0 + 5, MX1 - MX0 - 10, MY1 - MY0 - 10, 10); g.clip(); const r = Object.assign({}, o, { x: 800 - (o.x - 560) * 0.6, s: 0.86, hipY: o.hipY != null ? FLOOR - 20 - (FLOOR - o.hipY) * 0.86 : null, floor: FLOOR - 20, f: -(o.f || 1), col: "#9fb0d0", glowCol: "rgba(140,170,230,0.35)", a: 0.55 }); fig(r); g.restore(); };
      const LINES = [["hi! i'm alex, and i'm really passionate about", 16, 0.3], ["hello. my name is alex. i", 14, 0.4], ["good morning! thank you for having", 18, 0.3]];
      const FAST = ["hi, i'm-", "my greatest weakness is", "i'm a team player who", "hello.", "so, about me...", "hi. alex. hi.", "thank you for", "i'm a fast le-", "good mor-", "my name is"];
      const SCHED = (() => { let t = 0.4; return LINES.map(([s, c, h]) => { const o = { s, c, t0: t, t1: t + s.length / c }; o.t2 = o.t1 + h; o.t3 = o.t2 + 0.35; t = o.t3 + 0.15; return o; }); })();
      const LAPSE0 = SCHED[2].t3 + 0.1, LAPSE1 = 13.0, PHONE = 13.0, SENT = 15.6;
      const speech = (T) => { // what he says right now, and which rehearsal it is
        for (let i = 0; i < SCHED.length; i++) { const o = SCHED[i]; if (T >= o.t0 && T < o.t3) return { s: T < o.t1 ? o.s.slice(0, Math.floor((T - o.t0) * o.c)) : o.s, n: i + 1, strike: prog(T, o.t2, 0.35), talking: T < o.t1 }; if (T < o.t0) return { s: "", n: i + 1, strike: 0, talking: false }; }
        if (T < LAPSE1) { const u = prog(T, LAPSE0, LAPSE1 - LAPSE0), n = 4 + Math.floor(43 * Math.pow(u, 0.8)); const step = 0.42 - 0.22 * u, k = Math.floor((T - LAPSE0) / step), q = frac((T - LAPSE0) / step); return { s: FAST[k % FAST.length], n: Math.min(47, n), strike: prog(q, 0.55, 0.45), talking: q < 0.55, lapse: true }; }
        return { s: "", n: 47, strike: 0, talking: false };
      };
      const clockTop = (T) => { const m = T < LAPSE0 ? 9 * T / LAPSE0 : T < LAPSE1 ? 9 + 150 * (T - LAPSE0) / (LAPSE1 - LAPSE0) : 159 + 19 * prog(T, LAPSE1, 3.0) + 14 * prog(T, 16, 2); const tot = 7 * 60 + 2 + Math.floor(m), h = Math.floor(tot / 60), mm = tot % 60; return { s: h + ":" + String(mm).padStart(2, "0") + " AM", late: tot >= 600 }; };
      const TX = 70;
      const bigText = (sp, y, a) => {
        const L = sp.s ? wrap(sp.s, 18) : [];
        L.forEach((l, i) => txt(l, TX, y + i * 54, 40, "#f4f6fa", { al: "left", ls: 0, a: a * (1 - sp.strike * 0.85), glow: 10 }));
        if (sp.strike > 0) { g.save(); g.strokeStyle = RED; g.lineWidth = 5; g.globalAlpha = a * (1 - prog(sp.strike, 0.7, 0.3)); L.forEach((l, i) => { const w = l.length * 24 * Math.min(1, sp.strike * 2); g.beginPath(); g.moveTo(TX - 6, y + i * 54); g.lineTo(TX + w, y + i * 54); g.stroke(); }); g.restore(); }
      };
      const overthinker = (T) => {
        spot(560, 1, 300); floorGlow(); bed(); mirror();
        const sp = speech(T);
        let o;
        if (T < PHONE) {
          const t = sp.lapse ? 2.2 : 1, talk = sp.talking ? 1 : 0;
          o = { x: 560, f: 1, lean: 0.04, neck: 0.05, aL: [0.25 + 0.15 * talk * Math.sin(T * 6 * t), 0.4], aR: [0.5 + 0.45 * talk * Math.sin(T * 5 * t + 1), 0.9 + 0.4 * talk * Math.sin(T * 7 * t)] };
          if (sp.strike > 0) { const k = Math.sin(Math.PI * sp.strike); o.aR = [lerp(o.aR[0], 2.4, k), lerp(o.aR[1], 1.6, k)]; o.neck = 0.05 + 0.3 * k; }
        } else if (T < SENT + 0.2) { const k = eo(prog(T, PHONE, 0.3)); o = { x: 560, f: 1, lean: 0.06, neck: 0.35 * k, aL: [lerp(0.25, 0.35, k), lerp(0.4, 1.75, k)], aR: [lerp(0.5, 0.25, k), lerp(0.9, 1.85, k) + (T > PHONE + 0.3 && T < SENT ? 0.07 * Math.sin(T * 38) : 0)] }; }
        else if (T < 16.2) o = Object.assign({ x: lerp(560, 340, eio(prog(T, SENT + 0.2, 0.5))), f: -1, lean: 0.05, neck: 0.2 }, walk(T * 12, 0.7));
        else { const k = eo(prog(T, 16.2, 0.3)); o = { x: 340, f: 1, hipY: lerp(STAND_HIP, SIT_HIP, k), lean: 0.25 * k, neck: 0.55 * k, lL: [lerp(0.05, 1.5, k), lerp(-0.05, -1.5, k)], lR: [lerp(-0.05, 1.4, k), lerp(-0.05, -1.45, k)], aL: [0.6, 0.9], aR: [0.5, 1.0] }; }
        reflect(o);
        const P = fig(o);
        if (T >= PHONE && T < SENT + 0.2) { const h = [(P.hL[0] + P.hR[0]) / 2 + 6, (P.hL[1] + P.hR[1]) / 2 - 6]; g.save(); g.translate(h[0], h[1]); g.rotate(-0.5); g.fillStyle = "#1b1e24"; g.beginPath(); g.roundRect(-11, -18, 22, 36, 5); g.fill(); g.shadowColor = "#9fd0ff"; g.shadowBlur = 18; g.fillStyle = "rgba(170,215,255,1)"; g.beginPath(); g.roundRect(-8, -14, 16, 28, 3); g.fill(); g.restore(); }
        // the words: counter, clock, what he says / types
        const ck = clockTop(T);
        txt("REHEARSAL " + sp.n, TX, FLOOR - 600, 34, sp.lapse || sp.n >= 47 ? RED : "#e4e6ea", { al: "left", ls: 5 });
        txt(ck.s, TX, FLOOR - 556, 26, ck.late ? RED : GREY, { al: "left", ls: 3 });
        if (sp.lapse) txt("TIME-LAPSE ▸▸", TX + 300, FLOOR - 556, 18, GREY, { al: "left", ls: 3, a: 0.7 });
        if (T < PHONE) bigText(sp, FLOOR - 480, 1);
        else if (T < SENT) { const s = "sorry, something came up. can we reschedule?".slice(0, Math.max(0, Math.floor((T - PHONE - 0.3) * 20))); const L = s ? wrap(s, 18) : [""]; L.forEach((l, i) => txt(l, TX, FLOOR - 480 + i * 54, 40, "#f4f6fa", { al: "left", ls: 0, glow: 10 })); if (frac(T * 1.6) < 0.55) { g.fillStyle = "#9fd0ff"; g.fillRect(TX + L[L.length - 1].length * 24 + 4, FLOOR - 504 + (L.length - 1) * 54, 4, 48); } }
        else { const k = prog(T, SENT, 0.25), L = wrap("sorry, something came up. can we reschedule?", 16), w = 16 * 19.6 + 40, h = L.length * 42 + 26; g.save(); g.globalAlpha = Math.min(1, k * 2); g.fillStyle = BLUE; g.shadowColor = "rgba(47,127,216,0.6)"; g.shadowBlur = 20; g.beginPath(); g.roundRect(TX, FLOOR - 510, w, h, 22); g.fill(); g.restore(); L.forEach((l, i) => txt(l, TX + 20, FLOOR - 476 + i * 42, 32, "#ffffff", { al: "left", ls: 0, w: 700, a: Math.min(1, k * 2) })); txt("Sent", TX + w, FLOOR - 510 + h + 22, 20, GREY, { al: "right", ls: 2, a: prog(T, SENT + 0.3, 0.3) }); }
        return { P };
      };

      // ---------------- bottom: the DOER just goes ----------------
      const office = () => {
        g.save();
        const glow = g.createRadialGradient(600, FLOOR - 300, 20, 600, FLOOR - 300, 600); glow.addColorStop(0, "rgba(220,230,255,0.13)"); glow.addColorStop(1, "rgba(220,230,255,0)"); g.fillStyle = glow; g.fillRect(0, FLOOR - 700, VW, 700);
        // door, wall clock at 10:00, plant
        g.fillStyle = "#24272d"; g.fillRect(40, FLOOR - 330, 150, 330); g.fillStyle = "#8a8f99"; g.beginPath(); g.arc(165, FLOOR - 160, 7, 0, 7); g.fill();
        g.fillStyle = "#e9ecf2"; g.beginPath(); g.arc(600, FLOOR - 520, 44, 0, 7); g.fill(); g.strokeStyle = "#3a3d44"; g.lineWidth = 6; g.stroke();
        g.strokeStyle = "#1b1e24"; g.lineWidth = 5; g.lineCap = "round"; g.beginPath(); g.moveTo(600, FLOOR - 520); g.lineTo(600, FLOOR - 554); g.moveTo(600, FLOOR - 520); g.lineTo(579, FLOOR - 532); g.stroke();
        g.save(); g.translate(600, FLOOR - 520); g.rotate(-Math.PI / 2 * 2 / 3 * 0); g.restore();
        g.fillStyle = "#2f4a36"; for (let i = 0; i < 5; i++) { g.beginPath(); g.ellipse(1040 + (i - 2) * 14, FLOOR - 150 - Math.abs(i - 2) * -10 - 40, 14, 44, (i - 2) * 0.35, 0, 7); g.fill(); } g.fillStyle = "#3a3d44"; g.fillRect(1010, FLOOR - 110, 60, 110);
        g.restore();
      };
      const desk = (x0, x1, front) => { g.save(); g.fillStyle = "#3a3d44"; g.beginPath(); g.roundRect(x0, FLOOR - 146, x1 - x0, 16, 6); g.fill(); if (front) { g.fillStyle = "#2c2f36"; g.fillRect(x0 + 10, FLOOR - 130, x1 - x0 - 20, 130); } else { g.fillRect(x0 + 10, FLOOR - 130, 12, 130); g.fillRect(x1 - 22, FLOOR - 130, 12, 130); } g.restore(); };
      const chair = (x, f) => { g.save(); g.fillStyle = "#3a3d44"; g.fillRect(x - 42, FLOOR - 84, 84, 12); g.fillRect(x - f * 42 - 6, FLOOR - 220, 12, 220); g.fillRect(x + f * 34 - 5, FLOOR - 72, 10, 72); g.restore(); };
      const BOSS = "#b9bec8";
      const tie = (P, f) => { g.save(); g.fillStyle = "#c0392b"; g.beginPath(); g.moveTo(P.sho[0] - 7, P.sho[1] + 4); g.lineTo(P.sho[0] + 7, P.sho[1] + 4); g.lineTo(P.sho[0] + 4 * f, P.sho[1] + 50); g.lineTo(P.sho[0] - 4 + 4 * f, P.sho[1] + 50); g.closePath(); g.fill(); g.restore(); };
      const HIRE = 10.0, DAY1 = 12.2;
      const doer = (T) => {
        if (T >= DAY1) {
          // first day: his own desk, laptop glowing, a NEW badge
          office(); floorGlow(); chair(420, 1); desk(530, 760, false);
          const o = sitPose(430, 1); o.lean = 0.12; o.neck = 0.15; o.aL = [1.1, 0.6 + 0.08 * Math.sin(T * 30)]; o.aR = [1.25, 0.45 + 0.08 * Math.sin(T * 30 + 1.5)];
          const P = fig(o);
          g.save(); g.fillStyle = "#1b1e24"; g.save(); g.translate(640, FLOOR - 150); g.rotate(-0.25); g.fillRect(-4, -70, 8, 70); g.restore(); g.fillStyle = "#1b1e24"; g.fillRect(560, FLOOR - 156, 110, 10);
          g.translate(640, FLOOR - 150); g.rotate(-0.25); g.fillStyle = "rgba(160,210,255,0.95)"; g.shadowColor = "#9fd0ff"; g.shadowBlur = 24; g.fillRect(-2, -66, 6, 62); g.restore();
          g.save(); g.fillStyle = "#ffc94a"; g.fillRect(P.sho[0] + 4, P.sho[1] + 36, 22, 14); g.restore();
          g.fillStyle = "#e9e3d8"; g.beginPath(); g.roundRect(706, FLOOR - 176, 28, 30, 5); g.fill();
          const u = T - DAY1; if (u < 3.4) txt("DAY 1", 160, FLOOR - 600, 26, "#d9dbe0", { ls: 6, a: eo(prog(u, 0.2, 0.4)) * (1 - prog(u, 2.8, 0.5)) });
          return { P, B: null };
        }
        office(); floorGlow(); chair(420, 1);
        // the interviewer behind the desk
        const bk = eio(prog(T, HIRE, 0.4));
        const bo = { x: lerp(820, 790, bk), f: -1, hipY: lerp(SIT_HIP, STAND_HIP, bk), lean: 0.05, neck: 0.05, lL: [lerp(1.5, 0.05, bk), lerp(-1.5, -0.05, bk)], lR: [lerp(1.4, -0.05, bk), lerp(-1.45, -0.05, bk)], aL: [0.5, 1.2], aR: [0.4, 1.3], col: BOSS, glowCol: "rgba(185,190,200,0.4)" };
        const shake = Math.sin(Math.PI * prog(T, HIRE + 0.4, 1.4));
        if (shake > 0) bo.aR = [lerp(0.4, 1.35, shake), lerp(1.3, 0.15 + 0.1 * Math.sin(T * 18), shake)];
        const B = fig(bo); tie(B, -1);
        desk(560, 760, true);
        // him
        let o;
        if (T < 1.0) o = Object.assign({ x: lerp(-80, 400, eo(T / 1.0)), f: 1, lean: 0.06, neck: 0.1 }, walk(T * 13, 1));
        else if (T < 1.3) { const k = eo(prog(T, 1.0, 0.3)); o = { x: lerp(400, 420, k), f: 1, hipY: lerp(STAND_HIP, SIT_HIP, k), lean: 0, neck: 0, lL: [lerp(0.05, 1.5, k), lerp(-0.05, -1.5, k)], lR: [lerp(-0.05, 1.4, k), lerp(-0.05, -1.45, k)], aL: [0.3, 0.3], aR: [0.2, 0.3] }; }
        else if (T < HIRE) { o = sitPose(420, 1); o.x += T > 3.2 && T < 4.6 ? 1.5 * Math.sin(T * 40) : 0; if (T > 4.8 && T < 6.6) o.aR = [0.6 + 0.3 * Math.sin(T * 5), 1.0]; if (T > 8.7 && T < 9.8) { o.lean = 0.1; o.neck = -0.1; } }
        else { const k = eio(prog(T, HIRE, 0.4)); o = { x: lerp(420, 520, k), f: 1, hipY: lerp(SIT_HIP, STAND_HIP, k), lean: 0.05, neck: 0, lL: [lerp(1.5, 0.05, k), lerp(-1.5, -0.05, k)], lR: [lerp(1.4, -0.05, k), lerp(-1.45, -0.05, k)], aL: [0.2, 0.3], aR: [lerp(0.2, 1.35, shake), lerp(0.3, 0.15 + 0.1 * Math.sin(T * 18), shake)] };
          if (T > HIRE + 1.6) { const j = eo(prog(T, HIRE + 1.6, 0.3)); o.aL = [lerp(0.2, 2.8, j), 0.1]; o.aR = [lerp(o.aR[0], -2.8, j), -0.1]; o.hipY -= 30 * Math.abs(Math.sin(Math.PI * prog(T, HIRE + 1.7, 0.4))); }
        }
        const P = fig(o);
        if (T > 3.2 && T < 4.8) { g.save(); g.fillStyle = "rgba(150,210,255,0.85)"; const q = frac(T * 1.2); g.beginPath(); g.ellipse(P.head[0] - 28, P.head[1] - 18 + q * 40, 4, 6, 0, 0, 7); g.fill(); g.restore(); }
        return { P, B };
      };

      // ---------------- one frame ----------------
      const REV = 16.4;
      const scene = (T) => {
        T_ = T;
        let O, D;
        panel(TOPY, FLOOR_TOP, () => { O = overthinker(T); });
        panel(BOTY, FLOOR_BOT, () => { D = doer(T); });
        if (T > DAY1 - 0.3 && T < DAY1 + 0.3) { g.save(); g.fillStyle = "rgba(0,0,0," + (1 - Math.abs(T - DAY1) / 0.3) + ")"; g.fillRect(0, BOTY, 1080, PH); g.restore(); }
        const la = 1 - prog(T, 19.6, 0.3);
        g.save(); g.globalAlpha = la; g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(140, 1130, 800, 2); g.restore();
        txt("OVERTHINKER", MID, 1106, 22, "#d9dbe0", { ls: 6, a: la }); txt("DOER", MID, 1156, 22, "#d9dbe0", { ls: 6, a: la });
        const say = (s, t0, dur, p, col) => { const k = prog(T, t0, dur); if (k > 0 && k < 1) txt(s, p[0], p[1], 22, col || "#e2e4e8", { ls: 1, box: "rgba(58,61,68,0.95)", a: Math.min(1, k * 8) * (1 - prog(k, 0.85, 0.15)) }); };
        const oh = toScr(FLOOR_TOP, O.P.head);
        say("WHAT IF I BLANK?", 3.2, 1.6, [oh[0] + 150, oh[1] - 70]);
        say("NOT READY YET.", 6.4, 1.6, [oh[0] + 150, oh[1] - 70]);
        say("ONE MORE TIME.", 9.8, 1.4, [oh[0] + 150, oh[1] - 70]);
        say("AGAIN.", 11.6, 1.2, [oh[0] + 150, oh[1] - 70]);
        if (T < DAY1) {
          const dh = toScr(FLOOR_BOT, D.P.head), bh = toScr(FLOOR_BOT, D.B.head);
          say("TELL ME ABOUT YOURSELF.", 1.5, 1.7, [Math.min(860, bh[0] - 60), bh[1] - 70]);
          say("UH- HI. I'M SAM.", 3.3, 1.4, [dh[0] + 30, dh[1] - 70]);
          say("I'M NERVOUS. BUT I LEARN FAST.", 4.8, 1.9, [dh[0] + 120, dh[1] - 70]);
          say("WHEN CAN YOU START?", 7.0, 1.6, [Math.min(860, bh[0] - 40), bh[1] - 70]);
          say("TODAY?", 8.7, 1.1, [dh[0] + 20, dh[1] - 70]);
          say("YOU'RE HIRED.", HIRE + 0.5, 1.5, [Math.min(860, bh[0] - 30), bh[1] - 80], "#ffffff");
        }
        // the reveal
        if (T > 16.8 && T < 19.6) txt(tw("HE PRACTICED 47 TIMES.", 16.8), MID, 400, 34, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        if (T > 17.8 && T < 19.6) txt(tw("HE SHOWED UP ONCE.", 17.8), MID, 1240, 34, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        const lesson = (s, t0, y, col, size) => txt(s, MID, y, size || 30, col || "#ffffff", { a: eo(prog(T, t0, 0.4)), ls: 2, glow: col ? 12 : 0, box: "rgba(0,0,0,0.8)" });
        if (T > 19.8) { lesson("SHOWING UP IS", 19.8, 1096, null, 30); lesson("80 PERCENT OF LIFE.", 20.1, 1150, GOLD, 34); txt("— WOODY ALLEN", MID, 1200, 18, GREY, { ls: 4, a: eo(prog(T, 20.6, 0.4)) }); }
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
