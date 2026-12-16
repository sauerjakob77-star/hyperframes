#!/usr/bin/env python3
"""Builds assets/bed.wav for "The most boring guy" = music (Mixkit "Sci-Fi Score" by Arulo) + earshot SFX.

The music is ARRANGED like the reference videos rather than run as a flat bed:
- the hook sits on a muffled bed with sparse heartbeat hits; a short drop-out (stillness) before "RICHEST",
  then the full beat drops in on it;
- "same car / same watch / same routine": the music is low-passed (muffled, boring), a monotone clock ticks;
- "everyone else upgraded": the filter sweeps open;
- drop-outs right before the twists ("ten years later", the tree's payoff), each answered by a hit;
- "nobody noticed": near silence with a heartbeat (the quietest moment);
- the tree: a long crescendo with a cymbal swell into "TALLEST", the biggest hit, and the last third the loudest;
- the ending returns to the hook's muffled heartbeat, and a reverse swell peaks on the last frame, so the loop
  lands on frame 0's first heartbeat.
Usage: mix.py [music.mp3 offset out.wav]"""
import subprocess, sys, numpy as np
from pathlib import Path

HERE = Path(__file__).parent
A = HERE.parent / "assets"
SR, DUR, FRAME = 48000, 39.0, 1 / 30
MUSIC_SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else A / "music-src.mp3"
MUSIC_OFFSET = float(sys.argv[2]) if len(sys.argv) > 2 else 13.9
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else A / "bed.wav"
MUSIC_DB = -5.0      # music loudness relative to the voice (at arrangement gain 0)
DUCK_DB = 3.0        # extra dip while the voice is speaking
SFX_DB = -13.0
BEAT = 0.513         # the track's beat (117 bpm)

# arrangement: (time, gain dB, muffle 0..1). Linear between keys.
ARR = [
    (0.0, 0, 1.0), (2.7, 0, 1.0), (2.85, -40, 1.0), (3.18, -40, 1.0), (3.22, 1, 0.0),
    (4.4, 0, 0.0), (5.0, -2, 0.85), (9.3, -2, 0.85), (10.1, 0, 0.0),
    (13.7, 0, 0.0), (13.85, -40, 0.0), (14.22, -40, 0.0), (14.26, 0, 0.0),
    (18.4, 0, 0.0), (18.8, -15, 0.9), (21.45, -15, 0.9), (21.6, 0, 0.0),
    (24.9, 0, 0.0), (25.3, -12, 0.8), (26.0, -12, 0.8), (31.0, 1, 0.0), (31.08, -40, 0.0), (31.22, -40, 0.0), (31.26, 2, 0.0),
    (36.2, 1, 0.0), (36.6, -7, 1.0), (DUR, -7, 1.0),
]
HEARTS = [0.0, BEAT * 2, BEAT * 4, 18.9, 18.9 + BEAT * 2, 18.9 + BEAT * 4, DUR - BEAT * 4, DUR - BEAT * 2]

def load(path, mono=True, ss=0.0, t=None, af=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", str(path)] + (["-af", af] if af else []) + ["-ac", "1" if mono else "2", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).copy()
    return x if mono else x.reshape(-1, 2)

def lufs(x):
    st = x if x.ndim == 2 else np.repeat(x[:, None], 2, axis=1)
    out = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                         input=st.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(out.split("Summary:")[1].split("I:")[1].split("LUFS")[0])

def fit(x, n):
    return np.pad(x, ((0, max(0, n - len(x))),) + ((0, 0),) * (x.ndim - 1))[:n]

N = int(SR * DUR)
tt = np.arange(N) / SR
vo = fit(load(A / "vo.mp3"), N)
vo_st = np.repeat(vo[:, None], 2, axis=1)
L_vo = lufs(vo_st)

# ---------------- music: full and muffled versions, crossfaded by the arrangement
full = fit(load(MUSIC_SRC, mono=False, ss=MUSIC_OFFSET, t=DUR), N)
muff = fit(load(MUSIC_SRC, mono=False, ss=MUSIC_OFFSET, t=DUR, af="lowpass=f=300,lowpass=f=300,volume=2.2"), N)
full *= 10 ** ((L_vo + MUSIC_DB - lufs(full)) / 20)
muff *= 10 ** ((L_vo + MUSIC_DB - 2 - lufs(muff)) / 20)
kt = np.array([k[0] for k in ARR])
gain = 10 ** (np.interp(tt, kt, [k[1] for k in ARR]) / 20)
mf = np.interp(tt, kt, [k[2] for k in ARR])
mus = (full * (1 - mf)[:, None] + muff * mf[:, None]) * gain[:, None]
hop = 480
env = np.array([np.sqrt((vo[i:i + hop] ** 2).mean()) for i in range(0, N, hop)])
speech = (20 * np.log10(env + 1e-9) > -38).astype(float)
g = np.zeros_like(speech); a_up, a_dn = 1 - np.exp(-hop / SR / 0.08), 1 - np.exp(-hop / SR / 0.35)
for i in range(len(speech)):
    prev = g[i - 1] if i else 0
    g[i] = prev + (speech[i] - prev) * (a_up if speech[i] > prev else a_dn)
duck = np.interp(np.arange(N), np.arange(len(g)) * hop, 10 ** (-DUCK_DB * g / 20))
mus *= duck[:, None]

# ---------------- effects: few, and on the turns
HOOK = [t for t in HEARTS if t < 3]          # the hook's heartbeats are pushed hardest (user: louder drum/bass at the start)
CUES = [(t, "sub", 7 if t in HOOK else -3) for t in HEARTS] + [(t + 0.2, "thud", 1 if t in HOOK else -10) for t in HEARTS] + [
    (t, "bassdrum", -1) for t in HOOK] + [
    (0.35, "tick_2", -8),                                                    # MOST BORING
    (3.22, "bassdrum", 8), (3.22, "boom", 3), (3.22, "sub", 6), (3.26, "sparkle", -8),       # RICHEST: the beat drops in
] + [(4.4 + k * BEAT * 2, f"tick_{1 + k % 3}", -12) for k in range(5)] + [  # the years crawl by
    (9.4, "swellair", -10),                                                  # the filter opens
    (11.0, "pop2_1", -6), (11.8, "pop2_2", -6), (12.64, "pop2_1", -6), (11.15, "sparkle", -14), (11.95, "sparkle", -14),
    (13.14, "shutter", -2),                                                  # vacation photo flash
    (14.26, "timpani", -2), (14.26, "sub", -4),                              # TEN YEARS LATER after the drop-out
    (16.0, "power_down", -6), (16.05, "thud", -4),                           # payments
    (17.4, "coin", -6), (17.55, "coin", -9), (17.7, "coin", -12), (17.9, "cash", -10),   # interest
    (20.78, "tick_1", -10),                                                  # post.
    (21.62, "boom", -6), (21.62, "sub", -6),                                 # the beat comes back
    (22.34, "pop_2", -6), (24.18, "tick_3", -4), (24.25, "chime", -10),
    (25.16, "lowwhoosh", -10),
    (31.2, "swellcym", -4),                                                  # the long swell into TALLEST
    (31.26, "bassdrum", 2), (31.26, "boom", -2), (31.26, "sub", -2), (31.3, "sparkle", -6),
    (33.78, "punch", -8), (35.46, "timpani", -2), (35.46, "sub", -4),        # LOOK (hollow) vs BE (heavy)
    (36.44, "lowwhoosh", -12),
    (DUR - 0.02, "revcym", -8),                                              # swells into the loop's first heartbeat
] + [(S, f"pan_{1 + k % 3}", -12) for k, S in enumerate([4.36, 9.56, 14.26, 18.64, 21.62, 25.16, 33.02, 36.44])]

fx = np.zeros(N, dtype=np.float32)
cache = {}
for t, name, gain_db in CUES:
    x = cache.setdefault(name, load(HERE / "sfx" / f"{name}.wav"))
    peak = int(np.argmax(np.abs(x)))
    s = int((t + FRAME) * SR) - peak
    y = x if s >= 0 else x[-s:]
    s = max(0, s)
    e = min(N, s + len(y))
    if e > s:
        fx[s:e] += y[: e - s] * 10 ** ((gain_db + SFX_DB) / 20)

fade = np.ones(N); k = int(0.02 * SR); fade[:k] = np.linspace(0, 1, k); fade[-k:] = np.linspace(1, 0, k)
bed = (mus + fx[:, None]) * fade[:, None]
mix = bed + vo_st
pk = np.max(np.abs(mix)); lim = 0.89 / pk if pk > 0.89 else 1.0
bed *= lim
print(f"voice {L_vo:.1f} LUFS | music {lufs(mus):.1f} | bed {lufs(bed):.1f} | full mix {lufs(mix * lim):.1f} LUFS, peak {20*np.log10(np.max(np.abs(mix*lim))):.1f} dBFS (scale {lim:.2f})")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", str(OUT)],
               input=bed.astype(np.float32).tobytes(), check=True)
