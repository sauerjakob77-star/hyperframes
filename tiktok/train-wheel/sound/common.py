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
    <!-- end card: follow prompt in the silent tail after the voice -->
    <div id="v-follow" style="position: absolute; left: 0; right: 0; top: 1010px; text-align: center; opacity: 0">
      <span style="display: inline-block; background: #fe2c55; color: #fff; font-family: Inter, sans-serif; font-weight: 800; font-size: 64px; padding: 20px 70px; border-radius: 22px">+ Follow</span>
    </div>'''
FOLLOW_JS = '''      // end card in the silent tail
      tl.fromTo("#v-follow", { opacity: 0, y: 30, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.4, ease: "back.out(2)" }, TIMING.duration + 0.05);
'''
def write(project, body, beats, js):
    root = ('  <div id="root" data-composition-id="visuals" data-width="1080" data-height="1920" data-layout-allow-overlap data-layout-allow-overflow>\n'
            + body + FOLLOW_HTML + '\n  </div>\n\n')
    js = js + FOLLOW_JS
    init = "      " + ", ".join(f'"{b}"' for b in beats)
    init = f'      [{", ".join(chr(34)+b+chr(34) for b in beats)}].forEach((b) => tl.set("#" + b, {{ opacity: 0 }}, 0));\n'
    open(f"/home/user/hyperframes/tiktok/{project}/compositions/visuals.html", "w").write(HEAD + root + JS_PRE + init + js + JS_POST)
