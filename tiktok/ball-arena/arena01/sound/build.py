"""Ball Arena 01 - builds index.html and compositions/visuals.html.

The simulation (sound/sim.cjs) is inlined into the composition, so the picture and the sound
cue list (sound/events.cjs) come from the same deterministic run. No text, no logo, no account image.
Run: python3 sound/build.py
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DUR = 33.6

sim = open(os.path.join(HERE, "sim.cjs")).read()
sim = re.sub(r'\nif \(typeof module.*\n?$', "\n", sim)

RENDER = r"""
      const A = createArena();
      const { CX, CY, R, BR, ROD, TB, FPS } = A;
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
      function drawRod(t) {
        const M = A.mach(t), x0 = t < TB ? CX - R : -40;
        g.save(); g.fillStyle = metal(0, CY - ROD, 0, CY + ROD); g.shadowColor = "rgba(0,0,0,0.8)"; g.shadowBlur = 8;
        g.fillRect(x0, CY - ROD, 2 * (CX - x0), 2 * ROD); g.restore();
      }
      function drawMachine(t) {
        const S = A.S, M = A.mach(t), sb = t - S.lastBoom, fl = sb >= 0 && sb < 0.35 ? 1 - sb / 0.35 : 0, col = PAL[S.wi % PAL.length];
        const press = M.active && M.u > A.C_SHUT && M.u < A.C_BOOM ? (M.u - A.C_SHUT) / (A.C_BOOM - A.C_SHUT) : 0;
        const jx = press > 0 ? press * 3 * (hash(Math.floor(t * 90)) - 0.5) : 0;
        for (const side of [-1, 1]) {
          const hx = CX + side * M.off + jx;
          g.save(); g.translate(hx, CY); g.scale(side, 1);
          // solid half-moon (lx >= p, inside RS)
          const p = M.p, a = Math.acos(Math.min(1, p / A.RS));
          g.beginPath(); g.moveTo(p, -A.RS * Math.sin(a)); g.arc(0, 0, A.RS, -a, a); g.closePath();
          g.fillStyle = metal(p, -A.RS, A.RS, A.RS); g.shadowColor = "rgba(0,0,0,0.8)"; g.shadowBlur = 10; g.fill();
          g.shadowBlur = 0; g.lineWidth = 2; g.strokeStyle = "rgba(255,255,255,0.3)"; g.stroke();
          // rivets
          g.fillStyle = "rgba(40,42,46,0.8)"; for (const ry of [-0.62, 0.62]) { g.beginPath(); g.arc(p + 0.42 * (A.RS - p), ry * A.RS * 0.8, 3, 0, 7); g.fill(); }
          // the account name engraved on each shell
          g.save(); g.translate(p + 0.62 * (A.RS - p), 0); g.scale(side, 1); g.rotate(side * Math.PI / 2);
          g.font = "700 13px 'JetBrains Mono', monospace"; g.letterSpacing = "1.5px"; g.textAlign = "center"; g.textBaseline = "middle";
          g.fillStyle = "rgba(255,255,255,0.45)"; g.fillText("SPLIT ORBIT", 0, 1); g.fillStyle = "rgba(30,32,36,0.85)"; g.fillText("SPLIT ORBIT", 0, 0);
          g.restore();
          // glowing edge on the plate
          const eh = A.RS * Math.sin(a) - 6;
          g.fillStyle = fl > 0 ? col : "#ffb347"; g.shadowColor = fl > 0 ? col : "#ff9a2a"; g.shadowBlur = 10 + 30 * fl + 20 * press;
          g.fillRect(p + 1, -eh, 4, 2 * eh);
          // thin outer arc
          g.shadowColor = "rgba(0,0,0,0.8)"; g.shadowBlur = 8; g.lineCap = "round"; g.lineWidth = 2 * A.ATH + 2;
          g.strokeStyle = metal(0, -A.RH, A.RH, A.RH); g.beginPath(); g.arc(0, 0, A.RH, -Math.PI / 2, Math.PI / 2); g.stroke();
          g.shadowBlur = 0; g.lineWidth = 2; g.strokeStyle = "rgba(255,255,255,0.35)"; g.beginPath(); g.arc(0, 0, A.RH - 3, -1.45, 1.45); g.stroke();
          g.restore();
        }
        // the hit: a flash in the seam and a shock ring
        if (fl > 0) { g.save(); g.globalAlpha = fl; g.shadowColor = col; g.shadowBlur = 50;
          g.fillStyle = "#fff"; g.fillRect(CX - 3 - 10 * fl, CY - A.RS * 0.95, 6 + 20 * fl, 2 * A.RS * 0.95);
          g.lineWidth = 6 * fl + 1; g.strokeStyle = col; g.beginPath(); g.arc(CX, CY, A.RH + 20 + 160 * (1 - fl), 0, 7); g.stroke();
          for (let i = 0; i < 24; i++) { const an = hash(i + S.wi * 31) * 7, r0 = 20 + 220 * (1 - fl) * (0.4 + 0.6 * hash(i + 7)); g.fillStyle = i % 2 ? "#fff" : col; g.fillRect(CX + Math.cos(an) * r0, CY + Math.sin(an) * r0, 3, 3); }
          g.restore();
          // where the new ones come out
          const se = t - S.emitT0; if (se < 0.7) { const k = 1 - se / 0.7; for (const d of [-1, 1]) { const py = CY - d * (R - 30);
            const gr = g.createRadialGradient(CX, py, 0, CX, py, 140); gr.addColorStop(0, col); gr.addColorStop(1, "rgba(0,0,0,0)");
            g.save(); g.globalAlpha = 0.45 * k; g.fillStyle = gr; g.fillRect(CX - 140, py - 140, 280, 280); g.restore(); } } }
      }
      function drawBalls(t) {
        const S = A.S, half = 24;
        for (let i = 0; i < S.n; i++) { if (!S.a[i]) continue; const sp = SPR[S.c[i]], age = t - S.born[i];
          if (S.a[i] === 2) { const M = A.mach(t), q = M.u > A.C_SHUT ? Math.min(1, (M.u - A.C_SHUT) / (A.C_BOOM - A.C_SHUT)) : 0, s = 1 - 0.35 * q; g.globalAlpha = 1 - 0.3 * q; g.drawImage(sp, S.x[i] - half * s, S.y[i] - half * s, 48 * s, 48 * s); g.globalAlpha = 1; continue; }
          if (age < 0.12) { const s = 0.4 + 0.6 * age / 0.12; g.drawImage(sp, S.x[i] - half * s, S.y[i] - half * s, 48 * s, 48 * s); }
          else g.drawImage(sp, S.x[i] - half, S.y[i] - half, 48, 48); }
      }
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
        drawRod(tt); drawBalls(tt); drawMachine(tt); drawWall(tt);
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
""".replace("__DUR__", str(DUR))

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
    <title>Ball Arena 01</title>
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
