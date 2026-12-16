#!/usr/bin/env python3
"""QUICK WHY: "The guy who failed the most in your friend group is probably going to win."

Built from the @1percentdaily12 references: contrarian hook + mini story, rule of three, antithesis,
an everyday analogy, karaoke captions (dim words light up as they are spoken), emptier frames with
grey = inactive and white = in focus, and no outro: the last line ("And that's exactly why") cuts
straight back into the first, and the last frame matches frame 0, so the video loops seamlessly.
Run: python3 build.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).parent
COMP = ROOT / "compositions"
COMP.mkdir(exist_ok=True)

W, H = 1080, 1920
DUR = 36.0
GROUND = 1500
P = 0.35  # half of a camera pan

# sentence starts from the (tightened) voiceover's word timings
S = [0.0, 4.0, 11.24, 15.64, 19.34, 23.64, 29.08, 34.56, DUR]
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


# ============================================================ S1 hook: the one who failed the most -> probably wins
scene("s01", 0, f"""
      {friends("s01")}
      <div class="row" style="top:330px"><div id="s01-c" class="card" style="width:420px;box-sizing:border-box;border-color:{RED};box-shadow:0 0 26px rgba(255,75,75,.4)">
        <div class="lb">Fails</div><div id="s01-n" class="num" style="color:{RED};text-shadow:0 0 26px rgba(255,75,75,.8)">0</div></div></div>
      <div class="row" style="top:560px"><div id="s01-win" class="pill" style="font-size:44px;padding:14px 40px;background:{GOLD};box-shadow:0 0 30px rgba(244,201,93,.8)">PROBABLY WINS</div></div>
      {ticks('s01')}
""", """
      IN('#s01-c', 0.12, { s: 1.5, e: 'power4.out', d: 0.3 });
      COUNT('#s01-n', 0.2, 1.4, 0, 47, (v) => Math.round(v).toString(), 'power2.out');
      tl.to(['#s01-p0', '#s01-p1', '#s01-p2', '#s01-p3'], { opacity: 0.25, duration: 0.3 }, 1.6);
      IN('#s01-win', 3.26, { s: 0.3, r: -8, r2: -3 });
""")

# ============================================================ S2 first business: laughed; second: dead; third: nobody noticed
B2 = [(300, 4.0, 5.18, "LAUGHED"), (540, 6.46, 7.48, "DEAD"), (780, 8.62, 9.8, "IGNORED")]
scene("s02", 1, f"""
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        {"".join(bulb(x, 370, f"s02-b{k}") for k, (x, _, _, _) in enumerate(B2))}
        {xmark(300, 380, "s02-x0")}{xmark(540, 380, "s02-x1")}
        {lineup("s02")}
        {"".join(f'<g id="s02-ha{k}"><rect x="{x - 46}" y="1250" width="92" height="50" rx="14" fill="#1b1b20" stroke="#fff" stroke-width="4"/><text x="{x}" y="1285" text-anchor="middle" font-family="Inter" font-weight="900" font-size="28" fill="#fff">HA</text></g>' for k, x in enumerate(PAWNS))}
      </svg>
      {"".join(f'<div id="s02-l{k}" class="a lb" style="left:{x - 150}px;width:300px;text-align:center;top:500px;color:{RED if k < 2 else GREY}">{t}</div>' for k, (x, _, _, t) in enumerate(B2))}
      {ticks('s02')}
""", """
      [[4.0, 5.18], [6.46, 7.48], [8.62, 9.8]].forEach(([a, b], k) => {
        IN('#s02-b' + k, at(a), { s: 0.4 });
        IN('#s02-l' + k, at(b), { y: 20 });
      });
      gsap.set(['#s02-x0', '#s02-x1'], { opacity: 0 });
      tl.to('#s02-x0', { opacity: 1, duration: 0.12 }, at(5.2));
      tl.to('#s02-x1', { opacity: 1, duration: 0.12 }, at(7.5));
      tl.to(['#s02-b0', '#s02-b1'], { opacity: 0.35, duration: 0.3 }, at(7.6));
      tl.to('#s02-b2', { opacity: 0.25, duration: 0.5 }, at(9.8));
      // the friends laugh at the first one, then stop even looking
      tl.fromTo('[id^="s02-ha"]', { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.2, stagger: 0.07, ease: 'back.out(2)' }, at(5.4));
      tl.to('[id^="s02-ha"]', { opacity: 0, duration: 0.3 }, at(6.6));
      tl.to(['#s02-p0', '#s02-p1', '#s02-p2', '#s02-p3'], { opacity: 0.12, duration: 0.5 }, at(9.9));
""")

# ============================================================ S3 ten years later he is the only one who made it; everyone calls it luck
scene("s03", 2, f"""
      <div class="row" style="top:262px"><div class="lb">Year</div></div>
      <div class="a" style="left:0;right:0;top:310px;text-align:center"><div id="s03-y" class="num">1</div></div>
      <div class="row" style="top:470px"><div id="s03-only" class="pill">THE ONLY ONE</div></div>
      <div class="row" style="top:580px"><div id="s03-luck" class="pill" style="background:{GOLD};box-shadow:0 0 26px rgba(244,201,93,.7)">“JUST LUCK”</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s03-tw">{"".join(f'<rect x="{460 + (40 if r % 2 else 0) + c * 80 - (40 if r % 2 and c == 1 else 0)}" y="{GROUND - 40 * (r + 1)}" width="{80 if not (r % 2 and c == 1) else 40}" height="40" fill="#f2f2f2" stroke="#060607" stroke-width="5"/>' for r in range(5) for c in range(2))}</g>
        {lineup("s03", 0.25)}
      </svg>
      {ticks('s03')}
""", """
      COUNT('#s03-y', at(11.24), 0.9, 1, 10, (v) => Math.round(v).toString(), 'power1.in');
      tl.fromTo('#s03-tw', { scaleY: 0 }, { scaleY: 1, duration: 1.2, ease: 'power2.inOut', svgOrigin: '540 1500' }, at(12.2));
      IN('#s03-only', at(12.48), { s: 0.4 });
      IN('#s03-luck', at(14.85), { s: 0.3, r: -8, r2: -3 });
""")

# ============================================================ S4 they only counted his wins, never his attempts
scene("s04", 3, f"""
      <div id="s04-wn" class="a" style="left:120px;top:300px;width:330px"><div class="card" style="width:330px;box-sizing:border-box"><div class="lb">Wins</div><div class="num">1</div></div></div>
      <div id="s04-a" class="a" style="left:500px;top:300px;width:460px"><div class="card" style="width:460px;box-sizing:border-box;border-color:{GOLD};box-shadow:0 0 30px rgba(244,201,93,.45)">
        <div class="lb" style="color:{GOLD}">Attempts</div><div id="s04-n" class="num gold">0</div></div></div>
      <div class="row" style="top:560px"><div id="s04-seen" class="lb" style="color:#fff">What they see · What it took</div></div>
      {ticks('s04')}
""", """
      IN('#s04-wn', at(16.6), { y: 40, s: 0.8 });
      IN('#s04-a', at(17.6), { y: 40, s: 0.8 });
      COUNT('#s04-n', at(17.7), 0.9, 0, 50, (v) => Math.round(v).toString(), 'power2.out');
      tl.to('#s04-wn', { opacity: 0.35, duration: 0.3 }, at(18.1));
      tl.fromTo('#s04-a', { scale: 1 }, { scale: 1.07, duration: 0.15, yoyo: true, repeat: 1, transformOrigin: '50% 50%', immediateRender: false }, at(18.6));
      IN('#s04-seen', at(18.2), { y: 20 });
""")

# ============================================================ S5 school: failing is bad. life: pays you for failing faster
scene("s05", 4, f"""
      <div id="s05-s" class="a" style="left:100px;top:290px;width:400px"><div class="card" style="width:400px;box-sizing:border-box">
        <div class="lb">School</div><div id="s05-f" class="num" style="color:{RED};text-shadow:0 0 26px rgba(255,75,75,.8)">F</div><div class="lb" style="font-size:28px;color:{RED}">Failing = bad</div></div></div>
      <div id="s05-l" class="a" style="left:580px;top:290px;width:400px"><div class="card" style="width:400px;box-sizing:border-box;border-color:{GOLD};box-shadow:0 0 30px rgba(244,201,93,.45)">
        <div class="lb" style="color:{GOLD}">Life</div><div id="s05-d" class="num gold">$</div><div class="lb" style="font-size:28px;color:{GOLD}">Fail faster</div></div></div>
      <div class="row" style="top:600px"><div id="s05-fx" class="pill" style="background:{GOLD};box-shadow:0 0 26px rgba(244,201,93,.7)">FASTER = PAID</div></div>
      {ticks('s05')}
""", """
      IN('#s05-s', at(19.4), { x: -60, s: 1, e: 'power3.out', d: 0.35 });
      tl.fromTo('#s05-f', { scale: 2.2, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.2, ease: 'power4.out', transformOrigin: '50% 50%' }, at(20.0));
      tl.to('#s05-s', { opacity: 0.4, duration: 0.3 }, at(21.2));
      IN('#s05-l', at(21.44), { x: 60, s: 1, e: 'power3.out', d: 0.35 });
      tl.fromTo('#s05-d', { scale: 2.2, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.2, ease: 'power4.out', transformOrigin: '50% 50%' }, at(21.84));
      IN('#s05-fx', at(22.56), { s: 0.3, r: -8, r2: -3 });
""")

# ============================================================ S6 nobody learned to ride a bike without falling; nobody calls the kid a loser
KID = """<g id="s06-bike">
          <circle cx="-62" cy="-40" r="40" class="gl" stroke-width="7"/><circle cx="62" cy="-40" r="40" class="gl" stroke-width="7"/>
          <path d="M-62 -40 L-14 -40 L28 -96 L-34 -96 Z M-14 -40 L-34 -106 M28 -96 L62 -40 M24 -110 L40 -110 M-44 -110 h22" class="gl" stroke-width="7"/>
          <g id="s06-kid"><path d="M-30 -110 L-6 -170 M-6 -170 L28 -112 M-12 -160 L-30 -110 M-6 -170 L20 -150" class="gl" stroke-width="9"/><circle cx="-2" cy="-196" r="22" fill="#fff" style="filter:drop-shadow(0 0 8px #fff)"/></g></g>"""
scene("s06", 5, f"""
      <div class="row" style="top:262px"><div id="s06-l" class="lb">Learning to ride</div></div>
      <div class="a" style="left:0;right:0;top:310px;text-align:center"><div id="s06-n" class="num" style="font-size:96px">FALLS: 0</div></div>
      <div class="row" style="top:480px"><div id="s06-lo" class="pill" style="font-size:40px">LOSER?</div></div>
      {strike("s06-x", 400, 500, 280)}
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>
        <g id="s06-pos" transform="translate(750 {GROUND})">{KID}</g>
      </svg>
      {ticks('s06')}
""", """
      IN(['#s06-l', '#s06-n'], at(24.52), { y: 20, s: 1 });
      // falls (rotates over the front wheel), gets back up, falls again, then rides away
      tl.to('#s06-bike', { rotation: 70, duration: 0.25, ease: 'power2.in', svgOrigin: '102 0' }, at(25.8));
      tl.call(() => {}, null, at(25.8));
      COUNT('#s06-n', at(25.9), 0.9, 0, 12, (v) => 'FALLS: ' + Math.round(v), 'power2.out');
      tl.to('#s06-bike', { rotation: 0, duration: 0.3, ease: 'power2.out', svgOrigin: '102 0' }, at(26.4));
      tl.fromTo('#s06-pos', { x: 0 }, { x: 420, duration: 1.4, ease: 'power2.in', immediateRender: false }, at(27.3));
      IN('#s06-lo', at(28.3), { s: 0.4 });
      gsap.set('#s06-x', { scaleX: 0, transformOrigin: '0% 50%' });
      tl.to('#s06-x', { scaleX: 1, duration: 0.22, ease: 'power3.out' }, at(28.6));
""")

# ============================================================ S7 the people laughing failed once and stopped; he failed 50 times and kept going
scene("s07", 6, f"""
      <div id="s07-a" class="a" style="left:110px;top:290px;width:380px"><div class="card" style="width:380px;box-sizing:border-box"><div class="lb">Them · Fails</div><div class="num">1</div></div></div>
      <div class="a" style="left:110px;top:520px;width:380px;text-align:center"><div id="s07-st" class="pill" style="background:{RED};color:#fff;box-shadow:0 0 26px {RED}">STOPPED</div></div>
      <div id="s07-b" class="a" style="left:590px;top:290px;width:380px"><div class="card" style="width:380px;box-sizing:border-box;border-color:{GOLD};box-shadow:0 0 30px rgba(244,201,93,.45)"><div class="lb" style="color:{GOLD}">Him · Fails</div><div id="s07-n" class="num gold">1</div></div></div>
      <div class="a" style="left:590px;top:520px;width:380px;text-align:center"><div id="s07-kg" class="pill" style="background:{GOLD};box-shadow:0 0 26px rgba(244,201,93,.7)">KEPT GOING</div></div>
      <svg class="a" style="left:0;top:0" width="1080" height="1920" viewBox="0 0 1080 1920" data-layout-ignore>{"".join(pawn(x, 150, f"s07-p{k}", 0.5) for k, x in enumerate((140, 290)))}</svg>
      {ticks('s07')}
""", """
      IN('#s07-a', at(29.4), { y: 40, s: 0.8 });
      IN('#s07-st', at(31.1), { s: 0.3, r: -8, r2: -3 });
      tl.to(['#s07-p0', '#s07-p1', '#s07-a'], { opacity: 0.2, duration: 0.4 }, at(31.3));
      IN('#s07-b', at(32.0), { y: 40, s: 0.8 });
      COUNT('#s07-n', at(32.3), 0.7, 1, 50, (v) => Math.round(v).toString(), 'power2.out');
      IN('#s07-kg', at(33.5), { s: 0.3, r: 8, r2: 3 });
      // he keeps walking: the ground streams past
      tl.fromTo('#s07-w .tick', { x: 0 }, { x: -120, duration: 0.3, ease: 'none', repeat: 5 }, at(32.3));
""")

# ============================================================ S8 "and that's exactly why" -> the frame-0 lineup, so the loop is seamless
scene("s08", 7, f"""
      {friends("s08")}
      {ticks('s08')}
""", "", end_i=8)

# ============================================================ captions: karaoke (the phrase is there dim; each word lights up as it is spoken)
KEY = {"failed", "most", "win", "laughed", "dead", "noticed", "only", "luck", "wins", "attempts", "bad", "faster", "falling",
       "loser", "once", "stopped", "50", "going", "why"}
GOLDKEY = {"win", "attempts", "faster", "50", "going", "why"}
groups, cur = [], []
for t, w in WORDS:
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
      <div id="bd-tag">FAIL FASTER</div>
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
// S1 frame 0 = the last frame (loop). "failed the most": a red flash; "win": gold
K(0.75, { red: 1, head: 10 }, 0.15);
K(1.6, { red: 0, head: 0 }, 0.4);
K(3.45, { gold: 1, glow: 1.5, beam: 1.3, head: -8, aU: 60, aL: 20, bU: -60, bL: -20 }, 0.25, 'o');
K(4.3, Object.assign({}, REST), 0.3);
// S2 three businesses: knocked back each time, then a shrug
K(5.3, { head: 16, lean: 6 }, 0.2); K(6.1, { head: 0, lean: 0 }, 0.3);
K(7.55, { head: 18, lean: 8, red: 0.6 }, 0.2); K(8.3, { head: 0, lean: 0, red: 0 }, 0.3);
K(9.95, { aU: 45, aL: 70, bU: -45, bL: -70, head: 10 }, 0.25, 'o');
K(10.8, Object.assign({}, STAND), 0.3);
// S3 ten years: he rises on the tower, arms up; "luck": a shrug; then hops down for the pan
K(13.4, { lift: 200 }, 1.2, 'io');
K(13.6, { aU: 155, aL: 0, bU: -155, bL: 0, glow: 1.4, gold: 1, beam: 1.3 }, 0.25, 'o');
K(14.6, { aU: 12, aL: 14, bU: -12, bL: 14 }, 0.3);
K(15.05, { aU: 45, aL: 70, bU: -45, bL: -70, head: 8 }, 0.2, 'o');
K(15.6, Object.assign({}, STAND, { glow: 0.9, gold: 0, beam: 0.8 }), 0.35, 'in');
// S4 wins (head down) vs attempts (hands on hips, proud)
K(16.9, { head: 12 }, 0.25);
K(18.3, { aU: 40, aL: -95, bU: -40, bL: 95, head: -6, glow: 1.3 }, 0.3);
K(19.1, Object.assign({}, STAND, { glow: 0.9 }), 0.3);
// S5 school: dims and bows; life: chest up, fist up on "faster"
K(20.1, { head: 16, dim: 0.65, red: 0.5 }, 0.3);
K(21.6, { head: -6, dim: 1, red: 0, glow: 1.3 }, 0.3);
K(22.7, { aU: 155, aL: 0, gold: 1, glow: 1.5 }, 0.2, 'o');
K(23.45, Object.assign({}, REST), 0.3);
// S6 watches the kid fall (flinch), then nods it off
K(24.7, { lean: 4, head: 6 }, 0.3);
K(26.0, { lean: -6, head: -10 }, 0.15, 'o');
K(26.7, { lean: 2, head: 0 }, 0.3);
K(28.65, { head: -10 }, 0.12); K(28.85, { head: 10 }, 0.15); K(29.05, { head: 0, lean: 0 }, 0.12);
// S7 them: stopped (he looks at them); him: keeps walking, gold
K(30.9, { head: 10 }, 0.3);
K(32.2, { head: -4, glow: 1.3, gold: 1, beam: 1.2 }, 0.3);
// S8 back to exactly the frame-0 pose
K(34.9, Object.assign({}, REST), 0.5);

"""
walks = "".join(f"WALK({t - P - 0.05:.2f}, {t + P + 0.05:.2f}, 540, 540, 'walk');\n" for t in PANS)
walks += "WALK(32.3, 34.15, 540, 540, 'walk');\n"   # kept going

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
    <title>The guy who failed the most</title>
    <script src="assets/gsap.min.js"></script>
    <style>
      html, body {{ margin: 0; background: #060607; }}
      #root {{ position: relative; width: {W}px; height: {H}px; overflow: hidden; background: #060607; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="{W}" data-height="{H}">
{chr(10).join(hosts)}
      <audio id="vo" class="clip" src="assets/vo.mp3" data-start="0" data-duration="36.0" data-track-index="4" data-volume="1"></audio>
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
