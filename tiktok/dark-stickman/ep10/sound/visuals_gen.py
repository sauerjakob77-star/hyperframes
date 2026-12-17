"""Dark Stickman 10 "The Rope" (split screen), 24 s, one story in three 8 s acts, no flash-forward, loops.
Left, LOOKS DOWN: climbs a rope out of a dark shaft, keeps looking down, freezes and slips back; stuck near the
  bottom. Act 3 he clings to the rope, then looks up at the light on the other side and starts to climb.
Right, LOOKS UP: hand over hand, eyes on the next grip; time-lapse in act 2, pulls himself over the rim into
  daylight in act 3. Heights and grip counts are plainly symbolic. Run from the sound folder: python3 visuals_gen.py"""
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
      const HIP_Y = FLOOR - 144 - 9;
      const reach = (x, f, lean, tx, ty, hipY) => {
        const ua = LEN.ua, fa = LEN.fa, hy = hipY == null ? HIP_Y : hipY;
        const sx = x + f * Math.sin(lean) * LEN.to, sy = hy - Math.cos(lean) * LEN.to;
        let dx = f * (tx - sx), dy = ty - sy, d = Math.hypot(dx, dy); const dm = ua + fa - 2;
        if (d > dm) { dx *= dm / d; dy *= dm / d; d = dm; }
        const th = Math.atan2(dx, dy), al = Math.acos(clamp((ua * ua + d * d - fa * fa) / (2 * ua * d), -1, 1));
        const a = th - al, ex = Math.sin(a) * ua, ey = Math.cos(a) * ua;
        return [a - lean, Math.atan2(dx - ex, dy - ey) - a];
      };

      // ---------------- split screen: each half drawn in a 675-wide virtual space ----------------
      const SC = 0.8, VW = 540 / SC, GY = 1120;
      let SX0 = 0;
      const toScreen = (vx, vy) => [SX0 + vx * SC, GY + (vy - FLOOR) * SC];
      const half = (x0, fn) => { g.save(); g.beginPath(); g.rect(x0, 0, 540, 1920); g.clip(); SX0 = x0; g.translate(x0, GY); g.scale(SC, SC); g.translate(0, -FLOOR); fn(); g.restore(); };

      // ---------------- the shaft: rock walls, a rope, the floor far below, the rim and the light far above ----------------
      const ROPE = 350, TOP = 6000, HIPV = 1400, PIT = -153; // world heights are hip heights; the pit floor is at PIT
      const vyOf = (w, cam) => HIPV - (w - cam);
      const shaft = (cam, T, shake) => {
        g.save(); g.translate(shake || 0, 0);
        const rimY = vyOf(TOP, cam), floorY = vyOf(PIT, cam);
        // back wall
        const bg = g.createLinearGradient(0, 600, 0, 2100); bg.addColorStop(0, "#15161a"); bg.addColorStop(1, "#08080a");
        g.fillStyle = bg; g.fillRect(-20, Math.max(rimY, 500), VW + 40, 2100);
        // light far above, stronger the higher you are
        const up = clamp(cam / TOP, 0, 1), lg = g.createLinearGradient(0, 520, 0, 1300);
        lg.addColorStop(0, "rgba(255,214,140," + (0.05 + 0.22 * up * up) + ")"); lg.addColorStop(1, "rgba(255,214,140,0)");
        g.fillStyle = lg; g.fillRect(-20, Math.max(rimY, 500), VW + 40, 900);
        // rocks on both walls, world-anchored so they scroll as he climbs
        const r0 = Math.floor((cam - 900) / 90), r1 = Math.ceil((cam + 900) / 90);
        for (let r = r0; r <= r1; r++) {
          const w = r * 90; if (w > TOP + 40) continue; const y = vyOf(w, cam);
          for (const side of [0, 1]) {
            const k = r * 3 + side * 101, x = side ? VW - 70 + 30 * hash(k) : 10 + 30 * hash(k + 7);
            g.fillStyle = side ? "#26272c" : "#232428"; g.beginPath(); g.ellipse(x, y, 50 + 20 * hash(k + 2), 34 + 12 * hash(k + 3), hash(k + 4), 0, 7); g.fill();
            g.strokeStyle = "rgba(255,255,255,0.05)"; g.lineWidth = 2; g.stroke();
          }
          if (hash(r + 500) > 0.6) { g.strokeStyle = "rgba(255,255,255,0.04)"; g.lineWidth = 2; const x = 140 + 380 * hash(r + 600); g.beginPath(); g.moveTo(x, y); g.lineTo(x + 20, y + 40); g.lineTo(x + 6, y + 80); g.stroke(); }
        }
        // dust in the air
        for (let i = 0; i < 26; i++) { const w = Math.floor(cam / 1400) * 1400 + hash(i + 40) * 2800 - 1400, x = 90 + hash(i + 80) * (VW - 180) + 14 * Math.sin(T * 0.8 + i), y = vyOf(w, cam) - frac(T * 0.05 + hash(i)) * 120; g.fillStyle = "rgba(255,240,210," + (0.08 + 0.1 * hash(i + 9)) + ")"; g.fillRect(x, y, 3, 3); }
        // the floor far below
        if (floorY < 2200) { g.fillStyle = "#0d0c0b"; g.fillRect(-20, floorY, VW + 40, 900); g.fillStyle = "#2c2925"; g.fillRect(-20, floorY, VW + 40, 6); }
        // the rim and the daylight above it
        if (rimY > 300) {
          const sk = g.createLinearGradient(0, rimY - 700, 0, rimY); sk.addColorStop(0, "#1c1408"); sk.addColorStop(0.55, "#6a4518"); sk.addColorStop(1, "#c98b3c");
          g.fillStyle = sk; g.fillRect(-20, rimY - 1400, VW + 40, 1400);
          g.fillStyle = "#3b3226"; g.fillRect(-20, rimY, ROPE - 70, 70); g.fillRect(ROPE + 70, rimY, VW - ROPE, 70);
          g.fillStyle = "#5f9142"; g.fillRect(-20, rimY - 6, ROPE - 70, 8); g.fillRect(ROPE + 70, rimY - 6, VW - ROPE, 8);
          g.fillStyle = "#4b3b28"; g.fillRect(ROPE + 120, rimY - 50, 12, 52); // the stake the rope is tied to
        }
        // the rope
        const ry0 = Math.max(rimY, 400), ry1 = Math.min(floorY, 2200);
        g.strokeStyle = "#a68a5c"; g.lineWidth = 9; g.lineCap = "round"; g.beginPath(); g.moveTo(ROPE, ry0); g.lineTo(ROPE, ry1); g.stroke();
        if (rimY > 300) { g.beginPath(); g.moveTo(ROPE, rimY); g.lineTo(ROPE + 126, rimY - 40); g.stroke(); }
        g.strokeStyle = "#6e5a3a"; g.lineWidth = 2;
        for (let w = Math.floor((cam - 900) / 26) * 26; w < cam + 900; w += 26) { const y = vyOf(w, cam); if (y < ry0 || y > ry1) continue; g.beginPath(); g.moveTo(ROPE - 4, y); g.lineTo(ROPE + 4, y - 8); g.stroke(); }
        g.restore();
      };

      // ---------------- a climber on the rope ----------------
      // climbed: total distance pulled upward (drives the hand-over-hand cycle); look: 0..1 looking down and freezing
      const CYCLE = 88;
      const climber = (hy, climbed, o) => {
        o = o || {}; const x = ROPE - 34 + (o.dx || 0), ph = climbed / CYCLE;
        const F = { x, f: 1, hipY: hy, lean: -0.04, neck: o.neck == null ? -0.3 : o.neck, col: o.col, glowCol: o.glowCol };
        const sh = hy - LEN.to;
        const handY = (i) => { const q = frac(ph + i * 0.5); return q < 0.8 ? sh - 95 + 75 * (q / 0.8) : sh - 20 - 75 * ((q - 0.8) / 0.2); };
        let yA = handY(0), yB = handY(0.5 / 0.5 * 1 - 0.5 + 0.5);
        yB = handY(1);
        const hug = o.hug || 0; // both hands clamp together close to the chest
        yA = lerp(yA, sh - 50, hug); yB = lerp(yB, sh - 30, hug);
        F.aL = reach(x, 1, F.lean, ROPE - 2, yA, hy); F.aR = reach(x, 1, F.lean, ROPE - 2, yB, hy);
        const k = Math.sin(ph * Math.PI * 2), fl = o.flail || 0;
        F.lL = [0.55 + 0.25 * k + 0.6 * fl * Math.sin(o.T * 31), -1.0 - 0.3 * k];
        F.lR = [0.25 - 0.2 * k - 0.6 * fl * Math.sin(o.T * 27), -0.5 + 0.25 * k];
        if (hug) { F.lL = [lerp(F.lL[0], 0.9, hug), lerp(F.lL[1], -1.6, hug)]; F.lR = [lerp(F.lR[0], 0.7, hug), lerp(F.lR[1], -1.4, hug)]; }
        if (o.lean != null) F.lean = o.lean;
        return fig(F);
      };

      // ---------------- the right one: hand over hand, eyes on the next grip ----------------
      const HR = (T) => {
        if (T < 8) return 20 + 70 * T;
        if (T < 16) { const u = (T - 8) / 8; return 580 + 5170 * (0.6 * u + 0.4 * u * u); }
        return Math.min(TOP - 20, 5750 + 70 * (T - 16));
      };
      const UP_T = 19.3; // starts pulling himself over the rim
      const camR = (T) => Math.min(HR(T), TOP - 260);
      const rightSide = (T) => {
        const H = HR(T), cam = camR(T);
        shaft(cam, T, 0);
        if (T < UP_T) return { P: climber(vyOf(H, cam), H, { T }), H, cam };
        // over the edge and up onto the rim
        const p = prog(T, UP_T, 1.0), rimY = vyOf(TOP, cam);
        const hw = lerp(TOP - 20, TOP - PIT, eio(p)), x = lerp(ROPE - 34, ROPE + 150, eio(prog(p, 0.35, 0.65)));
        const o = { x, f: 1, hipY: vyOf(hw, cam), lean: 0.95 * Math.sin(Math.PI * Math.min(1, p * 1.1)), neck: -0.2 , glowCol: "rgba(255,206,90," + (0.55 + 0.4 * p) + ")" };
        o.aL = reach(x, 1, o.lean, ROPE + 80, rimY - 8, o.hipY); o.aR = reach(x, 1, o.lean, ROPE + 110, rimY - 8, o.hipY);
        const st = eo(prog(p, 0.55, 0.45)); o.lL = [lerp(1.2, 0.05, st), lerp(-1.6, -0.05, st)]; o.lR = [lerp(0.6, -0.05, st), lerp(-1.0, -0.05, st)];
        if (p >= 1) { const ch = eo(prog(T, UP_T + 1.4, 0.4)); o.lean = 0; o.neck = lerp(-0.2, -0.45, ch); o.aR = [lerp(0.3, 2.8, ch), 0.15]; o.aL = [lerp(0.3, -2.6, ch), -0.15]; o.hipY = rimY - 153; }
        return { P: fig(o), H: TOP, cam, top: true };
      };

      // ---------------- the left one: climbs, looks down, freezes, slips ----------------
      // segments: [t0, t1, kind, dh]; climb at rate px/s, slip by dh
      const LSEG = [[0, 3.0, "climb", 70], [3.0, 3.9, "look"], [3.9, 4.25, "slip", -170], [4.25, 4.7, "hold"], [4.7, 6.3, "climb", 70], [6.3, 7.0, "look"], [7.0, 7.3, "slip", -110], [7.3, 8.2, "hold"]];
      for (let i = 0; i < 5; i++) { const t = 8.2 + 1.55 * i; LSEG.push([t, t + 0.85, "climb", 150], [t + 0.85, t + 1.25, "look"], [t + 1.25, t + 1.55, "slip", -118]); }
      LSEG.push([15.95, 21.8, "freeze"], [21.8, 24.1, "climb", 45]);
      const LOOKS = LSEG.filter((s) => s[2] === "look").map((s) => s[0]);
      const leftState = (T) => {
        let H = 20, climbed = 20, cur = LSEG[0], u = 0;
        for (const s of LSEG) {
          if (T < s[0]) break; const d = Math.min(T, s[1]) - s[0]; cur = s; u = (Math.min(T, s[1]) - s[0]) / (s[1] - s[0]);
          if (s[2] === "climb") { H += s[3] * d; climbed += s[3] * d; }
          if (s[2] === "slip") H += s[3] * eio(clamp(d / (s[1] - s[0]), 0, 1));
        }
        return { H, climbed, kind: T < cur[1] ? cur[2] : "hold", u, t0: cur[0] };
      };
      const camL = (T) => { const st = leftState(T); return st.H; };
      const leftSide = (T) => {
        const st = leftState(T), cam = st.H;
        const lookK = st.kind === "look" ? Math.min(1, st.u * 4, (1 - st.u) * 6 + 0.2) : st.kind === "slip" ? 1 - st.u : 0;
        const freezeK = st.kind === "freeze" ? eo(prog(T, 15.95, 0.4)) : 0;
        const shake = (lookK * 5 + freezeK * 2.5) * Math.sin(T * 47);
        shaft(cam, T, st.kind === "slip" ? 6 * Math.sin(T * 61) : shake * 0.6);
        let neck = -0.3, hug = 0, flail = 0, col, glowCol;
        if (lookK > 0) { neck = lerp(-0.3, 1.1, lookK); hug = lookK; }
        if (st.kind === "slip") { flail = 1; neck = 0.9; }
        if (freezeK > 0) { hug = freezeK; neck = lerp(-0.3, 0.35, freezeK); }
        // 20.4: he looks up at the light on the other side; 21.8: he starts to climb, eyes up
        const lu = eo(prog(T, 20.4, 0.4)); if (lu > 0) { neck = lerp(neck, -0.55, lu); hug = hug * (1 - prog(T, 21.6, 0.3)); }
        const fear = Math.max(lookK, st.kind === "slip" ? 1 : 0, freezeK * (1 - lu));
        if (fear > 0) { col = "rgb(255," + Math.round(lerp(244, 150, fear)) + "," + Math.round(lerp(242, 140, fear)) + ")"; glowCol = "rgba(255,90,78," + 0.7 * fear + ")"; }
        const P = climber(vyOf(st.H, cam) + shake * 0.4, st.climbed, { T, neck, hug, flail, col, glowCol, dx: shake * 0.5 });
        // rope burn while he slides
        if (st.kind === "slip") { g.save(); g.strokeStyle = "rgba(255,120,80,0.8)"; g.lineWidth = 3; for (let i = 0; i < 4; i++) { const y = P.hL[1] - 30 - 40 * i - 30 * frac(T * 8); g.beginPath(); g.moveTo(ROPE + 10, y); g.lineTo(ROPE + 26, y - 18); g.stroke(); } g.restore(); }
        // his eye line, straight down into the dark
        if (lookK > 0.2) { g.save(); g.globalAlpha = lookK; g.strokeStyle = "rgba(255,90,78,0.8)"; g.lineWidth = 3; g.setLineDash([10, 12]); g.lineDashOffset = -T * 60; g.beginPath(); g.moveTo(P.head[0] + 14, P.head[1] + 30); g.lineTo(P.head[0] + 60, 2000); g.stroke(); g.restore(); }
        return { P, H: st.H, cam, lookK, kind: st.kind };
      };

      // ---------------- one frame ----------------
      const LEFT_SAY = [[3.05, "SO FAR DOWN…"], [9.2, "WHAT IF I FALL?"], [11.9, "IT'S TOO HIGH"], [14.4, "I'M STUCK"]];
      const scene = (T) => {
        let L, R;
        half(0, () => { L = leftSide(T); });
        half(540, () => { R = rightSide(T); });
        // fear vignette on the left
        const fk = Math.max(L.lookK, L.kind === "slip" ? 0.8 : 0);
        if (fk > 0) { g.save(); const vg = g.createRadialGradient(270, 1250, 120, 270, 1250, 620); vg.addColorStop(0, "rgba(120,0,0,0)"); vg.addColorStop(1, "rgba(150,10,10," + 0.45 * fk + ")"); g.fillStyle = vg; g.fillRect(0, 600, 540, 1320); g.restore(); }
        // the daylight spills over once he is out
        const lit = prog(T, UP_T + 0.4, 1.2);
        if (lit > 0) { g.save(); g.globalCompositeOperation = "lighter"; const gl = g.createRadialGradient(810, 900, 20, 810, 900, 760 * lit); gl.addColorStop(0, "rgba(255,206,90," + 0.16 * lit + ")"); gl.addColorStop(1, "rgba(255,190,60,0)"); g.fillStyle = gl; g.fillRect(0, 0, 1080, 1920); g.restore(); }
        // fade the halves into black at top and bottom so the labels sit on black
        g.save(); let fg = g.createLinearGradient(0, 560, 0, 860); fg.addColorStop(0, "rgba(0,0,0,1)"); fg.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = fg; g.fillRect(0, 0, 1080, 860);
        fg = g.createLinearGradient(0, 1640, 0, 1860); fg.addColorStop(0, "rgba(0,0,0,0)"); fg.addColorStop(1, "rgba(0,0,0,1)"); g.fillStyle = fg; g.fillRect(0, 1640, 1080, 280); g.restore();
        g.save(); const dg = g.createLinearGradient(0, 600, 0, 1700); dg.addColorStop(0, "rgba(255,255,255,0)"); dg.addColorStop(0.5, "rgba(255,255,255,0.2)"); dg.addColorStop(1, "rgba(255,255,255,0)"); g.fillStyle = dg; g.fillRect(MID - 1, 600, 2, 1100); g.restore();
        // labels and counters
        txt("LOOKS DOWN", 270, 640, 30, "#d9dbe0", { ls: 5 }); txt("LOOKS UP", 810, 640, 30, "#d9dbe0", { ls: 5 });
        const nl = LOOKS.filter((t) => T >= t + 0.1).length;
        txt("LOOKED DOWN " + nl + "×", 270, 690, 22, nl ? "#ff8a80" : GREY, { ls: 2 });
        txt("GRIPS " + Math.floor(R.H / 44), 810, 690, 22, "#9fd4ff", { ls: 2 });
        txt("HEIGHT " + Math.max(0, Math.floor(L.H / 100)) + " M", 270, 726, 18, GREY, { ls: 3 });
        txt("HEIGHT " + Math.floor(R.H / 100) + " M", 810, 726, 18, R.top ? GOLD : GREY, { ls: 3 });
        if (T >= 8 && T < 16) txt("TIME-LAPSE ▸▸", MID, 790, 17, "#9aa0aa", { ls: 3, box: "rgba(20,22,26,0.9)", a: 0.6 + 0.4 * Math.abs(Math.sin(T * 4)) });
        // right: a little marker on the next grip in act 1
        { const k = eo(prog(T, 0.3, 0.4)) * (1 - prog(T, 4.0, 0.4)); if (k > 0) { const p = [540 + (ROPE) * SC, GY + (R.P.head[1] - 110 - FLOOR) * SC]; g.save(); g.globalAlpha = k; g.strokeStyle = "#9fd4ff"; g.lineWidth = 3; g.beginPath(); g.arc(p[0], p[1], 14, 0, 7); g.stroke(); g.restore(); txt("NEXT GRIP", p[0] + 86, p[1], 16, "#9fd4ff", { ls: 2, a: k }); } }
        // what he says on the left
        const head = (P) => [P.head[0] * SC, GY + (P.head[1] - FLOOR) * SC];
        const lh = head(L.P);
        for (const [t0, s] of LEFT_SAY) { const p = prog(T, t0, 1.5); if (p > 0 && p < 1) txt(s, clamp(lh[0] + 40, 130, 410), lh[1] - 70 - 16 * p, 18, "#e2e4e8", { ls: 1, box: "rgba(58,61,68,0.95)", a: Math.min(1, p * 6) * (1 - prog(p, 0.8, 0.2)) }); }
        { const p = prog(T, 17.2, 1.5); if (p > 0 && p < 1) { const rh = [540 + R.P.head[0] * SC, GY + (R.P.head[1] - FLOOR) * SC], x = lerp(lh[0] + 60, rh[0] - 40, eo(p)), y = lerp(lh[1] - 70, rh[1] - 80, eo(p)) - 60 * Math.sin(Math.PI * p); txt("YOU'LL FALL! COME DOWN!", x, y, 18, "#e2e4e8", { ls: 1, box: "rgba(58,61,68,0.95)", a: Math.min(1, p * 6) * (1 - prog(p, 0.85, 0.15)) }); } }
        if (T > 20.5) txt("HOW…?", lh[0] + 10, lh[1] - 80, 22, "#ffffff", { ls: 3, a: eo(prog(T, 20.5, 0.3)) * (1 - prog(T, 22.0, 0.3)) });
        const lesson = (s, t0, y, col, size) => txt(s, MID, y, size || 30, col || "#ffffff", { a: eo(prog(T, t0, 0.4)), ls: 2, glow: col ? 12 : 0, box: "rgba(0,0,0,0.75)" });
        if (T > 6.3 && T < 8) lesson("LOOKING DOWN WON'T MOVE YOU UP.", 6.3, 1480, null, 26);
        if (T > 14.2 && T < 16) lesson("ONE GRIP. THEN THE NEXT.", 14.2, 1480, null, 28);
        if (T > 22.2) { lesson("DON'T LOOK DOWN.", 22.2, 1460, null, 36); lesson("LOOK NEXT.", 22.45, 1512, GOLD, 36); }
      };

      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        const k = Math.min(2, Math.floor(t / SEG));
        scene(t);
        drawLogo(g, 1, MID, 1000, 0.7, 0.5); // QUICK WHY watermark, centred
        txt("WHICH ONE ARE YOU?", MID, 300, 46, "#ffffff", { ls: 5 });
        for (let i = 0; i < 3; i++) { g.save(); g.fillStyle = i === k ? "#ffffff" : "rgba(255,255,255,0.25)"; g.fillRect(MID - 75 + i * 55, 345, 40, 5); g.restore(); }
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
