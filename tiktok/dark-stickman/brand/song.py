"""Dark Stickman brand song: 24 s, 90 bpm (one bar = 2.667 s, one comparison = 3 bars), A minor, loops.
Felt-piano hook melody over an arpeggio (8ths, then 16ths) and a pulsing octave bass, Am | F | G per comparison, so every hard cut lands on the tonic; soft half-time beat
that builds over the three comparisons. Notes and drums are earshot renders (felt_piano, kick/soft,
hat/closed, clap/hands, kick/deep). The hook melody is a real violin (tonejs-instruments violin samples, npm tonejs-instrument-violin-mp3),
pitch-shifted from the nearest sampled note. usage: python3 song.py <notes dir> <out.wav> <violin dir>"""
import sys, os, subprocess
import numpy as np, soundfile as sf
SR = 48000; DUR = 24.0; N = int(DUR * SR); BPM = 90; BEAT = 60 / BPM; BAR = 4 * BEAT
ND, out = sys.argv[1:3]; VD = sys.argv[3] if len(sys.argv) > 3 else None
def dec(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
C = {}
def get(n):
    if n not in C:
        if n == "p_A2": x = get("p_A3"); C[n] = np.stack([np.interp(np.arange(0, len(x), 0.5), np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
        else: C[n] = dec(os.path.join(ND, n + ".wav"))
    return C[n]
mix = np.zeros((N + SR * 5, 2))
def put(n, t, db, length=None, pan=0.0):
    x = get(n)
    if length: k = int(length * SR); x = x[:k].copy(); f = min(len(x), int(0.08 * SR)); x[len(x) - f:] *= np.linspace(1, 0, f)[:, None]
    i = int(round(t * SR)); g = 10 ** (db / 20) * np.array([min(1, 1 - pan), min(1, 1 + pan)])
    mix[i:i + len(x)] += x * g
MIDI = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
def midi(n): return 12 * (int(n[-1]) + 1) + MIDI[n[0]]
VS = ["G3", "A3", "C4", "E4", "G4", "A4", "C5", "E5", "G5", "A5", "C6", "E6", "G6"]
def vio(n):
    key = "v_" + n
    if key not in C:
        src = min(VS, key=lambda v: (abs(midi(v) - midi(n)), midi(v) < midi(n)))
        x = dec(os.path.join(VD, src + ".mp3")); r = 2 ** ((midi(n) - midi(src)) / 12)
        C[key] = np.stack([np.interp(np.arange(0, len(x) - 1, r), np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
    return C[key]
def putv(n, t, db, length, pan=0.0):
    x = vio(n)[: int(length * SR)].copy(); f = min(len(x), int(0.18 * SR)); x[len(x) - f:] *= np.linspace(1, 0, f)[:, None]
    i = max(0, int(round(t * SR))); mix[i:i + len(x)] += x * 10 ** (db / 20) * np.array([min(1, 1 - pan), min(1, 1 + pan)])
ARP = {"Am": ["A3", "E4", "A4", "C5", "E5", "C5", "A4", "E4"], "F": ["F3", "C4", "F4", "A4", "C5", "A4", "F4", "C4"], "G": ["G3", "D4", "G4", "B4", "D5", "B4", "G4", "D4"]}
BASS = {"Am": ("A2", "A3"), "F": ("F2", "F3"), "G": ("G2", "G3")}
# the hook melody, one 3-bar phrase per comparison: (beat, note, length in beats)
MEL = [[(0, "E5", 1.5), (1.5, "A5", 0.5), (2, "G5", 1), (3, "E5", 1)],
       [(0, "F5", 1.5), (1.5, "E5", 0.5), (2, "C5", 1), (3, "A4", 1)],
       [(0, "D5", 1.5), (1.5, "G5", 0.5), (2, "B4", 1), (3, "G4", 0.25), (3.25, "A4", 0.25), (3.5, "B4", 0.25), (3.75, "D5", 0.25)]]
VG = 1
for seg in range(3):
    for b, ch in enumerate(["Am", "F", "G"]):
        t0 = seg * 8.0 + b * BAR
        lo, hi = BASS[ch]
        put("p_" + lo, t0, -6, length=BAR + 0.3)
        if seg >= 1:  # pulsing octave bass on the 8ths
            for k in range(8): put("p_" + (hi if k % 2 else lo), t0 + k * BEAT / 2, -12 if k % 2 else -10, length=0.32)
        sub = 2 if seg >= 1 else 1  # 8ths in the first comparison, 16ths after
        notes = ARP[ch] * sub
        for k, n in enumerate(notes):
            acc = 2.5 if k % (2 * sub) == 0 else 0
            put("p_" + n, t0 + k * BEAT / (2 * sub), -14 + acc, length=1.0 if sub == 2 else 1.6, pan=0.3 * np.sin(k * 0.8))
        for (bt, n, ln) in MEL[b]:
            putv(n, t0 + bt * BEAT - 0.03, VG, length=ln * BEAT + 0.3, pan=-0.1)
            if seg == 2 and n[-1] != "4": putv(n[:-1] + "4", t0 + bt * BEAT - 0.03, VG - 6, length=ln * BEAT + 0.3, pan=0.15)
        for q in range(4):  # beat: half-time kick/clap, hats build up
            tq = t0 + q * BEAT
            if q == 0 or (q == 2 and seg >= 1 and b == 1) or (q == 1.5): put("kick", tq, -5 + (2 if seg == 2 else 0))
            if seg >= 1 and q == 3 and b == 2: put("kick", tq + BEAT / 2, -7)
            if seg == 2 and q == 0: put("kickdeep", tq, -15)
            if q == 2: put("clap", tq, -8 if seg >= 1 else -12)
            for h in range(2 if seg == 0 else 4):
                put("hat", tq + h * BEAT / (2 if seg == 0 else 4), (-22 if h % 2 else -18) - (3 if seg == 0 else 0), length=0.12, pan=0.3)
# a little air on top: a sustained A minor pad, very quiet
t = np.arange(N) / SR; pad = np.zeros(N)
for f in (220.0, 261.63, 329.63):
    pad += np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.2 * t)) / 3
mix[:N] += np.stack([pad, pad], 1) * 0.02
# wrap the tail back to the start so the 24 s loop is seamless
tail = mix[N:]; mix = mix[:N]; mix[:len(tail)] += tail
mix /= np.abs(mix).max() / 0.5
sf.write(out, mix.astype(np.float32), SR)
print("ok")
