---
name: you-invent-it
description: Make the next episode of the "You just invented X" TikTok series - a ~30 s English 3D (Three.js in HyperFrames) explainer, 1080x1920, where the viewer re-invents an everyday machine step by step (problem, naive fix, flaw, better fix, reveal). Use whenever the user asks for a new invention / "how does X work" video in this series, a new topic for it, or changes to one of its episodes (tiktok/pin-lock, ballpoint, elevator, airbag, train-wheel, heat-shield).
---

# You just invented X

The series format, the pipeline and the mistakes that cost re-renders. Renders take 30-60 min (software GL), so every
error has to be caught on stills before the render. The user speaks German: talk to them in German; the video is English.

## The episode

- **Story, 5-6 lines, ~25 s of voice (the user found 33 s too long; 24-27 s is the target; shorten lines, not the speed):**
  - l01 hook: a question or a surprising fact, gripping from frame 0 (no pause, no intro).
  - l02 "<naive build>. <first flaw>." (no "Let's build one." intro: the user wants the explaining to start at once)
  - l03 "So <fix 1>. But <flaw 2>."
  - l04 "So <fix 2>. But <flaw 3>." (or the fix that works)
  - l05 "So <the real trick>. <how it works in one sentence>."
  - last line "You just invented the <X>." and nothing more. The follow ask is silent: in the ~2.7 s tail the red
    "+ Follow" button pops in next to the presenter, he presses it ("Following ✓", click sound) and winks
    (tiktok/heat-shield: FOLLOW_HTML/FOLLOW_JS in sound/common.py, the reach/press poses and WINK in
    src/host.template.html; PRESS = TIMING.duration - 0.6, data-duration = voice + 1.4 s). Never tease a "part 2".
- **Facts first.** Check each claim with 2+ sources before writing a line; drop what you cannot verify. Give the user
  the sources as links when you send the video.
- **More motion** (user feedback after the airbag episode): pick topics where things move (vehicles driving,
  wheels rolling, things falling) and let the camera follow the moving object.
- **Fixed elements:** Kokoro voice `am_michael`, speed 1.08, gap 0.16, voice starts at 0.05 s; music bed, no
  whoosh at the start; the presenter (teal beanie, round glasses, yellow bolt hoodie) only at the end; the red
  "+ Follow" button that the presenter presses; title card "THE / <X>" at 600 px, a small fact line at 815 px, "a new one every day 📅" at 885 px.

## Pipeline (copy the newest episode, e.g. tiktok/train-wheel)

1. Copy the project without renders/voice: `.gitignore AGENTS.md CLAUDE.md compositions hyperframes.json index.html
meta.json package.json sound src` and `assets/three-0.159.0.min.js`; set the id in meta.json. Avoid `rm -rf` on
   folders (a safety check blocks it): copy what you need instead.
2. `sound/script.json`: lines, `keys` (highlighted caption words, with their punctuation: "fine.", "turn?"), `poses`
   (`["l06","You","point"]`, `["l06","Follow","thumbs"]`).
3. Run the project's voice script, make_voice.py in its sound folder, with python3 (cached per line: delete `assets/voice/lXX.wav` and `vo*.wav` of changed lines first).
   Print every word time from `sound/timing.json` and plan all beats on them.
   The word times are proportional guesses and can be 0.5 s off (numbers read out are long): find the pauses in
   `assets/voice/vo.wav` by energy and re-time the words inside each pause-bounded segment (tiktok/bullet-vest
   `sound/fix_timing.py`), then plan the beats.
4. Duration = voice total + 1.4 s, rounded up to 0.1 (the silent follow press ends ~1.35 s after the voice file): replace all 6 `data-duration` values in index.html (sed), then
   run the project's make_sfx.py (sound folder) with the duration for the music bed.
5. Write the scene generator `sound/visuals_gen.py` (uses `sound/common.py`: `write(project, body, beats, js)`; in the
   JS `W(id, prefix, n)` = start of a word, `S(id)` = start of a line, `pop`, `fade`). Run it, then
   run the project's build.py in its sound folder (injects TIMING, writes captions and host).
6. `plugin-cli.mjs lint`, then `snapshot --at ...` at every beat, cut and camera move, read every contact sheet,
   fix, repeat. Then render in the background:
   the plugin-cli.mjs launcher of the hyperframes skill, with: render --quality delivery --fps 30 --workers 4 -o renders/ID_v1.mp4 --quiet
   (`run_in_background`, timeout 7200000).
7. Check the render: ffprobe duration, `ebur128` loudness (~ -13 LUFS like the others), a tile of frames.
8. Sound effects go in after the render (no re-render needed): make them with earshot, place them with a small numpy
   mixer, then mux: `ffmpeg -i video.mp4 -i mix.wav -map 0:v -map 1:a -c:v copy -c:a aac`. Music can be swapped the
   same way.
9. Commit `git add tiktok/<id> && git add -f tiktok/<id>/compositions` (renders, voice and sfx are gitignored), push,
   send the MP4 with SendUserFile. No download folders unless the user asks.

## The Three.js scene

- One deterministic `renderAt(t)` driven by `hf-seek`, `tl.eventCallback("onUpdate")` and `renderAt(0)`; seeded
  `rnd()`; no `Date.now()` or `Math.random()`. Never name a JS variable `W` (it shadows the timing function).
- State as a pure function of t per phase (`st(t)`), so effects such as sparks can evaluate any earlier moment.
- Camera keyframes `[t, position, lookAt]`, eased; a hard cut = two keyframes at `L - 1e-4` and `L`. For a moving
  subject express them in the subject's local frame (x along its path, y up, z sideways) and follow it.
- Labels: project a 3D anchor to 2D (`LB = {id: [anchorFn, dx, dy]}`).
- Portrait FOV: with fov 45 the visible width is only ~0.47 x the distance. Keep the subject between y 450 and
  1400 px: captions sit at ~330-420 px, pills at 1460 px, the presenter covers y > ~1270 px at the end.
- Materials: PMREM softbox environment, ACES tone mapping, MeshStandard; `toneMapped: false` for glows and highlights.

## Mistakes that cost renders (check each on the stills)

- Camera too close: subject cut at the frame edge, or a wheel / head filling the screen. Pull back.
- A camera move between two keyframes passes through the object: add a keyframe in between that arcs around it.
- A label or its line crossing the caption line (y 330-420) or another label, or pointing off-screen: move dx/dy;
  short label texts are safer than long ones.
- A pill still on screen when the presenter appears (end pills before `S("l06") - 0.3`).
- The subject hidden behind the title card or the presenter at the end.
- Something passing through something else (a head into a seat, a rebound too large).
- Point-light glows flooding the floor: small distance and intensity.
- After every run of the scene generator (visuals_gen.py), run the project's build.py again: the generator writes an empty TIMING
  table, and without it the whole scene renders black.
- `src/host.template.html` shows the presenter at `W("l06", "You")`: if the episode has fewer lines, change the id to
  the last line, or the presenter stays on screen the whole film.
- Big hook card (3-5 words, e.g. "28,000 KM/H / WHY NO MELT?") from frame 0 to ~1.9 s, placed at y 450-750 under the
  caption line so both stay readable (see tiktok/heat-shield).
