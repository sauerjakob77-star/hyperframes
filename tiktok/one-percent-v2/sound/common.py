SRC = "/home/user/hyperframes/tiktok/dollar-second/compositions/visuals.html"
_src = open(SRC).read()
HEAD = _src[:_src.index('  <div id="root"')]
JS_PRE = '''  <script>
    (function () {
      const TIMING = /*TIMING*/{}/*END*/;
      const L = Object.fromEntries(TIMING.lines.map((l) => [l.id, l]));
      function W(id, prefix, n) {
        const ws = L[id].words.filter((x) => x.w.toLowerCase().startsWith(prefix.toLowerCase()));
        const w = ws[n || 0];
        return w ? w.s : L[id].start;
      }
      const S = (id) => L[id].start;
      const tl = gsap.timeline({ paused: true });
      function beat(id, t0, t1) {
        tl.fromTo("#" + id, { opacity: 0, y: 40, scale: 0.97 }, { opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "power3.out" }, Math.max(0, t0));
        if (t1 !== null) tl.to("#" + id, { opacity: 0, y: -30, duration: 0.22, ease: "power2.in" }, t1 - 0.22);
      }
      const pop = (sel, t) => tl.fromTo(sel, { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2)" }, t);
      const fade = (sel, t) => tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: 0.3 }, t);
'''
JS_POST = '''
      window.__timelines["visuals"] = tl;
    })();
  </script>
</template>
'''
FOLLOW_HTML = '''
    <!-- end card: a follow button that the presenter presses (no voice) -->
    <div id="v-follow" style="position: absolute; left: 680px; top: 1232px; width: 360px; height: 110px; opacity: 0">
      <div id="v-fol-a" style="position: absolute; inset: 0; background: #fe2c55; color: #fff; font-family: Inter, sans-serif; font-weight: 800; font-size: 60px; line-height: 110px; text-align: center; border-radius: 24px; box-shadow: 0 10px 30px rgba(254, 44, 85, 0.45)">+ Follow</div>
      <div id="v-fol-b" style="position: absolute; inset: 0; background: #3a3d46; color: #fff; font-family: Inter, sans-serif; font-weight: 800; font-size: 50px; line-height: 110px; text-align: center; border-radius: 24px; opacity: 0">Following ✓</div>
      <div id="v-fol-ring" style="position: absolute; left: 0; top: 0; width: 360px; height: 110px; border-radius: 30px; border: 6px solid #fe2c55; opacity: 0"></div>
    </div>'''
FOLLOW_JS = '''      // end card in the silent tail: the button pops in, the presenter presses it
      const PRESS = TIMING.duration - 0.6; // 0.2 s after the last word (the voice file ends ~0.8 s after the speech)
      tl.fromTo("#v-follow", { opacity: 0, y: 30, scale: 0.8 }, { opacity: 1, y: 0, scale: 1, duration: 0.35, ease: "back.out(2.2)" }, PRESS - 0.75);
      tl.to("#v-follow", { scale: 0.88, duration: 0.07, ease: "power2.in" }, PRESS - 0.07);
      tl.set("#v-fol-b", { opacity: 1 }, PRESS);
      tl.set("#v-fol-a", { opacity: 0 }, PRESS);
      tl.to("#v-follow", { scale: 1, duration: 0.35, ease: "back.out(3)" }, PRESS);
      tl.fromTo("#v-fol-ring", { opacity: 0.9, scale: 1 }, { opacity: 0, scale: 1.35, duration: 0.5, ease: "power2.out" }, PRESS);
'''
def write(project, body, beats, js):
    root = ('  <div id="root" data-composition-id="visuals" data-width="1080" data-height="1920" data-layout-allow-overlap data-layout-allow-overflow>\n'
            + body + FOLLOW_HTML + '\n  </div>\n\n')
    js = js + FOLLOW_JS
    init = "      " + ", ".join(f'"{b}"' for b in beats)
    init = f'      [{", ".join(chr(34)+b+chr(34) for b in beats)}].forEach((b) => tl.set("#" + b, {{ opacity: 0 }}, 0));\n'
    open(f"/home/user/hyperframes/tiktok/{project}/compositions/visuals.html", "w").write(HEAD + root + JS_PRE + init + js + JS_POST)
