#!/usr/bin/env python3
"""QUICK WHY: "Two weeks until 2027. You do not need a new year to start over."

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
DUR = 35.8
GROUND = 1500
P = 0.35  # half of a camera pan

# sentence starts from the voiceover's word timings
S = [0.0, 4.28, 8.18, 11.68, 14.48, 17.88, 19.88, 22.36, 26.9, 30.0, DUR]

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


# Scenes of "Two weeks until 2027". Scene starts S:
# 0 0.0 two weeks until 2027 + be honest | 1 4.28 you promised | 2 8.18 body / bank / mindset | 3 11.68 what did you do today
# 4 14.48 not planned, not bookmarked | 5 17.88 what did you actually do? | 6 19.88 waiting to feel ready
# 7 22.36 the clock runs out, not unlimited time | 8 26.9 no new year needed | 9 30.0 you have today -> MOVE

GOLD = "#f4c95d"
RED = "#ff4b4b"


def strike(gid, left, top, width):
    return f'<div id="{gid}" class="a" style="left:{left}px;top:{top}px;width:{width}px;height:10px;border-radius:5px;background:{RED};box-shadow:0 0 16px {RED}"></div>'


def hms(sec):
    return f"(v) => {{ const s = Math.max(0, Math.round(v)); const h = Math.floor(s / 3600), m = Math.floor(s / 60) % 60, x = s % 60; return [h, m, x].map((n) => String(n).padStart(2, '0')).join(':'); }}"


# ============================================================ S1 hook: countdown to 2027 from frame 0, be honest
scene("s01", 0, f"""
      <div class="row" style="top:270px"><div class="lb">Until 2027</div></div>
      <div class="a" style="left:0;right:0;top:320px;text-align:center"><div id="s01-n" class="num">14 DAYS</div></div>
      <div class="row" style="top:460px"><div id="s01-t" class="lb" style="font-size:44px;color:#fff;letter-spacing:.12em;font-variant-numeric:tabular-nums">23:59:59</div></div>
      <div class="row" style="top:560px"><div id="s01-be" class="pill" style="background:{GOLD};box-shadow:0 0 26px rgba(244,201,93,.7)">BE HONEST</div></div>
      {ticks('s01')}
""", """
      // frame 0: the clock is already running
      COUNT('#s01-t', 0, 4.3, 86399, 86399 - 43, """ + hms(0) + """, 'none');
      tl.fromTo('#s01-n', { scale: 1 }, { scale: 1.08, duration: 0.12, yoyo: true, repeat: 1, transformOrigin: '50% 50%' }, 0.92);
      IN('#s01-be', 2.6, { s: 0.3, r: -8, r2: -3 });
""")

# ============================================================ S2 you promised this would be the year
scene("s02", 1, f"""
      <div class="row" style="top:270px"><div id="s02-who" class="lb">You, January 1st</div></div>
      <div class="row" style="top:330px"><div id="s02-card" class="card" style="padding:26px 40px"><div class="num" style="font-size:78px">“THIS IS<br>MY YEAR.”</div></div></div>
      <div class="row" style="top:590px"><div id="s02-q" class="pill">DID IT CHANGE?</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s02-sp">{"".join(f'<path d="M{x} {y - 22} L{x + 6} {y - 6} L{x + 22} {y} L{x + 6} {y + 6} L{x} {y + 22} L{x - 6} {y + 6} L{x - 22} {y} L{x - 6} {y - 6}Z" fill="{GOLD}" style="filter:drop-shadow(0 0 8px {GOLD})"/>' for x, y in [(230, 340), (860, 360), (210, 540), (880, 560)])}</g>
      </svg>
      {ticks('s02')}
""", """
      IN('#s02-who', at(4.4), { y: 20 });
      IN('#s02-card', at(4.6), { y: 40, s: 0.7 });
      tl.fromTo('#s02-sp', { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.3, ease: 'back.out(2)', svgOrigin: '540 450' }, at(5.9));
      // "finally changed": the sparkles go out, the card tips
      tl.to('#s02-sp', { opacity: 0, duration: 0.3 }, at(7.0));
      tl.to('#s02-card', { rotation: -4, opacity: 0.55, duration: 0.4, ease: 'power2.out' }, at(7.2));
      IN('#s02-q', at(7.3), { s: 0.3, r: -8, r2: -3 });
""")

# ============================================================ S3 the body, the bank account, the mindset: barely moved
rows3 = [("THE BODY", 8.38, 7, 330), ("THE BANK ACCOUNT", 9.56, 3, 450), ("THE MINDSET", 10.46, 5, 570)]
scene("s03", 2, f"""
      {"".join(f'''<div id="s03-r{k}" class="a" style="left:110px;top:{y}px;width:860px">
        <div style="display:flex;justify-content:space-between"><div class="lb" style="color:#fff">{t}</div><div id="s03-p{k}" class="lb" style="color:#fff">0%</div></div>
        <div style="margin-top:12px;height:40px;border-radius:20px;border:3px solid rgba(255,255,255,.7);box-sizing:border-box;overflow:hidden">
          <div id="s03-f{k}" style="height:100%;width:{p}%;background:{RED};box-shadow:0 0 14px {RED}"></div></div></div>''' for k, (t, _, p, y) in enumerate(rows3))}
      {ticks('s03')}
""", """
      [[8.38, 7], [9.56, 3], [10.46, 5]].forEach(([t, p], k) => {
        IN('#s03-r' + k, at(t) - 0.1, { x: -60, s: 1, d: 0.3, e: 'power3.out' });
        tl.fromTo('#s03-f' + k, { scaleX: 0, transformOrigin: '0% 50%' }, { scaleX: 1, duration: 0.4, ease: 'power2.out' }, at(t) + 0.15);
        COUNT('#s03-p' + k, at(t) + 0.15, 0.4, 0, p, (v) => Math.round(v) + '%', 'power2.out');
      });
""")

# ============================================================ S4 look at what you actually did today
scene("s04", 3, f"""
      <div class="row" style="top:290px"><div id="s04-card" class="card" style="width:640px;box-sizing:border-box;text-align:left;padding:24px 34px">
        <div class="lb" style="color:#fff;margin-bottom:18px">Today</div>
        {"".join(f'<div style="display:flex;align-items:center;gap:20px;margin:14px 0"><div style="width:40px;height:40px;border:3px solid #fff;border-radius:8px"></div><div style="height:12px;width:{w}px;border-radius:6px;background:rgba(255,255,255,.25)"></div></div>' for w in (380, 300, 420))}
      </div></div>
      <div class="row" style="top:650px"><div id="s04-done" class="pill">DONE: 0</div></div>
      {ticks('s04')}
""", """
      IN('#s04-card', at(12.2), { y: 40, s: 0.7 });
      tl.fromTo('#s04-card', { scale: 1 }, { scale: 1.06, duration: 0.6, ease: 'power2.out', transformOrigin: '50% 50%', immediateRender: false }, at(12.84));
      IN('#s04-done', at(13.5), { s: 0.3, r: -8, r2: -3 });
""")

# ============================================================ S5 not what you planned, not what you bookmarked
cards5 = [("Planned", "12", 14.86, 300), ("Bookmarked", "347", 16.26, 780)]
scene("s05", 4, f"""
      {"".join(f'<div id="s05-c{k}" class="a" style="left:{x - 200}px;top:320px;width:400px;text-align:center"><div class="card" style="width:340px;box-sizing:border-box"><div class="lb">{t}</div><div class="num" style="font-size:110px">{n}</div></div></div>' for k, (t, n, _, x) in enumerate(cards5))}
      {strike("s05-x0", 140, 420, 320)}{strike("s05-x1", 620, 420, 320)}
      <div class="row" style="top:560px"><div id="s05-not" class="lb" style="color:#fff">Not that.</div></div>
      {ticks('s05')}
""", """
      gsap.set(['#s05-x0', '#s05-x1'], { scaleX: 0, transformOrigin: '0% 50%' });
      IN('#s05-c0', at(14.6), { y: 40, s: 0.7 });
      tl.to('#s05-x0', { scaleX: 1, duration: 0.22, ease: 'power3.out' }, at(15.1));
      tl.to('#s05-c0', { opacity: 0.4, duration: 0.3 }, at(15.3));
      IN('#s05-c1', at(15.9), { y: 40, s: 0.7 });
      tl.to('#s05-x1', { scaleX: 1, duration: 0.22, ease: 'power3.out' }, at(16.96));
      tl.to('#s05-c1', { opacity: 0.4, duration: 0.3 }, at(17.15));
      IN('#s05-not', at(17.2), { y: 20 });
""")

# ============================================================ S6 what did you actually do? -> 0
scene("s06", 5, f"""
      <div id="s06-q" class="a word" style="left:0;right:0;top:270px;font-size:280px">?</div>
      <div class="a" style="left:0;right:0;top:600px;text-align:center"><div id="s06-l" class="lb">Actually done</div><div id="s06-n" class="num">0</div></div>
      {ticks('s06')}
""", """
      tl.fromTo('#s06-q', { opacity: 0, scale: 1.8, filter: 'blur(24px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.3, ease: 'power4.out' }, at(18.0));
      IN(['#s06-l', '#s06-n'], at(18.9), { s: 1.6, e: 'power4.out' });
      tl.fromTo('#s06-n', { x: 0 }, { x: 10, duration: 0.05, yoyo: true, repeat: 5, immediateRender: false }, at(19.25));
""")

# ============================================================ S7 still waiting to feel ready: loading stuck at 12 %
scene("s07", 6, f"""
      <div class="row" style="top:300px"><div id="s07-l" class="lb" style="color:#fff">Feeling ready…</div></div>
      <div id="s07-bar" class="a" style="left:140px;top:370px;width:800px;height:56px;border-radius:28px;border:3px solid rgba(255,255,255,.8);box-sizing:border-box;overflow:hidden">
        <div id="s07-f" style="height:100%;width:100%;background:#f2f2f2;box-shadow:0 0 18px rgba(255,255,255,.7)"></div></div>
      <div class="row" style="top:460px"><div id="s07-p" class="num" style="font-size:90px">0%</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s07-sp"><circle cx="540" cy="680" r="40" fill="none" stroke="rgba(255,255,255,.2)" stroke-width="8"/>
          <path id="s07-arc" d="M540 640 a40 40 0 0 1 40 40" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round"/></g>
      </svg>
      {ticks('s07')}
""", """
      IN(['#s07-l', '#s07-bar'], at(19.95), { y: 20, s: 1 });
      IN('#s07-sp', at(20.1), { s: 0.4 });
      tl.fromTo('#s07-f', { scaleX: 0, transformOrigin: '0% 50%' }, { scaleX: 0.12, duration: 0.8, ease: 'power2.out' }, at(20.2));
      COUNT('#s07-p', at(20.2), 0.8, 0, 12, (v) => Math.round(v) + '%', 'power2.out');
      IN('#s07-p', at(20.2), { s: 0.8 });
      tl.fromTo('#s07-arc', { rotation: 0 }, { rotation: 1080, duration: 2.6, ease: 'none', svgOrigin: '540 680' }, at(20.1));
      // stuck: it creeps back and forth
      tl.to('#s07-f', { scaleX: 0.11, duration: 0.4, yoyo: true, repeat: 2, ease: 'sine.inOut' }, at(21.1));
""")

# ============================================================ S8 the clock runs out; you do not have unlimited time
scene("s08", 7, f"""
      <div class="row" style="top:270px"><div class="lb">Until 2027</div></div>
      <div class="a" style="left:0;right:0;top:320px;text-align:center"><div id="s08-n" class="num">14 DAYS</div></div>
      <div class="row" style="top:470px"><div id="s08-stop" class="pill" style="background:{RED};color:#fff;box-shadow:0 0 26px {RED}">STOP</div></div>
      <div class="row" style="top:570px"><div id="s08-inf" class="pill">∞ UNLIMITED TIME</div></div>
      {strike("s08-x", 330, 592, 420)}
      {ticks('s08')}
""", """
      COUNT('#s08-n', at(22.68), 1.0, 14, 0, (v) => Math.round(v) + ' DAYS', 'power2.in');
      tl.fromTo('#s08-n', { color: '#ffffff' }, { color: '#ff4b4b', duration: 0.3, immediateRender: false }, at(23.5));
      tl.fromTo('#s08-n', { x: 0 }, { x: 10, duration: 0.05, yoyo: true, repeat: 5, immediateRender: false }, at(23.6));
      IN('#s08-stop', at(24.1), { s: 1.8, e: 'power4.out', d: 0.3 });
      IN('#s08-inf', at(25.7), { y: 20 });
      gsap.set('#s08-x', { scaleX: 0, transformOrigin: '0% 50%' });
      tl.to('#s08-x', { scaleX: 1, duration: 0.25, ease: 'power3.out' }, at(26.34));
""")

# ============================================================ S9 you do not need a new year to start over
scene("s09", 8, f"""
      <div class="row" style="top:270px"><div id="s09-l" class="lb">To start over you need</div></div>
      <div id="s09-y" class="a word" style="left:0;right:0;top:360px;font-size:220px">2027</div>
      {strike("s09-x", 230, 460, 620)}
      <div class="row" style="top:640px"><div id="s09-any" class="pill" style="background:{GOLD};box-shadow:0 0 26px rgba(244,201,93,.7)">ANY DAY</div></div>
      {ticks('s09')}
""", """
      IN('#s09-l', at(26.95), { y: 20 });
      tl.fromTo('#s09-y', { opacity: 0, scale: 1.6, filter: 'blur(24px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.35, ease: 'power4.out' }, at(27.1));
      gsap.set('#s09-x', { scaleX: 0, transformOrigin: '0% 50%' });
      tl.to('#s09-x', { scaleX: 1, duration: 0.25, ease: 'power3.out' }, at(28.44));
      tl.to('#s09-y', { opacity: 0.35, duration: 0.3 }, at(28.6));
      IN('#s09-any', at(29.2), { s: 0.3, r: -8, r2: -3 });
""")

# ============================================================ S10 you have TODAY. enough, if you actually MOVE.
scene("s10", 9, f"""
      <div id="s10-today" class="a word gold" style="left:0;right:0;top:360px;font-size:200px">TODAY.</div>
      <div class="row" style="top:620px"><div id="s10-en" class="pill">THAT'S ENOUGH</div></div>
      <div id="s10-move" class="a word gold" style="left:0;right:0;top:360px;font-size:220px">MOVE.</div>
      {ticks('s10')}
""", """
      tl.fromTo('#s10-today', { opacity: 0, scale: 1.8, filter: 'blur(30px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.4, ease: 'power4.out' }, at(30.3));
      IN('#s10-en', at(31.7), { s: 0.4 });
      OUT(['#s10-today', '#s10-en'], at(33.0), { s: 1.2 });
      tl.fromTo('#s10-move', { opacity: 0, scale: 1.8, filter: 'blur(30px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.3, ease: 'power4.out' }, at(33.3));
      tl.fromTo('#s10-move', { scale: 1 }, { scale: 1.06, duration: 0.5, yoyo: true, repeat: 2, ease: 'sine.inOut', immediateRender: false }, at(33.8));
      // he runs: the ground streams past
      tl.fromTo('#s10-w .tick', { x: 0 }, { x: -120, duration: 0.15, ease: 'none', repeat: 8 }, at(33.3));
""", end_i=10)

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
      <div id="bd-tag">YOU HAVE TODAY</div>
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
      tl.fromTo('#bd-logo', {{ opacity: 0.5, scale: 1 }}, {{ opacity: 0.95, scale: 1.08, duration: 0.6, ease: 'power3.out' }}, 34.8);
      window.__timelines["backdrop"] = tl;
    }})();
  </script>
</template>
""")

# ============================================================ hero (stick figure + its spotlight)
PANS = [S[k] for k in range(1, len(S) - 1) if S[k] not in ()]
HERO_KEYS = r"""
const STAND = { lean: 0, head: 0, aU: 12, aL: 14, bU: -12, bL: 14, hA: 4, kA: 6, hB: -4, kB: 6, lift: 0, wob: 0 };
// S1 frame 0: looks up at the countdown; "be honest": guilty shrug inward
K(0, { head: -14 }, 0);
K(2.8, { head: 12, lean: 4, aU: 6, bU: -6 }, 0.4);
K(4.0, Object.assign({}, STAND), 0.3);
// S2 the promise: hand up like an oath, then a shrug
K(5.0, { aU: 165, aL: 0, head: -8 }, 0.35, 'o');
K(6.6, { aU: 12, aL: 14, head: 0 }, 0.35);
K(7.5, { aU: 45, aL: 70, bU: -45, bL: -70, head: 10 }, 0.3, 'o');
K(8.0, Object.assign({}, STAND), 0.25);
// S3 body (flex), bank account (empty hands), mindset (hand to the head)
K(8.55, { aU: 92, aL: 95, head: 8 }, 0.25, 'o');
K(9.4, { aU: 12, aL: 14 }, 0.2);
K(9.75, { aU: 35, aL: 0, bU: -35, bL: 0, head: 10 }, 0.25, 'o');
K(10.3, { aU: 12, bU: -12, bL: 14 }, 0.2);
K(10.65, { aU: 140, aL: 150, head: 6 }, 0.25, 'o');
K(11.4, Object.assign({}, STAND), 0.3);
// S4 leans in to look at today
K(12.6, { lean: 10, head: -10 }, 0.4);
K(14.1, Object.assign({}, STAND), 0.3);
// S5 shakes the head at each card
K(15.15, { head: -10 }, 0.12); K(15.35, { head: 10 }, 0.15); K(15.55, { head: 0 }, 0.15);
K(17.0, { head: -10 }, 0.12); K(17.2, { head: 10 }, 0.15); K(17.4, { head: 0 }, 0.15);
// S6 caught: big shrug
K(18.3, { aU: 50, aL: 80, bU: -50, bL: -80, head: 12, lean: 4 }, 0.25, 'o');
K(19.5, Object.assign({}, STAND), 0.3);
// S7 waits, arms crossed, greys out a little
K(20.4, { aU: 20, aL: -110, bU: -20, bL: 110, head: 6, dim: 0.7 }, 0.35);
K(22.1, Object.assign({}, STAND, { dim: 1 }), 0.3);
// S8 alarmed by the clock, STOP hand
K(23.2, { lean: -8, head: -16 }, 0.25, 'o');
K(24.25, { aU: 95, aL: -20, head: 0, lean: 2 }, 0.2, 'o');
K(25.2, Object.assign({}, STAND), 0.35);
K(26.45, { head: -10 }, 0.12); K(26.65, { head: 8 }, 0.15); K(26.85, { head: 0 }, 0.12);
// S9 looks at 2027, waves it off
K(27.4, { head: -14 }, 0.3);
K(28.55, { aU: 70, aL: 40, head: 6 }, 0.2, 'o'); K(28.8, { aU: 70, aL: 70 }, 0.12); K(29.0, { aU: 70, aL: 40 }, 0.12);
K(29.6, Object.assign({}, STAND), 0.3);
// S10 TODAY: chest up; MOVE: runs; final gold Y pose
K(30.5, { lean: -4, head: -8, glow: 1.4, gold: 0.5 }, 0.35);
K(31.9, { head: 6 }, 0.2); K(32.2, { head: -4 }, 0.2);
K(33.2, { lean: 0, head: 0, glow: 1.2, gold: 1, beam: 1.6 }, 0.2);
K(34.8, { aU: 155, aL: 0, bU: -155, bL: 0, lift: 80, head: -12, glow: 1.7, gold: 1, beam: 2.2 }, 0.22, 'o');
K(35.2, { lift: 0 }, 0.3, 'in');
K(35.6, { head: 0 }, 0.3);
"""
walks = "".join(f"WALK({t - P - 0.05:.2f}, {t + P + 0.05:.2f}, 540, 540, 'walk');\n" for t in PANS)
walks += "WALK(33.3, 34.6, 540, 540, 'run');\n"   # MOVE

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
    <title>Two weeks until 2027</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      html, body {{ margin: 0; background: #060607; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #060607; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
      <audio id="vo" class="clip" src="assets/vo.mp3" data-start="0" data-duration="34.19" data-track-index="4" data-volume="1"></audio>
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
