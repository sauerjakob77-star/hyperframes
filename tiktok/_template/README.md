# Explainer template (fixed presenter + fixed voice)

Every new "Why is…?" / tech explainer starts as a copy of this folder, so the
presenter and the voice stay identical across the channel.

**Fixed — do not change per video**

- Presenter: `src/host.template.html` (teal beanie, round glasses, yellow bolt hoodie).
- Voice: Kokoro `am_michael`, speed `1.08`, loudness-normalised in `sound/make_voice.py`.
- Captions, layout and build pipeline: `sound/build.py`.

**Per video**

1. `cp -r tiktok/_template tiktok/<new-name>` and set the id/name in `meta.json`.
2. Write `sound/script.json`: `lines` (text, optional phonetic `say`), caption `keys`, presenter `poses` (`[lineId, word, pose, nth?]`; poses: present, point, count, shrug, think, stop, thumbs, facepalm, rest).
3. `python3 sound/make_voice.py` (needs `pip install kokoro-onnx soundfile`).
4. Write `compositions/visuals.html` (the example inside is the "Why 60 seconds" video; keep its helpers W/S/beat/pop).
5. `python3 sound/build.py`, set the root `data-duration` in `index.html` to the printed duration + 1.5 s, then check, snapshot and render.
