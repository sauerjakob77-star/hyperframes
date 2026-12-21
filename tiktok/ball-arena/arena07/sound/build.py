"""Split Orbit 07 "The Scale" - builds index.html and compositions/visuals.html.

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
      // everything below is drawn in the arena's own frame: origin at the centre, y down
      const GOLDC = "#ffc94a";
      function drawStand(t) {
        if (t > TB + 0.45) return;
        g.save(); g.beginPath(); g.moveTo(-12, A.PY); g.lineTo(12, A.PY); g.lineTo(46, R - 6); g.lineTo(-46, R - 6); g.closePath();
        g.fillStyle = metal(-46, 0, 46, 0); g.fill();
        g.font = "800 15px Inter, sans-serif"; g.letterSpacing = "4px"; g.textAlign = "center"; g.textBaseline = "middle"; g.fillStyle = "rgba(20,22,26,0.55)";
        g.save(); g.translate(0, (A.PY + R) / 2 + 40); g.rotate(-Math.PI / 2); g.fillText("SPLIT ORBIT", 0, 0); g.restore();
        g.restore(); g.letterSpacing = "0px";
      }
      function drawScale(t) {
        const S = A.S; if (t > TB + 0.45) return;
        const u = t - S.lastSplit, pf = u >= 0 && u < 0.2 ? 1 - u / 0.2 : 0, col = PAL[A.colOf(Math.max(0, S.wi))];
        g.save(); g.translate(0, A.PY); g.rotate(S.th);
        // bin backs: a dark glass panel, the leading side glows a little
        for (const s of [-1, 1]) {
          const lead = (s < 0 ? S.mL - S.mR : S.mR - S.mL) > 0;
          g.fillStyle = lead ? "rgba(255,201,74,0.07)" : "rgba(255,255,255,0.03)";
          g.fillRect(s < 0 ? -A.XO : A.XI, A.YT, A.XO - A.XI, A.YF - A.YT);
        }
        // the roof: a solid wedge with a glowing ridge
        g.beginPath(); g.moveTo(-A.XI, A.YI); g.lineTo(0, A.YA); g.lineTo(A.XI, A.YI); g.lineTo(A.XI, A.YF); g.lineTo(-A.XI, A.YF); g.closePath();
        const gr = g.createLinearGradient(0, A.YA, 0, A.YF); gr.addColorStop(0, "#2a2d33"); gr.addColorStop(1, "#141518"); g.fillStyle = gr; g.fill();
        g.lineCap = "round"; g.lineJoin = "round";
        for (const sg of A.SEGS) {
          g.shadowColor = "rgba(0,0,0,0.9)"; g.shadowBlur = 8; g.lineWidth = 2 * A.WT + 2; g.strokeStyle = "#c3c8cf"; g.beginPath(); g.moveTo(sg[0], sg[1]); g.lineTo(sg[2], sg[3]); g.stroke();
          g.shadowBlur = 0; g.lineWidth = 2.2; g.strokeStyle = "rgba(255,255,255,0.8)"; g.beginPath(); g.moveTo(sg[0], sg[1]); g.lineTo(sg[2], sg[3]); g.stroke();
        }
        // the ridge flashes on every split
        g.save(); g.shadowColor = col; g.shadowBlur = 10 + 26 * pf; g.fillStyle = pf > 0 ? col : "#e8eaee"; g.beginPath(); g.arc(0, A.YA, A.WT + 3 + 3 * pf, 0, 7); g.fill(); g.restore();
        // live counts on the bin floors
        g.font = "800 26px Inter, sans-serif"; g.textAlign = "center"; g.textBaseline = "middle";
        for (const s of [-1, 1]) {
          const m = s < 0 ? S.mL : S.mR, lead = (s < 0 ? S.mL - S.mR : S.mR - S.mL) > 0;
          g.fillStyle = lead ? GOLDC : "rgba(230,232,236,0.85)"; g.shadowColor = lead ? GOLDC : "transparent"; g.shadowBlur = lead ? 12 : 0;
          g.fillText(String(m), s * (A.XI + A.XO) / 2, A.YF + 30);
        }
        g.shadowBlur = 0;
        g.restore();
      }
      function drawNozzle(t) {
        const S = A.S; if (t > TB + 0.12) return;
        const x = S.nz, y = A.NZY - 26, on = S.queue > 0;
        g.save();
        g.fillStyle = metal(x - 30, y, x + 30, y); g.beginPath(); g.moveTo(x - 34, y - 22); g.lineTo(x + 34, y - 22); g.lineTo(x + 14, y + 12); g.lineTo(x - 14, y + 12); g.closePath(); g.fill();
        g.fillStyle = on ? "#ffffff" : "#5c6066"; g.shadowColor = "#fff"; g.shadowBlur = on ? 14 : 0; g.fillRect(x - 12, y + 10, 24, 4);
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
        countAlive(); drawStand(tt); drawScale(tt); drawBalls(tt); drawNozzle(tt);
        g.restore();
        drawPct(tt, CX, CY + A.PY, 34);
        // the question at the start, the answer after the break
        { const q = tt < 3.2 ? 1 - sstep((tt - 2.6) / 0.6) : 0, w = tt > TB + 0.5 ? sstep((tt - TB - 0.5) / 0.4) : 0;
          g.save(); g.textAlign = "center"; g.textBaseline = "middle";
          if (q > 0) { g.globalAlpha = q; g.font = "800 54px Inter, sans-serif"; g.fillStyle = "#fff"; g.shadowColor = "rgba(255,201,74,0.6)"; g.shadowBlur = 22; g.fillText("LEFT OR RIGHT?", CX, CY - 250); }
          if (w > 0) { g.globalAlpha = w; const s = 0.85 + 0.15 * w; g.translate(CX, CY); g.scale(s, s); g.fillStyle = "rgba(0,0,0,0.78)"; g.beginPath(); g.roundRect(-330, -110, 660, 220, 36); g.fill(); g.font = "900 92px Inter, sans-serif"; g.fillStyle = "#ffc94a"; g.shadowColor = "#ffc94a"; g.shadowBlur = 30;
            g.fillText(A.S.slam < 0 ? "LEFT WINS" : "RIGHT WINS", 0, -20); g.shadowBlur = 0; g.font = "700 34px Inter, sans-serif"; g.fillStyle = "#fff";
            g.fillText(A.S.wL + " vs " + A.S.wR, 0, 60); }
          g.restore(); }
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
    <title>Split Orbit 07</title>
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
