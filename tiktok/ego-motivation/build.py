#!/usr/bin/env python3
"""Generates the HyperFrames project for "Waiting for motivation is your ego".

Dark glow style, QUICK WHY logo as centred watermark, one glowing stick figure
(the hero) that lives across the whole film in compositions/hero.html, and one
scene file per spoken sentence. Times come from the word timings of vo.mp3.
Run: python3 build.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent
COMP = ROOT / "compositions"
COMP.mkdir(exist_ok=True)

W, H = 1080, 1920
DUR = 57.4
GROUND = 1500

# sentence starts (s) from the transcript; each scene runs to the next start
STARTS = [0.0, 4.88, 9.2, 13.74, 17.38, 22.22, 27.04, 31.52, 36.22, 39.14, 42.9, 47.66, 51.82, DUR]

COMMON_CSS = """
#root{position:absolute;inset:0;font-family:Inter,sans-serif;color:#fff;overflow:hidden}
.a{position:absolute}
.row{position:absolute;left:0;right:0;display:flex;justify-content:center}
.card{display:inline-block;border:3px solid rgba(255,255,255,.92);border-radius:30px;background:rgba(9,9,11,.86);
 box-shadow:0 0 30px rgba(255,255,255,.26),inset 0 0 26px rgba(255,255,255,.06);text-align:center;padding:24px 40px 26px}
.cap{font-weight:700;font-size:28px;letter-spacing:.32em;color:#cfcfcf;text-transform:uppercase}
.big{font-weight:900;font-size:86px;letter-spacing:-.01em;line-height:1.04;text-shadow:0 0 20px rgba(255,255,255,.55)}
.mid{font-weight:900;font-size:60px;line-height:1.05;text-shadow:0 0 16px rgba(255,255,255,.5)}
.pill{display:inline-block;background:#f2f2f2;color:#111;border-radius:999px;padding:12px 28px;font-weight:900;font-size:30px;
 letter-spacing:.18em;box-shadow:0 0 24px rgba(255,255,255,.5);white-space:nowrap}
.gl{stroke:#fff;fill:none;stroke-linecap:round;stroke-linejoin:round;filter:drop-shadow(0 0 7px rgba(255,255,255,.9))}
.gold{color:#f4c95d;text-shadow:0 0 22px rgba(244,201,93,.75)}
"""

COMMON_JS = """
const tl = gsap.timeline({ paused: true });
const IN = (s, t, o = {}) => tl.fromTo(s,
  { opacity: 0, scale: o.s ?? 0.6, transformOrigin: '50% 50%', x: o.x ?? 0, y: o.y ?? 0, rotation: o.r ?? 0, filter: 'blur(10px)' },
  { opacity: 1, scale: 1, x: 0, y: 0, rotation: o.r2 ?? 0, filter: 'blur(0px)', duration: o.d ?? 0.45, ease: o.e ?? 'back.out(1.7)', immediateRender: o.ir ?? true }, t);
const OUT = (s, t, o = {}) => tl.fromTo(s,
  { opacity: 1, filter: 'blur(0px)' },
  { opacity: 0, scale: o.s ?? 1.18, y: o.y ?? 0, x: o.x ?? 0, filter: 'blur(14px)', duration: o.d ?? 0.3, ease: 'power2.in', immediateRender: false }, t);
const DRAW = (s, t, d = 0.6, e = 'power2.inOut') => tl.fromTo(s, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease: e }, t);
"""


def scene(sid, idx, html, js, extra_css=""):
    start, end = STARTS[idx], STARTS[idx + 1]
    dur = round(end - start, 3)
    doc = f"""<template>
  <style>
{COMMON_CSS}
{extra_css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
{html}
  </div>
  <script>
    (function () {{
{COMMON_JS}
      const T0 = {start};
      const at = (abs) => Math.max(0, +(abs - T0).toFixed(3));
      const END = {dur};
{js}
      window.__timelines["{sid}"] = tl;
    }})();
  </script>
</template>
"""
    (COMP / f"{sid}.html").write_text(doc)
    return sid, start, dur


SCENES = []

# ---------------------------------------------------------------- S1 hook
SCENES.append(scene("s01", 0, """
    <div class="row" style="top:300px"><div id="s01-card" class="card"><div class="cap">Waiting for</div><div class="big">MOTIVATION?</div></div></div>
    <div class="row" style="top:560px"><div id="s01-ego" class="pill">= YOUR EGO</div></div>
    <svg id="s01-glass" class="a" style="left:740px;top:1060px" width="140" height="200" viewBox="0 0 140 200">
      <g class="gl" stroke-width="7"><path d="M20 10 H120 M20 190 H120 M30 12 C30 70 110 80 110 100 C110 120 30 130 30 188 M110 12 C110 70 30 80 30 100 C30 120 110 130 110 188"/></g>
      <path id="s01-sandtop" d="M44 40 H96 L70 92 Z" fill="#fff" opacity=".85"/>
      <path id="s01-sandbot" d="M38 182 H102 L70 150 Z" fill="#fff" opacity=".85"/>
    </svg>
    <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
      <path id="s01-dome" class="gl" stroke-width="8" pathLength="1" stroke-dasharray="1" d="M285 1500 A255 255 0 0 1 795 1500"/>
      <path id="s01-domefill" d="M285 1500 A255 255 0 0 1 795 1500 Z" fill="rgba(255,255,255,.07)"/>
    </svg>
    <div class="row" style="top:1185px"><div id="s01-egolbl" class="cap" style="color:#fff;font-size:34px;font-weight:900">EGO</div></div>
    <div id="s01-fail" class="a pill" style="left:780px;top:1150px">FAILING</div>
""", """
      tl.set('#s01-card', { opacity: 1 }, 0);
      tl.fromTo('#s01-card', { scale: 1.08 }, { scale: 1, duration: 0.6, ease: 'power3.out' }, 0);
      tl.fromTo('#s01-glass', { rotation: 0 }, { rotation: 180, duration: 0.7, ease: 'power3.inOut', transformOrigin: '70px 100px' }, 0.9);
      tl.fromTo('#s01-sandtop', { scaleY: 1 }, { scaleY: 0.2, duration: 3, ease: 'none', svgOrigin: '70 92' }, 0);
      tl.fromTo('#s01-glass', { opacity: 1 }, { opacity: 0, duration: 0.3, immediateRender: false }, 2.2);
      IN('#s01-ego', 2.22, { y: 30 });
      DRAW('#s01-dome', 2.5, 0.5, 'power3.out');
      tl.fromTo('#s01-domefill', { opacity: 0 }, { opacity: 1, duration: 0.4 }, 2.75);
      IN('#s01-egolbl', 2.8, { s: 0.4 });
      tl.fromTo('#s01-fail', { x: 400, y: -120, opacity: 0, rotation: 20 }, { x: -70, y: -20, opacity: 1, rotation: -6, duration: 0.3, ease: 'power2.in' }, 3.45);
      tl.to('#s01-fail', { x: 260, y: -420, rotation: 40, opacity: 0, duration: 0.7, ease: 'power2.out' }, 3.75);
      tl.fromTo('#s01-dome', { opacity: 1 }, { opacity: 0.45, duration: 0.08, yoyo: true, repeat: 3, immediateRender: false }, 3.75);
      OUT(['#s01-card', '#s01-ego'], END - 0.32, { y: -40 });
      OUT(['#s01-dome', '#s01-domefill', '#s01-egolbl'], END - 0.25, { s: 1.05 });
"""))

# ---------------------------------------------------------------- S2 most people
pawns = "".join(
    f'<svg id="s02-p{i}" class="a" style="left:{150 + i*115}px;top:600px" width="80" height="120" viewBox="0 0 80 120">'
    f'<circle cx="40" cy="24" r="17" fill="#fff"/><path d="M40 44 C16 44 14 96 8 112 H72 C66 96 64 44 40 44Z" fill="#fff"/></svg>'
    for i in range(7))
SCENES.append(scene("s02", 1, f"""
    <div class="row" style="top:300px"><div id="s02-card" class="card"><div class="cap">Most people think</div><div id="s02-t1" class="mid">FEEL INSPIRED</div><div id="s02-t2" class="mid">→ THEN START</div></div></div>
    <div id="s02-crowd" style="filter:drop-shadow(0 0 10px rgba(255,255,255,.6))">{pawns}</div>
    <svg id="s02-bulb" class="a" style="left:470px;top:880px" width="140" height="170" viewBox="0 0 140 170">
      <g class="gl" stroke-width="7"><path d="M70 14 C34 14 18 42 22 68 C26 92 46 100 48 124 H92 C94 100 114 92 118 68 C122 42 106 14 70 14Z"/><path d="M52 140 H88 M58 156 H82"/></g>
      <text x="70" y="96" text-anchor="middle" font-family="Inter" font-weight="900" font-size="58" fill="#fff">?</text>
    </svg>
    <div id="s02-block" class="a" style="left:700px;top:1240px;width:270px;height:260px;border:4px solid #fff;border-radius:22px;background:rgba(255,255,255,.12);box-shadow:0 0 34px rgba(255,255,255,.45),inset 0 0 40px rgba(255,255,255,.15)"></div>
    <div id="s02-blbl" class="a pill" style="left:700px;top:1170px">HARD TASK</div>
""", """
      for (let i = 0; i < 7; i++) IN('#s02-p' + i, 0.02 + i * 0.07, { y: 40, s: 0.3 });
      IN('#s02-card', 0.0, { y: -30, s: 0.85 });
      tl.fromTo('#s02-t1', { opacity: 0.15 }, { opacity: 1, duration: 0.3 }, at(6.16));
      tl.fromTo('#s02-t2', { opacity: 0.15 }, { opacity: 1, duration: 0.3 }, at(7.48));
      IN('#s02-bulb', at(6.3), { y: 30 });
      tl.fromTo('#s02-bulb', { opacity: 1 }, { opacity: 0.35, duration: 0.25, yoyo: true, repeat: 3, immediateRender: false }, at(6.9));
      tl.fromTo('#s02-block', { y: -1300, opacity: 0 }, { y: 0, opacity: 1, duration: 0.32, ease: 'power3.in' }, at(7.5));
      tl.fromTo('#s02-block', { scaleY: 0.86 }, { scaleY: 1, duration: 0.35, ease: 'back.out(3)', transformOrigin: '50% 100%', immediateRender: false }, at(7.82));
      IN('#s02-blbl', at(7.9), { y: -20 });
      for (let i = 0; i < 7; i++) tl.fromTo('#s02-p' + i, { y: 0 }, { y: -18, duration: 0.12, yoyo: true, repeat: 1, ease: 'power2.out', immediateRender: false }, at(7.84) + i * 0.02);
      OUT(['#s02-card', '#s02-crowd', '#s02-bulb'], END - 0.32, { y: -40 });
      OUT(['#s02-block', '#s02-blbl'], END - 0.3, { x: 300, s: 1 });
"""))

# ---------------------------------------------------------------- S3 excuse
SCENES.append(scene("s03", 2, """
    <div class="row" style="top:300px"><div id="s03-real" class="pill">IN REALITY</div></div>
    <div class="row" style="top:420px"><div id="s03-card" class="card" style="width:720px;height:250px;position:relative;box-sizing:border-box">
      <div id="s03-front"><div class="cap">Waiting for</div><div class="big">MOTIVATION</div></div>
      <div id="s03-back" style="position:absolute;left:0;right:0;top:24px"><div class="cap">It's just an</div><div class="big">EXCUSE</div></div>
    </div></div>
    <div class="row" style="top:690px"><div id="s03-stamp" class="pill" style="font-size:36px">CLEVER</div></div>
""", """
      IN('#s03-real', 0.04, { y: -20 });
      IN('#s03-card', 0.25, { y: 40, s: 0.8 });
      tl.fromTo('#s03-front', { scaleY: 1, opacity: 1 }, { scaleY: 0, opacity: 0.3, duration: 0.16, ease: 'power2.in' }, at(12.3));
      tl.fromTo('#s03-back', { scaleY: 0, opacity: 0 }, { scaleY: 1, opacity: 1, duration: 0.22, ease: 'back.out(2)' }, at(12.46));
      tl.fromTo('#s03-card', { scaleY: 1 }, { scaleY: 1.06, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, at(12.3));
      tl.fromTo('#s03-stamp', { opacity: 0, scale: 2.4, rotation: -14 }, { opacity: 1, scale: 1, rotation: -7, duration: 0.25, ease: 'power4.in' }, at(12.05));
      OUT(['#s03-real', '#s03-card', '#s03-stamp'], END - 0.32, { y: -40 });
"""))

# ---------------------------------------------------------------- S4 never start
SCENES.append(scene("s04", 3, """
    <div class="row" style="top:300px"><div id="s04-card" class="card"><div class="cap">Never start =</div><div class="big">NEVER KNOW</div></div></div>
    <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
      <path id="s04-line" class="gl" stroke-width="6" stroke-dasharray="18 16" d="M690 1170 V1500"/>
      <rect id="s04-meter" class="gl" stroke-width="6" x="830" y="640" width="70" height="560" rx="35"/>
      <rect id="s04-fill" x="842" y="960" width="46" height="228" rx="23" fill="#fff" opacity=".9"/>
    </svg>
    <div id="s04-start" class="a pill" style="left:600px;top:1100px;font-size:30px">START</div>
    <div id="s04-q" class="a big" style="left:820px;top:690px;width:90px;text-align:center;font-size:100px">?</div>
    <div id="s04-lim" class="a cap" style="left:735px;top:585px;color:#fff">YOUR LIMIT</div>
    <div id="s04-fog" class="a" style="left:780px;top:600px;width:170px;height:400px;border-radius:80px;background:radial-gradient(closest-side,rgba(190,190,190,.55),rgba(190,190,190,0));filter:blur(18px)"></div>
""", """
      IN('#s04-line', 0.05, { s: 1, y: 60 });
      IN('#s04-start', 0.15, { y: 30 });
      IN('#s04-card', at(14.0), { y: -30, s: 0.85 });
      IN('#s04-meter', at(15.4), { y: 60, s: 0.9 });
      IN('#s04-fill', at(15.6), { y: 120, s: 1 });
      IN('#s04-fog', at(15.9), { s: 0.5 });
      IN('#s04-lim', at(16.0), { y: 20 });
      IN('#s04-q', at(16.3), { s: 2 });
      tl.fromTo('#s04-fog', { x: -10 }, { x: 14, duration: 1.2, ease: 'sine.inOut', yoyo: true, repeat: 1, immediateRender: false }, at(16.3));
      tl.fromTo('#s04-start', { y: 0 }, { y: -10, duration: 0.15, yoyo: true, repeat: 3, immediateRender: false }, at(14.3));
      OUT(['#s04-card', '#s04-meter', '#s04-fill', '#s04-q', '#s04-lim', '#s04-fog', '#s04-start', '#s04-line'], END - 0.32, { y: -40 });
"""))

# ---------------------------------------------------------------- S5 ego stays safe
SCENES.append(scene("s05", 4, """
    <div class="row" style="top:300px"><div id="s05-card" class="card"><div class="cap">Your ego stays</div><div class="big" style="display:flex;align-items:center;gap:22px;justify-content:center">
      <svg width="70" height="84" viewBox="0 0 70 84"><path class="gl" stroke-width="8" d="M16 38 V24 C16 6 54 6 54 24 V38"/><rect x="6" y="38" width="58" height="42" rx="10" fill="#fff"/></svg>SAFE</div></div></div>
    <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
      <path id="s05-dome" class="gl" stroke-width="8" pathLength="1" stroke-dasharray="1" d="M300 1500 A290 290 0 0 1 880 1500"/>
      <path id="s05-domefill" d="M300 1500 A290 290 0 0 1 880 1500 Z" fill="rgba(255,255,255,.07)"/>
    </svg>
    <div id="s05-bub" class="a" style="left:150px;top:830px">
      <div style="background:#f3f3f3;color:#111;border-radius:34px;padding:22px 34px;font-weight:900;font-size:40px;letter-spacing:.02em;box-shadow:0 0 26px rgba(255,255,255,.5);white-space:nowrap">I'M JUST NOT IN THE MOOD.</div>
      <svg width="60" height="50" style="position:absolute;left:420px;top:100px"><path d="M0 0 H50 L10 46 Z" fill="#f3f3f3"/></svg>
    </div>
""", """
      DRAW('#s05-dome', 0.1, 0.55, 'power3.out');
      tl.fromTo('#s05-domefill', { opacity: 0 }, { opacity: 1, duration: 0.4 }, 0.4);
      IN('#s05-card', at(17.95), { y: -30, s: 0.85 });
      tl.fromTo('#s05-dome', { scale: 1 }, { scale: 1.03, duration: 0.6, yoyo: true, repeat: 5, ease: 'sine.inOut', svgOrigin: '590 1500', immediateRender: false }, 0.7);
      IN('#s05-bub', at(19.9), { y: 30, s: 0.4, e: 'back.out(2.4)' });
      tl.fromTo('#s05-bub', { rotation: 0 }, { rotation: -2.5, duration: 0.5, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, at(20.5));
      OUT(['#s05-card', '#s05-bub'], END - 0.32, { y: -40 });
      OUT(['#s05-dome', '#s05-domefill'], END - 0.3, { s: 1.05 });
"""))

# ---------------------------------------------------------------- S6 shoes + videos
SCENES.append(scene("s06", 5, """
    <div class="row" style="top:300px"><div id="s06-imag" class="pill">IMAGINE…</div></div>
    <div class="row" style="top:390px"><div id="s06-screen" class="card" style="width:600px;padding:22px 28px 26px">
      <div class="cap" style="text-align:left">Workout video</div>
      <svg width="540" height="230" viewBox="0 0 540 230" style="display:block;margin-top:14px">
        <rect x="2" y="2" width="536" height="200" rx="18" fill="rgba(255,255,255,.08)" stroke="#fff" stroke-width="3"/>
        <path d="M245 70 L305 102 L245 134 Z" fill="#fff"/>
        <rect x="2" y="216" width="536" height="10" rx="5" fill="rgba(255,255,255,.25)"/>
        <rect id="s06-prog" x="2" y="216" width="536" height="10" rx="5" fill="#fff"/>
      </svg></div></div>
    <div class="row" style="top:810px"><div id="s06-week" class="pill" style="font-size:36px;position:relative;width:250px;height:48px;text-align:center">
      <span id="s06-w1" style="position:absolute;left:0;right:0">WEEK 1</span><span id="s06-w2" style="position:absolute;left:0;right:0">WEEK 2</span>
      <span id="s06-w3" style="position:absolute;left:0;right:0">WEEK 3</span><span id="s06-w4" style="position:absolute;left:0;right:0">WEEK 6</span></div></div>
    <svg id="s06-box" class="a" style="left:740px;top:1370px" width="230" height="130" viewBox="0 0 230 130">
      <rect class="gl" stroke-width="6" x="6" y="30" width="218" height="96" rx="10"/>
      <path id="s06-lid" class="gl" stroke-width="6" d="M0 30 H230"/>
      <path class="gl" stroke-width="4" d="M40 70 C60 60 90 60 110 78 L180 80 C190 82 190 100 180 102 H40 Z"/>
    </svg>
    <div id="s06-tag" class="a pill" style="left:780px;top:1200px;font-size:34px">$180</div>
""", """
      IN('#s06-imag', 0.02, { y: -20 });
      tl.fromTo('#s06-box', { y: -900, opacity: 0, rotation: -10 }, { y: 0, opacity: 1, rotation: 0, duration: 0.36, ease: 'power3.in' }, at(22.75));
      tl.fromTo('#s06-box', { scaleY: 0.85 }, { scaleY: 1, duration: 0.3, ease: 'back.out(3)', transformOrigin: '50% 100%', immediateRender: false }, at(23.11));
      tl.fromTo('#s06-tag', { opacity: 0, y: -60, rotation: 0 }, { opacity: 1, y: 0, rotation: 8, duration: 0.4, ease: 'back.out(2.5)' }, at(23.3));
      tl.fromTo('#s06-tag', { rotation: 8 }, { rotation: -6, duration: 0.35, yoyo: true, repeat: 3, ease: 'sine.inOut', immediateRender: false }, at(23.7));
      tl.fromTo('#s06-lid', { y: 0, rotation: 0 }, { y: -30, rotation: -25, duration: 0.3, ease: 'back.out(2)', svgOrigin: '0 30' }, at(24.0));
      tl.fromTo('#s06-imag', { opacity: 1 }, { opacity: 0, duration: 0.25, immediateRender: false }, at(24.6));
      IN('#s06-screen', at(24.75), { y: 50, s: 0.8 });
      tl.fromTo('#s06-prog', { scaleX: 0 }, { scaleX: 1, duration: 2.2, ease: 'none', transformOrigin: '0 0' }, at(25.0));
      IN('#s06-week', at(26.0), { y: 20 });
      const ws = ['#s06-w1', '#s06-w2', '#s06-w3', '#s06-w4'];
      ws.forEach((w, i) => {
        tl.set(w, { opacity: 0 }, 0);
        tl.fromTo(w, { opacity: 0, y: 26 }, { opacity: 1, y: 0, duration: 0.12, ease: 'power2.out' }, at(26.05) + i * 0.22);
        if (i < 3) tl.fromTo(w, { opacity: 1, y: 0 }, { opacity: 0, y: -26, duration: 0.12, immediateRender: false }, at(26.05) + (i + 1) * 0.22);
      });
      OUT(['#s06-screen', '#s06-week'], END - 0.32, { y: -40 });
      OUT(['#s06-box', '#s06-tag'], END - 0.3, { x: 200, s: 1 });
"""))

# ---------------------------------------------------------------- S7 couch, door
SCENES.append(scene("s07", 6, """
    <div class="row" style="top:300px"><div id="s07-card" class="card" style="width:640px;box-sizing:border-box">
      <div class="cap">Feels</div><div class="mid">PRODUCTIVE ✓</div>
      <div style="margin-top:16px;height:22px;border-radius:11px;background:rgba(255,255,255,.2);overflow:hidden"><div id="s07-bar" style="height:22px;width:100%;background:#fff;border-radius:11px;box-shadow:0 0 16px #fff"></div></div>
    </div></div>
    <div class="row" style="top:640px"><div id="s07-km" class="card" style="padding:16px 36px"><div class="cap">Runs outside</div><div class="big">0</div></div></div>
    <svg id="s07-couch" class="a" style="left:400px;top:1310px" width="360" height="190" viewBox="0 0 360 190">
      <g class="gl" stroke-width="7"><path d="M30 80 V20 C30 8 40 4 50 4 H310 C320 4 330 8 330 20 V80"/><path d="M10 82 H350 V150 H10 Z"/><path d="M30 150 V186 M330 150 V186"/></g>
    </svg>
    <svg id="s07-door" class="a" style="left:800px;top:1110px" width="170" height="390" viewBox="0 0 170 390">
      <rect x="8" y="8" width="154" height="382" rx="8" fill="rgba(255,255,255,.06)" class="gl" stroke-width="6"/>
      <circle cx="140" cy="210" r="9" fill="#fff"/>
      <path id="s07-leak" d="M8 390 L-120 390 L8 30 Z" fill="rgba(255,255,255,.08)"/>
    </svg>
    <div id="s07-out" class="a pill" style="left:770px;top:1040px;font-size:30px">OUTSIDE</div>
""", """
      IN('#s07-couch', 0.0, { y: 60, s: 0.9 });
      IN('#s07-card', at(27.3), { y: -30, s: 0.85 });
      tl.fromTo('#s07-bar', { scaleX: 0 }, { scaleX: 1, duration: 0.8, ease: 'power2.out', transformOrigin: '0 0' }, at(27.5));
      IN('#s07-door', at(29.6), { x: 120, s: 1 });
      IN('#s07-out', at(29.85), { y: -20 });
      tl.fromTo('#s07-leak', { opacity: 0.2 }, { opacity: 1, duration: 0.5, yoyo: true, repeat: 2, ease: 'sine.inOut' }, at(29.9));
      IN('#s07-km', at(30.4), { s: 1.8, e: 'power4.out' });
      OUT(['#s07-card', '#s07-km'], END - 0.32, { y: -40 });
      OUT(['#s07-couch', '#s07-door', '#s07-out'], END - 0.3, { s: 1 });
"""))

# ---------------------------------------------------------------- S8 planning phase
plans = "".join(
    f'<div id="s08-l{i}" style="display:flex;align-items:center;gap:14px;font-weight:800;font-size:32px;margin-top:10px">'
    f'<span style="width:26px;height:26px;border:3px solid #fff;border-radius:6px;display:inline-block"></span>PLAN v{i+1}</div>'
    for i in range(6))
SCENES.append(scene("s08", 7, f"""
    <div id="s08-board" class="a card" style="left:560px;top:330px;width:320px;box-sizing:border-box;text-align:left;padding:22px 30px">
      <div class="cap">The plan</div>{plans}
    </div>
    <div id="s08-try" class="a pill" style="left:130px;top:420px">TRYING</div>
    <div id="s08-strug" class="a pill" style="left:130px;top:510px">STRUGGLING</div>
    <div id="s08-hurt" class="a card" style="left:130px;top:610px;padding:14px 30px"><div class="cap">Hurts their</div><div class="mid">PRIDE</div></div>
    <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
      <path id="s08-x1" class="gl" stroke-width="6" pathLength="1" stroke-dasharray="1" d="M120 450 L470 450"/>
      <path id="s08-x2" class="gl" stroke-width="6" pathLength="1" stroke-dasharray="1" d="M120 540 L520 540"/>
    </svg>
""", """
      IN('#s08-board', at(31.9), { y: 40, s: 0.85 });
      for (let i = 0; i < 6; i++) IN('#s08-l' + i, at(32.15) + i * 0.3, { x: -30, s: 0.8, d: 0.3 });
      IN('#s08-try', at(33.1), { x: -40 });
      IN('#s08-strug', at(33.85), { x: -40 });
      DRAW('#s08-x1', at(33.5), 0.25);
      DRAW('#s08-x2', at(34.25), 0.25);
      IN('#s08-hurt', at(34.35), { s: 1.6, e: 'power4.out' });
      tl.fromTo('#s08-hurt', { x: 0 }, { x: 10, duration: 0.05, yoyo: true, repeat: 5, immediateRender: false }, at(34.6));
      OUT(['#s08-board', '#s08-try', '#s08-strug', '#s08-hurt', '#s08-x1', '#s08-x2'], END - 0.32, { y: -40 });
"""))

# ---------------------------------------------------------------- S9 not before
SCENES.append(scene("s09", 8, """
    <div class="row" style="top:300px"><div id="s09-card" class="card"><div class="cap">True motivation</div><div class="big">NOT BEFORE</div></div></div>
    <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
      <path id="s09-axis" class="gl" stroke-width="6" pathLength="1" stroke-dasharray="1" d="M140 760 H900 M880 744 L900 760 L880 776"/>
      <path id="s09-tick" class="gl" stroke-width="6" d="M540 730 V790"/>
      <circle id="s09-orb" cx="320" cy="660" r="44" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="10 10" opacity=".8"/>
      <path id="s09-x" class="gl" stroke-width="7" pathLength="1" stroke-dasharray="1" d="M280 620 L360 700 M360 620 L280 700"/>
    </svg>
    <div id="s09-q" class="a mid" style="left:300px;top:625px">?</div>
    <div id="s09-begin" class="a pill" style="left:465px;top:800px;font-size:30px">BEGIN</div>
    <div id="s09-bef" class="a cap" style="left:230px;top:800px">BEFORE</div>
    <div id="s09-aft" class="a cap" style="left:690px;top:800px">AFTER</div>
""", """
      DRAW('#s09-axis', 0.05, 0.5);
      IN('#s09-tick', 0.3, { s: 0.2 });
      IN('#s09-begin', 0.35, { y: 20 });
      IN('#s09-bef', 0.45, { y: 20 }); IN('#s09-aft', 0.55, { y: 20 });
      IN('#s09-card', at(36.3), { y: -30, s: 0.85 });
      IN('#s09-orb', at(36.5), { s: 0.4 }); IN('#s09-q', at(36.55), { s: 0.4 });
      tl.fromTo('#s09-orb', { rotation: 0 }, { rotation: 90, duration: 2, ease: 'none', svgOrigin: '320 660', immediateRender: false }, at(36.5));
      DRAW('#s09-x', at(37.15), 0.3);
      tl.fromTo(['#s09-orb', '#s09-q'], { opacity: 1 }, { opacity: 0.15, duration: 0.3, immediateRender: false }, at(37.5));
      OUT(['#s09-card', '#s09-x', '#s09-orb', '#s09-q'], END - 0.32, { y: -40 });
      OUT(['#s09-axis', '#s09-tick', '#s09-begin', '#s09-bef', '#s09-aft'], END - 0.3, { s: 1 });
"""))

# ---------------------------------------------------------------- S10 first messy step
SCENES.append(scene("s10", 9, """
    <div class="row" style="top:300px"><div id="s10-card" class="card"><div class="cap">It arrives only after</div><div class="big">STEP 1</div></div></div>
    <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
      <path id="s10-line" class="gl" stroke-width="6" stroke-dasharray="18 16" d="M500 1170 V1500"/>
      <path id="s10-splat" fill="#fff" opacity=".9" d="M612 1496 c-10 -14 6 -18 14 -10 c2 -16 18 -12 16 2 c14 -8 22 6 10 12 c14 4 6 16 -6 10 c0 12 -16 12 -16 0 c-12 6 -24 -4 -18 -14z"/>
    </svg>
    <div id="s10-start" class="a pill" style="left:520px;top:1110px;font-size:30px">START</div>
    <div id="s10-messy" class="a pill" style="left:680px;top:1300px;font-size:30px">MESSY</div>
    <div id="s10-ring" class="a" style="left:555px;top:1158px;width:120px;height:120px;border-radius:50%;border:6px solid #fff;box-shadow:0 0 20px #fff;box-sizing:border-box"></div>
    <div id="s10-orb" class="a" style="left:0;top:0;width:90px;height:90px;border-radius:50%;background:radial-gradient(circle,#fff 0 38%,rgba(255,255,255,.4) 55%,rgba(255,255,255,0) 72%)"></div>
""", """
      IN('#s10-line', 0.05, { s: 1, y: 60 });
      IN('#s10-start', 0.12, { y: 30 });
      tl.fromTo('#s10-start', { opacity: 1 }, { opacity: 0, y: -30, duration: 0.3, immediateRender: false }, at(40.45));
      IN('#s10-card', at(39.3), { y: -30, s: 0.85 });
      tl.fromTo('#s10-card', { scale: 1 }, { scale: 1.06, duration: 0.15, yoyo: true, repeat: 1, immediateRender: false }, at(40.9));
      IN('#s10-messy', at(41.25), { s: 0.4, r: -12, r2: -8 });
      tl.fromTo('#s10-splat', { opacity: 0 }, { opacity: 0.9, duration: 0.12 }, at(41.6));
      tl.fromTo('#s10-orb', { x: 960, y: 260, opacity: 0, scale: 0.4 }, { x: 760, y: 560, opacity: 1, scale: 1, duration: 0.3, ease: 'power2.out' }, at(41.55));
      tl.to('#s10-orb', { x: 570, y: 1173, duration: 0.38, ease: 'power3.in' }, at(41.85));
      tl.to('#s10-orb', { scale: 0.2, opacity: 0, duration: 0.15 }, at(42.23));
      tl.fromTo('#s10-ring', { opacity: 0, scale: 0.2 }, { opacity: 1, scale: 1, duration: 0.18, ease: 'power2.out' }, at(42.22));
      tl.to('#s10-ring', { opacity: 0, scale: 3, duration: 0.45, ease: 'power2.out' }, at(42.4));
      OUT(['#s10-card', '#s10-messy'], END - 0.32, { y: -40 });
      OUT(['#s10-line', '#s10-start', '#s10-splat'], END - 0.3, { s: 1 });
"""))

# ---------------------------------------------------------------- S11 let go of great
SCENES.append(scene("s11", 10, """
    <div class="row" style="top:300px"><div id="s11-card" class="card" style="position:relative;width:700px;height:190px;box-sizing:border-box">
      <div id="s11-a"><div class="cap">Let go of needing to be</div><div class="big">GREAT</div></div>
      <div id="s11-b" style="position:absolute;left:0;right:0;top:24px"><div class="cap">Then starting gets</div><div class="big">EASY</div></div></div></div>
    <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
      <ellipse id="s11-dust" cx="470" cy="1490" rx="160" ry="26" fill="rgba(255,255,255,.35)" style="filter:blur(10px)"/>
    </svg>
""", """
      IN('#s11-card', 0.05, { y: -30, s: 0.85 });
      tl.fromTo('#s11-a', { opacity: 1, scaleY: 1 }, { opacity: 0, scaleY: 0, duration: 0.18, ease: 'power2.in', immediateRender: false }, at(46.0));
      tl.fromTo('#s11-b', { opacity: 0, scaleY: 0 }, { opacity: 1, scaleY: 1, duration: 0.25, ease: 'back.out(2)' }, at(46.2));
      tl.fromTo('#s11-dust', { opacity: 0, scaleX: 0.3 }, { opacity: 1, scaleX: 1, duration: 0.15, svgOrigin: '470 1490' }, at(43.9));
      tl.to('#s11-dust', { svgOrigin: '470 1490', opacity: 0, scaleX: 1.8, duration: 0.6 }, at(44.05));
      OUT(['#s11-card'], END - 0.32, { y: -40 });
"""))

# ---------------------------------------------------------------- S12 momentum chart
pts = []
import math
for i in range(61):
    u = i / 60
    x = 110 + u * 830
    y = 1495 - (math.exp(5.2 * u) - 1) / (math.exp(5.2) - 1) * 905
    pts.append(f"{x:.1f} {y:.1f}")
curve = "M" + " L".join(pts)
SCENES.append(scene("s12", 11, f"""
    <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
      <path id="s12-yax" class="gl" stroke-width="5" d="M110 500 V1500"/>
      <path id="s12-curve" class="gl" stroke-width="9" pathLength="1" stroke-dasharray="1" d="{curve}"/>
      <g id="s12-speed" class="gl" stroke-width="5" opacity=".7"><path d="M150 1460 H230"/><path d="M360 1430 H420"/><path d="M560 1470 H660"/><path d="M800 1450 H860"/></g>
      <circle id="s12-dot" cx="940" cy="590" r="16" fill="#fff" style="filter:drop-shadow(0 0 18px #fff)"/>
    </svg>
    <div id="s12-act" class="a pill" style="left:150px;top:1205px">ACTION</div>
    <div id="s12-mom" class="a pill" style="left:420px;top:1050px">MOMENTUM</div>
    <div id="s12-mom2" class="a pill" style="left:520px;top:860px">MOMENTUM ×2</div>
    <div id="s12-card" class="a card" style="left:150px;top:540px"><div class="cap">Builds</div><div class="big">REAL DRIVE</div></div>
""", """
      IN('#s12-yax', 0.0, { s: 1, y: 80 });
      DRAW('#s12-curve', 0.05, 3.2, 'power1.in');
      IN('#s12-act', 0.02, { y: 20 });
      IN('#s12-mom', at(48.3), { y: 20 });
      IN('#s12-mom2', at(49.35), { y: 20 });
      IN('#s12-dot', at(50.55), { s: 0.2 });
      IN('#s12-card', at(50.6), { s: 1.5, e: 'power4.out' });
      tl.fromTo('#s12-dot', { scale: 1 }, { scale: 1.5, duration: 0.3, yoyo: true, repeat: 1, svgOrigin: '940 590', immediateRender: false }, at(50.9));
      tl.fromTo('#s12-speed', { x: 0 }, { x: -900, duration: 3.9, ease: 'none' }, 0);
      OUT(['#s12-yax', '#s12-curve', '#s12-dot', '#s12-act', '#s12-mom', '#s12-mom2', '#s12-card', '#s12-speed'], END - 0.32, { y: -40 });
"""))

# ---------------------------------------------------------------- S13 stop waiting / today
SCENES.append(scene("s13", 12, """
    <div class="row" style="top:300px"><div id="s13-card" class="card" style="position:relative">
      <div class="cap">Stop waiting to</div><div class="mid" style="position:relative;display:inline-block">FEEL READY
        <div id="s13-strike" style="position:absolute;left:-10px;right:-10px;top:30px;height:8px;background:#fff;border-radius:4px;box-shadow:0 0 14px #fff"></div></div></div></div>
    <div class="row" style="top:520px"><div id="s13-bad" class="card"><div class="cap">Be bad at</div><div class="mid">SOMETHING NEW</div></div></div>
    <div class="row" style="top:690px"><div id="s13-today" class="big gold" style="font-size:120px">TODAY.</div></div>
""", """
      IN('#s13-card', 0.02, { y: -30, s: 0.85 });
      tl.fromTo('#s13-strike', { scaleX: 0 }, { scaleX: 1, duration: 0.3, ease: 'power3.out', transformOrigin: '0 50%' }, at(52.85));
      IN('#s13-bad', at(54.3), { y: 40, s: 0.8 });
      tl.fromTo('#s13-bad', { rotation: 0 }, { rotation: 2, duration: 0.1, yoyo: true, repeat: 5, immediateRender: false }, at(54.7));
      IN('#s13-today', at(55.3), { s: 2.2, e: 'power4.out', d: 0.4 });
      tl.fromTo('#s13-today', { scale: 1 }, { scale: 1.05, duration: 0.5, yoyo: true, repeat: 2, ease: 'sine.inOut', immediateRender: false }, at(55.9));
"""))

# ---------------------------------------------------------------- backdrop (bg + logo + ground)
(COMP / "backdrop.html").write_text(f"""<template>
  <style>
#root{{position:absolute;inset:0;background:#060607;overflow:hidden;font-family:Inter,sans-serif}}
#bd-dots{{position:absolute;inset:-60px;background-image:radial-gradient(rgba(255,255,255,.07) 1.6px,transparent 1.8px);background-size:38px 38px}}
#bd-light{{position:absolute;left:90px;top:560px;width:900px;height:900px;border-radius:50%;background:radial-gradient(closest-side,rgba(255,255,255,.075),rgba(255,255,255,0))}}
.bk{{position:absolute;border-radius:50%;background:radial-gradient(closest-side,rgba(255,255,255,.06),rgba(255,255,255,0))}}
#bd-vig{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,0) 45%,rgba(0,0,0,.75) 100%)}}
#bd-ground{{position:absolute;left:60px;top:{GROUND}px;width:960px;height:5px;border-radius:3px;background:#fff;opacity:.85;box-shadow:0 0 14px rgba(255,255,255,.8)}}
#bd-logo{{position:absolute;left:0;right:0;top:870px;display:flex;flex-direction:column;align-items:center;opacity:.5}}
#bd-quick{{font-family:'Space Mono',monospace;font-weight:700;font-size:30px;letter-spacing:.55em;color:#bdbdbd;margin-left:.55em}}
#bd-why{{display:flex;align-items:flex-end;gap:4px;font-family:'Archivo Black',sans-serif;font-size:104px;line-height:.9;color:#d8d8d8;text-shadow:0 0 14px rgba(255,255,255,.25)}}
#bd-tag{{margin-top:16px;background:#d9d9d9;color:#222;border-radius:999px;padding:8px 22px;font-weight:900;font-size:24px;letter-spacing:.2em}}
  </style>
  <div id="root" data-composition-id="backdrop" data-width="{W}" data-height="{H}" data-layout-ignore>
    <div id="bd-dots"></div>
    <div id="bd-light"></div>
    <div id="bd-b1" class="bk" style="left:-120px;top:300px;width:520px;height:520px"></div>
    <div id="bd-b2" class="bk" style="left:640px;top:1250px;width:600px;height:600px"></div>
    <div id="bd-b3" class="bk" style="left:560px;top:120px;width:420px;height:420px"></div>
    <div id="bd-logo">
      <div id="bd-quick">QUICK</div>
      <div id="bd-why">WH<svg width="86" height="94" viewBox="0 0 86 94" style="margin-bottom:2px"><g stroke="#d8d8d8" stroke-width="17" stroke-linecap="round" fill="none"><path d="M10 9 L43 50 L76 9 M43 50 V86"/></g><circle cx="43" cy="22" r="12" fill="#d8d8d8"/></svg></div>
      <div id="bd-tag">MOST PEOPLE WAIT</div>
    </div>
    <div id="bd-ground"></div>
    <div id="bd-vig"></div>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo('#bd-dots', {{ x: 0, y: 0 }}, {{ x: -38, y: -76, duration: {DUR}, ease: 'none' }}, 0);
      tl.fromTo('#bd-b1', {{ x: 0, y: 0 }}, {{ x: 160, y: 220, duration: {DUR}, ease: 'sine.inOut' }}, 0);
      tl.fromTo('#bd-b2', {{ x: 0, y: 0 }}, {{ x: -220, y: -160, duration: {DUR}, ease: 'sine.inOut' }}, 0);
      tl.fromTo('#bd-b3', {{ x: 0, y: 0 }}, {{ x: -120, y: 260, duration: {DUR}, ease: 'sine.inOut' }}, 0);
      tl.fromTo('#bd-light', {{ scale: 1, opacity: 0.8 }}, {{ scale: 1.15, opacity: 1, duration: 4, yoyo: true, repeat: 13, ease: 'sine.inOut' }}, 0);
      tl.fromTo('#bd-logo', {{ opacity: 0.5, scale: 1 }}, {{ opacity: 0.95, scale: 1.08, duration: 0.6, ease: 'power3.out' }}, 55.5);
      window.__timelines["backdrop"] = tl;
    }})();
  </script>
</template>
""")

# ---------------------------------------------------------------- hero (the stick figure)
HERO_KEYS = r"""
// K(time, params, transitionSeconds, ease)  ease: io (sine), o (overshoot), in (accelerate), lin
const STAND = { lean: 0, head: 0, aU: 12, aL: 14, bU: -12, bL: 14, hA: 4, kA: 6, hB: -4, kB: 6, seat: 0, lift: 0, wob: 0 };
// S1 sitting on the floor, chin on hand, waiting
K(0, { x: 540, seat: 1, seatY: 1484, lean: 16, head: 14, hA: 118, kA: 92, hB: 108, kB: 82, aU: 48, aL: 118, bU: 20, bL: 40 }, 0);
K(1.2, { head: 6 }, 0.6); K(2.0, { head: 16 }, 0.6);
K(2.55, { head: -20, lean: 6 }, 0.35);
K(3.72, { lean: -14, head: -22, aU: 125, aL: 40, bU: 150, bL: 50 }, 0.16, 'o');
K(4.5, { lean: 6, head: 4, aU: 60, aL: 70, bU: 20, bL: 40 }, 0.6);
// S2 stands up, looks at the bulb, flinches at the block
K(5.05, { lean: 38, head: 10, seat: 0.55 }, 0.3);
K(5.7, Object.assign({}, STAND), 0.55);
K(6.6, { head: -24, aU: 150, aL: 20, lean: -3 }, 0.35, 'o');
K(7.4, { head: -10, aU: 25, aL: 30 }, 0.4);
K(8.05, { x: 470, lean: -14, head: 10, aU: 80, aL: 70, bU: 60, bL: 70 }, 0.2, 'o');
K(8.9, { lean: 0, head: 0, aU: 15, aL: 20, bU: -15, bL: 20 }, 0.5);
// S3 points at the card, shrugs at "excuse"
K(10.5, { aU: 145, aL: 10, head: -18, lean: -4 }, 0.45, 'o');
K(12.0, { aU: 20, aL: 20, head: 0, lean: 0 }, 0.35);
K(12.65, { aU: 38, aL: 95, bU: -38, bL: 95, head: 14, lift: 8 }, 0.22, 'o');
K(13.3, { aU: 14, aL: 14, bU: -14, bL: 14, head: 0, lift: 0 }, 0.4);
// S4 walks to the start line and stops right before it
WALK(13.85, 14.3, 470, 575, 'walk');
K(14.55, { lean: -10, aU: 40, aL: 40, bU: -50, bL: 40 }, 0.2, 'o');
K(15.2, { lean: 0, aU: 12, aL: 14, bU: -12, bL: 14 }, 0.4);
K(15.6, { head: -16 }, 0.4); K(16.6, { head: -22, lean: -4 }, 0.5);
K(17.2, { head: 0, lean: 0 }, 0.3);
// S5 reclines inside the ego dome
K(18.1, { seat: 1, seatY: 1478, lean: -28, head: -6, aU: 168, aL: 150, bU: -168, bL: -150, hA: 96, kA: 18, hB: 88, kB: 30 }, 0.7);
K(20.4, { head: 6 }, 0.4); K(21.3, { head: -6 }, 0.5);
// S6 stands, shoes, phone
K(22.9, Object.assign({}, STAND), 0.55);
K(23.3, { head: 18, lean: 6 }, 0.3);
K(24.15, { shoes: 1, lift: 26, aU: 60, bU: -60 }, 0.15, 'o');
K(24.45, { lift: 0, aU: 12, bU: -12, head: 6, lean: 0 }, 0.25);
K(25.0, { phone: 1, aU: 55, aL: 85, head: 24, lean: 6 }, 0.35);
// S7 on the couch scrolling, glances at the door
K(27.55, { seat: 1, seatY: 1388, hA: 86, kA: 82, hB: 80, kB: 76, lean: -12, head: 22 }, 0.55);
K(29.75, { head: -6 }, 0.3); K(30.6, { head: 24 }, 0.45);
// S8 stands, crown of pride, points at the plan, crown falls
K(31.9, Object.assign({}, STAND, { phone: 0, head: -4 }), 0.5);
K(32.0, { crown: 1 }, 0.3, 'o');
K(32.5, { aU: 138, aL: 12, head: -20 }, 0.35, 'o');
K(33.9, { aU: 110, aL: 25 }, 0.4);
K(34.4, { crownDrop: 0 }, 0);
K(35.0, { crownDrop: 1 }, 0.5, 'in');
K(34.65, { lean: -12, head: 16, aU: 150, aL: 130, bU: 140, bL: 120 }, 0.2, 'o');
K(35.7, { crown: 0, lean: 0, head: 0, aU: 12, aL: 14, bU: -12, bL: 14 }, 0.4);
// S9 walks back to "before", looks around, arms crossed
WALK(36.3, 37.1, 575, 360, 'walk');
K(37.5, { aU: 32, aL: 112, bU: 26, bL: 110, head: -12 }, 0.35);
K(38.1, { head: 10 }, 0.35); K(38.7, { head: -14 }, 0.35);
// S10 the first messy step, the orb hits the chest
K(39.6, { aU: 12, aL: 14, bU: -12, bL: 14, head: 0 }, 0.35);
WALK(40.5, 41.65, 360, 600, 'walk');
K(41.8, { lean: 18, aU: 70, aL: 30, bU: -70, bL: 30 }, 0.15, 'o');
K(42.15, { lean: -2 }, 0.2);
K(42.32, { glow: 1.6, lean: -12, head: -14, aU: 95, aL: 10, bU: -95, bL: 10 }, 0.14, 'o');
K(42.85, { glow: 1.0, lean: 0, head: 0 }, 0.4);
// S11 holds the "BE GREAT" barbell, lets it go, starts jogging
K(43.05, { bar: 1, aU: 170, aL: 8, bU: -170, bL: 8, hA: 18, kA: 34, hB: -14, kB: 30, wob: 1 }, 0.3, 'o');
K(43.4, { barDrop: 0 }, 0);
K(43.88, { barDrop: 1 }, 0.48, 'in');
K(43.6, { wob: 0, aU: 120, aL: 20, bU: -120, bL: 20 }, 0.15);
K(44.3, { aU: 14, aL: 14, bU: -14, bL: 14, hA: 4, kA: 6, hB: -4, kB: 6, lean: -4, head: -8 }, 0.5);
K(45.4, { lean: 0, head: 0 }, 0.3);
K(47.0, { bar: 0 }, 0.4);
WALK(45.8, 47.6, 600, 640, 'jog');
// S12 runs (in place, the world moves)
WALK(47.6, 51.75, 640, 640, 'run');
// S13 stops, balances badly on one leg, cheers TODAY as the logo's Y
K(52.1, { lean: -16, head: -6, aU: 60, aL: 30, bU: -50, bL: 30 }, 0.18, 'o');
K(52.7, Object.assign({}, STAND), 0.4);
K(54.5, { hB: -60, kB: 80, aU: 92, aL: 10, bU: -95, bL: 10, wob: 1.4, lean: 6 }, 0.3);
K(55.2, { hB: -4, kB: 6, wob: 0, lean: 0, aU: 40, bU: -40 }, 0.25);
K(55.55, { aU: 155, aL: 0, bU: -155, bL: 0, lift: 70, head: -12, glow: 1.5 }, 0.2, 'o');
K(55.9, { lift: 0 }, 0.3, 'in');
K(56.3, { head: 0, glow: 1.1 }, 0.4);
"""

(COMP / "hero.html").write_text(f"""<template>
  <style>
#root{{position:absolute;inset:0;overflow:visible}}
#hero-svg{{position:absolute;left:0;top:0}}
#hero-fig{{filter:drop-shadow(0 0 8px rgba(255,255,255,.95)) drop-shadow(0 0 22px rgba(255,255,255,.45))}}
  </style>
  <div id="root" data-composition-id="hero" data-width="{W}" data-height="{H}" data-layout-ignore>
    <svg id="hero-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
      <ellipse id="hero-shadow" cx="540" cy="{GROUND+4}" rx="70" ry="10" fill="rgba(255,255,255,.18)"/>
      <g id="hero-fig" stroke="#fff" stroke-linecap="round" stroke-linejoin="round" fill="none">
        <polyline id="hero-legB" stroke-width="13" opacity=".72"/>
        <polyline id="hero-armB" stroke-width="12" opacity=".72"/>
        <line id="hero-torso" stroke-width="14"/>
        <polyline id="hero-legA" stroke-width="13"/>
        <circle id="hero-head" r="34" fill="#fff" stroke="none"/>
        <polyline id="hero-armA" stroke-width="12"/>
        <g id="hero-shoes" fill="#fff" stroke="none"><rect id="hero-shoeA" width="44" height="18" rx="8"/><rect id="hero-shoeB" width="44" height="18" rx="8" opacity=".72"/></g>
        <g id="hero-phone"><rect x="-17" y="-30" width="34" height="58" rx="7" fill="#111" stroke="#fff" stroke-width="5"/><rect x="-10" y="-22" width="20" height="38" rx="3" fill="#fff" opacity=".85" stroke="none"/></g>
        <path id="hero-crown" d="M-34 0 L-38 -36 L-18 -18 L0 -44 L18 -18 L38 -36 L34 0 Z" fill="#fff" stroke="none"/>
        <g id="hero-bar"><line x1="-150" y1="0" x2="150" y2="0" stroke-width="10"/>
          <rect x="-170" y="-46" width="32" height="92" rx="8" fill="#fff" stroke="none"/><rect x="138" y="-46" width="32" height="92" rx="8" fill="#fff" stroke="none"/>
          <rect x="-82" y="-62" width="164" height="44" rx="22" fill="#f2f2f2" stroke="none"/>
          <text x="0" y="-31" text-anchor="middle" font-family="Inter" font-weight="900" font-size="24" letter-spacing="2" fill="#111" stroke="none">BE GREAT</text></g>
      </g>
    </svg>
  </div>
  <script>
    (function () {{
      const GROUND = {GROUND};
      const L = {{ torso: 135, neck: 16, head: 34, ua: 70, fa: 66, th: 96, sh: 96 }};
      const BASE = {{ x: 540, lean: 0, head: 0, aU: 12, aL: 14, bU: -12, bL: 14, hA: 4, kA: 6, hB: -4, kB: 6,
        lift: 0, seat: 0, seatY: GROUND - 16, glow: 0.9, phone: 0, crown: 0, crownDrop: 0, bar: 0, barDrop: 0, shoes: 0, wob: 0 }};
      const KEYS = [], WALKS = [];
      const K = (t, p, d = 0.4, e = 'io') => KEYS.push({{ t, p, d, e }});
      const WALK = (t0, t1, x0, x1, mode) => {{ WALKS.push({{ t0, t1, x0, x1, mode }}); K(t1, {{ x: x1 }}, t1 - t0, mode === 'run' ? 'lin' : 'io'); }};
{HERO_KEYS}
      KEYS.sort((a, b) => a.t - b.t);
      const EASE = {{
        io: (u) => 0.5 - 0.5 * Math.cos(Math.PI * u),
        lin: (u) => u,
        in: (u) => u * u,
        o: (u) => {{ const c = 1.5, v = u - 1; return 1 + (c + 1) * v * v * v + c * v * v; }},
      }};
      function val(name, t) {{
        let v = BASE[name], prevT = -1e9;
        for (const k of KEYS) {{
          if (!(name in k.p)) continue;
          const s = Math.max(k.t - k.d, prevT);
          if (t >= k.t) {{ v = k.p[name]; prevT = k.t; continue; }}
          if (t > s) {{ const u = (t - s) / (k.t - s); v = v + (k.p[name] - v) * EASE[k.e](u); }}
          break;
        }}
        return v;
      }}
      const R = Math.PI / 180;
      const vec = (a, len) => [Math.sin(a * R) * len, Math.cos(a * R) * len];
      const $ = (id) => document.getElementById(id);
      const pl = (el, pts) => el.setAttribute('points', pts.map((p) => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' '));
      function pose(t) {{
        const p = {{}};
        for (const n in BASE) p[n] = val(n, t);
        // gait cycles
        for (const w of WALKS) {{
          if (t <= w.t0 - 0.15 || t >= w.t1 + 0.15) continue;
          const ramp = Math.min(1, (t - (w.t0 - 0.15)) / 0.2, ((w.t1 + 0.15) - t) / 0.2);
          const run = w.mode === 'run', jog = w.mode === 'jog';
          const f = run ? 2.6 : jog ? 2.2 : 1.9;
          const ph = 2 * Math.PI * f * Math.max(0, t - w.t0);
          const s = Math.sin(ph), c = Math.cos(ph);
          const legA = run ? 42 : jog ? 30 : 26, arm = run ? 55 : jog ? 38 : 24;
          p.hA += ramp * legA * s; p.hB -= ramp * legA * s;
          p.kA += ramp * (run ? 70 : 34) * Math.max(0, -Math.sin(ph - 0.6));
          p.kB += ramp * (run ? 70 : 34) * Math.max(0, Math.sin(ph - 0.6));
          p.aU -= ramp * arm * s; p.bU += ramp * arm * s;
          if (run || jog) {{ p.aL += ramp * (run ? 80 : 60); p.bL += ramp * (run ? 80 : 60); p.lean += ramp * (run ? 14 : 7); }}
          p.lift += ramp * (run ? 22 : jog ? 14 : 6) * Math.abs(c);
        }}
        // life: breath and wobble
        p.lean += 1.2 * Math.sin(t * 2.1) + p.wob * 5 * Math.sin(t * 11);
        p.aU += 2.2 * Math.sin(t * 1.7 + 1) + p.wob * 10 * Math.sin(t * 9);
        p.bU += 2.2 * Math.sin(t * 1.9) - p.wob * 10 * Math.sin(t * 8 + 1);
        p.head += 1.5 * Math.sin(t * 1.3 + 2);
        return p;
      }}
      function draw(t) {{
        const p = pose(t);
        const lA1 = vec(p.hA, L.th), lA2 = vec(p.hA - p.kA, L.sh);
        const lB1 = vec(p.hB, L.th), lB2 = vec(p.hB - p.kB, L.sh);
        const legY = Math.max(lA1[1] + lA2[1], lB1[1] + lB2[1]);
        const yStand = GROUND - legY - p.lift;
        const hy = yStand + (p.seatY - p.lift - yStand) * p.seat;
        const hx = p.x;
        const tv = [Math.sin(p.lean * R) * L.torso, -Math.cos(p.lean * R) * L.torso];
        const sx = hx + tv[0], sy = hy + tv[1];
        const ha = p.lean + p.head;
        const hcx = sx + Math.sin(ha * R) * (L.neck + L.head), hcy = sy - Math.cos(ha * R) * (L.neck + L.head);
        const kAx = hx + lA1[0], kAy = hy + lA1[1], fAx = kAx + lA2[0], fAy = kAy + lA2[1];
        const kBx = hx + lB1[0], kBy = hy + lB1[1], fBx = kBx + lB2[0], fBy = kBy + lB2[1];
        const sh = (u, l) => {{ const a = vec(u, L.ua), b = vec(u + l, L.fa); return [[sx, sy], [sx + a[0], sy + a[1]], [sx + a[0] + b[0], sy + a[1] + b[1]]]; }};
        const armA = sh(p.aU, p.aL), armB = sh(p.bU, p.bL);
        pl($('hero-legA'), [[hx, hy], [kAx, kAy], [fAx, fAy], [fAx + 16, fAy]]);
        pl($('hero-legB'), [[hx, hy], [kBx, kBy], [fBx, fBy], [fBx + 16, fBy]]);
        pl($('hero-armA'), armA); pl($('hero-armB'), armB);
        const to = $('hero-torso');
        to.setAttribute('x1', hx); to.setAttribute('y1', hy); to.setAttribute('x2', sx); to.setAttribute('y2', sy);
        $('hero-head').setAttribute('cx', hcx); $('hero-head').setAttribute('cy', hcy);
        // shoes
        $('hero-shoes').setAttribute('opacity', p.shoes);
        $('hero-shoeA').setAttribute('x', fAx - 14); $('hero-shoeA').setAttribute('y', fAy - 12);
        $('hero-shoeB').setAttribute('x', fBx - 14); $('hero-shoeB').setAttribute('y', fBy - 12);
        // phone in hand A
        const hA = armA[2];
        $('hero-phone').setAttribute('opacity', p.phone);
        $('hero-phone').setAttribute('transform', `translate(${{hA[0] + 6}},${{hA[1] - 18}}) rotate(${{-12}})`);
        // crown on the head, falls when crownDrop goes 0 -> 1
        const cd = p.crownDrop;
        const cx = hcx + cd * 120, cy = (hcy - L.head - 2) + cd * (GROUND - (hcy - L.head)), cr = ha + cd * 200;
        $('hero-crown').setAttribute('opacity', p.crown);
        $('hero-crown').setAttribute('transform', `translate(${{cx}},${{cy}}) rotate(${{cr}})`);
        // barbell between the hands, falls behind when barDrop goes 0 -> 1
        const bd = p.barDrop;
        const mx = (armA[2][0] + armB[2][0]) / 2, my = (armA[2][1] + armB[2][1]) / 2;
        const bx = mx - bd * 110, by = my + bd * (GROUND - 46 - my), brot = p.wob * 4 * Math.sin(t * 9) - bd * 12;
        $('hero-bar').setAttribute('opacity', p.bar);
        $('hero-bar').setAttribute('transform', `translate(${{bx}},${{by}}) rotate(${{brot}})`);
        // glow + shadow
        const g = p.glow;
        $('hero-fig').style.filter = `drop-shadow(0 0 ${{(6 * g).toFixed(1)}}px rgba(255,255,255,.95)) drop-shadow(0 0 ${{(20 * g).toFixed(1)}}px rgba(255,255,255,${{Math.min(.8, .35 * g).toFixed(2)}}))`;
        const sh2 = $('hero-shadow');
        sh2.setAttribute('cx', hx); sh2.setAttribute('rx', 70 - Math.min(40, p.lift * 0.5));
      }}
      const st = {{ t: 0 }};
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo(st, {{ t: 0 }}, {{ t: {DUR}, duration: {DUR}, ease: 'none', onUpdate: () => draw(st.t) }}, 0);
      draw(0);
      window.__timelines["hero"] = tl;
    }})();
  </script>
</template>
""")

# ---------------------------------------------------------------- sound effects cue list (used by mix.py)
# ---------------------------------------------------------------- index
hosts = []
hosts.append(f'''      <div id="backdrop" data-composition-id="backdrop" data-composition-src="compositions/backdrop.html" class="clip"
        data-start="0" data-duration="{DUR}" data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:1"></div>''')
for sid, start, dur in SCENES:
    hosts.append(f'''      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" class="clip"
        data-start="{start}" data-duration="{dur}" data-track-index="1" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:2"></div>''')
hosts.append(f'''      <div id="hero" data-composition-id="hero" data-composition-src="compositions/hero.html" class="clip"
        data-start="0" data-duration="{DUR}" data-track-index="2" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:3"></div>''')

(ROOT / "index.html").write_text(f"""<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <title>Waiting for motivation is your ego</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      html, body {{ margin: 0; background: #060607; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #060607; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
      <audio id="vo" class="clip" src="assets/vo.mp3" data-start="0" data-duration="55.95" data-track-index="3" data-volume="1"></audio>
      <audio id="sfx" class="clip" src="assets/sfx.wav" data-start="0" data-duration="{DUR}" data-track-index="4" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
print("built", len(SCENES), "scenes")
