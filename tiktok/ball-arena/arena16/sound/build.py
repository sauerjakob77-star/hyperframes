"""Split Orbit 16 "Hammer Piano" - builds index.html and compositions/visuals.html.

The simulation (sound/sim.cjs) is inlined into the composition, so the picture and the sound
cue list (sound/events.cjs) come from the same deterministic run.
Run: node sound/events.cjs && python3 sound/build.py
"""
import json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TIM = json.load(open(os.path.join(HERE, "timing.json")))
DUR = TIM["DUR"]

sim = open(os.path.join(HERE, "sim.cjs")).read()
sim = re.sub(r'\nif \(typeof module.*\n?$', "\n", sim)

RENDER = (r"""
      const A = createArena({ TB: __TB__, FULL: __FULL__ });
      const { CX, CY, BR, TB, FPS } = A;
      const DUR = __DUR__;
      const cv = document.getElementById("v-c"), g = cv.getContext("2d");
      // pastel ball sprites with a pearly highlight
      const SPR = [];
      for (let k = 0; k < 90; k++) {
        const h = (k / 90) * 360, s = document.createElement("canvas"), n = 48; s.width = s.height = n; const c = s.getContext("2d");
        const gr = c.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2);
        gr.addColorStop(0, "hsla(" + h + ",80%,75%,0.35)"); gr.addColorStop(0.4, "hsla(" + h + ",80%,75%,0.12)"); gr.addColorStop(1, "hsla(" + h + ",80%,75%,0)");
        c.fillStyle = gr; c.fillRect(0, 0, n, n);
        c.beginPath(); c.arc(n / 2, n / 2, BR, 0, 7); c.fillStyle = "hsl(" + h + ",72%,74%)"; c.fill();
        const hl = c.createRadialGradient(n / 2 - 3, n / 2 - 3, 0, n / 2, n / 2, BR);
        hl.addColorStop(0, "rgba(255,255,255,0.85)"); hl.addColorStop(0.45, "rgba(255,255,255,0.1)"); hl.addColorStop(1, "rgba(60,40,90,0.3)");
        c.fillStyle = hl; c.fill();
        SPR.push(s);
      }
      const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
      const sstep = (u) => { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
      const hash = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };

      // seeking: snapshots every 30 frames, stepped forward from the closest one
      const snaps = [A.snapshot()]; let cur = 0;
      function goTo(f) {
        if (f < cur || f - cur > 30) {
          const k = Math.min(Math.floor(f / 30), snaps.length - 1);
          if (!(cur >= k * 30 && cur <= f)) { A.restore(snaps[k]); cur = k * 30; }
        }
        while (cur < f) { A.stepFrame(); cur++; if (cur % 30 === 0 && !snaps[cur / 30]) snaps[cur / 30] = A.snapshot(); }
      }
      function metal(x0, y0, x1, y1) {
        const gr = g.createLinearGradient(x0, y0, x1, y1);
        gr.addColorStop(0, "#5d6168"); gr.addColorStop(0.45, "#d9dde3"); gr.addColorStop(0.55, "#aeb3ba"); gr.addColorStop(1, "#3c3f44");
        return gr;
      }
      // the box: steel walls and floor with bolts, a rail across the top; it breaks into pieces at the end
      const HW = A.HW, TOPY = A.TOPY, FY = A.FY, NH = A.NH, HWD = A.HWD, HH = A.HH, HRB = A.HRB, WT = 14;
      const PIECES = [];
      for (const sg of [-1, 1]) for (let k = 0; k < 4; k++) PIECES.push({ x: sg * (HW + WT / 2) - WT / 2, y: TOPY + (k * (FY + 34 - TOPY)) / 4, w: WT, h: (FY + 34 - TOPY) / 4 + (k === 3 ? WT : 0) });
      for (let k = 0; k < 6; k++) PIECES.push({ x: -HW + (k * 2 * HW) / 6, y: FY + 34, w: (2 * HW) / 6, h: WT });
      for (let k = 0; k < 4; k++) PIECES.push({ x: -HW - WT + (k * (2 * HW + 2 * WT)) / 4, y: TOPY - 4, w: (2 * HW + 2 * WT) / 4, h: 26 });
      PIECES.forEach((p, i) => { p.v = 320 + 460 * hash(i + 11); p.vr = (hash(i + 4) - 0.5) * 8; p.up = 150 + 250 * hash(i + 7); });
      function steel(x, y, w, h, red) {
        const vert = h > w; g.fillStyle = vert ? metal(x, 0, x + w, 0) : metal(0, y, 0, y + h); g.fillRect(x, y, w, h);
        if (red > 0) { g.fillStyle = "rgba(255,50,40," + 0.55 * red + ")"; g.fillRect(x, y, w, h); }
        g.fillStyle = "rgba(25,27,31,0.55)";
        const n = Math.max(1, Math.round((vert ? h : w) / 90));
        for (let k = 0; k < n; k++) { const q = (k + 0.5) / n; g.beginPath(); g.arc(vert ? x + w / 2 : x + w * q, vert ? y + h * q : y + h / 2, 2.4, 0, 7); g.fill(); }
      }
      function drawWall(t) {
        const pre = clamp((t - (TB - 2.4)) / 2.4, 0, 1);
        g.save(); g.translate(CX, CY);
        if (t < TB) {
          const sh = pre > 0 ? pre * pre * 4 : 0; g.translate(sh * (hash(Math.floor(t * 60)) - 0.5), sh * (hash(Math.floor(t * 60) + 7) - 0.5));
          g.fillStyle = "rgba(28,34,46,0.5)"; g.fillRect(-HW, TOPY, 2 * HW, FY - TOPY);
          const red = pre > 0 ? pre * (0.6 + 0.4 * Math.sin(t * 24)) : 0;
          if (pre > 0) { g.save(); g.shadowColor = "#ff3b3b"; g.shadowBlur = 22 * pre; }
          for (const p of PIECES) steel(p.x, p.y, p.w, p.h, p.h === 26 ? 0 : red);
          if (pre > 0) g.restore();
          g.font = "800 15px Inter, sans-serif"; g.letterSpacing = "8px"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "rgba(25,27,31,0.72)";
          g.fillText("SPLIT ORBIT", -HW * 0.55, TOPY + 9); g.fillText("SPLIT ORBIT", HW * 0.55, TOPY + 9);
          g.restore(); return;
        }
        const u = t - TB;
        for (const p of PIECES) {
          const cx0 = p.x + p.w / 2, cy0 = p.y + p.h / 2, dx = cx0, dy = cy0 - 120, dd = Math.hypot(dx, dy) + 1e-6;
          const ox = (dx / dd) * p.v * u, oy = (dy / dd) * p.v * u - p.up * u + 700 * u * u;
          g.save(); g.translate(cx0 + ox, cy0 + oy); g.rotate(p.vr * u); g.translate(-cx0, -cy0); steel(p.x, p.y, p.w, p.h, 1); g.restore(); }
        g.restore();
        if (u < 0.9) { const k = u / 0.9; g.save(); g.globalAlpha = 1 - k;
          for (let i = 0; i < 70; i++) { const a = hash(i + 200) * 7, r0 = 200 + (60 + 900 * hash(i + 300)) * k; g.fillStyle = i % 3 ? "#ff5a4a" : "#ffc94a";
            g.fillRect(CX + Math.cos(a) * r0, CY + 120 + Math.sin(a) * r0 + 300 * k * k, 5, 3); }
          g.restore(); }
      }
      // the hammers: felt-tipped steel heads on rods from the top rail; the piano keys below light up on each strike
      const NOTE = ["C", "D", "E", "G", "A", "C", "D", "E"];
      function drawHammers(t) {
        const S = A.S, u = Math.max(0, t - TB);
        for (let h = 0; h < NH; h++) {
          const x = A.hx(h), w = HWD - 8, yb = S.hy[h];
          g.save();
          if (u > 0) { g.translate((hash(h + 3) - 0.5) * 400 * u, -300 * u + 900 * u * u); g.rotate((hash(h + 9) - 0.5) * 4 * u); g.globalAlpha = Math.max(0, 1 - u / 1.3); }
          g.fillStyle = metal(x - 5, 0, x + 5, 0); g.fillRect(x - 5, TOPY + 20, 10, yb - HH - TOPY - 18);
          g.shadowColor = "rgba(0,0,0,0.8)"; g.shadowBlur = 10;
          g.fillStyle = metal(0, yb - HH, 0, yb); g.beginPath(); g.roundRect(x - w / 2, yb - HH, w, HH - 10, 5); g.fill();
          g.shadowBlur = 0;
          // felt tip, glows gold just after a strike
          const lit = clamp(1 - (t - S.hs[h] - 0.16) / 0.35, 0, 1) * (t - S.hs[h] >= 0.12 ? 1 : 0);
          g.fillStyle = lit > 0 ? "rgb(" + Math.round(150 + 105 * lit) + "," + Math.round(40 + 161 * lit) + "," + Math.round(50 + 24 * lit) + ")" : "#8a2b33";
          if (lit > 0) { g.shadowColor = "#ffc94a"; g.shadowBlur = 18 * lit; }
          g.beginPath(); g.roundRect(x - w / 2 + 3, yb - 11, w - 6, 11, 4); g.fill();
          g.shadowBlur = 0; g.font = "800 13px Inter, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "rgba(25,27,31,0.7)"; g.fillText(NOTE[h], x, yb - HH + 15);
          g.restore();
        }
      }
      function drawKeys(t) {
        const S = A.S, u = Math.max(0, t - TB);
        g.save(); if (u > 0) { g.translate(0, 250 * u + 800 * u * u); g.globalAlpha = Math.max(0, 1 - u / 1.2); }
        for (let h = 0; h < NH; h++) {
          const x0 = -HW + h * HWD + 1.5, w = HWD - 3, lit = clamp(1 - (t - S.hs[h] - 0.16) / 0.4, 0, 1) * (t - S.hs[h] >= 0.12 ? 1 : 0);
          const dip = lit * 4;
          g.fillStyle = lit > 0 ? "rgb(255," + Math.round(255 - 54 * lit) + "," + Math.round(255 - 181 * lit) + ")" : "#eef0f3";
          if (lit > 0) { g.shadowColor = "#ffc94a"; g.shadowBlur = 20 * lit; }
          g.beginPath(); g.roundRect(x0, FY + dip, w, 34 - dip, [0, 0, 5, 5]); g.fill(); g.shadowBlur = 0;
          if (h > 0 && h !== 3 && h !== 7) { g.fillStyle = "#16171a"; g.beginPath(); g.roundRect(x0 - 13, FY, 22, 20, [0, 0, 3, 3]); g.fill(); }
        }
        g.restore();
      }
      // a crushed ball pops: thin pearly bubble rings fly out where it split
      function drawPops(t) {
        const S = A.S; g.save(); g.lineWidth = 1.6;
        for (let k = 0; k < 64; k++) { const u = t - S.pt[k]; if (u < 0 || u > 0.45) continue; const q = u / 0.45;
          for (let j = 0; j < 4; j++) { const a = hash(k * 7 + j + S.pt[k] * 13) * 7, d = (6 + 26 * hash(k + j * 3 + S.pt[k])) * Math.sqrt(q) + 2;
            g.globalAlpha = 0.85 * (1 - q); g.strokeStyle = "hsl(" + ((S.pc[k] * 4 + j * 60) % 360) + ",80%,80%)";
            g.beginPath(); g.arc(S.px[k] + Math.cos(a) * d, S.py[k] + Math.sin(a) * d, 2 + 7 * q * hash(j + k), 0, 7); g.stroke(); } }
        g.restore();
      }
      function drawBalls(t) {
        const S = A.S, half = 24;
        for (let i = 0; i < S.n; i++) { if (!S.a[i]) continue; const sp = SPR[S.c[i]], age = t - S.born[i];
          if (S.a[i] === 3) { const q = Math.min(1, (t - S.die[i]) / 0.2), s = 1 - 0.8 * q; g.globalAlpha = 1 - 0.6 * q; g.drawImage(sp, S.x[i] - half * s, S.y[i] - half * s, 48 * s, 48 * s); g.globalAlpha = 1; continue; }
          if (age < 0.12) { const s = 0.4 + 0.6 * age / 0.12; g.drawImage(sp, S.x[i] - half * s, S.y[i] - half * s, 48 * s, 48 * s); }
          else g.drawImage(sp, S.x[i] - half, S.y[i] - half, 48, 48); }
      }
""" + open(os.path.join(ROOT, "..", "shared", "pct_badge.js")).read() + r"""
      const renderAt = (t) => {
        const f = clamp(Math.round(t * FPS), 0, Math.round(DUR * FPS)); goTo(f); const tt = f / FPS;
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.fillStyle = "#000"; g.fillRect(0, 0, 1080, 1920);
        // brand plate above the arena: the account name, always in the same place
        { g.save(); g.font = "800 50px Inter, sans-serif"; g.letterSpacing = "16px"; g.textAlign = "center"; g.textBaseline = "middle";
          const gr = g.createLinearGradient(0, 425, 0, 475); gr.addColorStop(0, "#f4f5f7"); gr.addColorStop(0.55, "#b9bec6"); gr.addColorStop(1, "#7d838c");
          g.shadowColor = "rgba(255,201,74,0.35)"; g.shadowBlur = 18; g.fillStyle = gr; g.fillText("SPLIT ORBIT", 548, 452);
          g.shadowBlur = 0; g.font = "500 22px 'JetBrains Mono', monospace"; g.letterSpacing = "6px"; g.fillStyle = "rgba(255,201,74,0.9)"; g.fillText("@split.orbit", 543, 1452);
          g.restore(); }
        // camera: slow push in while it fills, a punch at the break
        const fill = clamp(tt / 30, 0, 1), z = 1.0 + 0.04 * sstep(fill) + (tt > TB ? 0.1 * sstep((tt - TB) / 0.9) : 0);
        const sh = tt > TB && tt < TB + 0.6 ? 16 * (1 - (tt - TB) / 0.6) : 0;
        g.translate(540 + sh * (hash(f) - 0.5), 980 + sh * (hash(f + 3) - 0.5)); g.scale(z, z); g.translate(-540, -980);
        countAlive();
        drawWall(tt);
        g.save(); g.translate(CX, CY); drawKeys(tt); drawBalls(tt); drawPops(tt); drawHammers(tt); g.restore();
        if (tt <= TB) drawPct(tt, CX, CY + TOPY - 36, 30);
        g.setTransform(1, 0, 0, 1, 0, 0);
        if (tt > TB && tt < TB + 0.25) { g.fillStyle = "rgba(255,255,255," + 0.55 * (1 - (tt - TB) / 0.25) + ")"; g.fillRect(0, 0, 1080, 1920); }
        if (tt > DUR - 0.5) { g.fillStyle = "rgba(0,0,0," + sstep((tt - DUR + 0.5) / 0.5) + ")"; g.fillRect(0, 0, 1080, 1920); }
      };
      const tl = gsap.timeline({ paused: true });
      tl.to({ v: 0 }, { v: 1, duration: DUR, ease: "none" }, 0);
      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => renderAt(tl.time()));
      renderAt(0);
      window.__timelines["visuals"] = tl;
""").replace("__DUR__", str(DUR)).replace("__TB__", str(TIM["TB"])).replace("__FULL__", str(TIM["FULL"]))

VIS = """<template>
  <style>
    #root { position: absolute; inset: 0; background: #000; overflow: hidden; }
  </style>
  <div id="root" data-composition-id="visuals" data-width="1080" data-height="1920" data-layout-allow-overlap data-layout-allow-overflow>
    <canvas id="v-c" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
  </div>
  <script>
    (function () {
""" + sim + RENDER + """    })();
  </script>
</template>
"""

INDEX = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>Split Orbit 16</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
      #root {{ position: relative; width: 100%; height: 100%; background: #000; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
      <div id="visuals" class="clip" data-composition-id="visuals" data-composition-src="compositions/visuals.html" data-start="0" data-duration="{DUR}" data-track-index="0" data-width="1080" data-height="1920"></div>
      <audio id="mix" src="assets/sfx/mix.wav" data-start="0" data-duration="{DUR}" data-track-index="3" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
open(os.path.join(ROOT, "compositions", "visuals.html"), "w").write(VIS)
open(os.path.join(ROOT, "index.html"), "w").write(INDEX)
print("built", DUR)
