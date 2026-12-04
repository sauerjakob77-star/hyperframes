Sound added after the render (no re-render):
earshot make --spec spec.json -o <sfx dir>
python3 mix.py <sfx dir> <mixkit track.mp3> <track LUFS over 25.6 s> mix.wav
then gain mix.wav to -13.3 LUFS, alimiter 0.89, and mux onto the render with -c:v copy.
Cues are placed by their attack (hit()) on the word times in sound/timing.json (re-timed by sound/fix_timing.py).
Music: Mixkit Stock Music Free License, https://assets.mixkit.co/music/480/480.mp3
