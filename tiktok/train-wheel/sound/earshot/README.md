Sound effects added after the render (no re-render):
earshot make --spec spec.json -o out; earshot make --recipe squeal.json -o out/squeal.wav;
earshot make --recipe squeal.json --seed 3 -o out/squeal2.wav; earshot make --recipe fall.json -o out/fall_low.wav
python3 mix.py sfx_track.wav
ffmpeg -i ../../renders/train-wheel_v1.mp4 -i sfx_track.wav -filter_complex "[0:a]aresample=48000[a0];[1:a]volume=3dB[s];[a0][s]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.89:level=false[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k ../../renders/train-wheel_v1_sfx.mp4

Music versions (Mixkit Stock Music Free License): 173 "Better Times are Coming", 480 "Curiosity", 175 "Digital Clouds",
from https://assets.mixkit.co/music/<id>/<id>.mp3. Mixed ~15 LU under the voice, lifted after the last word:
python3 mixmusic.py <track.mp3> <track LUFS over 35.1 s> mix.wav, then gain to -13.3 LUFS and mux (alimiter 0.89).
