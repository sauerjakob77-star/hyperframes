"""Split Orbit 10 "Planet Gear" - builds index.html and compositions/visuals.html.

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
      const A = createArena({ TB: __TB__ });
      const { CX, CY, R, BR, TB, FPS } = A;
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
      // the ring gear: a toothed inner edge, a plain outer edge
      function ringPath(a0, a1) {
        const n = Math.max(8, Math.ceil(((a1 - a0) / (Math.PI * 2)) * A.NR * 10));
        g.beginPath();
        for (let k = 0; k <= n; k++) { const a = a0 + ((a1 - a0) * k) / n, r = A.ringR(a); if (k) g.lineTo(Math.cos(a) * r, Math.sin(a) * r); else g.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
        g.arc(0, 0, R + 16, a1, a0, true); g.closePath();
      }
      const FR = 22, FRAG = [];
      for (let i = 0; i < FR; i++) { const a0 = (i + 0.15 * (hash(i) - 0.5)) / FR * Math.PI * 2, a1 = (i + 1 + 0.15 * (hash(i + 1) - 0.5)) / FR * Math.PI * 2;
        FRAG.push({ a0, a1, v: 380 + 520 * hash(i + 9), vr: (hash(i + 3) - 0.5) * 7, up: 200 + 300 * hash(i + 5) }); }
      function drawWall(t) {
        const pre = clamp((t - (TB - 2.0)) / 2.0, 0, 1);
        if (t < TB) {
          const sh = pre > 0 ? pre * pre * 5 : 0, ox = sh * (hash(Math.floor(t * 60)) - 0.5), oy = sh * (hash(Math.floor(t * 60) + 7) - 0.5);
          g.save(); g.translate(CX + ox, CY + oy);
          g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 16;
          g.fillStyle = metal(-R, -R, R, R); ringPath(0, Math.PI * 2); g.fill();
          g.shadowBlur = 0; g.strokeStyle = "rgba(255,255,255,0.35)"; g.lineWidth = 1.5; g.beginPath(); g.arc(0, 0, R + 16, 0, 7); g.stroke();
          // bolts in the rim
          for (let k = 0; k < 12; k++) { const a = (k / 12) * Math.PI * 2 + 0.13; g.fillStyle = "rgba(40,42,46,0.7)"; g.beginPath(); g.arc(Math.cos(a) * (R + 6), Math.sin(a) * (R + 6), 2.6, 0, 7); g.fill(); }
          // it glows red as it is about to give
          if (pre > 0) { g.globalAlpha = pre * (0.5 + 0.5 * Math.sin(t * 30)); g.strokeStyle = "#ff3b3b"; g.shadowColor = "#ff3b3b"; g.shadowBlur = 24; g.lineWidth = 4; g.beginPath(); g.arc(0, 0, R + 16, 0, 7); g.stroke(); }
          g.restore();
          return;
        }
        const u = t - TB;
        g.save();
        for (const f of FRAG) { const am = (f.a0 + f.a1) / 2, d = f.v * u, px = CX + Math.cos(am) * d, py = CY + Math.sin(am) * d - f.up * u + 700 * u * u;
          g.save(); g.translate(px, py); g.translate(Math.cos(am) * R, Math.sin(am) * R); g.rotate(f.vr * u); g.translate(-Math.cos(am) * R, -Math.sin(am) * R);
          g.fillStyle = metal(-R, -R, R, R); ringPath(f.a0, f.a1); g.fill(); g.restore(); }
        g.restore();
        if (u < 0.9) { const k = u / 0.9; g.save(); g.globalAlpha = 1 - k; g.lineWidth = 26 * (1 - k) + 2; g.strokeStyle = "#fff"; g.shadowColor = "#fff"; g.shadowBlur = 40;
          g.beginPath(); g.arc(CX, CY, R + 40 + 520 * Math.sqrt(k), 0, 7); g.stroke();
          for (let i = 0; i < 70; i++) { const a = hash(i + 200) * 7, r0 = R + (60 + 900 * hash(i + 300)) * k; g.fillStyle = i % 3 ? "#ff5a4a" : "#ffc94a";
            g.fillRect(CX + Math.cos(a) * r0, CY + Math.sin(a) * r0 + 300 * k * k, 5, 3); }
          g.restore(); }
      }
      // everything below is drawn in the arena's own frame: origin at the centre, y down
      const GOLDC = "#ffc94a";
      // the planet gear: teeth, a hub plate with bolts and the engraving; it flies off at the break
      function drawPlanet(t) {
        const P = A.planet(); let ox = 0, oy = 0, rot = 0;
        if (t > TB) { const u = t - TB; ox = Math.cos(A.S.al) * 380 * u; oy = Math.sin(A.S.al) * 380 * u - 250 * u + 700 * u * u; rot = 3 * u; }
        g.save(); g.translate(P.pcx + ox, P.pcy + oy); g.rotate(rot);
        g.shadowColor = "rgba(0,0,0,0.85)"; g.shadowBlur = 14;
        g.beginPath(); const n = A.NP * 12;
        for (let k = 0; k <= n; k++) { const a = (k / n) * Math.PI * 2, r = A.planR(a, P.psi); if (k) g.lineTo(Math.cos(a) * r, Math.sin(a) * r); else g.moveTo(Math.cos(a) * r, Math.sin(a) * r); }
        g.closePath(); g.fillStyle = metal(-A.RP, -A.RP, A.RP, A.RP); g.fill();
        g.shadowBlur = 0; g.strokeStyle = "rgba(30,32,36,0.45)"; g.lineWidth = 1.5;
        g.beginPath(); g.arc(0, 0, A.RP * 0.62, 0, 7); g.stroke();
        g.rotate(P.psi);
        for (let k = 0; k < 6; k++) { const a = (k / 6) * Math.PI * 2; g.fillStyle = "rgba(35,37,41,0.75)"; g.beginPath(); g.arc(Math.cos(a) * A.RP * 0.5, Math.sin(a) * A.RP * 0.5, 4, 0, 7); g.fill(); }
        g.fillStyle = metal(-22, -22, 22, 22); g.beginPath(); g.arc(0, 0, 22, 0, 7); g.fill();
        g.fillStyle = "rgba(30,32,36,0.8)"; g.beginPath(); g.arc(0, 0, 8, 0, 7); g.fill();
        g.font = "800 11px Inter, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "rgba(25,27,31,0.72)";
        const txt = "SPLIT ORBIT \u2022 SPLIT ORBIT \u2022 ", rr = A.RP * 0.36, m = txt.length;
        for (let k = 0; k < m; k++) { const a = (k / m) * Math.PI * 2; g.save(); g.rotate(a); g.translate(0, -rr); g.fillText(txt[k], 0, 0); g.restore(); }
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
      // the metal hub collar around the % badge
      function drawHub(t) {
        if (t > TB + 0.1) return;
        g.save();
        g.shadowColor = "rgba(0,0,0,0.8)"; g.shadowBlur = 10;
        g.fillStyle = metal(-A.HUB, -A.HUB, A.HUB, A.HUB); g.beginPath(); g.arc(0, 0, A.HUB, 0, 7); g.fill();
        g.shadowBlur = 0; g.strokeStyle = "rgba(20,22,26,0.55)"; g.lineWidth = 1.5; g.beginPath(); g.arc(0, 0, A.HUB - 1, 0, 7); g.stroke();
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
        const fill = clamp(tt / 26, 0, 1), z = 1 + 0.06 * sstep(fill) + (tt > TB ? 0.1 * sstep((tt - TB) / 0.9) : 0);
        const sh = tt > TB && tt < TB + 0.6 ? 16 * (1 - (tt - TB) / 0.6) : 0;
        g.translate(540 + sh * (hash(f) - 0.5), 960 + sh * (hash(f + 3) - 0.5)); g.scale(z, z); g.translate(-CX, -CY);
        g.save(); g.translate(CX, CY);
        countAlive(); drawBalls(tt); drawPops(tt); drawPlanet(tt); drawHub(tt);
        g.restore();
        drawPct(tt, CX, CY, 34);
        drawWall(tt);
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
""").replace("__DUR__", str(DUR)).replace("__TB__", str(TIM["TB"]))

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
    <title>Split Orbit 10</title>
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
