"""Build a Glow Money episode: python3 ../tools/build.py  (run in the episode folder).

Joins tools/glow.js (the look), the QUICK WHY logo, sound/timing.json and sound/scenes.js into
compositions/visuals.html, and writes index.html with the episode length and the audio mix.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import HEAD, JS_PRE, JS_POST
EP = os.getcwd()
LOGO = open(os.path.join(HERE, "..", "..", "dark-stickman", "brand", "logo.js")).read()
TIM = json.load(open(os.path.join(EP, "sound", "timing.json")))
DUR = math.ceil(TIM["duration"] * 10) / 10
meta = json.load(open(os.path.join(EP, "meta.json")))
body = '''
    <div id="v-bg" class="beat" style="background: #000"></div>
    <canvas id="v-c" width="1080" height="1920" style="position: absolute; left: 0; top: 0; width: 1080px; height: 1920px"></canvas>
    <div id="v-ov" class="beat"></div>
    <div style="position: absolute; left: 0; top: 0; opacity: 0; font-family: Inter, sans-serif; font-weight: 800">$0</div>
    <div style="position: absolute; left: 0; top: 0; opacity: 0; font-family: Inter, sans-serif; font-weight: 600">$0</div>
'''
js = ('      tl.set(["#v-bg", "#v-ov"], { opacity: 1 }, 0);\n'
      + "      const DUR = %s;\n      const TIM = %s;\n" % (DUR, json.dumps(TIM["lines"]))
      + open(os.path.join(HERE, "glow.js")).read() + "\n" + open(os.path.join(EP, "sound", "scenes.js")).read() + '''
      const renderAt = (t) => {
        g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.shadowBlur = 0;
        background(t);
        scene(t);
        drawLogo(g, 1, MID, 1000, 0.7, 0.5); // QUICK WHY watermark, centred
        vignette();
      };
      tl.to({}, { duration: DUR }, 0);
      window.addEventListener("hf-seek", (e) => renderAt(e.detail.time));
      tl.eventCallback("onUpdate", () => renderAt(tl.time()));
      if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => renderAt(tl.time()));
      renderAt(0);
''')
pre = "  <script>\n    (function () {\n      const tl = gsap.timeline({ paused: true });\n"
root = ('  <div id="root" data-composition-id="visuals" data-width="1080" data-height="1920" data-layout-allow-overlap data-layout-allow-overflow>\n' + body + '\n  </div>\n\n')
init = '      ["v-bg", "v-ov"].forEach((b) => tl.set("#" + b, { opacity: 0 }, 0));\n'
os.makedirs(os.path.join(EP, "compositions"), exist_ok=True)
open(os.path.join(EP, "compositions", "visuals.html"), "w").write(HEAD + root + pre + init + LOGO + js + JS_POST)
idx = '''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <title>%s</title>
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { width: 1080px; height: 1920px; overflow: hidden; background: #000; }
      #root { position: relative; width: 100%%; height: 100%%; background: #000; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="%s" data-width="1080" data-height="1920">
      <div id="visuals" data-composition-id="visuals" data-composition-src="compositions/visuals.html" data-start="0" data-duration="%s" data-track-index="0" data-track-kind="graphics" data-width="1080" data-height="1920"></div>
      <audio id="mix" src="assets/sfx/mix.wav" data-start="0" data-duration="%s" data-track-index="3" data-volume="1"></audio>
    </div>
    <script>
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
''' % (meta["name"], DUR, DUR, DUR)
open(os.path.join(EP, "index.html"), "w").write(idx)
print("built", meta["name"], DUR, "s")
