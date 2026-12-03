Sound added after the render (no re-render):
earshot make --spec spec.json -o <sfx dir>
python3 mix.py <sfx dir> <mixkit track.mp3> <track LUFS over 27.8 s> mix.wav
then gain mix.wav to -13.3 LUFS, alimiter 0.89, and mux onto the render with -c:v copy.
Music: Mixkit Stock Music Free License, https://assets.mixkit.co/music/<id>/<id>.mp3
