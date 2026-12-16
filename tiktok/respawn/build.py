#!/usr/bin/env python3
"""QUICK WHY: "A video game never says you failed. It just says: respawn."

Built from the GPS/systems references (one everyday metaphor carried through the whole video,
X-box negations, word-by-word captions with boxed keywords, a 3-beat mirrored close) on top of
the house style: dark glow, stick-figure hero in a spotlight, centre logo, camera pans.
A game HUD (level + attempt counter) runs from frame 0 and pays off at every respawn.
Run: python3 build.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent
COMP = ROOT / "compositions"
COMP.mkdir(exist_ok=True)

W, H = 1080, 1920
DUR = 42.0
GROUND = 1500
P = 0.35  # half of a camera pan

# sentence starts from the (tightened) voiceover's word timings
S = [0.0, 4.24, 10.36, 12.9, 15.72, 20.36, 24.74, 29.5, 32.88, 36.06, 37.9, DUR]
WORDS = json.loads((ROOT / "sound" / "words.json").read_text())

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


# Scenes. Starts S:
# 0 0.0 game never says you failed -> RESPAWN | 1 4.24 the pit; no delete, no level one | 2 10.36 checkpoint
# 3 12.9 one bad day | 4 15.72 workout, decision, message | 5 20.36 I ruined everything -> Monday
# 6 24.74 the game only cares about the next jump | 7 29.5 game over? part of the level
# 8 32.88 finishers fall the most | 9 36.06 RESPAWN immediately | 10 37.9 same level, new attempt, keep playing

GOLD = "#f4c95d"
RED = "#ff4b4b"
MONO = "'Space Mono',monospace"


def strike(gid, left, top, width):
    return f'<div id="{gid}" class="a" style="left:{left}px;top:{top}px;width:{width}px;height:10px;border-radius:5px;background:{RED};box-shadow:0 0 16px {RED}"></div>'


def xrow(gid, top, text, badge="✕", col=RED, width=760):
    """A reference-style negation row: a coloured badge box and the text."""
    return (f'<div id="{gid}" class="a" style="left:{(W - width) // 2}px;top:{top}px;width:{width}px;height:96px;box-sizing:border-box;'
            f'border:3px solid rgba(255,255,255,.85);border-radius:20px;background:rgba(9,9,11,.88);display:flex;align-items:center;gap:26px;padding:0 22px;'
            f'box-shadow:0 0 22px rgba(255,255,255,.18)">'
            f'<div style="width:58px;height:58px;border-radius:12px;background:{col};color:#fff;display:flex;align-items:center;justify-content:center;'
            f'font-weight:900;font-size:36px;box-shadow:0 0 16px {col}">{badge}</div>'
            f'<div class="lb" style="color:#fff;font-size:34px;letter-spacing:.14em">{text}</div></div>')


def flag(x, h=250, gid="", col=GOLD):
    top = GROUND - h
    return (f'<g id="{gid}"><line x1="{x}" y1="{GROUND}" x2="{x}" y2="{top}" stroke="#fff" stroke-width="8" stroke-linecap="round" class="gl"/>'
            f'<path id="{gid}-f" d="M{x + 4} {top + 4} L{x + 120} {top + 40} L{x + 4} {top + 80}Z" fill="{col}" style="filter:drop-shadow(0 0 12px {col})"/></g>')


SAVE = f"""<div class="card" style="width:600px;box-sizing:border-box;text-align:left;padding:22px 30px">
          <div style="display:flex;justify-content:space-between;align-items:center"><div class="lb" style="color:#fff">Save file</div><div class="lb" style="font-family:{MONO};letter-spacing:.06em">LVL 7</div></div>
          <div style="margin-top:16px;height:30px;border-radius:15px;border:3px solid rgba(255,255,255,.7);box-sizing:border-box;overflow:hidden"><div style="height:100%;width:64%;background:#f2f2f2;box-shadow:0 0 12px rgba(255,255,255,.7)"></div></div>
          <div class="lb" style="margin-top:12px;font-size:28px;font-family:{MONO};letter-spacing:.06em">64% · 31 HOURS</div></div>"""

# ============================================================ S1 hook: the hero drops in at frame 0; no "YOU FAILED", only RESPAWN
scene("s01", 0, f"""
      <div class="row" style="top:300px"><div id="s01-card" class="card" style="padding:24px 44px;border-color:{RED};box-shadow:0 0 30px rgba(255,75,75,.45)">
        <div class="num" style="font-size:100px;color:{RED};text-shadow:0 0 26px rgba(255,75,75,.8)">YOU FAILED</div></div></div>
      {strike("s01-x", 150, 372, 780)}
      <div class="row" style="top:540px"><div id="s01-rs" class="pill" style="font-size:52px;padding:16px 44px;background:{GOLD};box-shadow:0 0 34px rgba(244,201,93,.8)">↻ RESPAWN</div></div>
      {ticks('s01')}
""", """
      IN('#s01-card', 0.1, { s: 1.5, e: 'power4.out', d: 0.3 });
      gsap.set('#s01-x', { scaleX: 0, transformOrigin: '0% 50%' });
      tl.to('#s01-x', { scaleX: 1, duration: 0.25, ease: 'power3.out' }, 0.68);
      tl.to('#s01-card', { opacity: 0.35, scale: 0.92, duration: 0.3 }, 0.9);
      tl.to(['#s01-card', '#s01-x'], { opacity: 0.18, duration: 0.3 }, 3.1);
      IN('#s01-rs', 3.24, { s: 0.3, r: -8, r2: -3, d: 0.4 });
""")

# ============================================================ S2 you fall into the pit; the save file survives; no X, no level one
scene("s02", 1, f"""
      <div class="row" style="top:270px"><div id="s02-save">{SAVE}</div></div>
      {xrow("s02-r0", 500, "Delete save file")}
      {xrow("s02-r1", 620, "Back to level 1")}
      <div id="s02-pit" class="a" style="left:690px;top:1488px;width:180px;height:440px;background:#060607"></div>
      <div id="s02-e1" class="a" style="left:684px;top:1496px;width:6px;height:420px;background:linear-gradient(#fff,rgba(255,255,255,0));box-shadow:0 0 12px rgba(255,255,255,.7)"></div>
      <div id="s02-e2" class="a" style="left:870px;top:1496px;width:6px;height:420px;background:linear-gradient(#fff,rgba(255,255,255,0));box-shadow:0 0 12px rgba(255,255,255,.7)"></div>
      {ticks('s02')}
""", """
      IN('#s02-save', at(4.5), { y: 40, s: 0.8 });
      // the hero falls at 5.86; the save card shakes, then holds
      tl.fromTo('#s02-save', { x: 0 }, { x: 10, duration: 0.05, yoyo: true, repeat: 5, immediateRender: false }, at(6.0));
      IN('#s02-r0', at(7.15), { x: -60, s: 1, d: 0.3, e: 'power3.out' });
      IN('#s02-r1', at(8.6), { x: -60, s: 1, d: 0.3, e: 'power3.out' });
      tl.fromTo('#s02-save', { scale: 1 }, { scale: 1.05, duration: 0.18, yoyo: true, repeat: 1, ease: 'sine.inOut', transformOrigin: '50% 50%', immediateRender: false }, at(9.7));
""")

# ============================================================ S3 right back at the last checkpoint
scene("s03", 2, f"""
      <div class="row" style="top:300px"><div id="s03-cp" class="pill" style="font-size:44px;padding:14px 40px;background:{GOLD};box-shadow:0 0 30px rgba(244,201,93,.8)">CHECKPOINT</div></div>
      <div class="row" style="top:430px"><div id="s03-kept" class="lb" style="color:#fff">Progress kept · 64%</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>{flag(330, 250, "s03-fl")}</svg>
      {ticks('s03')}
""", """
      tl.fromTo('#s03-fl-f', { scaleY: 0.2, opacity: 0.3 }, { scaleY: 1, opacity: 1, duration: 0.35, ease: 'back.out(2)', svgOrigin: '334 1290' }, at(10.75));
      IN('#s03-cp', at(11.9), { s: 0.3, r: -8, r2: -3 });
      IN('#s03-kept', at(11.95), { y: 20 });
""")

# ============================================================ S4 how you treat yourself after ONE bad day
cells = "".join(f'<div id="s04-d{k}" style="width:70px;height:70px;border-radius:12px;background:rgba(255,255,255,.85);box-shadow:0 0 10px rgba(255,255,255,.4)"></div>' for k in range(28))
scene("s04", 3, f"""
      <div class="row" style="top:250px"><div id="s04-l" class="lb">This month</div></div>
      <div id="s04-g" class="a" style="left:241px;top:310px;width:598px;display:grid;grid-template-columns:repeat(7,70px);gap:18px">{cells}</div>
      <div class="row" style="top:670px"><div id="s04-bad" class="pill" style="background:{RED};color:#fff;box-shadow:0 0 26px {RED}">1 BAD DAY</div></div>
      {ticks('s04')}
""", """
      IN('#s04-l', at(13.0), { y: 20 });
      tl.fromTo('#s04-g > div', { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.25, ease: 'back.out(2)', stagger: 0.025 }, at(13.1));
      tl.fromTo('#s04-d17', { backgroundColor: 'rgba(255,255,255,0.85)' }, { backgroundColor: '#ff4b4b', boxShadow: '0 0 22px #ff4b4b', duration: 0.2, immediateRender: false }, at(14.82));
      tl.fromTo('#s04-d17', { scale: 1 }, { scale: 1.3, duration: 0.15, yoyo: true, repeat: 1, immediateRender: false }, at(14.82));
      IN('#s04-bad', at(14.85), { s: 0.3, r: -8, r2: -3 });
""")

# ============================================================ S5 one skipped workout, one wrong decision, one message
rows5 = [("Skipped workout", 15.72, 300), ("Wrong decision", 16.96, 420), ("Message sent", 18.36, 540)]
scene("s05", 4, f"""
      {"".join(xrow(f"s05-r{k}", y, t, "1") for k, (t, _, y) in enumerate(rows5))}
      <div class="row" style="top:665px"><div id="s05-read" class="lb" style="font-family:{MONO};letter-spacing:.06em;color:#fff">✓✓ SEEN 19:42</div></div>
      {ticks('s05')}
""", """
      [15.72, 16.96, 18.36].forEach((t, k) => IN('#s05-r' + k, at(t) - 0.05, { x: -60, s: 1, d: 0.3, e: 'power3.out' }));
      IN('#s05-read', at(19.2), { y: 20 });
""")

# ============================================================ S6 "I ruined everything." -> delete the save yourself -> Monday
scene("s06", 5, f"""
      <div class="row" style="top:250px"><div id="s06-b" class="card" style="padding:22px 38px;border-color:{RED};box-shadow:0 0 26px rgba(255,75,75,.4)">
        <div class="num" style="font-size:58px;color:#fff">“I RUINED<br>EVERYTHING.”</div></div></div>
      <div class="row" style="top:450px"><div id="s06-dlg" class="card" style="width:600px;box-sizing:border-box;padding:24px 30px">
        <div class="lb" style="color:#fff">Delete save file?</div>
        <div style="display:flex;gap:24px;justify-content:center;margin-top:20px">
          <div id="s06-yes" class="pill" style="font-size:30px">YES</div><div class="pill" style="font-size:30px;background:transparent;color:#999;box-shadow:none;border:3px solid #555">NO</div></div></div></div>
      <div class="row" style="top:665px"><div id="s06-mon" class="pill" style="background:{RED};color:#fff;box-shadow:0 0 26px {RED}">RESTART: MONDAY</div></div>
      {ticks('s06')}
""", """
      IN('#s06-b', at(21.5), { s: 0.5, y: 30, e: 'back.out(2)' });
      IN('#s06-dlg', at(22.3), { y: 40, s: 0.8 });
      tl.fromTo('#s06-yes', { backgroundColor: '#f2f2f2', color: '#111' }, { backgroundColor: '#ff4b4b', color: '#ffffff', boxShadow: '0 0 26px #ff4b4b', duration: 0.15, immediateRender: false }, at(22.8));
      tl.fromTo('#s06-yes', { scale: 1 }, { scale: 0.88, duration: 0.08, yoyo: true, repeat: 1, immediateRender: false }, at(22.8));
      IN('#s06-mon', at(23.95), { s: 0.3, r: -8, r2: -3 });
""")

# ============================================================ S7 a game doesn't do that: it only cares about the next jump, from where you are
scene("s07", 6, f"""
      <div class="row" style="top:290px"><div id="s07-no" class="pill" style="font-size:40px">NO RESET</div></div>
      <div class="row" style="top:270px"><div id="s07-l" class="lb">The game only cares about</div></div>
      <div class="row" style="top:340px"><div id="s07-nj" class="pill" style="font-size:52px;padding:16px 44px;background:{GOLD};box-shadow:0 0 34px rgba(244,201,93,.8)">THE NEXT JUMP ↗</div></div>
      <div class="row" style="top:600px"><div id="s07-here" class="pill">YOU ARE HERE</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <path id="s07-ar" d="M540 680 V750 M512 724 L540 752 L568 724" class="gl" stroke-width="8"/>
        <rect id="s07-pf" x="780" y="1310" width="220" height="34" rx="10" fill="rgba(255,255,255,.12)" stroke="#fff" stroke-width="5" style="filter:drop-shadow(0 0 10px rgba(255,255,255,.8))"/>
      </svg>
      {ticks('s07')}
""", """
      IN('#s07-no', at(25.0), { s: 0.4 });
      OUT('#s07-no', at(25.85));
      IN('#s07-l', at(26.1), { y: 20 });
      IN('#s07-pf', at(26.4), { x: 80, s: 1, e: 'power3.out' });
      IN('#s07-nj', at(27.3), { s: 0.3, r: -8, r2: -3 });
      IN(['#s07-here', '#s07-ar'], at(28.4), { y: -30, s: 0.8 });
      tl.fromTo('#s07-ar', { y: 0 }, { y: 14, duration: 0.25, yoyo: true, repeat: 1, ease: 'sine.inOut', immediateRender: false }, at(29.0));
""")

# ============================================================ S8 falling isn't GAME OVER, it's part of the level
lvl = "M120 760 H360 M470 760 H690 M800 760 H960"
scene("s08", 7, f"""
      <div id="s08-go" class="a word" style="left:0;right:0;top:310px;font-size:118px;color:{RED};text-shadow:0 0 30px rgba(255,75,75,.9),0 0 80px rgba(255,75,75,.45)">GAME OVER</div>
      {strike("s08-x", 130, 362, 820)}
      <div class="row" style="top:520px"><div id="s08-pl" class="pill" style="font-size:44px;padding:14px 40px;background:{GOLD};box-shadow:0 0 30px rgba(244,201,93,.8)">PART OF THE LEVEL</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g transform="translate(0 -100)"><g id="s08-map"><path d="{lvl}" class="gl" stroke-width="8"/>
          <path id="s08-tr" d="M240 730 Q330 650 400 740 L415 820" pathLength="1" stroke-dasharray="1" class="gl" stroke="{GOLD}" stroke-width="6" style="stroke:{GOLD}"/>
          <path id="s08-tr2" d="M360 735 Q420 660 520 735 Q620 650 700 730 Q760 650 860 735" pathLength="1" stroke-dasharray="1" class="gl" stroke-width="6" style="stroke:{GOLD}"/>
          <text id="s08-rs" x="415" y="860" text-anchor="middle" font-family="Inter" font-weight="900" font-size="34" fill="{GOLD}">↻</text></g></g>
      </svg>
      {ticks('s08')}
""", """
      tl.fromTo('#s08-go', { opacity: 0, scale: 1.7, filter: 'blur(24px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.3, ease: 'power4.out' }, at(29.55));
      gsap.set('#s08-x', { scaleX: 0, transformOrigin: '0% 50%' });
      tl.to('#s08-x', { scaleX: 1, duration: 0.25, ease: 'power3.out' }, at(30.84));
      tl.to('#s08-go', { opacity: 0.3, duration: 0.3 }, at(31.0));
      IN('#s08-pl', at(31.55), { s: 0.3, r: -8, r2: -3 });
      IN('#s08-map', at(31.6), { y: 30, s: 1 });
      DRAW('#s08-tr', at(31.8), 0.45, 'power1.in');
      IN('#s08-rs', at(32.25), { s: 0.3 });
      DRAW('#s08-tr2', at(32.35), 0.5, 'none');
""")

# ============================================================ S9 the players who finish are not the ones who never fall
scene("s09", 8, f"""
      <div class="row" style="top:260px"><div id="s09-l" class="lb">Players who finished</div></div>
      <div class="row" style="top:320px"><div id="s09-c" class="card" style="width:560px;box-sizing:border-box"><div class="lb">Falls</div><div id="s09-n" class="num" style="font-size:130px">0</div></div></div>
      <div class="row" style="top:600px"><div id="s09-nf" class="pill">NEVER FELL: NOBODY</div></div>
      {ticks('s09')}
""", """
      IN('#s09-l', at(32.95), { y: 20 });
      IN('#s09-c', at(33.15), { y: 40, s: 0.8 });
      COUNT('#s09-n', at(33.4), 1.8, 0, 214, (v) => Math.round(v).toString(), 'power2.in');
      tl.fromTo('#s09-n', { scale: 1 }, { scale: 1.12, duration: 0.12, yoyo: true, repeat: 1, transformOrigin: '50% 50%', immediateRender: false }, at(35.2));
      IN('#s09-nf', at(34.95), { s: 0.3, r: -8, r2: -3 });
""")

# ============================================================ S10 they RESPAWN immediately
scene("s10", 9, f"""
      <div id="s10-rs" class="a word gold" style="left:0;right:0;top:330px;font-size:160px">RESPAWN.</div>
      <div class="row" style="top:560px"><div id="s10-im" class="pill" style="font-family:{MONO};letter-spacing:.08em">0.0 S LATER</div></div>
      {ticks('s10')}
""", """
      tl.fromTo('#s10-rs', { opacity: 0, scale: 1.8, filter: 'blur(30px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.35, ease: 'power4.out' }, at(36.16));
      IN('#s10-im', at(36.6), { s: 0.4 });
""")

# ============================================================ S11 same level. new attempt. keep playing.
rows11 = [("SAME LEVEL", 37.9, 280, "#f2f2f2"), ("NEW ATTEMPT", 38.76, 400, "#f2f2f2"), ("KEEP PLAYING", 39.76, 520, GOLD)]
scene("s11", 10, f"""
      {"".join(f'<div class="row" style="top:{y}px"><div id="s11-p{k}" class="pill" style="font-size:46px;padding:14px 40px;background:{c};box-shadow:0 0 30px {c}">{t}</div></div>' for k, (t, _, y, c) in enumerate(rows11))}
      {ticks('s11')}
""", """
      [37.9, 38.76, 39.76].forEach((t, k) => IN('#s11-p' + k, at(t) - 0.04, { s: 0.3, r: k % 2 ? 6 : -6, r2: 0 }));
      tl.fromTo('#s11-p2', { scale: 1 }, { scale: 1.08, duration: 0.45, yoyo: true, repeat: 2, ease: 'sine.inOut', immediateRender: false }, at(40.3));
      // he runs: the ground streams past
      tl.fromTo('#s11-w .tick', { x: 0 }, { x: -120, duration: 0.15, ease: 'none', repeat: 8 }, at(39.8));
""", end_i=11)

# ============================================================ HUD: a game status bar from frame 0 (level + attempt counter)
HUD_EV = [(3.3, "attempt", 2), (10.8, "attempt", 3), (22.85, "lvl", 1), (25.0, "lvl", 7), (36.2, "attempt", 4), (38.8, "attempt", 5)]
(COMP / "hud.html").write_text(f"""<template>
  <style>
#root{{position:absolute;inset:0;font-family:'Space Mono',monospace;color:#d6d6d6;overflow:hidden}}
.hd{{position:absolute;top:150px;font-weight:700;font-size:28px;letter-spacing:.08em;display:flex;align-items:center;gap:14px;
 padding:8px 20px;border:2px solid rgba(255,255,255,.35);border-radius:12px;background:rgba(9,9,11,.6)}}
.hd b{{color:#fff;font-size:32px;text-shadow:0 0 12px rgba(255,255,255,.7)}}
  </style>
  <div id="root" data-composition-id="hud" data-width="{W}" data-height="{H}" data-layout-ignore>
    <div id="hud-l" class="hd" style="left:56px">LVL <b id="hud-lv">7</b></div>
    <div id="hud-a" class="hd" style="right:56px">ATTEMPT <b id="hud-at">01</b></div>
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
      const lv = document.getElementById('hud-lv'), at = document.getElementById('hud-at');
      tl.fromTo(['#hud-l', '#hud-a'], {{ opacity: 0, y: -30 }}, {{ opacity: 1, y: 0, duration: 0.35, ease: 'power3.out' }}, 0);
      const EV = {json.dumps(HUD_EV)};
      const state = (t) => {{
        let a = 1, l = 7;
        for (const [et, k, v] of EV) if (t >= et) {{ if (k === 'attempt') a = v; else l = v; }}
        at.textContent = String(a).padStart(2, '0'); lv.textContent = l;
        lv.style.color = l === 1 ? '#ff4b4b' : '#ffffff';
      }};
      const st = {{ t: 0 }};
      tl.fromTo(st, {{ t: 0 }}, {{ t: {DUR}, duration: {DUR}, ease: 'none', onUpdate: () => state(st.t) }}, 0);
      for (const [et, k] of EV) {{
        const box = k === 'attempt' ? '#hud-a' : '#hud-l';
        tl.fromTo(box, {{ scale: 1 }}, {{ scale: 1.18, duration: 0.12, yoyo: true, repeat: 1, ease: 'power2.out', transformOrigin: '50% 50%', immediateRender: false }}, et);
      }}
      state(0);
      window.__timelines["hud"] = tl;
    }})();
  </script>
</template>
""")

# ============================================================ captions: word by word, keywords boxed (from the references)
KEY = {"failed", "respawn", "pit", "save", "file", "checkpoint", "yourself", "bad", "day", "workout", "decision", "message", "ruined",
       "everything", "monday", "jump", "exactly", "over", "finish", "never", "fall", "immediately", "attempt", "playing"}
GOLDKEY = {"respawn", "checkpoint", "jump", "immediately", "playing"}
groups, cur = [], []
for t, w in WORDS:
    cur.append((t, w))
    if w[-1] in ".,?!" or len(cur) == 3:
        groups.append(cur); cur = []
if cur:
    groups.append(cur)
cap_html, cap_js = [], []
for g, grp in enumerate(groups):
    spans = []
    for k, (t, w) in enumerate(grp):
        bare = w.strip(".,?!").lower()
        txt = w.upper().rstrip(",")
        cls = "cw ck" + (" cg" if bare in GOLDKEY else "") if bare in KEY else "cw"
        spans.append(f'<span id="cp{g}-{k}" class="{cls}">{txt}</span>')
    cap_html.append(f'<div id="cp{g}" class="cl">{"".join(spans)}</div>')
    start = grp[0][0] - 0.04
    nxt = groups[g + 1][0][0] - 0.04 if g + 1 < len(groups) else DUR - 0.6
    end = min(nxt, grp[-1][0] + 0.9) if g + 1 < len(groups) else nxt
    cap_js.append(f"tl.set('#cp{g}', {{ opacity: 1 }}, {start:.2f}); tl.set('#cp{g}', {{ opacity: 0 }}, {end:.2f});")
    for k, (t, w) in enumerate(grp):
        cap_js.append(f"tl.fromTo('#cp{g}-{k}', {{ opacity: 0, y: 16, scale: 0.85 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.12, ease: 'back.out(2)' }}, {max(0, t - 0.03):.2f});")
(COMP / "captions.html").write_text(f"""<template>
  <style>
#root{{position:absolute;inset:0;font-family:Inter,sans-serif;overflow:hidden}}
.cl{{position:absolute;left:40px;right:40px;top:776px;display:flex;justify-content:center;align-items:center;gap:12px;opacity:0}}
.cw{{display:inline-block;font-weight:900;font-size:48px;letter-spacing:.01em;color:#fff;text-shadow:0 0 18px rgba(255,255,255,.45),0 3px 0 #000}}
.ck{{background:#f2f2f2;color:#0b0b0d;text-shadow:none;border-radius:12px;padding:2px 16px;box-shadow:0 0 20px rgba(255,255,255,.45)}}
.cg{{background:{GOLD};box-shadow:0 0 22px rgba(244,201,93,.7)}}
  </style>
  <div id="root" data-composition-id="captions" data-width="{W}" data-height="{H}">
{chr(10).join(cap_html)}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cap_js)}
      window.__timelines["captions"] = tl;
    }})();
  </script>
</template>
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
      <div id="bd-tag">KEEP PLAYING</div>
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
      tl.fromTo('#bd-logo', {{ opacity: 0.5, scale: 1 }}, {{ opacity: 0.95, scale: 1.08, duration: 0.6, ease: 'power3.out' }}, 40.4);
      window.__timelines["backdrop"] = tl;
    }})();
  </script>
</template>
""")

# ============================================================ hero (stick figure + its spotlight)
PANS = [S[k] for k in range(1, len(S) - 1) if S[k] not in ()]
HERO_KEYS = r"""
const STAND = { lean: 0, head: 0, aU: 12, aL: 14, bU: -12, bL: 14, hA: 4, kA: 6, hB: -4, kB: 6, lift: 0, wob: 0 };
// S1 frame 0: he drops in from above and lands in a crouch
K(0, { lift: 170, aU: 150, aL: 0, bU: -150, bL: 0, hA: 18, kA: 40, hB: -18, kB: 40, head: -10 }, 0);
K(0.38, { lift: 0, hA: 30, kA: 60, hB: -30, kB: 60, aU: 45, aL: 30, bU: -45, bL: -30, head: 6 }, 0.38, 'in');
K(0.95, Object.assign({}, STAND), 0.45);
K(1.6, { head: 14, aU: 8, bU: -8 }, 0.3);
K(2.6, { head: 0 }, 0.3);
// RESPAWN: he blinks back in, brighter
K(3.3, { dim: 0.2 }, 0.03); K(3.42, { dim: 1 }, 0.03); K(3.54, { dim: 0.2 }, 0.03); K(3.66, { dim: 1 }, 0.03);
K(3.7, { glow: 1.5, aU: 60, aL: 20, bU: -60, bL: -20 }, 0.2, 'o');
K(4.1, { glow: 0.9, aU: 12, aL: 14, bU: -12, bL: 14 }, 0.3);
// S2 "think about that": a beat of looking down, then he walks into the pit and falls
K(4.95, { head: 10 }, 0.25);
K(5.3, { head: 4 }, 0.2);
K(5.98, { aU: 165, aL: 0, bU: -165, bL: 0, head: -16, hA: 20, kA: 30, hB: -20, kB: 30 }, 0.14, 'o');
K(6.5, { lift: -760 }, 0.55, 'in');
K(6.45, { dim: 0, beam: 0 }, 0.4, 'in');
// gone while the save card survives; reset off-screen
K(9.0, Object.assign({}, STAND, { x: 540 }), 0.01);
// S3 respawn at the checkpoint: flicker in, glow, arms open
K(10.8, { beam: 0.8 }, 0.25);
K(10.82, { dim: 1 }, 0.02); K(10.92, { dim: 0.15 }, 0.02); K(11.02, { dim: 1 }, 0.02); K(11.12, { dim: 0.15 }, 0.02); K(11.22, { dim: 1 }, 0.02);
K(11.3, { glow: 1.6, gold: 0.5, aU: 60, aL: 20, bU: -60, bL: -20, head: -6 }, 0.25, 'o');
K(12.4, Object.assign({}, STAND, { glow: 0.9, gold: 0 }), 0.4);
// S4 he looks at himself: one bad day, head drops
K(13.4, { lean: 6, head: -6 }, 0.4);
K(15.0, { head: 18, lean: 8, aU: 6, bU: -6, glow: 0.7 }, 0.35);
// S5 every small thing slumps him more
K(16.0, { head: 22, lean: 12 }, 0.3);
K(17.3, { head: 26, lean: 16, dim: 0.82 }, 0.3);
K(18.7, { head: 32, lean: 20, dim: 0.66 }, 0.3);
// S6 "I ruined everything": hands on the head, red; then gives up
K(21.65, { aU: 150, aL: 150, bU: -150, bL: -150, head: -6, lean: -4, red: 1, dim: 1, glow: 1 }, 0.25, 'o');
K(22.9, { aU: 40, aL: 70, bU: -40, bL: -70, head: 14, lean: 6, red: 0.6 }, 0.3, 'o');
K(24.1, { head: 22, lean: 10 }, 0.3);
// S7 the game says no: back up, head shake, then the next jump
K(25.1, Object.assign({}, STAND, { red: 0, glow: 0.9 }), 0.4);
K(25.45, { head: -10 }, 0.12); K(25.65, { head: 10 }, 0.15); K(25.85, { head: 0 }, 0.12);
K(27.25, { hA: 28, kA: 56, hB: -28, kB: 56, aU: -25, aL: 10, bU: 25, bL: -10, lean: 8 }, 0.25);
K(27.65, { lift: 210, hA: 4, kA: 10, hB: -4, kB: 10, aU: 165, aL: 0, bU: -165, bL: 0, lean: 0, glow: 1.3 }, 0.22, 'o');
K(28.05, { lift: 0, hA: 20, kA: 40, hB: -20, kB: 40 }, 0.4, 'in');
K(28.45, Object.assign({}, STAND, { glow: 0.9 }), 0.3);
K(28.9, { head: 12 }, 0.25);
// S8 GAME OVER makes him flinch; "part of the level": hands on hips
K(29.8, { lean: -8, head: -12 }, 0.25, 'o');
K(31.0, { lean: 0, head: 0 }, 0.3);
K(31.9, { aU: 40, aL: -95, bU: -40, bL: 95, head: -4, glow: 1.2 }, 0.3);
// S9 finisher: fist up on "fall"
K(33.3, Object.assign({}, STAND, { glow: 0.9 }), 0.35);
K(35.3, { aU: 155, aL: 0, head: -8, gold: 0.5, glow: 1.3 }, 0.25, 'o');
// S10 RESPAWN: gold flicker in place
K(36.22, { dim: 0.2 }, 0.02); K(36.32, { dim: 1 }, 0.02); K(36.42, { dim: 0.2 }, 0.02); K(36.52, { dim: 1 }, 0.02);
K(36.6, { aU: 12, aL: 14, head: 0, gold: 1, glow: 1.6, beam: 1.5 }, 0.2);
// S11 keep playing: runs; final gold Y pose
K(38.9, { head: -6 }, 0.3);
K(41.45, { aU: 155, aL: 0, bU: -155, bL: 0, lift: 80, head: -12, glow: 1.7, gold: 1, beam: 2.2 }, 0.22, 'o');
K(41.8, { lift: 0 }, 0.3, 'in');

"""
walks = "".join(f"WALK({t - P - 0.05:.2f}, {t + P + 0.05:.2f}, 540, 540, 'walk');\n" for t in PANS)
walks += "WALK(5.3, 5.85, 540, 780, 'walk');\n"   # into the pit
walks += "WALK(39.8, 41.15, 540, 540, 'run');\n"   # keep playing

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
hosts.append(f'''      <div id="hud" data-composition-id="hud" data-composition-src="compositions/hud.html" class="clip"
        data-start="0" data-duration="{DUR}" data-track-index="6" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:38"></div>''')
hosts.append(f'''      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" class="clip"
        data-start="0" data-duration="{DUR}" data-track-index="7" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:45"></div>''')
hosts.append(f'''      <div id="hero" data-composition-id="hero" data-composition-src="compositions/hero.html" class="clip"
        data-start="0" data-duration="{DUR}" data-track-index="3" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:40"></div>''')
(ROOT / "index.html").write_text(f"""<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <title>Respawn</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      html, body {{ margin: 0; background: #060607; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #060607; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
      <audio id="vo" class="clip" src="assets/vo.mp3" data-start="0" data-duration="40.72" data-track-index="4" data-volume="1"></audio>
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
