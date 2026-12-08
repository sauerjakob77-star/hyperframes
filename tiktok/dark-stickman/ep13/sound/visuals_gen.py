"""Dark Stickman 13 "The Text" (stacked split: top / bottom), 24 s.
Top, OVERTHINKER: on his bed at night, writes a message to her and deletes it, draft after draft, while the
  clock runs to 3:17 AM; falls asleep with "hey" unsent.
Bottom, DOER: types "hey :) coffee tomorrow?" and sends; she answers YES; next day they laugh in a cafe.
Reveal: her room, 3:17 AM - she had 9 drafts too. Ends on Wayne Gretzky: "You miss 100% of the shots you don't take."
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

      // ---------------- the bedroom ----------------
      const BX = 330; // where he sits on the bed edge
      const bedroom = (moonU) => {
        g.save();
        // window with the moon crossing it (time passing)
        g.fillStyle = "#0f1d33"; g.fillRect(110, FLOOR - 560, 200, 190);
        g.save(); g.beginPath(); g.rect(110, FLOOR - 560, 200, 190); g.clip();
        const mx = lerp(130, 290, moonU), my = FLOOR - 470 - 50 * Math.sin(moonU * Math.PI);
        g.fillStyle = "#e8ecff"; g.shadowColor = "#e8ecff"; g.shadowBlur = 20; g.beginPath(); g.arc(mx, my, 16, 0, 7); g.fill();
        g.shadowBlur = 0; g.fillStyle = "#0f1d33"; g.beginPath(); g.arc(mx + 7, my - 5, 14, 0, 7); g.fill();
        g.restore();
        g.strokeStyle = "#2a2d33"; g.lineWidth = 10; g.strokeRect(110, FLOOR - 560, 200, 190);
        g.beginPath(); g.moveTo(210, FLOOR - 560); g.lineTo(210, FLOOR - 370); g.stroke();
        // bed
        g.fillStyle = "#2a2d33"; g.beginPath(); g.roundRect(70, FLOOR - 250, 24, 250, 8); g.fill();
        g.fillStyle = "#30343d"; g.beginPath(); g.roundRect(84, FLOOR - 96, 370, 30, 10); g.fill();
        g.fillStyle = "#3d424d"; g.beginPath(); g.roundRect(100, FLOOR - 118, 110, 26, 12); g.fill();
        g.fillStyle = "#24272d"; g.fillRect(90, FLOOR - 66, 360, 22); g.fillRect(430, FLOOR - 44, 14, 44);
        g.restore();
      };
      const phoneGlow = (p, a) => {
        g.save(); const gr = g.createRadialGradient(p[0], p[1], 5, p[0], p[1], 190); gr.addColorStop(0, "rgba(120,180,255," + 0.28 * a + ")"); gr.addColorStop(1, "rgba(120,180,255,0)"); g.fillStyle = gr; g.fillRect(p[0] - 200, p[1] - 200, 400, 400);
        g.translate(p[0], p[1]); g.rotate(-0.5); g.fillStyle = "#1b1e24"; g.beginPath(); g.roundRect(-11, -18, 22, 36, 5); g.fill();
        g.shadowColor = "#9fd0ff"; g.shadowBlur = 18 * a; g.fillStyle = "rgba(170,215,255," + a + ")"; g.beginPath(); g.roundRect(-8, -14, 16, 28, 3); g.fill();
        g.restore();
      };
      // her: same figure with a ponytail and a warm glow
      const HER = "#ffd6e0", HERGLOW = "rgba(255,150,190,0.6)";
      const herFig = (o) => {
        const P = fig(Object.assign({}, o, { col: HER, glowCol: HERGLOW })), f = o.f || 1;
        g.save(); g.strokeStyle = HER; g.lineCap = "round"; g.lineWidth = 12; g.shadowColor = HERGLOW; g.shadowBlur = 16;
        const sw = 4 * Math.sin(T_ * 3);
        g.beginPath(); g.moveTo(P.head[0] - f * 22, P.head[1] - 14); g.quadraticCurveTo(P.head[0] - f * 52, P.head[1] - 6 + sw, P.head[0] - f * 46, P.head[1] + 26 + sw); g.stroke();
        g.restore(); return P;
      };

      // ---------------- the phone screen, shown big beside him ----------------
      const CX = 640, CY = FLOOR - 575, CW = 420, CH = 460;
      const wrap = (s, n) => { const w = s.split(" "), L = []; let cur = ""; for (const x of w) { if ((cur + " " + x).trim().length > n) { L.push(cur); cur = x; } else cur = (cur + " " + x).trim(); } if (cur) L.push(cur); return L; };
      // big, readable text instead of a phone screen: what he types, and the messages as large bubbles
      const TX = 640;
      const typed = (s, y, o) => {
        o = o || {}; const a = o.a == null ? 1 : o.a; if (a <= 0) return;
        const L = s ? wrap(s, 17) : [""], size = 40;
        L.forEach((l, i) => txt(l, TX, y + i * 54, size, "#f4f6fa", { al: "left", ls: 0, a, glow: 10 }));
        const last = L[L.length - 1];
        g.save(); g.globalAlpha = a;
        if (frac(T_ * 1.6) < 0.55) { g.fillStyle = "#9fd0ff"; g.shadowColor = "#9fd0ff"; g.shadowBlur = 10; g.fillRect(TX + last.length * 24 + 4, y + (L.length - 1) * 54 - 24, 4, 48); }
        g.fillStyle = "rgba(255,255,255,0.18)"; g.fillRect(TX, y + (L.length - 1) * 54 + 34, 440, 2);
        g.restore();
        if (o.draft) { const pop = 1 + 0.3 * (1 - prog(o.draftAge, 0, 0.25)); g.save(); g.globalAlpha = a; g.translate(TX, y - 150); g.scale(pop, pop); txt("DRAFT " + o.draft, 0, 0, 34, o.draftAge < 0.4 ? RED : "#e4e6ea", { ls: 5, al: "left" }); g.restore(); }
        if (o.time) txt(o.time, TX, y - 96, 26, GREY, { al: "left", ls: 3, a });
      };
      const bubble = (s, me, y, k) => {
        if (k <= 0) return 0;
        const L = wrap(s, 14), size = 32, w = Math.max(...L.map((l) => l.length)) * 19.6 + 40, h = L.length * 42 + 26;
        const x = me ? VW - 50 - w : TX, sc = 0.8 + 0.2 * eo(Math.min(1, k * 1.5));
        g.save(); g.globalAlpha = Math.min(1, k * 2); g.translate(me ? x + w : x, y); g.scale(sc, sc); g.translate(-(me ? x + w : x), -y);
        g.fillStyle = me ? BLUE : "#2e323c"; g.shadowColor = me ? "rgba(47,127,216,0.6)" : "rgba(0,0,0,0)"; g.shadowBlur = 20; g.beginPath(); g.roundRect(x, y, w, h, 22); g.fill(); g.shadowBlur = 0;
        L.forEach((l, i) => txt(l, x + 20, y + 34 + i * 42, size, "#ffffff", { al: "left", ls: 0, w: 700 }));
        g.restore(); return h;
      };
      // ---------------- poses ----------------
      const SIT_HIP = FLOOR - 81;
      const phonePose = (x, typing) => ({ x, f: 1, hipY: SIT_HIP, lean: 0.12, neck: 0.35, lL: [1.5, -1.5], lR: [1.4, -1.45], aL: [0.35, 1.75 + (typing ? 0.07 * Math.sin(T_ * 38) : 0)], aR: [0.25, 1.85 + (typing ? 0.07 * Math.sin(T_ * 38 + 1.7) : 0)] });
      const handsMid = (P) => [(P.hL[0] + P.hR[0]) / 2 + 6, (P.hL[1] + P.hR[1]) / 2 - 6];

      // ---------------- top: the OVERTHINKER writes and deletes all night ----------------
      const DR = [["hey! so i was wondering if maybe you'd want to", 16, 0.5, 45], ["hi :) are you free", 16, 0.5, 45], ["hey", 8, 0.9, 45], ["sorry if this is weird but", 30, 0.25, 70], ["heyy", 20, 0.25, 70], ["hey stranger", 30, 0.2, 70], ["hi.", 20, 0.2, 70], ["you up?", 28, 0.15, 70], ["hey", 10, 99, 70]];
      const SCHED = (() => { let t = 0.4; return DR.map(([s, c, h, d]) => { const o = { s, c, d, t0: t, t1: t + s.length / c }; o.t2 = o.t1 + h; o.t3 = o.t2 + s.length / d; t = o.t3 + 0.15; return o; }); })();
      const draftAt = (T) => {
        let i = -1; SCHED.forEach((o, k) => { if (T >= o.t0) i = k; });
        if (i < 0) return { input: "", n: 1, age: 9, typing: false };
        const o = SCHED[i], L = o.s.length;
        let s = "", typing = false;
        if (T < o.t1) { s = o.s.slice(0, Math.floor((T - o.t0) * o.c)); typing = true; }
        else if (T < o.t2) s = o.s;
        else if (T < o.t3) { s = o.s.slice(0, Math.max(0, L - Math.floor((T - o.t2) * o.d))); typing = true; }
        return { input: s, n: i + 1, age: T - o.t0, typing };
      };
      const clock = (T) => { const m = T < 7 ? 13 * T / 7 : 13 + 202 * Math.min(1, (T - 7) / 7); const tot = 23 * 60 + 42 + Math.floor(m); const h = Math.floor(tot / 60) % 24, mm = tot % 60; const h12 = h % 12 === 0 ? 12 : h % 12; return h12 + ":" + String(mm).padStart(2, "0") + (h >= 12 ? " PM" : " AM"); };
      const OLD = { me: false, s: "it was nice meeting you :)" };
      const LIE = 13.6;
      const overthinker = (T) => {
        bedroom(prog(T, 0, 16)); floorGlow();
        const dr = draftAt(T);
        let o = phonePose(BX, dr.typing && T < LIE);
        // doubts: lowers the phone and looks away
        const doubt = Math.max(Math.sin(Math.PI * prog(T, 3.5, 1.5)), Math.sin(Math.PI * prog(T, 6.4, 1.4)));
        o.neck = lerp(0.35, -0.25, doubt); o.aL = [lerp(o.aL[0], 0.2, doubt), lerp(o.aL[1], 1.2, doubt)]; o.aR = [lerp(o.aR[0], 0.15, doubt), lerp(o.aR[1], 1.3, doubt)];
        const lie = eio(prog(T, LIE, 0.6));
        o.lean = lerp(o.lean, -1.36, lie); o.neck = lerp(o.neck, 0, lie);
        if (lie > 0) { o.aL = [lerp(o.aL[0], 0.15, lie), lerp(o.aL[1], 0.1, lie)]; o.aR = [lerp(o.aR[0], 0.3, lie), lerp(o.aR[1], 0.1, lie)]; }
        const P = fig(o);
        const ph = lie > 0 ? [lerp(handsMid(P)[0], 420, lie), lerp(handsMid(P)[1], FLOOR - 104, lie)] : handsMid(P);
        phoneGlow(ph, 1);
        if (T > LIE + 0.8) { for (let i = 0; i < 3; i++) { const q = frac(T * 0.5 + i / 3); txt("Z", P.head[0] + 30 + q * 50, P.head[1] - 40 - q * 90, 22 + q * 14, "#c9d4ff", { a: Math.sin(q * Math.PI), ls: 0 }); } }
        typed(dr.input, FLOOR - 330, { time: clock(T), draft: dr.n, draftAge: dr.age, a: 1 - 0.35 * lie });
        return { P };
      };
      // the reveal: her room, same night
      const herRoom = (T) => {
        bedroom(1); floorGlow();
        const o = phonePose(BX, false); o.neck = 0.35 + 0.06 * Math.sin(T * 1.3);
        const P = herFig(o); phoneGlow(handsMid(P), 1);
        typed("hey... you up?", FLOOR - 330, { time: "3:17 AM", draft: 9, draftAge: 9 });
        return { P };
      };

      // ---------------- bottom: the DOER sends it ----------------
      const MSG = "hey :) coffee tomorrow?", SEND = 1.8, REPLY = 4.0, CAFE = 6.4;
      const hearts = (p, T, t0) => { const u = T - t0; if (u < 0 || u > 2.2) return; g.save(); for (let i = 0; i < 6; i++) { const q = u / 2.2 + i * 0.03, x = p[0] + Math.sin(i * 2.1 + u * 3) * 40 + (i - 2.5) * 18, y = p[1] - q * 260 - i * 14, s = 9 + (i % 3) * 3; g.globalAlpha = Math.max(0, 1 - q) * prog(u, i * 0.08, 0.15); g.fillStyle = "#ff6f91"; g.shadowColor = "#ff6f91"; g.shadowBlur = 14; g.beginPath(); g.moveTo(x, y + s); g.bezierCurveTo(x - s * 1.6, y - s * 0.2, x - s * 0.6, y - s * 1.4, x, y - s * 0.4); g.bezierCurveTo(x + s * 0.6, y - s * 1.4, x + s * 1.6, y - s * 0.2, x, y + s); g.fill(); } g.restore(); };
      const chair = (x, f) => { g.save(); g.fillStyle = "#3a3d44"; g.fillRect(x - 42, FLOOR - 84, 84, 12); g.fillRect(x - f * 42 - 6, FLOOR - 220, 12, 220); g.fillRect(x + f * 34 - 5, FLOOR - 72, 10, 72); g.restore(); };
      const cafe = (T) => {
        const u = T - CAFE;
        g.save(); const glow = g.createRadialGradient(600, FLOOR - 260, 20, 600, FLOOR - 260, 520); glow.addColorStop(0, "rgba(255,200,120,0.18)"); glow.addColorStop(1, "rgba(255,200,120,0)"); g.fillStyle = glow; g.fillRect(0, FLOOR - 700, VW, 700);
        g.fillStyle = "#2a2d33"; g.fillRect(598, FLOOR - 700, 4, 230); g.fillStyle = "#ffd89a"; g.shadowColor = "#ffcf80"; g.shadowBlur = 30; g.beginPath(); g.moveTo(560, FLOOR - 440); g.quadraticCurveTo(600, FLOOR - 500, 640, FLOOR - 440); g.closePath(); g.fill(); g.restore();
        floorGlow(); chair(440, 1); chair(760, -1);
        const laugh = Math.max(Math.sin(Math.PI * prog(T, 9.0, 1.6)), 0) * (1 - prog(T, 10.6, 0.2));
        const bob = laugh * 0.08 * Math.sin(T * 22);
        const him = { x: 440, f: 1, hipY: SIT_HIP, lean: 0.12 + bob - 0.12 * laugh, neck: 0.05 - 0.2 * laugh, lL: [1.5, -1.5], lR: [1.4, -1.45], aL: [1.0, 0.7], aR: [1.25, 0.45 + 0.1 * Math.sin(u * 0.9)] };
        const her = { x: 760, f: -1, hipY: SIT_HIP, lean: 0.12 - bob - 0.1 * laugh, neck: 0.05 - 0.25 * laugh, lL: [1.5, -1.5], lR: [1.4, -1.45], aL: [1.0, 0.7], aR: [1.25 + 0.5 * laugh, 0.45 + 1.0 * laugh] };
        g.save(); g.fillStyle = "#3a3d44"; g.beginPath(); g.roundRect(500, FLOOR - 146, 200, 14, 6); g.fill(); g.fillRect(594, FLOOR - 132, 12, 132); g.fillRect(560, FLOOR - 8, 80, 8);
        g.fillStyle = "#e9e3d8"; [548, 652].forEach((cx) => { g.beginPath(); g.roundRect(cx - 14, FLOOR - 176, 28, 30, 5); g.fill(); });
        g.strokeStyle = "rgba(255,255,255,0.35)"; g.lineWidth = 3; [548, 652].forEach((cx, j) => { for (let i = 0; i < 2; i++) { const q = frac(u * 0.6 + i * 0.5 + j * 0.25); g.globalAlpha = Math.sin(q * Math.PI) * 0.8; g.beginPath(); g.moveTo(cx - 5 + i * 10, FLOOR - 184 - q * 50); g.quadraticCurveTo(cx + 5 + i * 10, FLOOR - 200 - q * 50, cx - 5 + i * 10, FLOOR - 214 - q * 50); g.stroke(); } });
        g.restore();
        const kz = eio(prog(T, 11.0, 0.7));
        if (kz > 0) {
          const bl = (o, x1, s) => { o.x = lerp(o.x, x1, kz); o.s = lerp(1, s, kz); o.hipY = lerp(SIT_HIP, FLOOR - 153 * s, kz); o.lean = lerp(o.lean, 0.14, kz); o.neck = lerp(o.neck, 0.28, kz); o.lL = [lerp(1.5, 0.05, kz), lerp(-1.5, -0.05, kz)]; o.lR = [lerp(1.4, -0.05, kz), lerp(-1.45, -0.05, kz)]; o.aL = [lerp(o.aL[0], 1.1, kz), lerp(o.aL[1], 0.5, kz)]; o.aR = [lerp(o.aR[0], 0.9, kz), lerp(o.aR[1], 0.7, kz)]; };
          bl(him, 539, 1); bl(her, 659, 0.93);
        }
        const P = fig(him); herFig(her);
        if (T > 11.7) { const q = prog(T, 11.7, 0.5), pulse = 1 + 0.08 * Math.sin(T * 6); const x = 600, y = FLOOR - 390 - 20 * eo(q), s = 26 * bko(q) * pulse; g.save(); g.globalAlpha = Math.min(1, q * 2); g.fillStyle = "#ff6f91"; g.shadowColor = "#ff6f91"; g.shadowBlur = 24; g.beginPath(); g.moveTo(x, y + s); g.bezierCurveTo(x - s * 1.6, y - s * 0.2, x - s * 0.6, y - s * 1.4, x, y - s * 0.4); g.bezierCurveTo(x + s * 0.6, y - s * 1.4, x + s * 1.6, y - s * 0.2, x, y + s); g.fill(); g.restore(); }
        if (u < 3.2) txt("NEXT DAY", 160, FLOOR - 600, 24, "#d9dbe0", { ls: 6, a: eo(prog(u, 0.2, 0.4)) * (1 - prog(u, 2.6, 0.5)) });
        return { P };
      };
      const doer = (T) => {
        if (T >= CAFE) return cafe(T);
        bedroom(0.15); floorGlow();
        let o, P, ph;
        if (T < REPLY + 0.3) {
          o = phonePose(BX, T > 0.3 && T < 0.3 + MSG.length / 17);
          if (T > SEND && T < REPLY) { o.neck = 0.35 + 0.05 * Math.sin(T * 5); }
          P = fig(o); ph = handsMid(P);
        } else {
          // jumps up: YES!
          const k = eo(prog(T, REPLY + 0.3, 0.25)), hop = 70 * Math.abs(Math.sin(Math.PI * prog(T, REPLY + 0.6, 0.6))) + 40 * Math.abs(Math.sin(Math.PI * prog(T, REPLY + 1.25, 0.5)));
          o = { x: BX + 40 * k, f: 1, hipY: lerp(SIT_HIP, FLOOR - 153 - hop, k), lean: 0, neck: -0.25 * k, lL: [lerp(1.5, 0.15, k), lerp(-1.5, -0.3, k)], lR: [lerp(1.4, -0.15, k), lerp(-1.45, -0.3, k)], aL: [lerp(0.35, 2.7, k), lerp(1.75, 0.3, k)], aR: [lerp(0.25, -2.7, k), lerp(1.85, -0.3, k)] };
          P = fig(o); ph = P.hL;
        }
        phoneGlow(ph, 1);
        hearts([VW - 200, FLOOR - 300], T, REPLY + 0.1);
        const typedS = T < SEND ? MSG.slice(0, Math.max(0, Math.floor((T - 0.3) * 17))) : "";
        const msgs = [];
        if (T >= SEND) msgs.push({ me: true, s: MSG, a: prog(T, SEND, 0.25), note: T < REPLY ? "Delivered" : "Read", noteA: prog(T, SEND + 0.3, 0.3) });
        if (T >= REPLY) msgs.push({ me: false, s: "YES!! i was hoping you'd text :)", a: prog(T, REPLY, 0.25) });
        let y = FLOOR - 560;
        if (T < SEND + 0.15) typed(typedS, FLOOR - 330, { a: 1 - prog(T, SEND, 0.15) });
        for (const m of msgs) { const h = bubble(m.s, m.me, y, m.a); y += h + 14; if (m.note) { txt(m.note, VW - 54, y + 6, 20, GREY, { al: "right", ls: 2, a: m.noteA }); y += 34; } }
        if (T > 2.9 && T < REPLY) { g.save(); g.fillStyle = "#2e323c"; g.beginPath(); g.roundRect(TX, y, 120, 64, 22); g.fill(); for (let i = 0; i < 3; i++) { g.fillStyle = "#d4d7dd"; g.beginPath(); g.arc(TX + 30 + i * 30, y + 32 - 7 * Math.max(0, Math.sin(T * 9 - i * 0.9)), 7, 0, 7); g.fill(); } g.restore(); }
        return { P };
      };

      // ---------------- one frame ----------------
      const REV = 16.4;
      const scene = (T) => {
        T_ = T;
        let O, D;
        panel(TOPY, FLOOR_TOP, () => { O = T < REV ? overthinker(T) : herRoom(T); });
        panel(BOTY, FLOOR_BOT, () => { D = doer(T); });
        const dip = (t0, y0) => { if (T > t0 - 0.3 && T < t0 + 0.3) { g.save(); g.fillStyle = "rgba(0,0,0," + (1 - Math.abs(T - t0) / 0.3) + ")"; g.fillRect(0, y0, 1080, PH); g.restore(); } };
        dip(CAFE, BOTY); dip(REV, TOPY);
        const la = 1 - prog(T, 19.6, 0.3);
        g.save(); g.globalAlpha = la; g.fillStyle = "rgba(255,255,255,0.35)"; g.fillRect(140, 1130, 800, 2); g.restore();
        txt("OVERTHINKER", MID, 1106, 22, "#d9dbe0", { ls: 6, a: la }); txt("DOER", MID, 1156, 22, "#d9dbe0", { ls: 6, a: la });
        const say = (s, t0, dur, p) => { const k = prog(T, t0, dur); if (k > 0 && k < 1) txt(s, p[0], p[1], 20, "#e2e4e8", { ls: 1, box: "rgba(58,61,68,0.95)", a: Math.min(1, k * 8) * (1 - prog(k, 0.85, 0.15)) }); };
        if (T < REV) {
          const oh = toScr(FLOOR_TOP, O.P.head);
          say("TOO MUCH?", 3.5, 1.5, [oh[0] + 10, oh[1] - 70]);
          say("SHE'LL LAUGH.", 6.4, 1.5, [oh[0] + 10, oh[1] - 70]);
          say("MAYBE TOMORROW.", 13.0, 1.5, [Math.max(150, oh[0] + 10), oh[1] - 70]);
        }
        if (T < CAFE) { const dh = toScr(FLOOR_BOT, D.P.head); say("YES!", REPLY + 0.4, 1.4, [dh[0], dh[1] - 80]); }
        // the reveal
        if (T > 16.8 && T < 19.6) txt(tw("SHE HAD 9 DRAFTS TOO.", 16.8), MID, 400, 34, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        if (T > 17.8 && T < 19.6) txt(tw("HE SENT HIS.", 17.8), MID, 1240, 34, "#ffffff", { ls: 4, box: "rgba(0,0,0,0.75)" });
        const lesson = (s, t0, y, col, size) => txt(s, MID, y, size || 30, col || "#ffffff", { a: eo(prog(T, t0, 0.4)), ls: 2, glow: col ? 12 : 0, box: "rgba(0,0,0,0.8)" });
        if (T > 19.8) { lesson("YOU MISS 100% OF THE SHOTS", 19.8, 1096, null, 30); lesson("YOU DON'T TAKE.", 20.1, 1150, GOLD, 34); txt("— WAYNE GRETZKY", MID, 1200, 18, GREY, { ls: 4, a: eo(prog(T, 20.6, 0.4)) }); }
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
