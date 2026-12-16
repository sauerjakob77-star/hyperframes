#!/usr/bin/env python3
"""QUICK WHY: "When someone treats you poorly, it is almost never about you" (the coffee cup).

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
DUR = 60.0
GROUND = 1500
P = 0.35  # half of a camera pan

# sentence starts from the voiceover's word timings
S = [0.0, 4.06, 9.72, 13.64, 19.04, 26.48, 31.16, 37.0, 42.4, 47.78, 53.26, DUR]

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


# Scenes of "It's almost never about you". Imported text: build.py inserts this between its header and the hero.
# Sentence starts S (from the voiceover's word timings):
# 0 0.0 hook | 1 4.06 rude/cold/anger | 2 9.72 replay | 3 13.64 mirror | 4 19.04 spill frustration
# 5 26.48 bump + boiling coffee | 6 31.16 spill, not because they dislike you | 7 37.0 people = cups
# 8 42.4 sharp tone = their inner state | 9 47.78 stop absorbing -> PEACE | 10 53.26 drop the weight

ANGER, FEAR, TIRED = "#ff5a5a", "#a68bff", "#7fa6cc"


def cloud(cx, cy, s=1.0, gid="", op=1.0, bolt=True):
    """A small dark storm cloud (a bad mood) with a glowing outline and a bolt."""
    p = (f'M{cx - 70 * s:.0f} {cy + 20 * s:.0f} a{28 * s:.0f} {28 * s:.0f} 0 0 1 {16 * s:.0f} {-50 * s:.0f} '
         f'a{38 * s:.0f} {38 * s:.0f} 0 0 1 {66 * s:.0f} {-16 * s:.0f} a{32 * s:.0f} {32 * s:.0f} 0 0 1 {56 * s:.0f} {26 * s:.0f} '
         f'a{24 * s:.0f} {24 * s:.0f} 0 0 1 {-6 * s:.0f} {40 * s:.0f}z')
    b = (f'<path d="M{cx + 4 * s:.0f} {cy + 24 * s:.0f} l{-18 * s:.0f} {34 * s:.0f} h{16 * s:.0f} l{-10 * s:.0f} {30 * s:.0f} l{30 * s:.0f} {-42 * s:.0f} h{-16 * s:.0f} l{10 * s:.0f} {-22 * s:.0f}z" '
         f'fill="#f4c95d" style="filter:drop-shadow(0 0 8px rgba(244,201,93,.9))"/>') if bolt else ""
    return f'<g id="{gid}" opacity="{op}"><path d="{p}" fill="#2a2a30" stroke="#fff" stroke-width="5" style="filter:drop-shadow(0 0 7px rgba(255,255,255,.7))"/>{b}</g>'


def cup(cx, cy, s=1.0, gid="", liquid="#8a5a2b", lvl_id="", steam=True):
    """A glowing take-away cup; lvl_id names the liquid rect (scaleY from the bottom)."""
    w, h = 70 * s, 96 * s
    st = "".join(f'<path class="gl" stroke-width="{4 * s:.1f}" d="M{cx + dx * s:.0f} {cy - h / 2 - 14 * s:.0f} c{-10 * s:.0f} {-14 * s:.0f} {10 * s:.0f} {-22 * s:.0f} 0 {-40 * s:.0f}" opacity=".8"/>' for dx in (-16, 0, 16)) if steam else ""
    return (f'<g id="{gid}"><defs><clipPath id="{gid}-cp"><path d="M{cx - w / 2:.0f} {cy - h / 2:.0f} H{cx + w / 2:.0f} L{cx + w * .38:.0f} {cy + h / 2:.0f} H{cx - w * .38:.0f}Z"/></clipPath></defs>'
            f'<rect id="{lvl_id}" x="{cx - w:.0f}" y="{cy - h / 2:.0f}" width="{2 * w:.0f}" height="{h:.0f}" fill="{liquid}" clip-path="url(#{gid}-cp)"/>'
            f'<path class="gl" stroke-width="{5 * s:.1f}" d="M{cx - w / 2:.0f} {cy - h / 2:.0f} H{cx + w / 2:.0f} L{cx + w * .38:.0f} {cy + h / 2:.0f} H{cx - w * .38:.0f}Z"/>'
            f'<path class="gl" stroke-width="{6 * s:.1f}" d="M{cx - w / 2 - 6 * s:.0f} {cy - h / 2:.0f} H{cx + w / 2 + 6 * s:.0f}"/>'
            f'<g id="{gid}-st">{st}</g></g>')


# ============================================================ S1 hook: someone is rude, ABOUT YOU 100% -> 3%
scene("s01", 0, f"""
      <div class="a" style="left:0;right:0;top:300px;text-align:center"><div class="lb">About you</div><div id="s01-n" class="num">100%</div></div>
      <div class="row" style="top:520px"><div id="s01-not" class="pill">IT'S NOT ABOUT YOU</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s01-st">{pawn(220, 240, "s01-pw")}</g>
        <g id="s01-yell"><path class="gl" stroke-width="6" d="M120 1080 l40 -36 l14 30 l40 -44 l14 36 l44 -30 l2 40 l46 -6 l-26 36 l34 26 l-46 8 l14 40 l-44 -18 l-16 40 l-26 -36 l-40 24 l4 -42 l-46 -8 l34 -26z"/>
          <text x="232" y="1104" text-anchor="middle" font-family="Inter" font-weight="900" font-size="46" fill="#fff">#@!</text></g>
        <path id="s01-z1" class="gl" stroke-width="6" d="M330 1160 l40 -16 l-10 26 l46 -16" />
        <path id="s01-z2" class="gl" stroke-width="6" d="M330 1210 l46 4 l-20 18 l48 6" />
      </svg>
      {ticks('s01')}
""", """
      // frame 0: the yell is already on screen (no fade-in)
      tl.fromTo('#s01-yell', { scale: 1 }, { scale: 1.08, duration: 0.12, yoyo: true, repeat: 5, svgOrigin: '232 1090' }, 0);
      tl.fromTo('#s01-st', { x: 0 }, { x: 10, duration: 0.05, yoyo: true, repeat: 9 }, 0);
      tl.fromTo(['#s01-z1', '#s01-z2'], { opacity: 1, x: 0 }, { opacity: 0, x: 60, duration: 0.6, ease: 'power2.out' }, 0.1);
      tl.fromTo(['#s01-z1', '#s01-z2'], { opacity: 1, x: 0 }, { opacity: 0, x: 60, duration: 0.6, ease: 'power2.out', immediateRender: false }, 0.8);
      COUNT('#s01-n', 2.3, 0.95, 100, 3, (v) => Math.round(v) + '%', 'power2.in');
      tl.fromTo('#s01-n', { scale: 1 }, { scale: 1.15, duration: 0.15, yoyo: true, repeat: 1, transformOrigin: '50% 50%', immediateRender: false }, 3.25);
      IN('#s01-not', 3.2, { s: 0.3, r: -8, r2: -3 });
      OUT('#s01-yell', 2.2, { s: 0.6 });
""")

# ============================================================ S2 rude comments, cold replies, sudden anger -> taken personally
items2 = [("RUDE COMMENT", 5.58, 450), ("COLD REPLY", 6.8, 560), ("SUDDEN ANGER", 7.84, 670)]
darts2 = "".join(f'<path id="s02-d{k}" class="gl" stroke-width="7" d="M960 {1180 + k * 40} H1040 M960 {1180 + k * 40} l22 -16 M960 {1180 + k * 40} l22 16"/>' for k in range(3))
scene("s02", 1, f"""
      <div class="row" style="top:290px"><div class="lb">Taken personally:&nbsp;<span id="s02-n" style="color:#fff">0</span></div></div>
      {"".join(f'<div class="row" style="top:{y}px"><div id="s02-i{k}" class="pill"{' style="background:#cfe6ff;box-shadow:0 0 24px rgba(160,210,255,.8)"' if k == 1 else ''}>{t}</div></div>' for k, (t, _, y) in enumerate(items2))}
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>{darts2}
        <g id="s02-hurt">{"".join(f'<path class="gl" stroke-width="5" d="M{540 + 70 * __import__("math").cos(a):.0f} {1230 + 70 * __import__("math").sin(a):.0f} l{26 * __import__("math").cos(a):.0f} {26 * __import__("math").sin(a):.0f}"/>' for a in [0.3, 1.1, 1.9, 2.7, 3.5, 4.3, 5.1, 5.9])}</g>
      </svg>
      {ticks('s02')}
""", """
      const n = document.querySelector('#s02-n'); n.textContent = '0';
      [5.58, 6.8, 7.84].forEach((t, k) => {
        IN('#s02-i' + k, at(t), { x: 160, s: 0.8, e: 'power3.out', d: 0.35 });
        // a dart flies from the right edge into his chest
        tl.fromTo('#s02-d' + k, { x: 0, opacity: 0 }, { x: -400, opacity: 1, duration: 0.18, ease: 'power2.in' }, at(t) - 0.05);
        tl.to('#s02-d' + k, { opacity: 0, duration: 0.08 }, at(t) + 0.13);
        tl.call(() => { n.textContent = String(k + 1); }, null, at(t) + 0.12);
        tl.call(() => { n.textContent = String(k); }, null, at(t) + 0.119);
      });
      gsap.set('#s02-hurt', { opacity: 0 });
      tl.fromTo('#s02-hurt', { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.25, svgOrigin: '540 1230', ease: 'back.out(2)' }, at(8.6));
      tl.to('#s02-hurt', { opacity: 0, duration: 0.3 }, at(9.3));
""")

# ============================================================ S3 replaying the conversation in your head
scene("s03", 2, f"""
      <div class="row" style="top:290px"><div class="lb">Replays:&nbsp;<span id="s03-n" style="color:#fff">×1</span></div></div>
      <div class="row" style="top:360px"><div id="s03-card" class="card" style="width:620px;box-sizing:border-box;padding:26px 30px">
        <div style="display:flex;align-items:center;gap:22px">
          <svg id="s03-rw" width="84" height="84" viewBox="0 0 84 84"><path d="M66 42 a24 24 0 1 1 -8 -18" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round"/><path d="M50 10 l12 16 l-20 4z" fill="#fff"/></svg>
          <div style="text-align:left">
            <div class="pill" style="font-size:28px;margin-bottom:12px">THEM: #@!</div><br>
            <div class="pill" style="font-size:28px;background:#2a2a30;color:#fff;border:2px solid #fff">YOU: …?</div>
          </div></div></div></div>
      <div class="row" style="top:690px"><div id="s03-q" class="lb" style="color:#fff">What did I do wrong?</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <circle id="s03-b1" cx="660" cy="1090" r="12" fill="#fff"/><circle id="s03-b2" cx="720" cy="1030" r="17" fill="#fff"/>
      </svg>
      {ticks('s03')}
""", """
      IN('#s03-b1', at(9.8), { s: 0.2 }); IN('#s03-b2', at(9.9), { s: 0.2 });
      IN('#s03-card', at(10.0), { y: 40, s: 0.6 });
      tl.fromTo('#s03-rw', { rotation: 0 }, { rotation: -1440, duration: 3.4, ease: 'none', transformOrigin: '50% 50%' }, at(10.1));
      COUNT('#s03-n', at(10.2), 3.0, 1, 27, (v) => '×' + Math.round(v), 'power2.in');
      IN('#s03-q', at(11.86), { y: 20 });
      tl.fromTo('#s03-card', { x: 0 }, { x: 8, duration: 0.05, yoyo: true, repeat: 9, immediateRender: false }, at(12.7));
""")

# ============================================================ S4 in reality: a MIRROR of what is happening inside them
scene("s04", 3, f"""
      <div class="row" style="top:290px"><div id="s04-real" class="pill">IN REALITY</div></div>
      <div id="s04-word" class="a word" style="left:0;right:0;top:470px;font-size:170px">MIRROR</div>
      <div id="s04-in" class="a lb" style="left:60px;width:320px;text-align:center;top:420px;color:#fff">Inside them</div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s04-st">{pawn(220, 300, "s04-pw")}</g>
        <circle id="s04-win" cx="220" cy="1330" r="78" fill="#151518" stroke="#fff" stroke-width="5" style="filter:drop-shadow(0 0 8px rgba(255,255,255,.8))"/>
        <g id="s04-storm">{cloud(220, 1310, 0.62, "s04-cl")}</g>
        <path id="s04-ar" class="gl" stroke-width="5" stroke-dasharray="12 10" d="M220 470 C 200 700 160 900 200 1230"/>
      </svg>
      {ticks('s04')}
""", """
      IN('#s04-real', at(13.7), { y: -20 });
      IN('#s04-st', at(14.6), { y: 80, s: 0.7 });
      tl.fromTo('#s04-word', { opacity: 0, scale: 1.6, filter: 'blur(24px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.35, ease: 'power4.out' }, at(16.46));
      tl.fromTo('#s04-word', { scale: 1 }, { scale: 1.05, duration: 0.8, ease: 'sine.inOut', immediateRender: false }, at(16.8));
      OUT('#s04-word', at(17.55), { s: 1.2 });
      gsap.set(['#s04-win', '#s04-storm'], { opacity: 0 });
      tl.fromTo('#s04-win', { opacity: 0, scale: 0.2 }, { opacity: 1, scale: 1, duration: 0.3, svgOrigin: '220 1330', ease: 'back.out(2)' }, at(17.68));
      tl.fromTo('#s04-storm', { opacity: 0 }, { opacity: 1, duration: 0.25 }, at(17.85));
      tl.fromTo('#s04-storm', { x: 0 }, { x: 6, duration: 0.07, yoyo: true, repeat: 7, immediateRender: false }, at(18.1));
      IN('#s04-in', at(17.7), { y: 20 });
      IN('#s04-ar', at(17.8), { s: 1, y: -30 });
""")

# ============================================================ S5 overwhelmed, insecure, stressed -> spills onto whoever is nearby
labels5 = [("OVERWHELMED", 19.68, 440), ("INSECURE", 20.82, 540), ("STRESSED", 21.68, 640)]
drops5 = "".join(f'<circle id="s05-d{k}" cx="0" cy="0" r="{8 + k % 3 * 3}" fill="{ANGER}"/>' for k in range(9))
scene("s05", 4, f"""
      <div class="a" style="left:110px;top:290px;width:260px;text-align:center"><div id="s05-fr" class="lb" style="font-size:28px">Frustration</div></div>
      {"".join(f'<div id="s05-l{k}" class="a pill" style="left:410px;top:{y}px">{t}</div>' for k, (t, _, y) in enumerate(labels5))}
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s05-glass">
          <defs><clipPath id="s05-cp"><path d="M130 350 H330 L310 780 H150Z"/></clipPath></defs>
          <rect id="s05-liq" x="100" y="350" width="260" height="430" fill="{ANGER}" opacity=".85" clip-path="url(#s05-cp)"/>
          <path class="gl" stroke-width="7" d="M130 350 L150 780 H310 L330 350"/>
        </g>
        {drops5}
        <g id="s05-st">{pawn(200, 230, "s05-pw")}</g>
      </svg>
      <div id="s05-near" class="a pill" style="left:640px;top:1130px">← NEARBY</div>
      {ticks('s05')}
""", """
      IN('#s05-glass', at(19.2), { y: -40, s: 0.8 }); IN('#s05-fr', at(19.25), { y: -20 });
      IN('#s05-st', at(19.3), { y: 60, s: 0.7 });
      gsap.set('#s05-liq', { scaleY: 0, svgOrigin: '230 780' });
      [[19.68, 0.34], [20.82, 0.67], [21.68, 1.04]].forEach(([t, v], k) => {
        tl.to('#s05-liq', { scaleY: v, duration: 0.45, ease: 'power2.out', svgOrigin: '230 780' }, at(t));
        IN('#s05-l' + k, at(t), { x: 60, s: 0.8 });
      });
      tl.fromTo('#s05-glass', { x: 0 }, { x: 6, duration: 0.05, yoyo: true, repeat: 7, immediateRender: false }, at(22.2));
      OUT(['#s05-l0', '#s05-l1', '#s05-l2'], at(22.3));
      // spill: the glass tips and red drops fly onto him
      tl.to('#s05-glass', { rotation: 38, duration: 0.3, ease: 'power2.in', svgOrigin: '330 760' }, at(22.55));
      for (let k = 0; k < 9; k++) {
        const mx = 470 + (k % 3) * 40, my = 700 + (k % 4) * 30;
        tl.fromTo('#s05-d' + k, { attr: { cx: 335, cy: 380 }, opacity: 0 }, { attr: { cx: mx, cy: my }, opacity: 1, duration: 0.22, ease: 'power1.out' }, at(22.8) + k * 0.025);
        tl.to('#s05-d' + k, { attr: { cx: 510 + (k % 5) * 16, cy: 1120 + (k % 3) * 40 }, opacity: 0, duration: 0.3, ease: 'power2.in' }, at(23.02) + k * 0.025);
      }
      tl.to('#s05-glass', { rotation: 0, duration: 0.5, ease: 'power2.inOut', svgOrigin: '330 760' }, at(23.7));
      tl.to('#s05-liq', { scaleY: 0.3, duration: 0.3, svgOrigin: '230 780' }, at(23.0));
      IN('#s05-near', at(25.08), { x: 60, s: 0.8 });
""")

# ============================================================ S6–S7 one street: bump, boiling coffee, spill, not because they dislike you
drops6 = "".join(f'<circle id="s06-d{k}" cx="0" cy="0" r="{8 + k % 3 * 3}" fill="#a8703a"/>' for k in range(8))
scene("s06", 5, f"""
      <div class="a" style="left:0;right:0;top:300px;text-align:center"><div id="s06-tl" class="lb">Coffee</div><div id="s06-n" class="num">20°C</div></div>
      <div class="row" style="top:520px"><div id="s06-boil" class="pill">BOILING</div></div>
      <div class="row" style="top:360px"><div id="s06-spill" class="word" style="font-size:150px">SPILL!</div></div>
      <div class="row" style="top:330px"><div id="s06-dis" class="card"><div class="num" style="font-size:66px">THEY DISLIKE YOU</div></div></div>
      <div id="s06-strike" class="a" style="left:180px;top:385px;width:720px;height:10px;border-radius:5px;background:{ANGER};box-shadow:0 0 18px {ANGER}"></div>
      <div class="row" style="top:300px"><div id="s06-in" class="lb">Inside their cup</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s06-big">{cup(540, 560, 1.9, "s06-bc", "#8a5a2b", "s06-bl")}</g>
        <g id="s06-st">{pawn(780, 300, "s06-pw")}{cup(660, 1300, 0.85, "s06-cup", "#8a5a2b", "s06-cl")}</g>
        {drops6}
      </svg>
      <div class="row" style="top:700px"><div id="s06-coffee" class="pill">COFFEE. NOT YOU.</div></div>
      <div id="s06-bump" class="a pill" style="left:720px;top:1090px">BUMP!</div>
      {ticks('s06')}
""", """
      // the stranger walks in from the right as the camera pans
      tl.fromTo('#s06-st', { x: 520 }, { x: 0, duration: 1.0, ease: 'power2.out' }, at(26.3));
      IN('#s06-bump', at(27.32), { s: 0.3, r: -12, r2: -6, d: 0.3 });
      OUT('#s06-bump', at(28.3));
      tl.fromTo('#s06-st', { x: 0 }, { x: 30, duration: 0.14, yoyo: true, repeat: 1, ease: 'power2.out', immediateRender: false }, at(27.3));
      IN(['#s06-tl', '#s06-n'], at(28.4), { s: 0.8 });
      COUNT('#s06-n', at(28.6), 1.6, 20, 98, (v) => Math.round(v) + '°C', 'power2.in');
      IN('#s06-boil', at(29.5), { s: 0.3, e: 'power4.out' });
      tl.fromTo('#s06-cup-st', { y: 0, opacity: 0.4 }, { y: -10, opacity: 1, duration: 0.5, yoyo: true, repeat: 3, ease: 'sine.inOut' }, at(28.6));
      OUT(['#s06-tl', '#s06-n', '#s06-boil'], at(30.85));
      // spill: the cup tips toward him
      tl.to('#s06-cup', { rotation: -55, duration: 0.2, ease: 'power2.in', svgOrigin: '640 1340' }, at(31.15));
      for (let k = 0; k < 8; k++) {
        tl.fromTo('#s06-d' + k, { attr: { cx: 625, cy: 1262 }, opacity: 0 }, { attr: { cx: 585 - (k % 3) * 14, cy: 1190 + (k % 4) * 26 }, opacity: 1, duration: 0.15, ease: 'power2.out' }, at(31.3) + k * 0.025);
        tl.to('#s06-d' + k, { attr: { cx: 552 + (k % 4) * 6, cy: 1240 + (k % 3) * 18 }, opacity: 0, duration: 0.2, ease: 'power2.in' }, at(31.45) + k * 0.025);
      }
      tl.to('#s06-cup', { rotation: 0, duration: 0.4, ease: 'power2.out', svgOrigin: '640 1340' }, at(31.8));
      tl.fromTo('#s06-spill', { opacity: 0, scale: 1.7, filter: 'blur(20px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.25, ease: 'power4.out' }, at(31.3));
      OUT('#s06-spill', at(32.3), { s: 1.2 });
      IN('#s06-dis', at(32.75), { y: 30, s: 0.8 });
      gsap.set('#s06-strike', { scaleX: 0, transformOrigin: '0% 50%' });
      tl.to('#s06-strike', { scaleX: 1, duration: 0.3, ease: 'power3.out' }, at(33.5));
      OUT(['#s06-dis', '#s06-strike'], at(34.25));
      // but because of what was inside the cup
      IN('#s06-in', at(34.5), { y: 20 });
      IN('#s06-big', at(34.6), { s: 0.4, y: 40 });
      gsap.set('#s06-bl', { scaleY: 0, svgOrigin: '540 651' });
      tl.to('#s06-bl', { scaleY: 1, duration: 0.6, ease: 'power2.out', svgOrigin: '540 651' }, at(35.45));
      IN('#s06-coffee', at(35.75), { s: 0.3, e: 'back.out(2)' });
""", end_i=7)

# ============================================================ S8 people are cups: full of anger, fear, exhaustion
cups8 = [(220, ANGER, "ANGER", 39.78), (540, FEAR, "FEAR", 40.56), (860, TIRED, "EXHAUSTION", 41.2)]
people8 = [(150, ANGER), (310, FEAR), (790, TIRED), (950, ANGER)]
scene("s08", 7, f"""
      <div class="row" style="top:290px"><div id="s08-same" class="lb">People work the same way</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        {"".join(cup(x, 470, 1.25, f"s08-c{k}", c, f"s08-l{k}", steam=False) for k, (x, c, _, _) in enumerate(cups8))}
        {"".join(pawn(x, 210, f"s08-p{k}") for k, (x, _) in enumerate(people8))}
      </svg>
      {"".join(f'<div id="s08-t{k}" class="a lb" style="left:{x - 160}px;width:320px;text-align:center;top:570px;color:{c};text-shadow:0 0 14px {c}">{t}</div>' for k, (x, c, t, _) in enumerate(cups8))}
      {ticks('s08')}
""", """
      IN('#s08-same', at(37.1), { y: 20 });
      for (let k = 0; k < 3; k++) { IN('#s08-c' + k, at(37.4) + k * 0.12, { y: 40, s: 0.5 }); gsap.set('#s08-l' + k, { scaleY: 0, svgOrigin: [220, 540, 860][k] + ' 530' }); }
      for (let k = 0; k < 4; k++) IN('#s08-p' + k, at(37.7) + k * 0.1, { y: 60, s: 0.6 });
      const T = [39.78, 40.56, 41.2], C = ['#ff5a5a', '#a68bff', '#7fa6cc'];
      for (let k = 0; k < 3; k++) {
        tl.to('#s08-l' + k, { scaleY: 1, duration: 0.45, ease: 'power2.out', svgOrigin: [220, 540, 860][k] + ' 530' }, at(T[k]));
        IN('#s08-t' + k, at(T[k]) + 0.05, { y: 20 });
      }
      // the people fill up with the same colours
      [[0, 0], [1, 1], [2, 2], [3, 0]].forEach(([p, c]) => {
        tl.to('#s08-p' + p + ' .pw', { fill: C[c], duration: 0.35 }, at(T[c]) + 0.1);
      });
""")

# ============================================================ S9 sharp tone bounces off a mirror: their inner state, not your worth
scene("s09", 8, f"""
      <div class="row" style="top:290px"><div id="s09-rf" class="lb">A reflection of</div></div>
      <div class="row" style="top:350px"><div id="s09-card" class="card"><div class="num" style="font-size:66px">THEIR INNER STATE</div></div></div>
      <div class="a" style="left:0;right:0;top:300px;text-align:center"><div id="s09-wl" class="lb">Your worth</div><div id="s09-n" class="num">100%</div></div>
      <div class="row" style="top:520px"><div id="s09-unch" class="pill">UNCHANGED</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s09-st">{pawn(180, 260, "s09-pw")}</g>
        {cloud(180, 1150, 0.7, "s09-cl")}
        <path id="s09-z" d="M290 1200 l30 -24 l14 30 l30 -26 l14 30 l30 -26" fill="none" stroke="{ANGER}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" style="filter:drop-shadow(0 0 8px {ANGER})"/>
        <path id="s09-zb" d="M410 1250 l-30 22 l-14 -30 l-30 24 l-14 -30 l-30 24" fill="none" stroke="{ANGER}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" style="filter:drop-shadow(0 0 8px {ANGER})"/>
        <g id="s09-mir"><rect x="424" y="1050" width="16" height="420" rx="8" fill="rgba(200,230,255,.5)" stroke="#fff" stroke-width="4" style="filter:drop-shadow(0 0 12px rgba(200,230,255,.9))"/>
          <path d="M428 1100 l8 -20 M428 1160 l8 -30" stroke="#fff" stroke-width="3" opacity=".8"/></g>
      </svg>
      {ticks('s09')}
""", """
      IN('#s09-st', at(42.3), { y: 60, s: 0.7 });
      tl.fromTo('#s09-z', { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: 0.25, ease: 'power3.out' }, at(42.6));
      IN('#s09-mir', at(43.4), { s: 0.3, y: 40, e: 'back.out(2.2)' });
      tl.to('#s09-z', { opacity: 0, duration: 0.1 }, at(43.62));
      tl.fromTo('#s09-zb', { opacity: 0, x: 0 }, { opacity: 1, x: -40, duration: 0.3, ease: 'power2.out' }, at(43.6));
      tl.to('#s09-zb', { opacity: 0, duration: 0.2 }, at(44.05));
      IN('#s09-cl', at(44.0), { s: 0.4 });
      tl.fromTo('#s09-cl', { x: 0 }, { x: 6, duration: 0.07, yoyo: true, repeat: 9, immediateRender: false }, at(44.4));
      IN('#s09-rf', at(43.6), { y: 20 }); IN('#s09-card', at(44.28), { y: 30, s: 0.8 });
      OUT(['#s09-rf', '#s09-card'], at(45.7));
      IN(['#s09-wl', '#s09-n'], at(46.0), { s: 0.8 });
      tl.fromTo('#s09-n', { x: 0 }, { x: 10, duration: 0.05, yoyo: true, repeat: 5, immediateRender: false }, at(46.6));
      IN('#s09-unch', at(46.95), { s: 0.3, r: -8, r2: -3 });
""")

# ============================================================ S10 stop absorbing bad moods -> shield -> PEACE
cl10 = [(-160, 1080, 330, 1100, 0.7), (1240, 1150, 760, 1140, 0.8), (-180, 1330, 300, 1320, 0.6), (1260, 1360, 780, 1350, 0.65), (1240, 960, 740, 990, 0.7)]
scene("s10", 9, f"""
      <div class="a" style="left:0;right:0;top:300px;text-align:center"><div id="s10-al" class="lb">Bad moods absorbed</div><div id="s10-n" class="num">0</div></div>
      <div class="row" style="top:520px"><div id="s10-pa" class="pill">✕ NOT A PERSONAL ATTACK</div></div>
      <div id="s10-word" class="a word gold" style="left:0;right:0;top:420px;font-size:210px">PEACE</div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        {"".join(cloud(0, 0, s, f"s10-c{k}") for k, (_, _, _, _, s) in enumerate(cl10))}
      </svg>
      {ticks('s10')}
""", """
      const CL = """ + str([[a, b, c, d] for a, b, c, d, _ in cl10]) + """;
      IN(['#s10-al', '#s10-n'], at(47.9), { s: 0.8 });
      COUNT('#s10-n', at(48.0), 0.5, 0, 2, undefined, 'none');
      CL.forEach(([x0, y0, x1, y1], k) => {
        gsap.set('#s10-c' + k, { x: x0, y: y0 });
        // drift in, hit the shield (from 48.9), bounce out
        const t0 = at(47.95) + k * 0.12;
        tl.to('#s10-c' + k, { x: x1, y: y1, duration: 0.9, ease: 'power2.out' }, t0);
        const bx = x1 < 540 ? x1 - 520 : (x1 > 540 ? x1 + 520 : 540), by = x1 === 540 ? -260 : y1 - 120;
        tl.to('#s10-c' + k, { x: bx, y: by, rotation: x1 < 540 ? -30 : 30, opacity: 0, duration: 0.7, ease: 'power2.in' }, at(49.1) + k * 0.1);
      });
      COUNT('#s10-n', at(49.0), 0.4, 2, 0, undefined, 'power2.out');
      tl.fromTo('#s10-n', { scale: 1 }, { scale: 1.15, duration: 0.15, yoyo: true, repeat: 1, transformOrigin: '50% 50%', immediateRender: false }, at(49.45));
      IN('#s10-pa', at(50.4), { s: 0.4, e: 'power4.out' });
      OUT(['#s10-al', '#s10-n', '#s10-pa'], at(52.0));
      tl.fromTo('#s10-word', { opacity: 0, scale: 1.8, filter: 'blur(30px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.4, ease: 'power4.out' }, at(52.2));
      tl.fromTo('#s10-word', { scale: 1 }, { scale: 1.05, duration: 0.6, ease: 'sine.inOut', immediateRender: false }, at(52.6));
""")

# ============================================================ S11 let them own their emotions, drop the weight that isn't yours
scene("s11", 10, f"""
      <div class="a" style="left:0;right:0;top:300px;text-align:center"><div id="s11-wl" class="lb">Weight you carry</div><div id="s11-n" class="num">0 KG</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        {pawn(130, 230, "s11-p0")}{pawn(950, 230, "s11-p1")}
        {cloud(130, 1110, 0.55, "s11-c0")}{cloud(950, 1110, 0.55, "s11-c1")}
      </svg>
      <div id="s11-o0" class="a pill" style="left:70px;top:960px;font-size:28px">THEIRS</div>
      <div id="s11-o1" class="a pill" style="left:815px;top:960px;font-size:28px">THEIRS</div>
      <div class="row" style="top:520px"><div id="s11-free" class="word gold" style="font-size:120px">LIGHT.</div></div>
      {ticks('s11')}
""", """
      for (let k = 0; k < 2; k++) { IN('#s11-p' + k, at(53.4) + k * 0.1, { y: 60, s: 0.6 }); IN('#s11-c' + k, at(54.1) + k * 0.12, { s: 0.3 }); IN('#s11-o' + k, at(54.3) + k * 0.12, { y: 20 }); }
      IN(['#s11-wl', '#s11-n'], at(53.6), { s: 0.8 });
      COUNT('#s11-n', at(53.7), 0.9, 0, 50, (v) => Math.round(v) + ' KG', 'power2.out');
      COUNT('#s11-n', at(55.75), 0.35, 50, 0, (v) => Math.round(v) + ' KG', 'power2.in');
      tl.fromTo('#s11-n', { scale: 1 }, { scale: 1.15, duration: 0.15, yoyo: true, repeat: 1, transformOrigin: '50% 50%', immediateRender: false }, at(56.1));
      OUT(['#s11-wl', '#s11-n'], at(57.4));
      IN('#s11-free', at(57.85), { s: 1.8, e: 'power4.out', d: 0.35 });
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
      <div id="bd-tag">IT'S NOT ABOUT YOU</div>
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
      tl.fromTo('#bd-logo', {{ opacity: 0.5, scale: 1 }}, {{ opacity: 0.95, scale: 1.08, duration: 0.6, ease: 'power3.out' }}, 58.4);
      window.__timelines["backdrop"] = tl;
    }})();
  </script>
</template>
""")

# ============================================================ hero (stick figure + its spotlight)
PANS = [S[k] for k in range(1, len(S) - 1) if S[k] not in (31.16,)]
HERO_KEYS = r"""
const STAND = { lean: 0, head: 0, aU: 12, aL: 14, bU: -12, bL: 14, hA: 4, kA: 6, hB: -4, kB: 6, lift: 0, wob: 0 };
// S1 frame 0: flinches back from the yell, arms up
K(0, { lean: -14, head: -10, aU: 50, aL: 70, bU: -40, bL: -60, hB: -14, kB: 16 }, 0);
K(0.5, { lean: -18, head: -14 }, 0.3, 'o');
K(1.6, { lean: 0, aU: 12, aL: 14, bU: -12, bL: 14, hB: -4, kB: 6, head: 16 }, 0.6);   // head down, hurt
K(3.25, { head: -4, lean: -2 }, 0.35, 'o');                                          // looks up: not about you
K(3.9, { head: 0, lean: 0 }, 0.3);
// S2 three hits
for (const t of [5.58, 6.8, 7.84]) { K(t + 0.1, { lean: -14, head: -16, aU: 40, bU: -40 }, 0.1, 'o'); K(t + 0.55, { lean: 2, head: 8, aU: 12, bU: -12 }, 0.4); }
K(8.8, { aU: 30, aL: 120, bU: -30, bL: -120, head: 18, lean: 8, kA: 14, kB: 14 }, 0.35);   // hands to the chest
K(9.6, Object.assign({}, STAND, { head: 10 }), 0.4);
// S3 replays: hand on chin, then both hands on the head
K(10.2, { aU: 30, aL: 140, head: -14 }, 0.35);
K(11.95, { aU: 150, aL: 150, bU: 145, bL: 150, head: 12, lean: 6 }, 0.35, 'o');
K(12.9, { aU: 45, aL: 70, bU: -45, bL: -70, head: 0, lean: 0 }, 0.3);   // shrug
K(13.4, Object.assign({}, STAND), 0.3);
// S4 looks at the stranger, then up at MIRROR
K(15.0, { head: -12 }, 0.4); K(16.5, { head: -6 }, 0.3); K(17.9, { head: -14 }, 0.4);
// S5 looks up at the glass; ducks the spill
K(19.9, { head: -20 }, 0.4);
K(22.9, { lean: 10, kA: 34, kB: 34, hA: 16, hB: 4, aU: 160, aL: 150, bU: 150, bL: 150, head: 14 }, 0.25, 'o');
K(24.4, Object.assign({}, STAND, { head: -6 }), 0.5);
K(25.3, { head: 0 }, 0.3);
// S6 bump, boiling coffee, spill
K(27.4, { lean: -16, head: -10, aU: 45, aL: 50, bU: -50, bL: -40 }, 0.15, 'o');
K(28.1, Object.assign({}, STAND), 0.4);
K(29.6, { head: 10 }, 0.4);
K(31.45, { lean: -14, head: 24, aU: 55, aL: 70, bU: -55, bL: -70, kA: 18, kB: 18 }, 0.18, 'o');
K(31.6, { stain: 1 }, 0.2);
K(32.6, { head: 30, lean: 6 }, 0.4);
K(33.3, Object.assign({}, STAND), 0.4);
K(35.8, { head: -8 }, 0.4); K(36.6, { head: 0 }, 0.3);
K(41.9, { stain: 0 }, 0.8);
// S8 people are cups: looks around
K(37.6, { head: -10 }, 0.4); K(39.6, { head: 10 }, 0.5); K(41.0, { head: 0 }, 0.3);
// S9 sharp tone hits the mirror; he stands tall, hands on hips
K(42.75, { lean: -6, head: -8 }, 0.15, 'o');
K(43.7, Object.assign({}, STAND), 0.3);
K(46.7, { aU: 40, aL: -100, bU: -40, bL: 100, head: -4, glow: 1.2 }, 0.35);
K(47.5, { aU: 12, aL: 14, bU: -12, bL: 14, glow: 0.9 }, 0.3);
// S10 the clouds come in; shield up; peace
K(48.5, { lean: 8, head: 14, dim: 0.75 }, 0.3);
K(49.0, { lean: 0, head: -6, dim: 1, shield: 1, glow: 1.3, aU: 30, aL: 20, bU: -30, bL: -20 }, 0.3, 'o');
K(52.4, { aU: 40, aL: 10, bU: -40, bL: -10, head: -8, glow: 1.4 }, 0.4);
K(53.1, { shield: 0, head: 0, glow: 0.9, aU: 12, aL: 14, bU: -12, bL: 14 }, 0.5);
// S11 carries the weight, drops it, Y-pose
K(53.9, { box: 1, aU: 165, aL: 10, bU: -165, bL: -10 }, 0.35);
K(54.9, { kA: 30, kB: 30, hA: 16, hB: -2, lean: 4, head: 14, wob: 0.6 }, 0.5);
K(55.6, { wob: 0 }, 0.1);
K(56.15, { boxF: 1 }, 0.55, 'in');
K(56.0, Object.assign({}, STAND, { head: 10 }), 0.4);
K(57.2, { head: -6, lift: 0 }, 0.4);
K(57.95, { aU: 155, aL: 0, bU: -155, bL: 0, lift: 80, head: -12, glow: 1.6, gold: 1, beam: 2.2 }, 0.22, 'o');
K(58.35, { lift: 0 }, 0.3, 'in');
K(59.0, { head: 0, glow: 1.2 }, 0.4);
"""
walks = "".join(f"WALK({t - P - 0.05:.2f}, {t + P + 0.05:.2f}, 540, 540, 'walk');\n" for t in PANS)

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
      <circle id="hero-shield" r="250" fill="rgba(244,201,93,.07)" stroke="#f4c95d" stroke-width="6" style="filter:drop-shadow(0 0 14px rgba(244,201,93,.9))"/>
      <polygon id="hero-beam" fill="url(#hero-bg1)"/>
      <polygon id="hero-beamg" fill="url(#hero-bg2)"/>
      <ellipse id="hero-pool" cx="540" cy="{GROUND + 2}" rx="190" ry="22" fill="rgba(255,255,255,.25)"/>
      <g id="hero-fig" stroke="#fff" stroke-linecap="round" stroke-linejoin="round" fill="none">
        <polyline id="hero-legB" stroke-width="13" opacity=".72"/>
        <polyline id="hero-armB" stroke-width="12" opacity=".72"/>
        <line id="hero-torso" stroke-width="14"/>
        <polyline id="hero-legA" stroke-width="13"/>
        <circle id="hero-head" r="34" fill="#fff" stroke="none"/>
        <ellipse id="hero-stain" rx="26" ry="34" fill="#8a5a2b" stroke="none"/>
        <polyline id="hero-armA" stroke-width="12"/>
        <g id="hero-cup"><path d="M-16 -26 H16 L12 18 H-12 Z" fill="rgba(255,255,255,.25)" stroke="#fff" stroke-width="5"/><rect x="-13" y="-10" width="26" height="24" fill="rgba(170,200,255,.8)" stroke="none"/></g>
      </g>
      <g id="hero-box" style="filter:drop-shadow(0 0 8px rgba(255,255,255,.9))"><rect x="-100" y="-62" width="200" height="124" rx="10" fill="#1b1b20" stroke="#fff" stroke-width="6"/>
        <text x="0" y="12" text-anchor="middle" font-family="Inter" font-weight="900" font-size="30" letter-spacing="3" fill="#fff">NOT YOURS</text></g>
    </svg>
  </div>
  <script>
    (function () {{
      const GROUND = {GROUND};
      const L = {{ torso: 135, neck: 16, head: 34, ua: 70, fa: 66, th: 96, sh: 96 }};
      const BASE = {{ x: 540, lean: 0, head: 0, aU: 12, aL: 14, bU: -12, bL: 14, hA: 4, kA: 6, hB: -4, kB: 6,
        lift: 0, seat: 0, seatY: GROUND - 16, glow: 0.9, cup: 0, wob: 0, beam: 0.8, gold: 0, red: 0, dim: 1, stain: 0, box: 0, boxF: 0, shield: 0 }};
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
        const st = $('hero-stain');
        st.setAttribute('cx', hx + tv[0] * 0.55 + 8); st.setAttribute('cy', hy + tv[1] * 0.55); st.setAttribute('opacity', p.stain);
        const sh = $('hero-shield');
        sh.setAttribute('cx', hx); sh.setAttribute('cy', hy - 70); sh.setAttribute('opacity', p.shield);
        sh.setAttribute('r', 200 + 50 * Math.min(1, p.shield));
        const bxA = (armA[2][0] + armB[2][0]) / 2, byA = Math.min(armA[2][1], armB[2][1]) - 58;
        const f = p.boxF, bx0 = f > 0 ? 540 : bxA, by0 = f > 0 ? 985 : byA;
        const bxx = bx0 + (730 - bx0) * f, byy = by0 + (GROUND - 66 - by0) * f;
        const bo = $('hero-box');
        bo.setAttribute('transform', `translate(${{bxx.toFixed(1)}},${{byy.toFixed(1)}}) rotate(${{(16 * f).toFixed(1)}})`);
        bo.setAttribute('opacity', Math.min(1, p.box));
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
    <title>It's not about you</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      html, body {{ margin: 0; background: #060607; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #060607; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
      <audio id="vo" class="clip" src="assets/vo.mp3" data-start="0" data-duration="58.51" data-track-index="4" data-volume="1"></audio>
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
