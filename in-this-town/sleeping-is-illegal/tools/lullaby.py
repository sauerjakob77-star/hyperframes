"""Synthesize the music-box lullaby (Brahms, 1868, public domain) used as a story cue."""
import sys, os, wave, numpy as np
SR = 44100
N = dict(G3=55, C4=60, D4=62, E4=64, F4=65, G4=67, A4=69, B4=71, C5=72, D5=74, E5=76, F5=77, G5=79)
MEL = [('E4', .5), ('E4', .5), ('G4', 1.5), ('E4', .5), ('E4', .5), ('G4', 1.5), ('E4', .5), ('G4', .5), ('C5', 1), ('B4', 1), ('A4', 1), ('A4', 1), ('G4', 1)]
BASS = {1: 'C4', 3.5: 'C4', 6.5: 'E4', 8.5: 'F4', 10.5: 'E4'}
def note(m, dur, g):
    f = 440 * 2 ** ((m + 12 - 69) / 12); t = np.arange(int(dur * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d) for r, a, d in [(1, 1, 2.2), (2, .35, 3.5), (3.01, .18, 6), (5.4, .08, 14)])
    return g * x * np.minimum(1, t / .003)
def render(path, notes, beat, slow=0):
    out = np.zeros(int(SR * 30)); t = b = 0
    for n, d in MEL[:notes]:
        x = note(N[n], 2.2, .5); i = int(t * SR); out[i:i + len(x)] += x
        if b in BASS: y = note(N[BASS[b]] - 12, 2.2, .22); out[i:i + len(y)] += y
        t += d * beat * (1 + slow * b / 12); b += d
    out = out[:int((t + 1.4) * SR)]; f = int(.8 * SR); out[-f:] *= np.linspace(1, 0, f); out *= .6 / np.abs(out).max()
    with wave.open(path, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
    print(os.path.basename(path), round(len(out) / SR, 2), 's')
d = sys.argv[1]
render(d + '/lullaby.wav', 6, .42)
render(d + '/lullabylong.wav', 13, .62, .25)
render(d + '/lullabyend.wav', 13, .24)
