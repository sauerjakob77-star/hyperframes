Sound added after the render (no re-render):
earshot make --spec spec.json -o <sfx dir>
python3 mix.py <sfx dir> <mixkit track.mp3> <track LUFS over 26.3 s> mix.wav
then gain mix.wav to -13.3 LUFS, alimiter 0.89, and mux onto the render with -c:v copy.
Music: Mixkit Stock Music Free License, https://assets.mixkit.co/music/<id>/<id>.mp3

v2 without "Let's build one." (frames 159-193 cut out, no re-render):
python3 mix.py <sfx dir> <track.mp3> 200 stem.wav (music gain ~0: voice + SFX only)
python3 cut.py stem.wav <track.mp3> <track LUFS> mix_cut.wav
ffmpeg -i renders/heat-shield_v1.mp4 -i mix_cut.wav -filter_complex "[0:v]select='not(between(n\,159\,193))',setpts=N/30/TB[v];[1:a]volume=<gain to -13.3 LUFS>dB,alimiter=limit=0.89:level=false[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 16 ...
