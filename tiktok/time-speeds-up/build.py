#!/usr/bin/env python3
"""QUICK WHY: "Time does not speed up as you get older, your brain just stops recording".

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
DUR = 56.6
GROUND = 1500
P = 0.35  # half of a camera pan

# sentence starts from the voiceover's word timings
S = [0.0, 5.42, 9.86, 14.68, 19.4, 24.94, 29.24, 35.44, 40.82, 45.42, 49.58, DUR]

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

# Scenes of "Time doesn't speed up, your brain stops recording".
# Sentence starts S: 0 0.0 hook | 1 5.42 years feel shorter | 2 9.86 time = new memories | 3 14.68 routine deleted
# 4 19.4 autopilot | 5 24.94 vacation (to 35.44, one location) | 7 35.44 4 days > 1 month | 8 40.82 repetition vs novelty
# 9 45.42 no need to quit | 10 49.58 small new moments -> FULL

GOLD = "#f4c95d"
RED = "#ff4b4b"


def clock(cx, cy, r, gid):
    return (f'<g id="{gid}"><circle class="gl" stroke-width="6" cx="{cx}" cy="{cy}" r="{r}"/>'
            + "".join(f'<path class="gl" stroke-width="4" d="M{cx} {cy - r + 8} V{cy - r + 20}" transform="rotate({a} {cx} {cy})"/>' for a in range(0, 360, 30))
            + f'<path id="{gid}-m" class="gl" stroke-width="6" d="M{cx} {cy} V{cy - r + 16}"/><path id="{gid}-h" class="gl" stroke-width="8" d="M{cx} {cy} V{cy - r * 0.55:.0f}"/>'
            f'<circle cx="{cx}" cy="{cy}" r="7" fill="#fff"/></g>')


BRAIN = ("M-120 10 C-140 -70 -70 -120 0 -100 C70 -120 140 -70 120 10 C132 72 54 112 0 98 C-54 112 -132 72 -120 10Z "
         "M0 -100 V98 M-80 -50 C-50 -40 -60 -10 -30 0 M-90 30 C-60 20 -40 50 -20 40 M80 -50 C50 -40 60 -10 30 0 M90 30 C60 20 40 50 20 40")


def polaroid(cx, cy, gid, icon, s=1.0):
    """A small glowing photo: white frame, dark picture, a line icon inside."""
    w, h = 120 * s, 140 * s
    return (f'<g id="{gid}"><g transform="translate({cx} {cy}) scale({s})">'
            f'<rect x="-60" y="-70" width="120" height="140" rx="6" fill="#f2f2f2" style="filter:drop-shadow(0 0 12px rgba(255,255,255,.6))"/>'
            f'<rect x="-50" y="-60" width="100" height="96" rx="3" fill="#15151a"/>'
            f'<g transform="translate(0 -12)" stroke="{GOLD}" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round">{icon}</g></g></g>')


ICON = {
    "street": "M-30 34 L-10 -34 M30 34 L10 -34 M0 30 V18 M0 4 V-8 M0 -20 V-28",
    "meal": "M-34 0 H34 C34 26 -34 26 -34 0Z M-14 -10 c0 -10 8 -10 8 -20 M6 -10 c0 -10 8 -10 8 -20",
    "view": "M-40 30 L-12 -12 L6 12 L18 -4 L40 30Z M24 -26 m-10 0 a10 10 0 1 0 20 0 a10 10 0 1 0 -20 0",
    "road": "M-30 34 L-10 -34 M30 34 L10 -34 M0 30 V18 M0 4 V-8",
    "lunch": "M-34 -10 H34 V28 H-34Z M-34 6 H34 M-10 -10 V-22 H10 V-10",
    "apps": "M-22 -36 H22 V36 H-22Z M-10 26 H10 M-10 -20 h8 v8 h-8z M4 -20 h8 v8 h-8z M-10 -6 h8 v8 h-8z M4 -6 h8 v8 h-8z",
    "laptop": "M-30 -22 H30 V14 H-30Z M-40 22 H40",
    "star": "M0 -30 L9 -9 L30 -6 L14 9 L19 30 L0 19 L-19 30 L-14 9 L-30 -6 L-9 -9Z",
}
ICON = {k: f'<path d="{v}"/>' for k, v in ICON.items()}


def day_cards(prefix, top, icon=None, labels=True):
    names = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    out = ""
    for k, n in enumerate(names):
        x = 75 + k * 135
        ic = (f'<svg width="80" height="80" viewBox="-40 -40 80 80" style="display:block;margin:4px auto 0"><g stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round">{ICON[icon]}</g></svg>' if icon else
              f'<svg id="{prefix}-g{k}" width="80" height="80" viewBox="-40 -40 80 80" style="display:block;margin:4px auto 0"><g stroke="{GOLD}" stroke-width="5" fill="{GOLD}" fill-opacity=".25" stroke-linejoin="round">{ICON["star"]}</g></svg>')
        out += (f'<div id="{prefix}-c{k}" class="a" style="left:{x}px;top:{top}px;width:120px;height:140px;border:3px solid rgba(255,255,255,.85);border-radius:16px;'
                f'background:rgba(9,9,11,.85);box-shadow:0 0 18px rgba(255,255,255,.25);box-sizing:border-box;text-align:center">'
                f'<div class="lb" style="font-size:28px;letter-spacing:.12em;margin-top:10px">{n}</div>{ic}</div>')
    return out


# ============================================================ S1 hook: age counts faster and faster, REC -> stopped
scene("s01", 0, f"""
      <div class="a" style="left:0;right:0;top:290px;text-align:center"><div class="lb">Age</div><div id="s01-n" class="num">18</div></div>
      <div class="row" style="top:500px"><div id="s01-rec" class="pill" style="background:{RED};color:#fff;box-shadow:0 0 26px {RED}">● REC</div></div>
      <div class="row" style="top:500px"><div id="s01-stop" class="pill" style="background:#3a3a40;color:#bbb;box-shadow:none">■ NOT RECORDING</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>{clock(540, 690, 70, "s01-k")}</svg>
      {ticks('s01')}
""", """
      // frame 0: the clock already races and the age already counts
      COUNT('#s01-n', 0, 3.1, 18, 40, (v) => String(Math.round(v)), 'power2.in');
      tl.fromTo('#s01-k-m', { rotation: 0 }, { rotation: 360 * 9, duration: 4.0, ease: 'power2.in', svgOrigin: '540 690' }, 0);
      tl.fromTo('#s01-k-h', { rotation: 0 }, { rotation: 360 * 2, duration: 4.0, ease: 'power2.in', svgOrigin: '540 690' }, 0);
      tl.fromTo('#s01-rec', { opacity: 1 }, { opacity: 0.35, duration: 0.35, yoyo: true, repeat: 4, immediateRender: false }, 0.5);
      tl.fromTo('#s01-rec', { opacity: 1 }, { opacity: 0, duration: 0.15, immediateRender: false }, 3.9);
      gsap.set('#s01-stop', { opacity: 0 });
      tl.fromTo('#s01-stop', { opacity: 0, scale: 1.4 }, { opacity: 1, scale: 1, duration: 0.25, ease: 'power4.out', transformOrigin: '50% 50%' }, 4.0);
      tl.fromTo('#s01-n', { scale: 1 }, { scale: 1.12, duration: 0.15, yoyo: true, repeat: 1, transformOrigin: '50% 50%', immediateRender: false }, 3.1);
""")

# ============================================================ S2 most people think: a year feels shorter after 20, because life is busier
bars2 = [("AGE 10", 860, 6.08, 380), ("AGE 20", 520, 6.72, 470), ("AGE 30", 260, 7.44, 560)]
scene("s02", 1, f"""
      <div class="row" style="top:290px"><div id="s02-mp" class="lb">Most people think</div></div>
      {"".join(f'<div id="s02-b{k}" class="a" style="left:110px;top:{y}px;width:860px;height:70px"><div class="lb" style="position:absolute;left:0;top:18px;font-size:28px;color:#fff">{t}</div><div id="s02-f{k}" style="position:absolute;left:190px;top:8px;height:54px;width:{w * 0.78:.0f}px;border-radius:27px;background:#f2f2f2;box-shadow:0 0 22px rgba(255,255,255,.55);color:#111;font-weight:900;font-size:26px;letter-spacing:.14em;display:flex;align-items:center;justify-content:center;white-space:nowrap">1 YEAR</div></div>' for k, (t, w, _, y) in enumerate(bars2))}
      <div class="row" style="top:680px"><div id="s02-busy" class="pill">LIFE GETS BUSIER?</div></div>
      {ticks('s02')}
""", """
      IN('#s02-mp', at(5.5), { y: 20 });
      [6.08, 6.72, 7.44].forEach((t, k) => {
        IN('#s02-b' + k, at(t), { x: -40, s: 1, d: 0.3, e: 'power3.out' });
        tl.fromTo('#s02-f' + k, { scaleX: 0, transformOrigin: '0% 50%' }, { scaleX: 1, duration: 0.45, ease: 'power3.out' }, at(t) + 0.05);
      });
      IN('#s02-busy', at(8.3), { s: 0.4, r: -6, r2: -2 });
      tl.fromTo('#s02-busy', { x: 0 }, { x: 8, duration: 0.05, yoyo: true, repeat: 7, immediateRender: false }, at(8.9));
""")

# ============================================================ S3 in reality: time = number of new memories
pol3 = [(250, 420, "street", -10), (830, 420, "meal", 8), (200, 640, "view", 6), (880, 640, "star", -6)]
scene("s03", 2, f"""
      <div class="row" style="top:270px"><div id="s03-real" class="pill">IN REALITY</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s03-brain"><path class="gl" stroke-width="7" d="{BRAIN}" transform="translate(540 500)"/></g>
        {"".join(polaroid(x, y, f"s03-p{k}", ICON[ic], 0.9) for k, (x, y, ic, _) in enumerate(pol3))}
      </svg>
      <div class="row" style="top:650px"><div id="s03-eq" class="card"><div class="num" style="font-size:58px">TIME = NEW MEMORIES</div></div></div>
      {ticks('s03')}
""", """
      IN('#s03-real', at(9.9), { y: -20 });
      IN('#s03-brain', at(10.94), { s: 0.5, y: 30 });
      tl.fromTo('#s03-brain', { scale: 1 }, { scale: 1.06, duration: 0.25, yoyo: true, repeat: 3, svgOrigin: '540 500', immediateRender: false }, at(11.6));
      IN('#s03-eq', at(11.56), { y: 30, s: 0.8 });
      [[250, 420, -10], [830, 420, 8], [200, 640, 6], [880, 640, -6]].forEach(([x, y, r], k) => {
        tl.fromTo('#s03-p' + k, { opacity: 0, x: 540 - x, y: 500 - y, scale: 0.2, rotation: 0, transformOrigin: '50% 50%' },
          { opacity: 1, x: 0, y: 0, scale: 1, rotation: r, duration: 0.45, ease: 'back.out(1.6)' }, at(12.76) + k * 0.16);
      });
""")

# ============================================================ S4 every day the same -> the brain deletes the routine to save energy
xs4 = "".join(f'<path id="s04-x{k}" d="M{90 + k * 135} 360 l90 110 M{180 + k * 135} 360 l-90 110" stroke="{RED}" stroke-width="9" stroke-linecap="round" style="filter:drop-shadow(0 0 8px {RED})"/>' for k in range(7))
scene("s04", 3, f"""
      <div class="row" style="top:250px"><div id="s04-same" class="lb">Every day the same</div></div>
      {day_cards("s04", 340, "laptop")}
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>{xs4}
        <g id="s04-bat"><rect class="gl" stroke-width="6" x="330" y="640" width="150" height="74" rx="12"/><rect x="484" y="662" width="12" height="30" rx="4" fill="#fff"/>
          <rect id="s04-bf" x="342" y="652" width="126" height="50" rx="6" fill="#7dffa0" style="filter:drop-shadow(0 0 10px #7dffa0)"/></g>
      </svg>
      <div class="a" style="left:0;right:0;top:530px;text-align:center"><div id="s04-rl" class="lb">Remembered:&nbsp;<span id="s04-n" style="color:#fff">7</span></div></div>
      <div id="s04-se" class="a pill" style="left:520px;top:650px">SAVE ENERGY</div>
      {ticks('s04')}
""", """
      IN('#s04-same', at(14.75), { y: 20 });
      for (let k = 0; k < 7; k++) IN('#s04-c' + k, at(15.0) + k * 0.08, { y: 40, s: 0.7 });
      IN('#s04-rl', at(15.9), { y: 10 });
      for (let k = 0; k < 7; k++) {
        tl.fromTo('#s04-x' + k, { opacity: 0 }, { opacity: 1, duration: 0.12 }, at(16.9) + k * 0.1);
        tl.to(['#s04-c' + k, '#s04-x' + k], { opacity: 0.12, duration: 0.25 }, at(17.05) + k * 0.1);
      }
      COUNT('#s04-n', at(16.95), 0.7, 7, 0, (v) => String(Math.round(v)), 'none');
      IN('#s04-bat', at(18.15), { s: 0.4 }); IN('#s04-se', at(18.25), { x: 40 });
      tl.fromTo('#s04-bf', { scaleX: 0.2 }, { scaleX: 1, duration: 0.9, ease: 'power2.out', svgOrigin: '342 677' }, at(18.3));
""")

# ============================================================ S5 same road, same lunch, same apps -> autopilot
cards5 = [("ROAD", "road", 19.82, 220), ("LUNCH", "lunch", 21.04, 540), ("APPS", "apps", 22.18, 860)]
scene("s05", 4, f"""
      <div class="a" style="left:0;right:0;top:250px;text-align:center"><div class="lb">Day&nbsp;<span id="s05-n" style="color:#fff">1</span></div></div>
      {"".join(f'<div id="s05-c{k}" class="a" style="left:{x - 120}px;top:320px;width:240px;text-align:center"><div class="card" style="padding:14px 20px"><svg width="110" height="100" viewBox="-50 -46 100 92"><g stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round">{ICON[ic]}</g></svg><div class="lb" style="color:#fff">{t}</div></div></div>' for k, (t, ic, _, x) in enumerate(cards5))}
      {"".join(f'<div id="s05-s{k}" class="a pill" style="left:{x - 62}px;top:560px">SAME</div>' for k, (_, _, _, x) in enumerate(cards5))}
      <div id="s05-word" class="a word" style="left:0;right:0;top:650px;font-size:120px">AUTOPILOT</div>
      {ticks('s05')}
""", """
      COUNT('#s05-n', at(19.5), 5.0, 1, 365, (v) => String(Math.round(v)), 'power1.in');
      [19.82, 21.04, 22.18].forEach((t, k) => { IN('#s05-c' + k, at(t), { y: 40, s: 0.6 }); IN('#s05-s' + k, at(t) + 0.35, { s: 0.3, r: -10, r2: -4 }); });
      tl.fromTo('#s05-w .tick', { x: 0 }, { x: -120, duration: 0.3, ease: 'none', repeat: 15 }, at(19.85));
      tl.fromTo('#s05-word', { opacity: 0, scale: 1.5, filter: 'blur(20px)' }, { opacity: 0.85, scale: 1, filter: 'blur(0px)', duration: 0.35, ease: 'power4.out' }, at(23.62));
""")

# ============================================================ S6 vacation in a new city: everything is recorded
bld = [(60, 220), (150, 330), (250, 260), (700, 300), (800, 380), (910, 240), (990, 320)]
city = "".join(f'<path class="gl" stroke-width="5" d="M{x} 1500 V{1500 - h} H{x + 80} V1500" opacity=".7"/>'
               + "".join(f'<rect x="{x + 16 + (j % 2) * 30}" y="{1500 - h + 22 + (j // 2) * 46}" width="18" height="22" rx="3" fill="{GOLD}" opacity=".55"/>' for j in range(int(h / 60) * 2)) for x, h in bld)
pol6 = [(220, 430, "street", -8, 29.6), (540, 410, "meal", 4, 30.56), (860, 430, "view", -4, 31.0)]
scene("s06", 5, f"""
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s06-city">{city}</g>
        {"".join(polaroid(x, y, f"s06-p{k}", ICON[ic], 1.3) for k, (x, y, ic, _, _) in enumerate(pol6))}
      </svg>
      <div class="row" style="top:270px"><div id="s06-vac" class="pill" style="background:{GOLD};box-shadow:0 0 26px rgba(244,201,93,.7)">NEW CITY</div></div>
      <div class="a" style="left:0;right:0;top:360px;text-align:center"><div id="s06-dl" class="lb">Days</div><div id="s06-d" class="num">0</div></div>
      {"".join(f'<div id="s06-t{k}" class="a lb" style="left:{x - 120}px;width:240px;text-align:center;top:560px;color:#fff">{t}</div>' for k, (x, t) in enumerate([(220, "STREET"), (540, "MEAL"), (860, "VIEW")]))}
      <div class="a" style="left:0;right:0;top:630px;text-align:center"><div id="s06-ml" class="lb"><span id="s06-rec" style="display:inline-block;width:22px;height:22px;border-radius:50%;background:{RED};box-shadow:0 0 14px {RED};margin-right:12px;vertical-align:middle"></span>Memories recorded</div><div id="s06-m" class="num" style="font-size:100px">0</div></div>
      {ticks('s06')}
""", """
      IN('#s06-city', at(25.0), { y: 80, s: 1, e: 'power3.out', d: 0.6 });
      IN('#s06-vac', at(25.76), { s: 0.4 });
      IN(['#s06-dl', '#s06-d'], at(27.4), { s: 0.8 });
      COUNT('#s06-d', at(27.6), 0.7, 0, 4, (v) => String(Math.round(v)), 'none');
      OUT(['#s06-dl', '#s06-d'], at(29.0));
      IN(['#s06-ml', '#s06-m'], at(29.3), { s: 0.8 });
      [29.6, 30.56, 31.0].forEach((t, k) => {
        tl.fromTo('#s06-p' + k, { opacity: 0, scale: 0.2, rotation: 0, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, rotation: [-8, 4, -4][k], duration: 0.4, ease: 'back.out(1.8)' }, at(t));
        IN('#s06-t' + k, at(t) + 0.1, { y: 10 });
      });
      COUNT('#s06-m', at(29.6), 1.5, 0, 9, (v) => String(Math.round(v)), 'none');
      COUNT('#s06-m', at(33.2), 1.5, 9, 120, (v) => String(Math.round(v)), 'power2.in');
      tl.fromTo('#s06-rec', { opacity: 1 }, { opacity: 0.2, duration: 0.3, yoyo: true, repeat: 5, immediateRender: false }, at(33.2));
""", end_i=7)

# ============================================================ S7 home: 4 days feel longer than a month at your desk
scene("s07", 7, f"""
      <div class="row" style="top:270px"><div id="s07-fl" class="lb">Feels like</div></div>
      <div id="s07-b0" class="a" style="left:110px;top:350px;width:860px">
        <div class="lb" style="font-size:28px;color:{GOLD};text-align:left">4 days away</div>
        <div id="s07-f0" style="margin-top:12px;height:64px;width:860px;border-radius:32px;background:{GOLD};box-shadow:0 0 26px rgba(244,201,93,.8)"></div></div>
      <div id="s07-b1" class="a" style="left:110px;top:520px;width:860px">
        <div class="lb" style="font-size:28px;text-align:left">1 month at your desk</div>
        <div id="s07-f1" style="margin-top:12px;height:64px;width:230px;border-radius:32px;background:#8a8a90"></div></div>
      <div class="row" style="top:700px"><div id="s07-lg" class="pill">4 DAYS &gt; 30 DAYS</div></div>
      {ticks('s07')}
""", """
      IN('#s07-fl', at(35.5), { y: 20 });
      IN('#s07-b0', at(36.6), { x: -40, s: 1 });
      tl.fromTo('#s07-f0', { scaleX: 0, transformOrigin: '0% 50%' }, { scaleX: 1, duration: 0.8, ease: 'power3.out' }, at(37.3));
      IN('#s07-b1', at(38.34), { x: -40, s: 1 });
      tl.fromTo('#s07-f1', { scaleX: 0, transformOrigin: '0% 50%' }, { scaleX: 1, duration: 0.5, ease: 'power3.out' }, at(38.98));
      IN('#s07-lg', at(39.6), { s: 0.4, r: -6, r2: -2 });
""")

# ============================================================ S8 repetition erases, novelty stretches
tl8 = "".join(f'<path class="gl" stroke-width="4" d="M{140 + k * 80} 660 V700"/>' for k in range(11))
scene("s08", 8, f"""
      <div id="s08-rep" class="a word" style="left:0;right:0;top:330px;font-size:118px">REPETITION</div>
      <div id="s08-er" class="row" style="top:480px"><div class="lb">Erases time</div></div>
      <div id="s08-nov" class="a word gold" style="left:0;right:0;top:330px;font-size:130px">NOVELTY</div>
      <div id="s08-st" class="row" style="top:480px"><div class="lb" style="color:{GOLD}">Stretches it</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s08-tl"><path class="gl" stroke-width="6" d="M140 680 H940"/>{tl8}</g>
      </svg>
      {ticks('s08')}
""", """
      IN('#s08-rep', at(40.82), { s: 1.3, e: 'power4.out', d: 0.3 });
      IN('#s08-tl', at(40.9), { s: 1 });
      // an eraser wipe from left to right
      tl.fromTo('#s08-rep', { clipPath: 'inset(0% 0% 0% 0%)' }, { clipPath: 'inset(0% 0% 0% 100%)', duration: 0.7, ease: 'power2.inOut', immediateRender: false }, at(41.3));
      IN('#s08-er', at(41.3), { y: 10 });
      tl.to('#s08-tl', { scaleX: 0.25, duration: 0.6, ease: 'power3.inOut', svgOrigin: '540 680' }, at(41.4));
      OUT('#s08-er', at(42.9));
      tl.fromTo('#s08-nov', { opacity: 0, scale: 0.6, filter: 'blur(20px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.3, ease: 'power4.out' }, at(43.4));
      tl.fromTo('#s08-nov', { scaleX: 1 }, { scaleX: 1.3, duration: 0.7, ease: 'power3.out', transformOrigin: '50% 50%', immediateRender: false }, at(43.92));
      tl.to('#s08-tl', { scaleX: 1.15, duration: 0.8, ease: 'power3.out', svgOrigin: '540 680' }, at(43.92));
      IN('#s08-st', at(44.0), { y: 10 });
""")

# ============================================================ S9 no need to quit your job or travel the world; slow life down
scene("s09", 9, f"""
      <div class="row" style="top:260px"><div id="s09-nn" class="lb">You don't need to</div></div>
      <div class="row" style="top:330px"><div id="s09-p0" class="pill">QUIT YOUR JOB</div></div>
      <div class="row" style="top:420px"><div id="s09-p1" class="pill">TRAVEL THE WORLD</div></div>
      <div id="s09-x0" class="a" style="left:330px;top:352px;width:420px;height:9px;border-radius:5px;background:{RED};box-shadow:0 0 14px {RED}"></div>
      <div id="s09-x1" class="a" style="left:290px;top:442px;width:500px;height:9px;border-radius:5px;background:{RED};box-shadow:0 0 14px {RED}"></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>{clock(540, 640, 80, "s09-k")}</svg>
      {ticks('s09')}
""", """
      IN('#s09-nn', at(45.5), { y: 20 });
      IN('#s09-p0', at(46.22), { x: -60 }); IN('#s09-p1', at(47.14), { x: 60 });
      gsap.set(['#s09-x0', '#s09-x1'], { scaleX: 0, transformOrigin: '0% 50%' });
      tl.to('#s09-x0', { scaleX: 1, duration: 0.25, ease: 'power3.out' }, at(46.75));
      tl.to('#s09-x1', { scaleX: 1, duration: 0.25, ease: 'power3.out' }, at(47.7));
      IN('#s09-k', at(47.9), { s: 0.4 });
      // the minute hand races, then slows down to almost nothing
      tl.fromTo('#s09-k-m', { rotation: 0 }, { rotation: 360 * 3, duration: 1.4, ease: 'power3.out', svgOrigin: '540 640' }, at(48.0));
      tl.fromTo('#s09-k-h', { rotation: 0 }, { rotation: 90, duration: 1.4, ease: 'power3.out', svgOrigin: '540 640' }, at(48.0));
""")

# ============================================================ S10 small unfamiliar moments in your week -> years feel FULL
new10 = [(1, "NEW ROUTE", 49.82), (3, "NEW FOOD", 50.58), (5, "NEW SONG", 50.96)]
scene("s10", 10, f"""
      <div class="row" style="top:250px"><div id="s10-wk" class="lb">Your week</div></div>
      {day_cards("s10", 320)}
      {"".join(f'<div id="s10-l{j}" class="a pill" style="left:{75 + k * 135 - 62}px;top:480px;font-size:24px;padding:8px 18px">{t}</div>' for j, (k, t, _) in enumerate(new10))}
      <div id="s10-yb" class="a" style="left:110px;top:590px;width:860px">
        <div class="lb" style="font-size:28px;text-align:left">Your year</div>
        <div style="margin-top:12px;height:58px;width:860px;border-radius:29px;border:3px solid rgba(255,255,255,.6);box-sizing:border-box;overflow:hidden">
          <div id="s10-yf" style="height:100%;width:100%;background:{GOLD};box-shadow:0 0 26px rgba(244,201,93,.8)"></div></div></div>
      <div id="s10-full" class="a word gold" style="left:0;right:0;top:560px;font-size:180px">FULL.</div>
      {ticks('s10')}
""", """
      IN('#s10-wk', at(49.6), { y: 20 });
      for (let k = 0; k < 7; k++) { IN('#s10-c' + k, at(49.65) + k * 0.06, { y: 40, s: 0.7 }); gsap.set('#s10-g' + k, { opacity: 0 }); }
      [[1, 49.82], [3, 50.58], [5, 50.96]].forEach(([k, t], j) => {
        tl.fromTo('#s10-g' + k, { opacity: 0, scale: 0.2, transformOrigin: '50% 50%' }, { opacity: 1, scale: 1, duration: 0.35, ease: 'back.out(2.5)' }, at(t) + 0.2);
        tl.to('#s10-c' + k, { borderColor: '#f4c95d', boxShadow: '0 0 26px rgba(244,201,93,.8)', duration: 0.3 }, at(t) + 0.2);
        IN('#s10-l' + j, at(t) + 0.3, { y: 10, s: 0.6 });
      });
      IN('#s10-yb', at(52.4), { y: 20, s: 1 });
      tl.fromTo('#s10-yf', { scaleX: 0.08, transformOrigin: '0% 50%' }, { scaleX: 1, duration: 1.1, ease: 'power2.inOut' }, at(52.74));
      OUT('#s10-yb', at(53.95));
      tl.fromTo('#s10-full', { opacity: 0, scale: 1.8, filter: 'blur(30px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 0.4, ease: 'power4.out' }, at(54.1));
      tl.fromTo('#s10-full', { scale: 1 }, { scale: 1.06, duration: 0.6, yoyo: true, repeat: 2, ease: 'sine.inOut', immediateRender: false }, at(54.6));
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
      <div id="bd-tag">STOP AUTOPILOT</div>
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
      tl.fromTo('#bd-logo', {{ opacity: 0.5, scale: 1 }}, {{ opacity: 0.95, scale: 1.08, duration: 0.6, ease: 'power3.out' }}, 54.8);
      window.__timelines["backdrop"] = tl;
    }})();
  </script>
</template>
""")

# ============================================================ hero (stick figure + its spotlight)
PANS = [S[k] for k in range(1, len(S) - 1) if S[k] not in (29.24,)]
HERO_KEYS = r"""
const STAND = { lean: 0, head: 0, aU: 12, aL: 14, bU: -12, bL: 14, hA: 4, kA: 6, hB: -4, kB: 6, lift: 0, wob: 0 };
// S1 frame 0: looks up at the racing clock, ages, then freezes when recording stops
K(0, { head: -18 }, 0);
K(2.6, { lean: 10, head: 8, kA: 14, kB: 14, aU: 20, bU: -20 }, 0.9);           // stooped: older
K(4.1, { lean: 0, head: -4, kA: 6, kB: 6, aU: 12, bU: -12, dim: 0.55 }, 0.2);  // recording stops: greys out
K(5.0, { dim: 1, head: 0 }, 0.4);
// S2 reads the bars; busy: hands on the head
K(6.3, { head: -10 }, 0.4);
K(8.45, { aU: 150, aL: 150, bU: 145, bL: 150, head: 10, lean: 4 }, 0.3, 'o');
K(9.4, Object.assign({}, STAND), 0.35);
// S3 looks up at the brain, opens the arms when the memories pop out
K(11.0, { head: -18 }, 0.4);
K(12.9, { aU: 55, aL: 10, bU: -55, bL: -10, head: -12, glow: 1.2 }, 0.35, 'o');
K(14.3, Object.assign({}, STAND, { glow: 0.9 }), 0.4);
// S4 bored, the days are deleted, low battery droop
K(15.4, { head: -8 }, 0.4);
K(17.2, { head: 14, lean: 6, aU: 8, bU: -8 }, 0.5);
K(18.6, { head: 18, lean: 8, dim: 0.75 }, 0.5);
// S5 autopilot: walks in place, grey, looking down
K(20.0, { dim: 0.5, head: 20, lean: 4, glow: 0.6 }, 0.5);
K(24.6, { dim: 1, head: 0, lean: 0, glow: 0.9 }, 0.4);
// S6 new city: looks around, cheers, records everything
K(25.9, { head: -14 }, 0.4);
K(27.3, { aU: 120, aL: 20, bU: -120, bL: -20, head: -10 }, 0.3, 'o');
K(28.2, Object.assign({}, STAND), 0.4);
K(29.7, { head: -16 }, 0.3); K(30.7, { head: 10 }, 0.3); K(31.2, { head: -18 }, 0.3);
K(33.4, { aU: 60, aL: 10, bU: -60, bL: -10, head: -10, glow: 1.4, gold: 0.6 }, 0.4, 'o');
K(35.0, Object.assign({}, STAND, { glow: 0.9, gold: 0 }), 0.4);
// S7 back home; a month at the desk feels short and grey
K(37.4, { head: -8, glow: 1.2 }, 0.4);
K(38.8, { head: 16, lean: 6, dim: 0.65, glow: 0.8 }, 0.5);
K(40.4, Object.assign({}, STAND, { dim: 1, glow: 0.9 }), 0.4);
// S8 repetition erases (shrinks), novelty stretches (arms wide)
K(41.6, { lean: 6, kA: 18, kB: 18, head: 10 }, 0.4);
K(44.1, { aU: 88, aL: 0, bU: -88, bL: 0, kA: 6, kB: 6, lean: 0, head: -8, glow: 1.3 }, 0.35, 'o');
K(45.1, Object.assign({}, STAND, { glow: 0.9 }), 0.35);
// S9 shakes the head: no need; calm
K(46.4, { head: -10 }, 0.15); K(46.65, { head: 10 }, 0.2); K(46.9, { head: -8 }, 0.2); K(47.15, { head: 0 }, 0.2);
K(48.6, { aU: 30, aL: 10, bU: -30, bL: -10 }, 0.5);
K(49.4, Object.assign({}, STAND), 0.3);
// S10 small new moments, then the gold Y pose
K(50.0, { head: -10 }, 0.4);
K(51.2, { aU: 40, aL: 30, bU: -40, bL: -30, head: -6, glow: 1.2 }, 0.3);
K(52.6, Object.assign({}, STAND, { glow: 1.0 }), 0.4);
K(54.2, { aU: 155, aL: 0, bU: -155, bL: 0, lift: 80, head: -12, glow: 1.6, gold: 1, beam: 2.2 }, 0.22, 'o');
K(54.6, { lift: 0 }, 0.3, 'in');
K(55.3, { head: 0, glow: 1.2 }, 0.4);
"""
walks = "".join(f"WALK({t - P - 0.05:.2f}, {t + P + 0.05:.2f}, 540, 540, 'walk');\n" for t in PANS)
walks += "WALK(19.85, 24.45, 540, 540, 'walk');\n"   # autopilot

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
    <title>Time speeds up</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      html, body {{ margin: 0; background: #060607; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #060607; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
      <audio id="vo" class="clip" src="assets/vo.mp3" data-start="0" data-duration="55.07" data-track-index="4" data-volume="1"></audio>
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
