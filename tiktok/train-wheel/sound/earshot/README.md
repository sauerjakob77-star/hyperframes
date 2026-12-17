Sound effects added after the render (no re-render):
earshot make --spec spec.json -o out; earshot make --recipe squeal.json -o out/squeal.wav;
earshot make --recipe squeal.json --seed 3 -o out/squeal2.wav; earshot make --recipe fall.json -o out/fall_low.wav
python3 mix.py sfx_track.wav
ffmpeg -i ../../renders/train-wheel_v1.mp4 -i sfx_track.wav -filter_complex "[0:a]aresample=48000[a0];[1:a]volume=3dB[s];[a0][s]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89:level=false[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k ../../renders/train-wheel_v1_sfx.mp4

Music versions (Mixkit Stock Music Free License): 173 "Better Times are Coming", 480 "Curiosity", 175 "Digital Clouds",
from https://assets.mixkit.co/music/<id>/<id>.mp3. Mixed ~15 LU under the voice, lifted after the last word:
python3 mixmusic.py <track.mp3> <track LUFS over 35.1 s> mix.wav, then gain to -13.3 LUFS and mux (alimiter 0.89).

## Hook card (v3)

Big "NO STEERING / WHEEL?" card over seconds 0-1.5, burned onto a finished render without re-rendering the scene:

```bash
python3 sound/earshot/card.py   # writes card.png (run it from sound/earshot/)
ffmpeg -i renders/train-wheel_v2_music<id>.mp4 -loop 1 -t 1.7 -framerate 30 -i sound/earshot/card.png \
  -filter_complex "[1:v]format=rgba,fade=t=out:st=1.3:d=0.2:alpha=1[c];[0:v][c]overlay=0:0:eof_action=pass:format=auto,format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -preset medium -crf 16 -c:a copy -movflags +faststart renders/train-wheel_v3_hook_music<id>.mp4
```

## v4: quieter rolling at start and end

The rolling sounds at 0-3.2 s and 28.4-35.1 s are 8 dB lower (mix.py gains -20 / -23 / -23). The new SFX track was mixed
with music 480 (`mixmusic.py t_480.mp3 -13.6 mix.wav`, reading the new SFX track), gained to -13.3 LUFS with
alimiter 0.89, and muxed onto `train-wheel_v3_hook_music480.mp4` with `-c:v copy` to make `train-wheel_v4_hook_music480_quietroll.mp4`.
