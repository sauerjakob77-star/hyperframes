"""Generate the timed compositions from sound/timing.json.

Run from the project folder after make_voice.py:  python3 sound/build.py
Writes compositions/host.html (presenter, mouth synced to the voice),
compositions/captions.html (word-by-word captions) and injects the timing
table into compositions/visuals.html (between the TIMING markers).
"""

import html
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
T = json.load(open(os.path.join(HERE, "timing.json")))

# words that get the thin highlight box
KEY = {"same", "speed", "shape", "2.0", "weird", "gen", "lane", "lanes", "twenty", "forty", "eighty", "speed", "slowest", "power", "watts", "e-marker", "gigabits", "seriously", "renamed", "usb-c", "test", "chip", "two"}
KEY_EXACT = {"ten", "seconds", "minutes", "Fourteen"}


def lines_json():
    slim = {"duration": T["duration"], "lines": [{"id": l["id"], "start": l["start"], "end": l["end"], "words": l["words"]} for l in T["lines"]]}
    return json.dumps(slim, separators=(",", ":"))


def build_host():
    src = open(os.path.join(ROOT, "src", "host.template.html")).read()
    src = src.replace("__TIMING__", lines_json()).replace("__MOUTH__", json.dumps(T["mouth"], separators=(",", ":")))
    open(os.path.join(ROOT, "compositions", "host.html"), "w").write(src)


def chunks(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        end_punct = re.search(r"[.?!,]$", w["w"])
        if len(cur) >= 3 or end_punct:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def build_captions():
    groups = []
    all_chunks = []
    for ln in T["lines"]:
        for c in chunks(ln["words"]):
            all_chunks.append(c)
    divs, tweens = [], []
    for i, c in enumerate(all_chunks):
        start = c[0]["s"] - 0.04
        nxt = all_chunks[i + 1][0]["s"] - 0.04 if i + 1 < len(all_chunks) else c[-1]["e"] + 0.4
        end = min(nxt, c[-1]["e"] + 0.7)
        spans = []
        for j, w in enumerate(c):
            bare = re.sub(r"[^\w\-.]", "", w["w"]).strip(".").lower()
            is_key = bare in KEY or w["w"].strip(".,?!") in KEY_EXACT
            cls = "cw key" if is_key else "cw"
            sid = f"cw-{i}-{j}"
            spans.append(f'<span id="{sid}" class="{cls}">{html.escape(w["w"])}</span>')
            tweens.append(f'tl.to("#{sid}", {{ color: "#ffffff", fontWeight: 800, duration: 0.08, ease: "none" }}, {max(0, w["s"] - 0.02):.3f});')
            if is_key:
                tweens.append(f'tl.fromTo("#{sid}", {{ "--box": 0 }}, {{ "--box": 1, duration: 0.18, ease: "power2.out" }}, {max(0, w["s"] - 0.02):.3f});')
        cid = f"cap-{i}"
        divs.append(f'    <div id="{cid}" class="clip cap" data-start="{start:.3f}" data-duration="{max(0.1, end - start):.3f}" data-track-index="1">{" ".join(spans)}</div>')
        tweens.append(f'tl.fromTo("#{cid}", {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: 0.14, ease: "power2.out" }}, {start:.3f});')
    html_out = f"""<template>
  <style>
    #root {{
      position: absolute;
      inset: 0;
      pointer-events: none;
      font-family: "Inter", sans-serif;
    }}
    .cap {{
      position: absolute;
      left: 120px;
      right: 120px;
      top: 330px;
      text-align: center;
      font-size: 60px;
      line-height: 1.15;
      letter-spacing: -0.01em;
    }}
    .cw {{
      color: #7a7a7a;
      font-weight: 500;
      position: relative;
      display: inline-block;
      --box: 0;
    }}
    .cw.key::after {{
      content: "";
      position: absolute;
      left: -8px;
      right: -8px;
      top: 2px;
      bottom: -2px;
      border: 3px solid #3aa0ff;
      border-radius: 10px;
      opacity: var(--box);
      transform: scale(calc(0.85 + 0.15 * var(--box)));
    }}
  </style>
  <div id="root" data-composition-id="captions" data-width="1080" data-height="1920" data-layout-allow-overlap>
{chr(10).join(divs)}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    {chr(10) + "    ".join([""] + tweens)}
    window.__timelines["captions"] = tl;
  </script>
</template>
"""
    open(os.path.join(ROOT, "compositions", "captions.html"), "w").write(html_out)


def inject_visuals():
    p = os.path.join(ROOT, "compositions", "visuals.html")
    if not os.path.exists(p):
        return
    s = open(p).read()
    s = re.sub(r"/\*TIMING\*/.*?/\*END\*/", "/*TIMING*/" + lines_json() + "/*END*/", s, flags=re.S)
    open(p, "w").write(s)


if __name__ == "__main__":
    build_host()
    build_captions()
    inject_visuals()
    print("built; duration", T["duration"])
