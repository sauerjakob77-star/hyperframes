# Cartoon shorts (2D characters in a 3D world)

Vertical history shorts, rendered with three.js inside Remotion. The kit in `studio/src/videos/bridge` comes from the
MIT licensed skill `mromidev/claude-animated-shorts` (licence in that folder).

- `lake-peigneur/`: script, facts, voice, sound mix
- `studio/src/videos/lake/`: `shots.ts` (cameras, staging, timing), `sets.ts`, `models.ts`, `water.ts`, `world.ts`

```bash
cd cartoon-shorts/studio && npm install --no-package-lock
node scripts/stills.mjs LakeShort out/stills 0.1,14.2,45.6      # stills at these seconds
node scripts/render.mjs LakeShort out/frames 4                  # resumable, one browser per core
node scripts/stills.mjs LakeCover out/cover 43.4 1               # cover, title without captions
python3 ../lake-peigneur/sound/mix.py <recordings> out/sfx.wav  # sound, see sound/SOURCES.md
ffmpeg -framerate 30 -i out/frames/f%05d.jpeg -i out/sfx.wav -c:v libx264 -crf 16 -pix_fmt yuv420p -c:a aac -b:a 256k -shortest out/lake.mp4
```

Two files are too large for plain git and must be put in place first:

- `lake-peigneur/voice/voice.mp3`: the ElevenLabs export of `lake-peigneur/vo_script.txt`
- `studio/public/fonts/Inter-ExtraBold.otf`: static Extra Bold from the Inter release on github.com/rsms/inter (SIL Open Font License)
