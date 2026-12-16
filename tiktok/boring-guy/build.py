#!/usr/bin/env python3
"""QUICK WHY: "The most boring guy you know is probably going to be the richest."

Same format as failed-the-most (karaoke captions, grey = inactive / white-gold = focus, seamless loop:
the last line "So next time someone calls you boring, remember:" runs into the first one, and the last
frame equals frame 0). New here: the sound is arranged like the references (sparse heartbeat under the
hook, the beat drops in on the payoff, music drop-outs before twists, the biggest hit in the last third);
see sound/mix.py.
Run: python3 build.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent
COMP = ROOT / "compositions"
COMP.mkdir(exist_ok=True)

W, H = 1080, 1920
DUR = 39.0
GROUND = 1500
P = 0.35  # half of a camera pan

# sentence starts from the (tightened) voiceover's word timings
S = [0.0, 4.36, 9.56, 14.26, 18.64, 21.62, 25.16, 33.02, 36.44, DUR]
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




# Scenes. Starts S:
# 0 0.0 failed the most -> probably wins | 1 4.0 first, second, third business | 2 11.24 ten years later, the tower; luck?
# 3 15.64 wins vs attempts | 4 19.34 school vs life | 5 23.64 the bike | 6 29.08 stopped vs kept going
# 7 34.56 "and that's exactly why" = the frame-0 lineup again (seamless loop)

GREY = "#8c8c8c"
PAWNS = [170, 320, 760, 910]


def lineup(sid, op=0.5):
    return "".join(pawn(x, 150, f"{sid}-p{k}", op) for k, x in enumerate(PAWNS))


def friends(sid):
    """The frame-0 picture: label + grey friends. The last scene repeats it exactly, so the loop is invisible."""
    return f"""<div class="row" style="top:262px"><div class="lb">Your friend group</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>{lineup(sid)}</svg>"""


def bulb(cx, cy, gid):
    return (f'<g id="{gid}"><path d="M{cx - 42} {cy} a42 42 0 1 1 84 0 c0 22 -18 30 -20 52 h-44 c-2 -22 -20 -30 -20 -52z" class="gl" stroke-width="7"/>'
            f'<path d="M{cx - 20} {cy + 64} h40 M{cx - 14} {cy + 78} h28" class="gl" stroke-width="7"/></g>')


def xmark(cx, cy, gid, r=46):
    return f'<path id="{gid}" d="M{cx - r} {cy - r} L{cx + r} {cy + r} M{cx + r} {cy - r} L{cx - r} {cy + r}" stroke="{RED}" stroke-width="12" stroke-linecap="round" fill="none" style="filter:drop-shadow(0 0 10px {RED})"/>'


# Scenes. Starts S:
# 0 0.0 most boring -> richest | 1 4.36 same car / watch / routine | 2 9.56 everyone else upgraded | 3 14.26 payments vs interest
# 4 18.64 nobody noticed, boring doesn't post | 5 21.62 attention vs time | 6 25.16 the tree | 7 33.02 look rich vs be rich
# 8 36.44 "so next time someone calls you boring, remember:" = the frame-0 lineup again (seamless loop)


def two(sid, left_html, right_html, lcol="#fff", rcol=GOLD, top=290):
    lb = "rgba(255,255,255,.9)" if lcol == "#fff" else lcol
    return (f'<div id="{sid}-L" class="a" style="left:100px;top:{top}px;width:400px"><div class="card" style="width:400px;box-sizing:border-box;border-color:{lb}">{left_html}</div></div>'
            f'<div id="{sid}-R" class="a" style="left:580px;top:{top}px;width:400px"><div class="card" style="width:400px;box-sizing:border-box;border-color:{rcol};box-shadow:0 0 30px rgba(244,201,93,.45)">{right_html}</div></div>')


# ============================================================ S1 hook: the most boring one -> the richest
scene("s01", 0, f"""
      {friends("s01")}
      <div class="row" style="top:330px"><div id="s01-b" class="pill" style="background:#3a3a40;color:#cfcfcf;box-shadow:none;font-size:36px">MOST BORING ↓</div></div>
      <div id="s01-r" class="a word gold" style="left:0;right:0;top:430px;font-size:150px">RICHEST.</div>
      {ticks('s01')}
""", """
      IN('#s01-b', 0.35, { y: -30, s: 1, e: 'power3.out', d: 0.3 });
      tl.to(['#s01-p0', '#s01-p1', '#s01-p2', '#s01-p3'], { opacity: 0.25, duration: 0.4 }, 1.7);
      tl.to('#s01-b', { opacity: 0.35, duration: 0.3 }, 3.1);
      tl.fromTo('#s01-r', { opacity: 0, scale: 1.8, filter: 'blur(30px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.3, ease: 'power4.out' }, 3.22);
""")

# ============================================================ S2 same car for 10 years, same cheap watch, same routine, every single day
rows2 = [("SAME CAR", 4.36, 410), ("SAME CHEAP WATCH", 5.86, 510), ("SAME ROUTINE", 7.04, 610)]
scene("s02", 1, f"""
      <div class="row" style="top:262px"><div class="lb">Year</div></div>
      <div class="a" style="left:0;right:0;top:300px;text-align:center"><div id="s02-y" class="num" style="font-size:96px;color:#bdbdbd;text-shadow:none">1</div></div>
      {"".join(f'<div class="row" style="top:{y}px"><div id="s02-r{k}" class="pill" style="background:#2c2c31;color:#bdbdbd;box-shadow:none;border:2px solid #555">{t}</div></div>' for k, (t, _, y) in enumerate(rows2))}
      {ticks('s02')}
""", """
      // the years crawl by: one tick per second, monotone
      COUNT('#s02-y', at(4.4), 4.8, 1, 10, (v) => Math.floor(v).toString(), 'none');
      [4.36, 5.86, 7.04].forEach((t, k) => IN('#s02-r' + k, at(t) - 0.04, { y: 20, s: 1, e: 'power2.out', d: 0.3 }));
      tl.fromTo(['#s02-r0', '#s02-r1', '#s02-r2'], { opacity: 1 }, { opacity: 0.55, duration: 0.6, immediateRender: false }, at(8.3));
""")

# ============================================================ S3 everyone else upgraded: new phone, new car, new vacation photos
rows3 = [("NEW PHONE", 11.0, 370, 128), ("NEW CAR", 11.8, 480, 342), ("NEW VACATION PHOTOS", 12.64, 590, 1904)]
scene("s03", 2, f"""
      <div class="row" style="top:262px"><div id="s03-l" class="lb" style="color:#fff">Everyone else</div></div>
      {"".join(f'<div class="row" style="top:{y}px"><div id="s03-r{k}" class="pill" style="font-size:34px">{t} <span style="color:#ff4b4b">❤</span> <span id="s03-h{k}">0</span></div></div>' for k, (t, _, y, _) in enumerate(rows3))}
      <div id="s03-flash" class="a" style="inset:0;background:#fff;opacity:0"></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>{lineup("s03", 0.9)}</svg>
      {ticks('s03')}
""", """
      IN('#s03-l', at(9.6), { y: 20 });
      [[11.0, 128], [11.8, 342], [12.64, 1904]].forEach(([t, n], k) => {
        IN('#s03-r' + k, at(t) - 0.05, { s: 0.3, r: k % 2 ? 6 : -6, r2: 0, d: 0.35 });
        COUNT('#s03-h' + k, at(t) + 0.1, 0.8, 0, n, (v) => Math.round(v).toLocaleString('en-US'), 'power2.out');
      });
      tl.fromTo('#s03-flash', { opacity: 0 }, { opacity: 0.55, duration: 0.05, yoyo: true, repeat: 1, immediateRender: false }, at(13.14));
""")

# ============================================================ S4 ten years later: they're still making payments, he's making interest
scene("s04", 3, f"""
      <div class="row" style="top:262px"><div id="s04-l" class="lb" style="color:#fff">10 years later</div></div>
      {two("s04", f'<div class="lb">Them</div><div class="num" style="font-size:90px;color:{RED};text-shadow:0 0 22px rgba(255,75,75,.8)">−$489</div><div class="lb" style="font-size:28px;color:{RED}">Payments / mo</div>',
           f'<div class="lb" style="color:{GOLD}">Him</div><div id="s04-n" class="num gold" style="font-size:90px">+$0</div><div class="lb" style="font-size:28px;color:{GOLD}">Interest / mo</div>', lcol=RED, top=320)}
      {ticks('s04')}
""", """
      IN('#s04-l', at(14.3), { y: 20 });
      IN('#s04-L', at(15.9), { y: 40, s: 0.8, e: 'power4.out', d: 0.3 });
      tl.fromTo('#s04-L', { y: 0 }, { y: 16, duration: 0.25, ease: 'power2.in', immediateRender: false }, at(16.3));
      IN('#s04-R', at(17.3), { y: 40, s: 0.8, e: 'power4.out', d: 0.3 });
      COUNT('#s04-n', at(17.4), 0.9, 0, 1240, (v) => '+$' + Math.round(v).toLocaleString('en-US'), 'power2.out');
""")

# ============================================================ S5 nobody noticed. because boring doesn't post. (stillness)
scene("s05", 4, f"""
      <div class="row" style="top:300px"><div id="s05-c" class="card" style="width:520px;box-sizing:border-box;text-align:left;padding:24px 30px">
        <div style="display:flex;align-items:center;gap:20px"><div style="width:74px;height:74px;border-radius:50%;background:#2c2c31;border:3px solid #777"></div>
          <div><div class="lb" style="color:#fff;font-size:30px">@him</div><div class="lb" style="font-size:28px;margin-top:6px">0 POSTS</div></div></div>
        <div style="margin-top:22px;display:flex;justify-content:space-between;align-items:center"><div class="lb" style="font-size:28px">Net worth</div><div id="s05-n" class="lb" style="color:{GOLD};font-size:34px;letter-spacing:.06em">$0</div></div></div></div>
      {ticks('s05')}
""", """
      IN('#s05-c', at(18.7), { y: 30, s: 0.9, e: 'power3.out', d: 0.4 });
      COUNT('#s05-n', at(19.6), 1.8, 410000, 1180000, (v) => '$' + Math.round(v).toLocaleString('en-US'), 'none');
""")

# ============================================================ S6 broke people buy attention, rich people buy time
HEART = f'<svg width="120" height="110" viewBox="0 0 120 110"><path d="M60 100 C10 64 4 36 16 20 C30 2 54 8 60 28 C66 8 90 2 104 20 C116 36 110 64 60 100Z" fill="{RED}" style="filter:drop-shadow(0 0 12px {RED})"/></svg>'
CLOCK = f'<svg width="120" height="120" viewBox="0 0 120 120"><circle cx="60" cy="60" r="48" fill="none" stroke="{GOLD}" stroke-width="8" style="filter:drop-shadow(0 0 10px {GOLD})"/><path id="s06-hand" d="M60 60 V26 M60 60 L82 70" stroke="{GOLD}" stroke-width="8" stroke-linecap="round"/></svg>'
scene("s06", 5, f"""
      {two("s06", f'<div class="lb">Broke buys</div><div style="margin:14px 0">{HEART}</div><div class="lb" style="color:{RED};font-size:30px">Attention</div>',
           f'<div class="lb" style="color:{GOLD}">Rich buys</div><div style="margin:14px 0">{CLOCK}</div><div class="lb" style="color:{GOLD};font-size:30px">Time</div>', lcol=RED)}
      {ticks('s06')}
""", """
      IN('#s06-L', at(21.62), { x: -60, s: 1, e: 'power3.out', d: 0.35 });
      tl.to('#s06-L', { opacity: 0.4, duration: 0.3 }, at(23.2));
      IN('#s06-R', at(23.36), { x: 60, s: 1, e: 'power3.out', d: 0.35 });
      tl.fromTo('#s06-hand', { rotation: 0 }, { rotation: 360, duration: 1.2, ease: 'power2.inOut', svgOrigin: '60 60' }, at(23.6));
""")

# ============================================================ S7 a tree grows a few centimeters a year ... then one day it's the tallest thing in the forest
def tree(x, h, gid, op=1.0, col="#fff"):
    return (f'<g id="{gid}" opacity="{op}"><rect x="{x - h * 0.05:.0f}" y="{GROUND - h * 0.45:.0f}" width="{h * 0.1:.0f}" height="{h * 0.45:.0f}" fill="{col}"/>'
            f'<path d="M{x} {GROUND - h} L{x + h * 0.26:.0f} {GROUND - h * 0.55:.0f} H{x - h * 0.26:.0f}Z M{x} {GROUND - h * 0.8:.0f} L{x + h * 0.32:.0f} {GROUND - h * 0.35:.0f} H{x - h * 0.32:.0f}Z" fill="{col}"/></g>')


scene("s07", 6, f"""
      <div class="row" style="top:262px"><div id="s07-l" class="lb">Growth per year</div></div>
      <div class="row" style="top:310px"><div id="s07-cm" class="num" style="font-size:96px">+3 CM</div></div>
      <div class="row" style="top:470px"><div id="s07-nw" class="lb" style="color:{GREY}">Nobody watching</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        {tree(150, 210, "s07-t1", 0.45, GREY)}{tree(260, 260, "s07-t2", 0.45, GREY)}{tree(360, 190, "s07-t3", 0.45, GREY)}
        <g style="filter:drop-shadow(0 0 14px rgba(244,201,93,.9))">{tree(820, 640, "s07-big", 1.0, GOLD)}</g>
      </svg>
      {ticks('s07')}
""", """
      IN(['#s07-l', '#s07-cm'], at(26.1), { y: 20, s: 1 });
      // years of tiny growth, then it shoots up on "tallest"
      const bigT = { s: 0.08 }, bigEl = document.querySelector('#s07-big');
      const bigSet = () => bigEl.setAttribute('transform', `translate(820 1500) scale(${bigT.s}) translate(-820 -1500)`);
      bigSet();
      tl.fromTo(bigT, { s: 0.08 }, { s: 0.22, duration: 4.6, ease: 'none', onUpdate: bigSet }, at(25.96));
      IN('#s07-nw', at(28.4), { y: 20 });
      tl.to(bigT, { s: 0.82, duration: 0.5, ease: 'back.out(1.6)', onUpdate: bigSet }, at(31.2));
      tl.to(['#s07-l', '#s07-cm', '#s07-nw'], { opacity: 0.25, duration: 0.3 }, at(31.2));
""")

# ============================================================ S8 they wanted to LOOK rich. he wanted to BE rich.
scene("s08", 7, f"""
      {two("s08", f'<div class="lb">They wanted to</div><div class="num" style="font-size:84px;color:#bdbdbd;text-shadow:none">LOOK</div><div class="lb" style="font-size:30px">rich</div>',
           f'<div class="lb" style="color:{GOLD}">He wanted to</div><div class="num gold" style="font-size:84px">BE</div><div class="lb" style="color:{GOLD};font-size:30px">rich</div>')}
      {ticks('s08')}
""", """
      IN('#s08-L', at(33.3), { x: -60, s: 1, e: 'power3.out', d: 0.3 });
      tl.to('#s08-L', { opacity: 0.35, duration: 0.3 }, at(34.5));
      IN('#s08-R', at(35.06), { s: 1.4, e: 'power4.out', d: 0.3 });
""")

# ============================================================ S9 "so next time someone calls you boring, remember:" -> the frame-0 lineup (seamless loop)
scene("s09", 8, f"""
      {friends("s09")}
      {ticks('s09')}
""", "", end_i=9)

# ============================================================ captions: karaoke (the phrase is there dim; each word lights up as it is spoken)
KEY = {"boring", "richest", "same", "upgraded", "payments", "interest", "nobody", "post", "attention", "time", "grow",
       "tallest", "look", "be", "remember"}
GOLDKEY = {"richest", "interest", "time", "tallest", "be"}
WORDS = [(t, 'buy' if w == 'by' and i and WORDS[i - 1][1].lower() == 'people' else w) for i, (t, w) in enumerate(WORDS)]
groups, cur = [], []
for t, w in WORDS:
    if cur and sum(len(x[1]) + 1 for x in cur) + len(w) > 22:
        groups.append(cur); cur = []
    cur.append((t, w))
    if w[-1] in ".,?!" or len(cur) == 4:
        groups.append(cur); cur = []
if cur:
    groups.append(cur)
cap_html, cap_js = [], []
for g, grp in enumerate(groups):
    spans = []
    for k, (t, w) in enumerate(grp):
        bare = w.strip(".,?!").lower()
        cls = "cw" + (" ck" if bare in KEY else "") + (" cg" if bare in GOLDKEY else "")
        spans.append(f'<span id="cp{g}-{k}" class="{cls}">{w.upper().rstrip(",")}</span>')
    cap_html.append(f'<div id="cp{g}" class="cl">{"".join(spans)}</div>')
    start = max(0, grp[0][0] - 0.12)
    end = groups[g + 1][0][0] - 0.12 if g + 1 < len(groups) else DUR + 1
    cap_js.append(f"tl.fromTo('#cp{g}', {{ opacity: 0, y: 10 }}, {{ opacity: 1, y: 0, duration: 0.08 }}, {start:.2f}); tl.set('#cp{g}', {{ opacity: 0 }}, {end:.2f});")
    for k, (t, w) in enumerate(grp):
        bare = w.strip(".,?!").lower()
        if bare in KEY:
            bg = GOLD if bare in GOLDKEY else "#f2f2f2"
            to = f"{{ color: '#0b0b0d', backgroundColor: '{bg}', scale: 1.08, duration: 0.1 }}"
            frm = "{ color: 'rgba(255,255,255,0.38)', backgroundColor: 'rgba(255,255,255,0)', scale: 1 }"
            cap_js.append(f"tl.fromTo('#cp{g}-{k}', {frm}, {to}, {max(0, t - 0.02):.2f}); tl.to('#cp{g}-{k}', {{ scale: 1, duration: 0.12 }}, {t + 0.1:.2f});")
        else:
            cap_js.append(f"tl.fromTo('#cp{g}-{k}', {{ color: 'rgba(255,255,255,0.38)' }}, {{ color: '#ffffff', duration: 0.08 }}, {max(0, t - 0.02):.2f});")
(COMP / "captions.html").write_text(f"""<template>
  <style>
#root{{position:absolute;inset:0;font-family:Inter,sans-serif;overflow:hidden}}
.cl{{position:absolute;left:130px;right:130px;top:752px;display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:6px 12px;opacity:0}}
.cw{{display:inline-block;font-weight:900;font-size:46px;letter-spacing:.01em;color:rgba(255,255,255,.38);border-radius:10px;padding:0 10px}}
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
      <div id="bd-tag">STAY BORING</div>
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
      window.__timelines["backdrop"] = tl;
    }})();
  </script>
</template>
""")

# ============================================================ hero (stick figure + its spotlight)
PANS = [S[k] for k in range(1, len(S) - 1) if S[k] not in ()]
HERO_KEYS = r"""
const STAND = { lean: 0, head: 0, aU: 12, aL: 14, bU: -12, bL: 14, hA: 4, kA: 6, hB: -4, kB: 6, lift: 0, wob: 0 };
const REST = Object.assign({}, STAND, { glow: 0.9, beam: 0.8, gold: 0, red: 0, dim: 1 });
// S1 frame 0 = last frame. "boring": he greys a little; "RICHEST": gold flash
K(0.8, { dim: 0.75, head: 6 }, 0.3);
K(3.36, { dim: 1, gold: 1, glow: 1.6, beam: 1.4, head: -8, aU: 40, aL: -95, bU: -40, bL: 95 }, 0.2, 'o');
K(4.25, Object.assign({}, REST), 0.35);
// S2 the same, every day: grey and still
K(5.2, { dim: 0.7, head: 4 }, 0.5);
K(9.3, { dim: 1, head: 0 }, 0.3);
// S3 the others upgrade; he just watches
K(10.4, { head: 8 }, 0.3); K(13.9, { head: 0 }, 0.3);
// S4 payments (them) vs interest (him): hands on hips, gold
K(17.5, { gold: 1, glow: 1.4, aU: 40, aL: -95, bU: -40, bL: 95 }, 0.3);
K(18.5, Object.assign({}, REST), 0.35);
// S5 stillness: nobody noticed
K(19.2, { head: 6, dim: 0.85 }, 0.5);
K(21.4, { dim: 1, head: 0 }, 0.3);
// S6 time: gold
K(24.3, { gold: 1, glow: 1.3 }, 0.3);
K(25.0, Object.assign({}, REST), 0.35);
// S7 the tree: he looks up as it shoots past him
K(31.35, { head: -14, lean: -6, glow: 1.5, gold: 1, beam: 1.4 }, 0.25, 'o');
K(32.7, Object.assign({}, REST), 0.4);
// S8 BE rich: fist up
K(35.3, { aU: 155, aL: 0, gold: 1, glow: 1.6, beam: 1.4 }, 0.2, 'o');
K(36.3, Object.assign({}, REST), 0.35);
// S9 back to exactly the frame-0 pose
K(37.6, Object.assign({}, REST), 0.5);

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
hosts.append(f'''      <div id="captions" data-composition-id="captions" data-composition-src="compositions/captions.html" class="clip"
        data-start="0" data-duration="{DUR}" data-track-index="7" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:45"></div>''')
hosts.append(f'''      <div id="hero" data-composition-id="hero" data-composition-src="compositions/hero.html" class="clip"
        data-start="0" data-duration="{DUR}" data-track-index="3" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:40"></div>''')
(ROOT / "index.html").write_text(f"""<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
    <title>The most boring guy</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      html, body {{ margin: 0; background: #060607; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #060607; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
      <audio id="vo" class="clip" src="assets/vo.mp3" data-start="0" data-duration="39.0" data-track-index="4" data-volume="1"></audio>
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
