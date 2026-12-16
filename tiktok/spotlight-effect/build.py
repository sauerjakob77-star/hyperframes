#!/usr/bin/env python3
"""QUICK WHY: "Nobody is paying half as much attention to your mistakes as you are" (spotlight effect).

Techniques from the viral references (tiktok/REFERENZ-ANALYSE-viral-6.md):
counter running from frame 0, spotlight beam on the hero, the metaphor shown literally,
tiny labels instead of text cards, one full-screen glowing word at the twist, and camera
pans (the world slides while the hero walks) instead of scene swaps.
Run: python3 build.py
"""
from pathlib import Path

ROOT = Path(__file__).parent
COMP = ROOT / "compositions"
COMP.mkdir(exist_ok=True)

W, H = 1080, 1920
DUR = 61.0
GROUND = 1500
P = 0.35  # half of a camera pan

# sentence starts from the voiceover's word timings
S = [0.0, 4.3, 8.88, 14.74, 20.42, 26.04, 31.12, 36.06, 41.56, 47.32, 53.7, DUR]

CSS = """
#root{position:absolute;inset:0;font-family:Inter,sans-serif;color:#fff;overflow:hidden}
.world{position:absolute;inset:0}
.a{position:absolute}
.row{position:absolute;left:0;right:0;display:flex;justify-content:center}
.lb{font-weight:700;font-size:30px;letter-spacing:.3em;color:#cfcfcf;text-transform:uppercase;white-space:nowrap}
.num{font-weight:900;font-size:124px;line-height:1;letter-spacing:-.02em;text-shadow:0 0 26px rgba(255,255,255,.6);font-variant-numeric:tabular-nums}
.pill{display:inline-block;background:#f2f2f2;color:#111;border-radius:999px;padding:10px 26px;font-weight:900;font-size:30px;
 letter-spacing:.18em;box-shadow:0 0 24px rgba(255,255,255,.5);white-space:nowrap}
.card{display:inline-block;border:3px solid rgba(255,255,255,.9);border-radius:26px;background:rgba(9,9,11,.86);
 box-shadow:0 0 28px rgba(255,255,255,.25);text-align:center;padding:18px 32px}
.gl{stroke:#fff;fill:none;stroke-linecap:round;stroke-linejoin:round;filter:drop-shadow(0 0 7px rgba(255,255,255,.9))}
.pw{fill:#fff;filter:drop-shadow(0 0 8px rgba(255,255,255,.7))}
.word{font-weight:900;letter-spacing:.06em;text-align:center;line-height:.95;text-shadow:0 0 30px rgba(255,255,255,.9),0 0 80px rgba(255,255,255,.45)}
.gold{color:#f4c95d;text-shadow:0 0 30px rgba(244,201,93,.9),0 0 80px rgba(244,201,93,.5)}
.tick{position:absolute;top:1514px;width:46px;height:4px;border-radius:2px;background:rgba(255,255,255,.35)}
"""

JS = """
const tl = gsap.timeline({ paused: true });
const IN = (s, t, o = {}) => tl.fromTo(s,
  { opacity: 0, scale: o.s ?? 0.6, transformOrigin: '50% 50%', x: o.x ?? 0, y: o.y ?? 0, rotation: o.r ?? 0, filter: 'blur(10px)' },
  { opacity: 1, scale: 1, x: 0, y: 0, rotation: o.r2 ?? 0, filter: 'blur(0px)', duration: o.d ?? 0.45, ease: o.e ?? 'back.out(1.7)' }, t);
const OUT = (s, t, o = {}) => tl.fromTo(s, { opacity: 1 },
  { opacity: 0, scale: o.s ?? 1, y: o.y ?? 0, filter: 'blur(10px)', duration: o.d ?? 0.3, ease: 'power2.in', immediateRender: false }, t);
const DRAW = (s, t, d = 0.6, e = 'power2.inOut') => tl.fromTo(s, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease: e }, t);
// a counter that ticks from a to b; fmt builds the text
const COUNT = (sel, t, d, a, b, fmt = (v) => Math.round(v).toLocaleString('en-US'), ease = 'power1.inOut') => {
  const el = document.querySelector(sel); const o = { v: a };
  el.textContent = fmt(a);
  tl.fromTo(o, { v: a }, { v: b, duration: d, ease, onUpdate: () => { el.textContent = fmt(o.v); } }, t);
};
"""


def pawn(x, h=150, gid="", op=1.0, extra=""):
    """A glowing pawn (round head, bell body) standing on the ground at x."""
    r = h * 0.16
    top = GROUND - h
    w = h * 0.36
    return (f'<g id="{gid}" opacity="{op}" {extra}><circle class="pw" cx="{x}" cy="{top + r}" r="{r:.1f}"/>'
            f'<path class="pw" d="M{x} {top + 2.2 * r:.1f} C{x - w * 0.9:.1f} {top + 2.2 * r:.1f} {x - w:.1f} {GROUND - h * 0.12:.1f} {x - w * 1.2:.1f} {GROUND} '
            f'H{x + w * 1.2:.1f} C{x + w:.1f} {GROUND - h * 0.12:.1f} {x + w * 0.9:.1f} {top + 2.2 * r:.1f} {x} {top + 2.2 * r:.1f}Z"/></g>')


def ticks(prefix):
    return "".join(f'<div class="tick" style="left:{40 + i * 120}px"></div>' for i in range(9))


SCENES = []


def scene(sid, i, html, js, end_i=None, pan_in=True, pan_out=True):
    """A scene from sentence i to sentence end_i (default i+1). Pans overlap the neighbours by P on each side."""
    end_i = end_i if end_i is not None else i + 1
    pan_in = pan_in and i > 0
    pan_out = pan_out and end_i < len(S) - 1
    start = S[i] - (P if pan_in else 0)
    end = S[end_i] + (P if pan_out else 0)
    dur = round(end - start, 3)
    pans = ""
    if pan_in:
        pans += f"tl.fromTo('#{sid}-w', {{ x: 1080 }}, {{ x: 0, duration: {2 * P}, ease: 'power2.inOut' }}, 0);\n"
    if pan_out:
        pans += f"tl.fromTo('#{sid}-w', {{ x: 0 }}, {{ x: -1080, duration: {2 * P}, ease: 'power2.inOut', immediateRender: false }}, {dur - 2 * P});\n"
    doc = f"""<template>
  <style>
{CSS}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-layout-allow-overlap>
    <div id="{sid}-w" class="world">
{html}
    </div>
  </div>
  <script>
    (function () {{
{JS}
      const T0 = {round(start, 3)};
      const at = (abs) => Math.max(0, +(abs - T0).toFixed(3));
      const END = {dur};
{js}
      {pans}
      window.__timelines["{sid}"] = tl;
    }})();
  </script>
</template>
"""
    (COMP / f"{sid}.html").write_text(doc)
    SCENES.append((sid, round(start, 3), dur))


# ============================================================ S1 hook: you noticed 100 %, they noticed 3 %
crowd1 = "".join(pawn(x, 120, f"s01-c{k}", 0.55) for k, x in enumerate([130, 250, 830, 950]))
phones1 = "".join(f'<rect x="{x + 14}" y="{GROUND - 92}" width="16" height="26" rx="4" fill="#fff" opacity=".9"/>' for x in [130, 250, 830, 950])
scene("s01", 0, f"""
      <div class="a" style="left:110px;top:300px;width:400px;text-align:center"><div class="lb">You noticed</div><div id="s01-n1" class="num">0%</div></div>
      <div class="a" style="left:570px;top:300px;width:400px;text-align:center"><div class="lb">They noticed</div><div id="s01-n2" class="num">0%</div></div>
      <div id="s01-div" class="a" style="left:538px;top:300px;width:4px;height:170px;background:rgba(255,255,255,.35);border-radius:2px"></div>
      <div class="row" style="top:520px"><div id="s01-tag" class="pill">✕ MISTAKE</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>{crowd1}{phones1}</svg>
      {ticks('s01')}
""", """
      COUNT('#s01-n1', 0.05, 2.4, 0, 100, (v) => Math.round(v) + '%', 'power2.in');
      COUNT('#s01-n2', 0.05, 0.9, 0, 3, (v) => Math.round(v) + '%', 'power2.out');
      tl.fromTo('#s01-n1', { scale: 1 }, { scale: 1.12, duration: 0.15, yoyo: true, repeat: 1, transformOrigin: '50% 50%' }, 2.45);
      tl.fromTo('#s01-n2', { opacity: 1 }, { opacity: 0.45, duration: 0.2, yoyo: true, repeat: 1 }, 1.32);
      IN('#s01-tag', 0.4, { s: 0.3, r: -10, r2: -4 });
      tl.to('#s01-tag', { y: -14, duration: 0.18, yoyo: true, repeat: 1, ease: 'power2.out' }, 2.3);
""")

# ============================================================ S2 the stage under a bright spotlight
heads = "".join(f'<circle cx="{60 + k * 80}" cy="1620" r="26" fill="#fff" opacity=".22"/><path d="M{30 + k * 80} 1700 C{30 + k * 80} 1655 {90 + k * 80} 1655 {90 + k * 80} 1700Z" fill="#fff" opacity=".18"/>' for k in range(13))
eyes = "".join(f'<g id="s02-e{k}"><circle cx="{50 + k * 80}" cy="1616" r="5" fill="#111"/><circle cx="{70 + k * 80}" cy="1616" r="5" fill="#111"/></g>' for k in range(13))
scene("s02", 1, f"""
      <div class="a" style="left:0;right:0;top:300px;text-align:center"><div class="lb">Eyes on you</div><div id="s02-n" class="num">0</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <path id="s02-cl" class="gl" stroke-width="6" d="M40 180 C120 200 170 400 140 1440 M40 180 H1040"/>
        <path id="s02-cr" class="gl" stroke-width="6" d="M1040 180 C960 200 910 400 940 1440"/>
        <path id="s02-stage" class="gl" stroke-width="6" d="M220 1500 L180 1580 H900 L860 1500"/>
        {heads}{eyes}
      </svg>
      <div class="row" style="top:500px"><div id="s02-lbl" class="pill">ON STAGE</div></div>
      {ticks('s02')}
""", """
      IN('#s02-cl', at(4.5), { x: -80, s: 1 }); IN('#s02-cr', at(4.55), { x: 80, s: 1 });
      IN('#s02-stage', at(4.7), { y: 40, s: 1 });
      IN('#s02-lbl', at(6.5), { y: 20 });
      COUNT('#s02-n', at(5.4), 2.6, 0, 247, undefined, 'power2.in');
      for (let k = 0; k < 13; k++) tl.fromTo('#s02-e' + k, { opacity: 0 }, { opacity: 1, duration: 0.15 }, at(5.6) + ((k * 7) % 13) * 0.12);
""")

# ============================================================ S3 the worries
scene("s03", 2, """
      <div class="row" style="top:290px"><div class="lb">Worries:&nbsp;<span id="s03-n" style="color:#fff">0</span></div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s03-b1"><path class="gl" stroke-width="6" d="M110 420 h240 a30 30 0 0 1 30 30 v120 a30 30 0 0 1 -30 30 h-150 l-40 40 v-40 h-50 a30 30 0 0 1 -30 -30 v-120 a30 30 0 0 1 30 -30z"/>
          <text x="230" y="530" text-anchor="middle" font-family="Inter" font-weight="900" font-size="54" fill="#fff">uh… um…</text></g>
        <g id="s03-b2"><path class="gl" stroke-width="6" d="M470 440 l40 -30 h60 l40 30 l-20 40 h-15 v120 h-90 v-120 h-15z"/>
          <path class="gl" stroke-width="8" d="M500 470 l90 110 M590 470 l-90 110" style="opacity:.9"/></g>
        <g id="s03-b3"><path class="gl" stroke-width="8" d="M760 520 H940"/><rect x="745" y="470" width="22" height="100" rx="6" fill="#fff"/><rect x="933" y="470" width="22" height="100" rx="6" fill="#fff"/>
          <rect x="720" y="485" width="20" height="70" rx="6" fill="#fff"/><rect x="960" y="485" width="20" height="70" rx="6" fill="#fff"/></g>
      </svg>
      <div class="a pill" id="s03-p1" style="left:160px;top:690px">WORDS</div>
      <div class="a pill" id="s03-p2" style="left:460px;top:690px">OUTFIT</div>
      <div class="a pill" id="s03-p3" style="left:790px;top:690px">GYM</div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <path id="s03-sweat" d="M610 1080 c-10 18 -14 26 -14 32 a14 14 0 0 0 28 0 c0 -6 -4 -14 -14 -32z" fill="#fff" opacity=".85"/>
      </svg>
      {T}
""".replace("{T}", ticks("s03")), """
      const n = document.querySelector('#s03-n'); n.textContent = '0';
      [[9.5, '#s03-b1', '#s03-p1'], [11.3, '#s03-b2', '#s03-p2'], [12.95, '#s03-b3', '#s03-p3']].forEach(([t, b, p], k) => {
        IN(b, at(t), { y: 40, s: 0.5 });
        IN(p, at(t) + 0.15, { y: 20 });
        tl.call(() => { n.textContent = String(k + 1); }, null, at(t));
        tl.call(() => { n.textContent = String(k); }, null, Math.max(0, at(t) - 0.001));
      });
      tl.fromTo('#s03-b1', { x: 0 }, { x: 8, duration: 0.06, yoyo: true, repeat: 7, immediateRender: false }, at(10.0));
      tl.fromTo('#s03-sweat', { opacity: 0, y: -20 }, { opacity: 0.85, y: 40, duration: 0.9, ease: 'power1.in' }, at(12.6));
      tl.to('#s03-sweat', { opacity: 0, duration: 0.2 }, at(13.5));
""")

# ============================================================ S4 everyone has their own spotlight
others = [130, 300, 780, 950]
beams4 = "".join(
    f'<polygon id="s04-bm{k}" points="{x - 30},0 {x + 30},0 {x + 110},{GROUND} {x - 110},{GROUND}" fill="url(#s04-g)"/>'
    f'<ellipse id="s04-pl{k}" cx="{x}" cy="{GROUND}" rx="110" ry="16" fill="rgba(255,255,255,.22)"/>' for k, x in enumerate(others))
pawns4 = "".join(pawn(x, 150, f"s04-pw{k}") for k, x in enumerate(others))
icons4 = ["?", "✕", "…", "!"]
bubbles4 = "".join(
    f'<g id="s04-th{k}"><circle cx="{x}" cy="1190" r="44" class="gl" stroke-width="5"/><circle cx="{x - 22}" cy="1262" r="9" fill="#fff"/><circle cx="{x - 10}" cy="1290" r="5" fill="#fff"/>'
    f'<text x="{x}" y="1210" text-anchor="middle" font-family="Inter" font-weight="900" font-size="54" fill="#fff">{icons4[k]}</text></g>' for k, x in enumerate(others))
scene("s04", 3, f"""
      <div class="row" style="top:290px"><div id="s04-real" class="pill">IN REALITY</div></div>
      <div class="a" style="left:0;right:0;top:380px;text-align:center"><div class="lb">Eyes on you</div><div id="s04-n" class="num">247</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <defs><linearGradient id="s04-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".26"/><stop offset="1" stop-color="#fff" stop-opacity=".06"/></linearGradient></defs>
        {beams4}{pawns4}{bubbles4}
      </svg>
      {ticks('s04')}
""", """
      IN('#s04-real', at(14.8), { y: -20 });
      IN('#s04-n', 0.2, { s: 0.8 });
      for (let k = 0; k < 4; k++) {
        IN('#s04-pw' + k, at(15.0) + k * 0.12, { y: 60, s: 0.6 });
        tl.fromTo(['#s04-bm' + k, '#s04-pl' + k], { opacity: 0 }, { opacity: 1, duration: 0.25 }, at(17.7) + [0.0, 0.15, 0.08, 0.22][k]);
        IN('#s04-th' + k, at(16.9) + [0.1, 0.0, 0.2, 0.06][k], { y: 30, s: 0.4 });
      }
      COUNT('#s04-n', at(18.6), 0.9, 247, 0, undefined, 'power2.in');
      tl.fromTo('#s04-n', { scale: 1 }, { scale: 1.15, duration: 0.15, yoyo: true, repeat: 1, transformOrigin: '50% 50%', immediateRender: false }, at(19.5));
""")

# ============================================================ S5 full-screen word + held back from risks
scene("s05", 4, f"""
      <div class="row" style="top:300px"><div id="s05-psy" class="lb">Psychologists call it</div></div>
      <div id="s05-word" class="a word" style="left:0;right:0;top:470px;font-size:150px">SPOT-<br>LIGHT<br>EFFECT</div>
      <div class="row" style="top:960px"><div id="s05-src" class="lb" style="font-size:28px;color:#9d9d9d">GILOVICH ET AL., 2000</div></div>
      <div class="a" style="left:0;right:0;top:330px;text-align:center"><div id="s05-rk" class="lb">Risks taken</div><div id="s05-n" class="num">0</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <path id="s05-ledge" class="gl" stroke-width="6" d="M760 1500 V1360 H1080"/>
        <path id="s05-stake" class="gl" stroke-width="10" d="M230 1500 V1400"/>
        <path id="s05-rope" class="gl" stroke-width="5" d="M230 1410 Q 390 1500 540 1312"/>
        <path id="s05-ropet" class="gl" stroke-width="6" d="M230 1410 L 540 1312"/>
      </svg>
      <div id="s05-risk" class="a pill" style="left:810px;top:1290px">RISK</div>
      {ticks('s05')}
""", """
      IN('#s05-psy', at(20.5), { y: 20 });
      tl.fromTo('#s05-word', { opacity: 0, scale: 1.6, filter: 'blur(24px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.35, ease: 'power4.out' }, at(21.62));
      IN('#s05-src', at(22.0), { y: 20 });
      tl.fromTo('#s05-word', { scale: 1 }, { scale: 1.05, duration: 1.0, ease: 'sine.inOut', immediateRender: false }, at(22.0));
      OUT(['#s05-word', '#s05-src', '#s05-psy'], at(22.95), { s: 1.2 });
      IN(['#s05-ledge', '#s05-risk'], at(23.0), { x: 120, s: 1 });
      IN(['#s05-stake', '#s05-rope'], at(23.15), { x: -80, s: 1 });
      gsap.set('#s05-ropet', { opacity: 0 });
      tl.set('#s05-rope', { opacity: 0 }, at(23.85)); tl.set('#s05-ropet', { opacity: 1 }, at(23.85));
      tl.fromTo('#s05-ropet', { scaleX: 1.04 }, { scaleX: 1, duration: 0.3, ease: 'elastic.out(1,0.4)', svgOrigin: '230 1410' }, at(23.85));
      IN(['#s05-rk', '#s05-n'], at(24.6), { s: 1.6, e: 'power4.out' });
      tl.fromTo('#s05-risk', { opacity: 1 }, { opacity: 0.35, duration: 0.5, immediateRender: false }, at(25.2));
""")

# ============================================================ S6–S8 the coffee shop (one location, the camera stays)
shop_x = [150, 300, 800, 950, 230, 880]
shop_y = [GROUND, GROUND, GROUND, GROUND, GROUND, GROUND]
shop = "".join(pawn(x, 140 if k < 4 else 0.0001, f"s06-pw{k}", 0.85) for k, x in enumerate(shop_x[:4]))
tables = "".join(f'<path class="gl" stroke-width="6" d="M{x - 70} 1420 H{x + 70} M{x} 1420 V1500"/><rect x="{x - 14}" y="1388" width="26" height="30" rx="4" fill="#fff"/>' for x in [225, 875])
scene("s06", 5, f"""
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s06-sign"><rect class="gl" stroke-width="5" x="390" y="300" width="300" height="90" rx="20"/>
          <path class="gl" stroke-width="5" d="M430 330 h44 v22 a22 22 0 0 1 -44 0z M474 336 a10 10 0 0 1 0 20"/></g>
        {tables}{shop}
        <g id="s06-drops">
          <circle id="s06-d0" cx="0" cy="0" r="9" fill="#fff"/><circle id="s06-d1" cx="0" cy="0" r="7" fill="#fff"/>
          <circle id="s06-d2" cx="0" cy="0" r="10" fill="#fff"/><circle id="s06-d3" cx="0" cy="0" r="6" fill="#fff"/><circle id="s06-d4" cx="0" cy="0" r="8" fill="#fff"/>
        </g>
      </svg>
      <div id="s06-cafe" class="a lb" style="left:510px;top:328px;color:#fff">CAFÉ</div>
      <div id="s06-wet" class="a" style="left:520px;top:1190px;width:56px;height:70px;border-radius:40%;background:rgba(170,200,255,.75);box-shadow:0 0 18px rgba(170,200,255,.9)"></div>
      <div class="row" style="top:450px"><div id="s06-crowd" class="lb">Crowded café</div></div>
      <div class="row" style="top:520px"><div id="s06-spill" class="pill">SPILL!</div></div>
      {ticks('s06')}
""", """
      IN('#s06-sign', at(26.3), { y: -40, s: 0.8 }); IN('#s06-cafe', at(26.35), { y: -40, s: 0.8 });
      for (let k = 0; k < 4; k++) IN('#s06-pw' + k, at(27.5) + k * 0.1, { y: 50, s: 0.6 });
      IN('#s06-crowd', at(27.6), { y: 20 });
      // water flies from the cup (hand ~ 610,1210) onto the shirt
      [[0, 640, 1150], [1, 600, 1120], [2, 655, 1190], [3, 590, 1160], [4, 625, 1100]].forEach(([k, px, py]) => {
        tl.fromTo('#s06-d' + k, { attr: { cx: 612, cy: 1215 }, opacity: 0 }, { attr: { cx: px, cy: py }, opacity: 1, duration: 0.18, ease: 'power2.out' }, at(29.0) + k * 0.03);
        tl.to('#s06-d' + k, { attr: { cx: 548 + k * 4, cy: 1230 + k * 6 }, opacity: 0, duration: 0.22, ease: 'power2.in' }, at(29.2) + k * 0.03);
      });
      tl.fromTo('#s06-wet', { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.25, ease: 'back.out(2)' }, at(29.35));
      tl.to('#s06-wet', { opacity: 0, duration: 0.6 }, at(38.0));
      IN('#s06-spill', at(29.1), { s: 1.8, e: 'power4.out' });
      OUT('#s06-spill', at(30.9));
      OUT('#s06-crowd', at(30.9));
      OUT(['#s06-sign', '#s06-cafe'], at(30.9));
""", end_i=8)

pawn_heads = [(150, GROUND - 140 + 22), (300, GROUND - 140 + 22), (800, GROUND - 140 + 22), (950, GROUND - 140 + 22)]
lines7 = "".join(f'<path id="s07-l{k}" class="gl" stroke-width="4" stroke-dasharray="14 12" d="M{x} {y} L 540 1150" opacity=".85"/>' for k, (x, y) in enumerate(pawn_heads))
eyes7 = "".join(f'<g id="s07-e{k}"><ellipse cx="{x}" cy="{y - 4}" rx="14" ry="9" fill="#111"/><circle cx="{x + (6 if x < 540 else -6)}" cy="{y - 4}" r="5" fill="#fff"/></g>' for k, (x, y) in enumerate(pawn_heads))
scene("s07", 6, f"""
      <div class="a" style="left:0;right:0;top:300px;text-align:center"><div class="lb">Staring at you</div><div id="s07-n" class="num">0/4</div></div>
      <div class="row" style="top:500px"><div id="s07-im" class="lb" style="color:#9d9d9d">(imagined)</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>{lines7}{eyes7}</svg>
""", """
      IN('#s07-n', at(32.9), { s: 0.7 });
      COUNT('#s07-n', at(33.04), 1.3, 0, 4, (v) => Math.round(v) + '/4', 'none');
      for (let k = 0; k < 4; k++) {
        tl.fromTo('#s07-e' + k, { opacity: 0, scale: 0.2 }, { opacity: 1, scale: 1, duration: 0.2, transformOrigin: '50% 50%' }, at(33.1) + k * 0.3);
        tl.fromTo('#s07-l' + k, { opacity: 0 }, { opacity: 0.85, duration: 0.2 }, at(33.15) + k * 0.3);
      }
      IN('#s07-im', at(34.4), { y: 10 });
      OUT(['#s07-n', '#s07-im'], END - 0.3);
      for (let k = 0; k < 4; k++) OUT(['#s07-e' + k, '#s07-l' + k], END - 0.25);
""", pan_in=False, pan_out=False)

ans = "".join(f'<div id="s08-q{k}" class="a" style="left:{x - 34}px;top:{GROUND - 250}px;width:68px;height:68px;border-radius:50%;background:#f2f2f2;color:#111;font-weight:900;font-size:44px;display:flex;align-items:center;justify-content:center;box-shadow:0 0 20px rgba(255,255,255,.5)">?</div>' for k, (x, y) in enumerate(pawn_heads))
scene("s08", 7, f"""
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s08-clock"><circle class="gl" stroke-width="6" cx="540" cy="360" r="62"/><path id="s08-hand" class="gl" stroke-width="7" d="M540 360 V312"/><path class="gl" stroke-width="7" d="M540 360 H572"/></g>
      </svg>
      <div class="row" style="top:440px"><div id="s08-plus" class="pill">+10 MIN</div></div>
      <div class="row" style="top:540px"><div id="s08-card" class="card"><div class="lb" style="font-size:30px">What color was his shirt?</div></div></div>
      <div class="a" style="left:0;right:0;top:660px;text-align:center"><div id="s08-rl" class="lb">Remember it</div><div id="s08-n" class="num">0/4</div></div>
      {ans}
""", """
      IN('#s08-clock', at(36.06), { s: 0.4 });
      tl.fromTo('#s08-hand', { rotation: 0 }, { rotation: 720, duration: 0.9, ease: 'power2.inOut', svgOrigin: '540 360' }, at(36.1));
      IN('#s08-plus', at(36.3), { y: 20 });
      IN('#s08-card', at(39.0), { y: 30, s: 0.8 });
      for (let k = 0; k < 4; k++) IN('#s08-q' + k, at(39.5) + k * 0.18, { y: 30, s: 0.3 });
      IN(['#s08-rl', '#s08-n'], at(37.4), { s: 0.8 });
      tl.fromTo('#s08-n', { scale: 1 }, { scale: 1.12, duration: 0.15, yoyo: true, repeat: 1, transformOrigin: '50% 50%', immediateRender: false }, at(40.3));
""", pan_in=False)

# ============================================================ S9 main character / extra
scene("s09", 8, f"""
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <defs><linearGradient id="s09-g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".3"/><stop offset="1" stop-color="#fff" stop-opacity=".07"/></linearGradient></defs>
        <polygon id="s09-bm" points="190,0 250,0 330,{GROUND} 110,{GROUND}" fill="url(#s09-g)"/>
        {pawn(220, 190, "s09-pw")}
        <g id="s09-vf" class="gl" stroke-width="7">
          <path d="M380 1040 h-0 M380 1040 h60 M380 1040 v60 M700 1040 h-60 M700 1040 v60 M380 1520 h60 M380 1520 v-60 M700 1520 h-60 M700 1520 v-60"/>
        </g>
      </svg>
      <div id="s09-rec" class="a lb" style="left:395px;top:985px;color:#fff"><span style="display:inline-block;width:20px;height:20px;border-radius:50%;background:#ff4b4b;box-shadow:0 0 12px #ff4b4b;margin-right:10px;vertical-align:middle"></span>REC</div>
      <div class="row" style="top:340px"><div id="s09-main" class="card"><div class="lb">Your movie</div><div class="num" style="font-size:76px">MAIN CHARACTER</div></div></div>
      <div class="row" style="top:560px"><div id="s09-theirs" class="card"><div class="lb">Their movie</div><div class="num" style="font-size:76px">YOU = EXTRA</div></div></div>
      <div id="s09-extra" class="a pill" style="left:600px;top:1180px">EXTRA</div>
      {ticks('s09')}
""", """
      gsap.set(['#s09-bm', '#s09-pw'], { opacity: 0 });
      IN('#s09-vf', at(41.8), { s: 1.3, e: 'power3.out' });
      IN('#s09-rec', at(42.0), { y: 10 });
      tl.fromTo('#s09-rec', { opacity: 1 }, { opacity: 0.3, duration: 0.4, yoyo: true, repeat: 3, immediateRender: false }, at(42.6));
      IN('#s09-main', at(42.3), { y: 30, s: 0.8 });
      // "but": the camera of their movie swings to another person
      tl.to('#s09-vf', { x: -320, scale: 0.85, duration: 0.5, ease: 'power3.inOut', svgOrigin: '540 1280' }, at(44.2));
      tl.to('#s09-rec', { x: -320, duration: 0.5, ease: 'power3.inOut' }, at(44.2));
      tl.fromTo(['#s09-bm', '#s09-pw'], { opacity: 0 }, { opacity: 1, duration: 0.35 }, at(44.3));
      tl.fromTo('#s09-main', { opacity: 1 }, { opacity: 0.35, duration: 0.3, immediateRender: false }, at(44.4));
      IN('#s09-theirs', at(44.6), { y: 30, s: 0.8 });
      IN('#s09-extra', at(45.05), { s: 0.3, r: -10, r2: -5 });
""")

# ============================================================ S10 imaginary judges vanish, then action (beat drop)
judges = "".join(
    f'<g id="s10-j{k}"><g opacity=".9" stroke="#fff" stroke-width="4" stroke-dasharray="10 8" fill="none">'
    f'<circle cx="{x}" cy="420" r="30"/><path d="M{x} 456 C{x - 44} 456 {x - 50} 540 {x - 60} 560 H{x + 60} C{x + 50} 540 {x + 44} 456 {x} 456Z"/></g>'
    f'<rect x="{x + 20}" y="440" width="64" height="74" rx="8" fill="#f2f2f2"/><text x="{x + 52}" y="496" text-anchor="middle" font-family="Inter" font-weight="900" font-size="48" fill="#111">{sc}</text></g>'
    for k, (x, sc) in enumerate([(270, "2"), (540, "1"), (810, "3")]))
scene("s10", 9, f"""
      <div class="row" style="top:290px"><div id="s10-lbl" class="lb">Imaginary judges</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <path id="s10-table" class="gl" stroke-width="6" d="M150 570 H930"/>
        {judges}
        <g id="s10-pf">{"".join(f'<circle id="s10-p{k}" cx="540" cy="470" r="6" fill="#fff"/>' for k in range(14))}</g>
      </svg>
      <div class="a" style="left:150px;top:620px;width:780px">
        <div id="s10-c1" class="pill" style="display:block;width:fit-content;margin:0 auto 18px">✓ TRY NEW THINGS</div>
        <div id="s10-c2" class="pill" style="display:block;width:fit-content;margin:0 auto 18px">✓ SPEAK UP</div>
        <div id="s10-c3" class="pill" style="display:block;width:fit-content;margin:0 auto">✓ CHASE GOALS</div>
      </div>
      {ticks('s10')}
""", """
      IN('#s10-table', at(47.9), { s: 1, y: -30 });
      IN('#s10-lbl', at(48.4), { y: 20 });
      for (let k = 0; k < 3; k++) IN('#s10-j' + k, at(48.5) + k * 0.1, { y: -40, s: 0.6 });
      // they pop like bubbles
      for (let k = 0; k < 3; k++) tl.fromTo('#s10-j' + k, { opacity: 1, scale: 1 }, { opacity: 0, scale: 1.3, duration: 0.18, transformOrigin: '50% 50%', immediateRender: false }, at(49.55) + k * 0.08);
      for (let k = 0; k < 14; k++) {
        const jx = [270, 540, 810][k % 3], ang = k * 2.4;
        tl.fromTo('#s10-p' + k, { attr: { cx: jx, cy: 480 }, opacity: 0 }, { attr: { cx: jx + Math.cos(ang) * 110, cy: 480 + Math.sin(ang) * 90 }, opacity: 1, duration: 0.25, ease: 'power2.out' }, at(49.6) + (k % 3) * 0.08);
        tl.to('#s10-p' + k, { opacity: 0, duration: 0.3 }, at(49.85) + (k % 3) * 0.08);
      }
      OUT(['#s10-table', '#s10-lbl'], at(49.9));
      IN('#s10-c1', at(50.1), { x: -60 });
      IN('#s10-c2', at(51.05), { x: 60 });
      IN('#s10-c3', at(51.95), { x: -60 });
""")

# ============================================================ S11 forgotten in seconds -> FREE
scene("s11", 10, f"""
      <div class="row" style="top:330px"><div id="s11-card" class="card" style="width:640px;box-sizing:border-box"><div class="lb">Your awkward moment</div>
        <div class="lb" style="margin-top:14px">Forgotten in</div><div id="s11-n" class="num">3s</div></div></div>
      <div id="s11-word" class="a word gold" style="left:0;right:0;top:420px;font-size:230px">FREE.</div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s11-dust">{"".join(f'<circle id="s11-d{k}" cx="540" cy="470" r="5" fill="#fff"/>' for k in range(18))}</g>
      </svg>
      {ticks('s11')}
""", """
      IN('#s11-card', at(53.85), { y: 30, s: 0.8 });
      COUNT('#s11-n', at(55.5), 1.6, 3, 0, (v) => Math.ceil(v - 0.001) + 's', 'none');
      tl.fromTo('#s11-card', { opacity: 1, scale: 1 }, { opacity: 0, scale: 0.9, filter: 'blur(14px)', duration: 0.35, immediateRender: false }, at(57.2));
      for (let k = 0; k < 18; k++) {
        const ang = k * 0.35, rx = 250 + (k % 4) * 40;
        tl.fromTo('#s11-d' + k, { attr: { cx: 540 + Math.cos(k) * 200, cy: 470 + Math.sin(k) * 60 }, opacity: 0 },
          { attr: { cx: 540 + Math.cos(ang * 3) * rx, cy: 300 - (k % 5) * 30 }, opacity: 1, duration: 0.5, ease: 'power2.out' }, at(57.2) + (k % 6) * 0.03);
        tl.to('#s11-d' + k, { opacity: 0, duration: 0.3 }, at(57.7) + (k % 6) * 0.03);
      }
      tl.fromTo('#s11-word', { opacity: 0, scale: 1.8, filter: 'blur(30px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.4, ease: 'power4.out' }, at(58.7));
      tl.fromTo('#s11-word', { scale: 1 }, { scale: 1.06, duration: 0.6, yoyo: true, repeat: 2, ease: 'sine.inOut', immediateRender: false }, at(59.2));
""")

# ============================================================ backdrop (bg + logo + ground)
(COMP / "backdrop.html").write_text(f"""<template>
  <style>
#root{{position:absolute;inset:0;background:#060607;overflow:hidden;font-family:Inter,sans-serif}}
#bd-dots{{position:absolute;inset:-60px;background-image:radial-gradient(rgba(255,255,255,.07) 1.6px,transparent 1.8px);background-size:38px 38px}}
.bk{{position:absolute;border-radius:50%;background:radial-gradient(closest-side,rgba(255,255,255,.06),rgba(255,255,255,0))}}
#bd-vig{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 50%,rgba(0,0,0,0) 45%,rgba(0,0,0,.75) 100%)}}
#bd-ground{{position:absolute;left:40px;top:{GROUND}px;width:1000px;height:5px;border-radius:3px;background:#fff;opacity:.85;box-shadow:0 0 14px rgba(255,255,255,.8)}}
#bd-logo{{position:absolute;left:0;right:0;top:870px;display:flex;flex-direction:column;align-items:center;opacity:.5}}
#bd-quick{{font-family:'Space Mono',monospace;font-weight:700;font-size:30px;letter-spacing:.55em;color:#bdbdbd;margin-left:.55em}}
#bd-why{{display:flex;align-items:flex-end;gap:4px;font-family:'Archivo Black',sans-serif;font-size:104px;line-height:.9;color:#d8d8d8;text-shadow:0 0 14px rgba(255,255,255,.25)}}
#bd-tag{{margin-top:16px;background:#d9d9d9;color:#222;border-radius:999px;padding:8px 22px;font-weight:900;font-size:24px;letter-spacing:.2em}}
  </style>
  <div id="root" data-composition-id="backdrop" data-width="{W}" data-height="{H}" data-layout-ignore>
    <div id="bd-dots"></div>
    <div id="bd-b1" class="bk" style="left:-120px;top:300px;width:520px;height:520px"></div>
    <div id="bd-b2" class="bk" style="left:640px;top:1250px;width:600px;height:600px"></div>
    <div id="bd-b3" class="bk" style="left:560px;top:120px;width:420px;height:420px"></div>
    <div id="bd-logo">
      <div id="bd-quick">QUICK</div>
      <div id="bd-why">WH<svg width="86" height="94" viewBox="0 0 86 94" style="margin-bottom:2px"><g stroke="#d8d8d8" stroke-width="17" stroke-linecap="round" fill="none"><path d="M10 9 L43 50 L76 9 M43 50 V86"/></g><circle cx="43" cy="22" r="12" fill="#d8d8d8"/></svg></div>
      <div id="bd-tag">NOBODY IS WATCHING</div>
    </div>
    <div id="bd-ground"></div>
    <div id="bd-vig"></div>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo('#bd-dots', {{ x: 0 }}, {{ x: -38 * 30, duration: {DUR}, ease: 'none' }}, 0);
      tl.fromTo('#bd-b1', {{ x: 0, y: 0 }}, {{ x: -260, y: 220, duration: {DUR}, ease: 'sine.inOut' }}, 0);
      tl.fromTo('#bd-b2', {{ x: 0, y: 0 }}, {{ x: -320, y: -160, duration: {DUR}, ease: 'sine.inOut' }}, 0);
      tl.fromTo('#bd-b3', {{ x: 0, y: 0 }}, {{ x: -220, y: 260, duration: {DUR}, ease: 'sine.inOut' }}, 0);
      tl.fromTo('#bd-logo', {{ opacity: 0.5, scale: 1 }}, {{ opacity: 0.95, scale: 1.08, duration: 0.6, ease: 'power3.out' }}, 59.4);
      window.__timelines["backdrop"] = tl;
    }})();
  </script>
</template>
""")

# ============================================================ hero (stick figure + its spotlight)
PANS = [S[k] for k in range(1, len(S) - 1) if S[k] not in (31.12, 36.06)]
HERO_KEYS = r"""
const STAND = { lean: 0, head: 0, aU: 12, aL: 14, bU: -12, bL: 14, hA: 4, kA: 6, hB: -4, kB: 6, seat: 0, lift: 0, wob: 0 };
// S1 trips at frame 0, recovers, hand to the back of the head
K(0, { lean: 10, aU: 40, aL: 20, bU: -30, bL: 20, hB: -30, kB: 30 }, 0);
K(0.4, { lean: 26, head: 12, aU: 95, aL: 10, bU: -80, bL: 10, hA: 14, kA: 26, hB: -40, kB: 50 }, 0.3, 'o');
K(1.2, { lean: 0, head: 0, aU: 12, aL: 14, bU: -12, bL: 14, hA: 4, kA: 6, hB: -4, kB: 6 }, 0.5);
K(1.9, { aU: 150, aL: 140, head: 10, lean: 4 }, 0.35, 'o');
K(3.2, { head: -4 }, 0.5);
K(3.9, { aU: 12, aL: 14, head: 0, lean: 0 }, 0.4);
// S2 on stage: nervous, hands clasped, looks up into the light
K(5.3, { aU: 30, aL: 85, bU: -10, bL: 95, head: 0 }, 0.4);
K(7.5, { head: -22, lean: -4, beam: 1.9 }, 0.4, 'o');
K(8.4, { head: -6, lean: 0 }, 0.4);
// S3 the worries
K(9.6, { aU: 120, aL: 140, head: 10, beam: 1.2 }, 0.3, 'o');      // hand over mouth
K(10.9, { aU: 12, aL: 14 }, 0.3);
K(11.6, { head: 32, lean: 10, aU: 40, aL: 20, bU: -40, bL: 20 }, 0.35);  // looks at his shirt
K(12.6, { head: 0, lean: 0, aU: 12, bU: -12 }, 0.3);
K(13.1, { aU: 160, aL: 150, bU: 150, bL: 150, head: 18, lean: 8, kA: 20, kB: 20 }, 0.3, 'o');  // covers the face
K(14.2, Object.assign({}, STAND), 0.4);
// S4 everyone else: looks left and right
K(16.0, { head: -10 }, 0.4); K(17.0, { head: 10 }, 0.5); K(18.2, { head: -4 }, 0.4);
K(19.3, { aU: 40, aL: 70, bU: -40, bL: 70, lift: 10 }, 0.25, 'o'); K(19.9, { aU: 12, aL: 14, bU: -12, bL: 14, lift: 0 }, 0.3);
// S5 held back from the risk by the spotlight
K(23.3, { lean: 18, aU: 70, aL: 10, bU: -60, bL: 20, head: -6 }, 0.35);
K(23.8, { hA: 24, kA: 20, hB: -20, kB: 10 }, 0.3);
K(24.05, { lean: -18, head: 10, aU: 20, aL: 40, bU: -70, bL: 40, hA: -4, kA: 6, hB: -20, kB: 30 }, 0.15, 'o');
K(24.9, Object.assign({}, STAND, { head: 14, lean: 4 }), 0.5);
K(25.6, { head: 0, lean: 0 }, 0.3);
// S6 walks into the café with a cup, trips, spills
K(26.4, { cup: 1, aU: 55, aL: 70 }, 0.3);
K(28.8, { lean: 22, head: 10, aU: 95, aL: 10, bU: -70, bL: 10, hB: -36, kB: 40 }, 0.25, 'o');
K(29.4, { lean: -6, head: 24, aU: 40, aL: 60, bU: -40, bL: 60, hB: -4, kB: 6, cup: 0.0 }, 0.3);
K(30.5, { head: 28 }, 0.3);
// S7 face turns red, shrinks under the stares
K(32.2, { red: 1, head: 20 }, 0.5);
K(33.4, { lean: 8, kA: 26, kB: 26, hA: 14, hB: 6, aU: 150, aL: 150, bU: 145, bL: 150, head: 22, beam: 1.6 }, 0.4);
// S8 ten minutes later: relaxes
K(36.9, Object.assign({}, STAND, { red: 0, beam: 1 }), 0.7);
K(39.3, { head: -8 }, 0.4); K(40.2, { head: 8 }, 0.4); K(41.0, { head: 0 }, 0.3);
// S9 main character, then just an extra
K(42.5, { aU: 150, aL: 10, bU: -150, bL: 10, lift: 16, glow: 1.2 }, 0.3, 'o');
K(43.2, { lift: 0 }, 0.2);
K(44.0, { aU: 30, aL: 20, bU: -30, bL: 20, glow: 0.9 }, 0.3);
K(44.6, { dim: 0.45, beam: 0.2, head: -14, aU: 12, bU: -12 }, 0.4);
K(46.7, { dim: 1, beam: 1, head: 0 }, 0.5);
// S10 shrinks under the judges, then acts
K(48.8, { lean: 8, kA: 24, kB: 24, hA: 12, hB: 4, aU: 70, aL: 120, bU: -10, bL: 110, head: -16 }, 0.35);
K(49.7, Object.assign({}, STAND, { head: -10 }), 0.3);
K(50.25, { lift: 50, aU: 140, aL: 20, bU: -140, bL: 20 }, 0.2, 'o'); K(50.55, { lift: 0, aU: 12, bU: -12 }, 0.2, 'in');
K(51.2, { aU: 165, aL: 0, head: -10 }, 0.25, 'o');   // hand up: speaks up
K(51.8, { aU: 12, aL: 14, head: 0 }, 0.25);
// S11 the awkward moment fades, FREE
K(54.5, { head: -10 }, 0.4);
K(57.3, { head: 6 }, 0.3);
K(58.75, { aU: 155, aL: 0, bU: -155, bL: 0, lift: 80, head: -12, glow: 1.6, gold: 1, beam: 2.2 }, 0.22, 'o');
K(59.15, { lift: 0 }, 0.3, 'in');
K(59.8, { head: 0, glow: 1.2 }, 0.4);
"""
walks = "".join(f"WALK({t - P - 0.05:.2f}, {t + P + 0.05:.2f}, 540, 540, 'walk');\n" for t in PANS)
walks += "WALK(51.95, 53.9, 540, 540, 'run');\n"

(COMP / "hero.html").write_text(f"""<template>
  <style>
#root{{position:absolute;inset:0;overflow:visible}}
#hero-svg{{position:absolute;left:0;top:0}}
  </style>
  <div id="root" data-composition-id="hero" data-width="{W}" data-height="{H}" data-layout-ignore>
    <svg id="hero-svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
      <defs>
        <linearGradient id="hero-bg1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".30"/><stop offset="1" stop-color="#fff" stop-opacity=".07"/></linearGradient>
        <linearGradient id="hero-bg2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f4c95d" stop-opacity=".45"/><stop offset="1" stop-color="#f4c95d" stop-opacity=".1"/></linearGradient>
      </defs>
      <polygon id="hero-beam" fill="url(#hero-bg1)"/>
      <polygon id="hero-beamg" fill="url(#hero-bg2)"/>
      <ellipse id="hero-pool" cx="540" cy="{GROUND + 2}" rx="190" ry="22" fill="rgba(255,255,255,.25)"/>
      <g id="hero-fig" stroke="#fff" stroke-linecap="round" stroke-linejoin="round" fill="none">
        <polyline id="hero-legB" stroke-width="13" opacity=".72"/>
        <polyline id="hero-armB" stroke-width="12" opacity=".72"/>
        <line id="hero-torso" stroke-width="14"/>
        <polyline id="hero-legA" stroke-width="13"/>
        <circle id="hero-head" r="34" fill="#fff" stroke="none"/>
        <polyline id="hero-armA" stroke-width="12"/>
        <g id="hero-cup"><path d="M-16 -26 H16 L12 18 H-12 Z" fill="rgba(255,255,255,.25)" stroke="#fff" stroke-width="5"/><rect x="-13" y="-10" width="26" height="24" fill="rgba(170,200,255,.8)" stroke="none"/></g>
      </g>
    </svg>
  </div>
  <script>
    (function () {{
      const GROUND = {GROUND};
      const L = {{ torso: 135, neck: 16, head: 34, ua: 70, fa: 66, th: 96, sh: 96 }};
      const BASE = {{ x: 540, lean: 0, head: 0, aU: 12, aL: 14, bU: -12, bL: 14, hA: 4, kA: 6, hB: -4, kB: 6,
        lift: 0, seat: 0, seatY: GROUND - 16, glow: 0.9, cup: 0, wob: 0, beam: 1, gold: 0, red: 0, dim: 1 }};
      const KEYS = [], WALKS = [];
      const K = (t, p, d = 0.4, e = 'io') => KEYS.push({{ t, p, d, e }});
      const WALK = (t0, t1, x0, x1, mode) => {{ WALKS.push({{ t0, t1, x0, x1, mode }}); if (x0 !== x1) K(t1, {{ x: x1 }}, t1 - t0, 'io'); }};
{HERO_KEYS}
{walks}
      KEYS.sort((a, b) => a.t - b.t);
      const EASE = {{
        io: (u) => 0.5 - 0.5 * Math.cos(Math.PI * u), lin: (u) => u, in: (u) => u * u,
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
        for (const w of WALKS) {{
          if (t <= w.t0 - 0.12 || t >= w.t1 + 0.12) continue;
          const ramp = Math.max(0, Math.min(1, (t - (w.t0 - 0.12)) / 0.2, ((w.t1 + 0.12) - t) / 0.2));
          const run = w.mode === 'run';
          const f = run ? 2.6 : 2.1;
          const ph = 2 * Math.PI * f * Math.max(0, t - w.t0);
          const s = Math.sin(ph), c = Math.cos(ph);
          const leg = run ? 42 : 28, arm = run ? 55 : 26;
          p.hA += ramp * leg * s; p.hB -= ramp * leg * s;
          p.kA += ramp * (run ? 70 : 36) * Math.max(0, -Math.sin(ph - 0.6));
          p.kB += ramp * (run ? 70 : 36) * Math.max(0, Math.sin(ph - 0.6));
          p.aU -= ramp * arm * s; p.bU += ramp * arm * s;
          if (run) {{ p.aL += ramp * 80; p.bL += ramp * 80; p.lean += ramp * 14; }}
          p.lift += ramp * (run ? 22 : 7) * Math.abs(c);
        }}
        p.lean += 1.2 * Math.sin(t * 2.1) + p.wob * 5 * Math.sin(t * 11);
        p.aU += 2.2 * Math.sin(t * 1.7 + 1);
        p.bU += 2.2 * Math.sin(t * 1.9);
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
        const arm = (u, l) => {{ const a = vec(u, L.ua), b = vec(u + l, L.fa); return [[sx, sy], [sx + a[0], sy + a[1]], [sx + a[0] + b[0], sy + a[1] + b[1]]]; }};
        const armA = arm(p.aU, p.aL), armB = arm(p.bU, p.bL);
        pl($('hero-legA'), [[hx, hy], [kAx, kAy], [fAx, fAy], [fAx + 16, fAy]]);
        pl($('hero-legB'), [[hx, hy], [kBx, kBy], [fBx, fBy], [fBx + 16, fBy]]);
        pl($('hero-armA'), armA); pl($('hero-armB'), armB);
        const to = $('hero-torso');
        to.setAttribute('x1', hx); to.setAttribute('y1', hy); to.setAttribute('x2', sx); to.setAttribute('y2', sy);
        const hd = $('hero-head');
        hd.setAttribute('cx', hcx); hd.setAttribute('cy', hcy);
        const rr = Math.round(255), gg = Math.round(255 - 170 * p.red), bb = Math.round(255 - 170 * p.red);
        hd.setAttribute('fill', `rgb(${{rr}},${{gg}},${{bb}})`);
        const hA = armA[2];
        $('hero-cup').setAttribute('opacity', p.cup);
        $('hero-cup').setAttribute('transform', `translate(${{hA[0] + 4}},${{hA[1] - 14}})`);
        // the spotlight follows him
        const bw = 150 + 40 * Math.max(0, p.beam - 1);
        const bpts = `${{hx - 45}},-20 ${{hx + 45}},-20 ${{hx + bw}},${{GROUND + 4}} ${{hx - bw}},${{GROUND + 4}}`;
        $('hero-beam').setAttribute('points', bpts); $('hero-beamg').setAttribute('points', bpts);
        $('hero-beam').setAttribute('opacity', Math.min(1, p.beam) * (1 - p.gold));
        $('hero-beamg').setAttribute('opacity', p.gold * Math.min(1, p.beam));
        const pool = $('hero-pool');
        pool.setAttribute('cx', hx); pool.setAttribute('rx', bw); pool.setAttribute('opacity', Math.min(1.6, p.beam));
        pool.setAttribute('fill', p.gold > 0.5 ? 'rgba(244,201,93,.35)' : 'rgba(255,255,255,.25)');
        const g = p.glow * (0.7 + 0.3 * Math.min(1.5, p.beam));
        const col = p.gold > 0.5 ? '244,201,93' : (p.red > 0.5 ? '255,110,110' : '255,255,255');
        const fig = $('hero-fig');
        fig.style.filter = `drop-shadow(0 0 ${{(6 * g).toFixed(1)}}px rgba(${{col}},.95)) drop-shadow(0 0 ${{(20 * g).toFixed(1)}}px rgba(${{col}},${{Math.min(.8, .35 * g).toFixed(2)}}))`;
        fig.setAttribute('opacity', p.dim);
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

# ============================================================ index
hosts = [f'''      <div id="backdrop" data-composition-id="backdrop" data-composition-src="compositions/backdrop.html" class="clip"
        data-start="0" data-duration="{DUR}" data-track-index="0" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:1"></div>''']
for n, (sid, start, dur) in enumerate(SCENES):
    hosts.append(f'''      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" class="clip"
        data-start="{start}" data-duration="{dur}" data-track-index="{1 + n % 2}" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:{2 + n}"></div>''')
hosts.append(f'''      <div id="hero" data-composition-id="hero" data-composition-src="compositions/hero.html" class="clip"
        data-start="0" data-duration="{DUR}" data-track-index="3" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:40"></div>''')
(ROOT / "index.html").write_text(f"""<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <title>The spotlight effect</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      html, body {{ margin: 0; background: #060607; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #060607; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
      <audio id="vo" class="clip" src="assets/vo.mp3" data-start="0" data-duration="59.56" data-track-index="4" data-volume="1"></audio>
      <audio id="bed" class="clip" src="assets/bed.wav" data-start="0" data-duration="{DUR}" data-track-index="5" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
print("built", len(SCENES), "scenes")
