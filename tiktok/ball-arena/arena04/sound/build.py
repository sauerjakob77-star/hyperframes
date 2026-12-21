"""Split Orbit 04 "Orbit Gates" - builds index.html and compositions/visuals.html.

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
      const PAL = ["#ffffff", "#ff4d6d", "#a259ff", "#2ee86f", "#e6e3ff", "#2f8cff", "#21e6e6", "#ff8a1f",
        "#ff5fc8", "#b6ff2e", "#7a5cff", "#19d3a2", "#ff2fd0", "#5ce1ff", "#ffc94a"];
      // one glow sprite per colour
      const SPR = PAL.map((col) => {
        const s = document.createElement("canvas"), n = 48; s.width = s.height = n; const c = s.getContext("2d");
        const gr = c.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2);
        gr.addColorStop(0, col + "88"); gr.addColorStop(0.4, col + "33"); gr.addColorStop(1, col + "00");
        c.fillStyle = gr; c.fillRect(0, 0, n, n);
        c.beginPath(); c.arc(n / 2, n / 2, BR, 0, 7); c.fillStyle = col; c.fill();
        const hl = c.createRadialGradient(n / 2 - 3, n / 2 - 3, 0, n / 2, n / 2, BR);
        hl.addColorStop(0, "rgba(255,255,255,0.75)"); hl.addColorStop(0.5, "rgba(255,255,255,0.05)"); hl.addColorStop(1, "rgba(0,0,0,0.25)");
        c.fillStyle = hl; c.fill();
        return s;
      });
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
      // wall pieces after the break
      const FR = 46, FRAG = [];
      for (let i = 0; i < FR; i++) { const a0 = (i + 0.08 * (hash(i) - 0.5)) / FR * Math.PI * 2, a1 = (i + 1) / FR * Math.PI * 2;
        FRAG.push({ a0, a1, v: 420 + 520 * hash(i + 9), vr: (hash(i + 3) - 0.5) * 9, up: 200 + 300 * hash(i + 5) }); }

      function drawWall(t) {
        const pre = clamp((t - (TB - 2.2)) / 2.2, 0, 1);
        if (t < TB) {
          const sh = pre > 0 ? pre * pre * 5 : 0, ox = sh * (hash(Math.floor(t * 60)) - 0.5), oy = sh * (hash(Math.floor(t * 60) + 7) - 0.5);
          g.save(); g.translate(ox, oy);
          g.shadowColor = "rgba(255,255,255,0.55)"; g.shadowBlur = 18;
          g.lineWidth = 9; g.strokeStyle = pre > 0.6 && Math.floor(t * 14) % 2 ? "#ffd8d8" : "#f4f4f4";
          g.beginPath(); g.arc(CX, CY, R + 4.5, 0, Math.PI * 2); g.stroke(); g.restore();
          // cracks grow before it breaks
          if (pre > 0) { g.save(); g.strokeStyle = "rgba(0,0,0,0.9)"; g.lineWidth = 3;
            for (let i = 0; i < 9; i++) { const a = hash(i + 40) * Math.PI * 2; if (pre < i / 12) continue; const L = 10 + 14 * pre;
              g.beginPath(); g.moveTo(CX + Math.cos(a) * (R), CY + Math.sin(a) * R); g.lineTo(CX + Math.cos(a + 0.012) * (R + 9), CY + Math.sin(a + 0.012) * (R + 9)); g.stroke();
              g.beginPath(); g.moveTo(CX + Math.cos(a) * (R + 4), CY + Math.sin(a) * (R + 4)); g.lineTo(CX + Math.cos(a + L / R) * (R + 4), CY + Math.sin(a + L / R) * (R + 4)); g.stroke(); }
            g.restore(); }
          return;
        }
        const u = t - TB;
        g.save(); g.shadowColor = "rgba(255,255,255,0.5)"; g.shadowBlur = 12; g.lineWidth = 9; g.strokeStyle = "#f4f4f4"; g.lineCap = "butt";
        for (const f of FRAG) { const am = (f.a0 + f.a1) / 2, d = f.v * u, px = CX + Math.cos(am) * (R + 4.5 + d), py = CY + Math.sin(am) * (R + 4.5 + d) - f.up * u + 700 * u * u;
          g.save(); g.translate(px, py); g.rotate(am + f.vr * u); g.beginPath(); g.arc(-(R + 4.5), 0, R + 4.5, (f.a0 - f.a1) / 2, (f.a1 - f.a0) / 2); g.stroke(); g.restore(); }
        g.restore();
        // spark ring
        if (u < 0.9) { const k = u / 0.9; g.save(); g.globalAlpha = 1 - k; g.lineWidth = 26 * (1 - k) + 2; g.strokeStyle = "#fff"; g.shadowColor = "#fff"; g.shadowBlur = 40;
          g.beginPath(); g.arc(CX, CY, R + 40 + 520 * Math.sqrt(k), 0, 7); g.stroke();
          for (let i = 0; i < 70; i++) { const a = hash(i + 200) * 7, r0 = R + (60 + 900 * hash(i + 300)) * k; g.fillStyle = i % 3 ? "#fff" : "#ffc94a";
            g.fillRect(CX + Math.cos(a) * r0, CY + Math.sin(a) * r0 + 300 * k * k, 4, 4); }
          g.restore(); }
      }
      const GOLD = A.WAVES.length - 1;
      function drawCore(t) {
        // the core: open it glows in the wave colour, shut it is dark; in the last wave it only wants gold
        const S = A.S, RC = A.RC, last = S.wi === GOLD, col = last ? "#ffc94a" : PAL[Math.max(0, S.wi) % PAL.length], open = A.coreOpen(t) && !S.broken;
        const pulse = last ? 0.5 + 0.5 * Math.sin(t * 14) : 0;
        g.save();
        if (open) { const gr = g.createRadialGradient(CX, CY, 0, CX, CY, RC * 2.6); gr.addColorStop(0, col); gr.addColorStop(0.4, "rgba(0,0,0,0)"); g.globalAlpha = 0.35 + 0.35 * pulse; g.fillStyle = gr; g.fillRect(CX - RC * 3, CY - RC * 3, RC * 6, RC * 6); g.globalAlpha = 1; }
        g.beginPath(); g.arc(CX, CY, RC, 0, 7); const gr0 = g.createRadialGradient(CX, CY, 0, CX, CY, RC);
        gr0.addColorStop(0, open ? col : "#1a1b1f"); gr0.addColorStop(open ? 0.45 : 0.7, open ? "rgba(16,16,20,0.95)" : "#111215"); gr0.addColorStop(1, "#0b0c0e");
        g.fillStyle = gr0; g.fill();
        g.lineWidth = 4; g.strokeStyle = open ? col : "rgba(190,196,204,0.45)"; g.shadowColor = col; g.shadowBlur = open ? 16 + 20 * pulse : 0; g.stroke(); g.shadowBlur = 0;
        g.font = "700 8px 'JetBrains Mono', monospace"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "rgba(220,224,230,0.55)";
        const txt = "SPLIT ORBIT · SPLIT ORBIT · ", rot = -t * 0.3;
        for (let i = 0; i < txt.length; i++) { const an = rot + i / txt.length * Math.PI * 2; g.save(); g.translate(CX + Math.cos(an) * (RC - 6), CY + Math.sin(an) * (RC - 6)); g.rotate(an + Math.PI / 2); g.fillText(txt[i], 0, 0); g.restore(); }
        g.restore();
      }
      function drawBoom(t) {
        const S = A.S, u = t - S.lastBoom; if (u < 0 || u > 0.7) return;
        const k = u / 0.7, ci = S.wi === GOLD && S.finalT > 0 ? GOLD : Math.max(0, S.wi - 1), col = PAL[ci % PAL.length];
        g.save(); g.globalAlpha = 1 - k;
        const gr = g.createRadialGradient(CX, CY, 0, CX, CY, 240); gr.addColorStop(0, "#ffffff"); gr.addColorStop(0.25, col); gr.addColorStop(1, "rgba(0,0,0,0)");
        g.fillStyle = gr; g.fillRect(CX - 240, CY - 240, 480, 480);
        g.lineWidth = 12 * (1 - k) + 2; g.strokeStyle = "#fff"; g.shadowColor = col; g.shadowBlur = 30; g.beginPath(); g.arc(CX, CY, A.RC + 360 * Math.sqrt(k), 0, 7); g.stroke();
        for (let i = 0; i < 36; i++) { const an = hash(i + S.wi * 61) * 7, r0 = A.RC + 280 * k * (0.3 + 0.7 * hash(i + 9 + S.wi)); g.fillStyle = i % 2 ? "#fff" : col; g.fillRect(CX + Math.cos(an) * r0, CY + Math.sin(an) * r0, 4, 4); }
        g.restore();
      }
      function drawRings(t) {
        const S = A.S; if (t > TB + 0.12) return;
        const col = S.wi === GOLD ? "#ffc94a" : PAL[Math.max(0, S.wi) % PAL.length];
        g.save(); g.lineCap = "round";
        for (let k = 0; k < 3; k++) {
          const Rk = A.RINGS[k].r, ga = S.ang[k], gh = A.gapOf(k), pass = t - S.passT[k], pf = pass >= 0 && pass < 0.35 ? 1 - pass / 0.35 : 0;
          const a0 = ga + gh, a1 = ga - gh + Math.PI * 2;
          g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 10; g.lineWidth = 2 * A.WT + 3; g.strokeStyle = "#b9bec6";
          g.beginPath(); g.arc(CX, CY, Rk, a0, a1); g.stroke();
          g.shadowBlur = 0; g.lineWidth = 2.5; g.strokeStyle = "rgba(255,255,255,0.75)"; g.beginPath(); g.arc(CX, CY, Rk, a0, a1); g.stroke();
          // tick marks so the turning reads
          g.lineWidth = 2; g.strokeStyle = "rgba(40,42,46,0.9)";
          for (let m = 1; m < 24; m++) { const an = a0 + (a1 - a0) * m / 24; g.beginPath(); g.moveTo(CX + Math.cos(an) * (Rk - A.WT), CY + Math.sin(an) * (Rk - A.WT)); g.lineTo(CX + Math.cos(an) * (Rk + A.WT), CY + Math.sin(an) * (Rk + A.WT)); g.stroke(); }
          // glowing gate posts at the gap ends, brighter when a ball slips through
          for (const an of [ga - gh, ga + gh]) { const x = CX + Math.cos(an) * Rk, y = CY + Math.sin(an) * Rk;
            g.fillStyle = col; g.shadowColor = col; g.shadowBlur = 12 + 30 * pf; g.beginPath(); g.arc(x, y, A.WT + 2 + 3 * pf, 0, 7); g.fill(); g.shadowBlur = 0;
            g.fillStyle = "#fff"; g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill(); }
          if (pf > 0) { g.globalAlpha = 0.5 * pf; g.lineWidth = 3; g.strokeStyle = col; g.beginPath(); g.arc(CX, CY, Rk, ga - gh, ga + gh); g.stroke(); g.globalAlpha = 1; }
        }
        g.restore();
      }
      function drawPorts(t) {
        const S = A.S; if (t > TB + 0.12) return;
        const u = t - S.lastSpawn, on = u >= 0 && u < 0.6 ? 1 - u / 0.6 : 0, col = PAL[Math.max(0, S.wi) % PAL.length];
        g.save();
        for (const a of A.PA) {
          const da = 20 / R, x0 = CX + Math.cos(a) * (R + 4.5), y0 = CY + Math.sin(a) * (R + 4.5);
          g.lineWidth = 13; g.strokeStyle = "#000"; g.beginPath(); g.arc(CX, CY, R + 4.5, a - da, a + da); g.stroke();
          g.lineWidth = 5; g.strokeStyle = on > 0 ? col : "rgba(255,201,74,0.55)"; g.shadowColor = on > 0 ? col : "#ffc94a"; g.shadowBlur = 8 + 30 * on;
          g.beginPath(); g.arc(CX, CY, R + 4.5, a - da, a + da); g.stroke(); g.shadowBlur = 0;
          if (on > 0) { g.globalAlpha = on; const gr = g.createRadialGradient(x0, y0, 0, x0, y0, 110); gr.addColorStop(0, col); gr.addColorStop(1, "rgba(0,0,0,0)"); g.fillStyle = gr; g.fillRect(x0 - 110, y0 - 110, 220, 220); g.globalAlpha = 1; }
        }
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
        countAlive(); drawCore(tt); drawBalls(tt); drawRings(tt); drawBoom(tt); drawPct(tt, CX, CY, 30); drawWall(tt); drawPorts(tt);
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
    <title>Split Orbit 04</title>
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
