# Free ricksclips-style pipeline (no Higgsfield)

Same workflow as the `ricksclips-short-style` skill, with every paid generation step replaced by a free, local one.
The bundled three.js stage (`stage/`) is unchanged except that `render.mjs` uses the preinstalled Chromium
and `shortkit.py` feeds Whisper decoded audio.

| Skill step (Higgsfield)                 | Free replacement here                                                                                                                                 |
| --------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------- |
| Character + emotion sheet (Nano Banana) | `tools/character.py` draws each puppet in code, straight into layers, with 6 faces and `rig.json`                                                     |
| Slice + rig (`puppet.py slice/faces`)   | not needed: layers and pivots come out of the drawing; `puppet.py preview` still checks them                                                          |
| Hand-painted textures                   | `tools/paint.py` (cobble, plaster, shingles, planks; all tile seamlessly)                                                                             |
| Background painting                     | `tools/paint.py` (`bg/strasbourg.jpg`, `bg/hanoi.jpg`, `bg/kentucky.jpg`, `bg/outback.jpg`, `bg/sanjuan.jpg`, `bg/colorado.jpg`)                      |
| Image-to-3D hero props                  | `tools/models.py` builds low-poly GLBs with trimesh (stage, chapel, cathedral, vat, sewer, desk, pen, palm, barn, kettle, microscope, fence, chateau) |
| Voice                                   | Kokoro TTS (`tools/tts.py`, voice `am_michael`, speed 1.25 + atempo 1.12, about 4 words/s)                                                            |
| Music                                   | `tools/pizzicato.py` synthesizes a plucked pizzicato bed (Karplus-Strong)                                                                             |
| Word timing                             | faster-whisper `small.en` via `shortkit.py words`                                                                                                     |

## Setup

```bash
pip install numpy pillow scipy opencv-python-headless kokoro-onnx faster-whisper trimesh
cd stage && npm install
# Kokoro model files (into tools/):
#   https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
#   https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
```

## A new video

```bash
python3 tools/character.py library/puppets     # once (edit CHARS for a new cast)
python3 tools/paint.py library                 # once
python3 tools/models.py library                # once (add props as needed)
P=dancing-plague
python3 tools/tts.py $P/audio/tts_text.txt $P/audio/voice_raw.wav am_michael 1.25
ffmpeg -i $P/audio/voice_raw.wav -af "atempo=1.12,loudnorm=I=-15:TP=-1.5:LRA=7" -ar 44100 $P/audio/voice.mp3
SHORTKIT_WHISPER_MODEL=small.en python3 stage/shortkit.py words $P/audio/voice.mp3 $P/audio/script.txt -o $P/audio/words.json
python3 tools/pizzicato.py $P/audio/music.wav 42.5 21.0 28.3 40.75   # length, quiet section, stop time
python3 $P/build.py                                                  # writes short.json
cd stage && node render.mjs ../$P/short.json ../$P/out.mp4 --stills && node render.mjs ../$P/short.json ../$P/out.mp4
```

Then the loop end card, cover and texts:

```bash
python3 tools/endcard.py $P $P/endcard.json     # -> $P/final.mp4 + $P/cover.jpg
# $P/youtube.md: title + description (English, "Subscribe", #shorts)
```

The project folder links `puppets/ textures/ models/ bg/` to `library/`.

## Per-video checklist (same every time)

1. Topic: a true story with a paradox; fact-check every date, name and number, leave out disputed figures.
2. Script: write the hook first, per [HOOKS.md](HOOKS.md): 10 candidates, scored, top 3 shown. Line 1 is at most 11 words and 2.5 s, with no year in front. Then escalation, "You see...", and the twist in the last line. About 4 words/s; spell numbers out in `tts_text.txt`. After the voice, run `python3 tools/hookcheck.py $P`.
3. Voice (Kokoro `am_michael`), word timings, pizzicato bed: quiet from "You see", stops on the punch line.
4. `build.py` (copy the newest one): one shot per phrase, day -> deep-blue night on "You see", dissolve on every location change.
5. `--stills` until the check is clean and the sheet looks right, then the full render.
6. End card: a spoken question that the first line answers; the title words appear as they are spoken.
7. `youtube.md`, then commit (mp3/mp4 stay out of git: the repo rejects files over 500 KB).

## Pitfalls

- A `house` roof is a pyramid as wide as the house: keep houses about 8 wide or less, or the roof swallows the camera (`CAMERA_INSIDE_PROP`).
- trimesh cylinders run along z: stand them up (`UP` in `tools/models.py`).
- Locations far from the origin need `"ground": {"size": 600}`.
- Every puppet needs a `head` layer; cutouts get an invisible one.
