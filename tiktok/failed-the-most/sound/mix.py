#!/usr/bin/env python3
"""Builds assets/bed.wav for "The guy who failed the most" = music (Mixkit "Sci-Fi Score" by Arulo) + earshot SFX.
v2: the music is ARRANGED like the reference videos instead of a flat bed:
- hook on a muffled bed with sparse heartbeat hits; a drop-out right before "win.", where the full beat drops in;
- the three failed businesses on the full beat; "nobody even noticed" falls to near silence with a heartbeat;
- drop-outs before each twist ("10 years later", "But they only counted his wins", "Life pays you"), each answered by a hit;
- "School taught you": muffled; "Life pays you for failing faster": full again on a bass drum;
- the bike: a crescendo from muffled to full;
- "...and stopped.": everything stops (silence + one heartbeat), then "He failed 50 times" swells into "kept going",
  the biggest hit; the last third is the loudest;
- the ending returns to the hook's muffled heartbeat and a reverse swell peaks on the last frame, into the loop.
Usage: mix.py [music.mp3 offset out.wav]"""
import subprocess, sys, numpy as np
from pathlib import Path

HERE = Path(__file__).parent
A = HERE.parent / "assets"
SR, DUR, FRAME = 48000, 36.0, 1 / 30
MUSIC_SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else A / "music-src.mp3"
MUSIC_OFFSET = float(sys.argv[2]) if len(sys.argv) > 2 else 13.9
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else A / "bed.wav"
MUSIC_DB = -5.0      # music loudness relative to the voice (at arrangement gain 0)
DUCK_DB = 3.0        # extra dip while the voice is speaking
SFX_DB = -13.0
BEAT = 0.513         # the track's beat (117 bpm)

# arrangement: (time, gain dB, muffle 0..1). Linear between keys.
ARR = [
    (0.0, -3, 1.0), (2.8, -3, 1.0), (2.95, -40, 1.0), (3.24, -40, 1.0), (3.28, 1, 0.0),       # hook -> WIN drops in
    (9.6, 0, 0.0), (10.0, -16, 0.9), (10.95, -16, 0.9), (11.05, -40, 0.9), (11.2, -40, 0.9),  # nobody noticed -> stillness
    (11.24, 0, 0.0),                                                                          # 10 YEARS LATER
    (15.2, 0, 0.0), (15.32, -40, 0.0), (15.6, -40, 0.0), (15.64, 1, 0.0),                     # luck. ... BUT
    (19.0, 1, 0.0), (19.5, -4, 0.85), (21.1, -4, 0.85), (21.2, -40, 0.85), (21.42, -40, 0.85), (21.46, 1, 0.0),  # school (muffled) -> LIFE
    (23.4, 1, 0.0), (23.8, -9, 0.75), (25.85, -3, 0.3), (25.9, 1, 0.0), (28.6, 1, 0.0),      # bike crescendo, full on the crash
    (31.2, 1, 0.0), (31.45, -40, 0.0), (31.95, -40, 0.0), (32.05, -10, 0.6),                  # ...and STOPPED: silence
    (33.68, 0, 0.0), (33.72, 2, 0.0), (34.8, 2, 0.0), (35.2, -7, 1.0), (DUR, -7, 1.0),       # swell -> KEPT GOING -> loop
]
HEARTS = [0.0, BEAT * 2, BEAT * 4, 10.15, 10.15 + BEAT, 31.6, DUR - BEAT * 2]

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
CUES = [(t, "sub", 4 if t in HOOK else -3) for t in HEARTS] + [(t + 0.2, "thud", -2 if t in HOOK else -10) for t in HEARTS] + [
    (t, "bassdrum", -4) for t in HOOK] + [
    (0.12, "hit", 0),                                                       # FAILS card at frame 0
    (0.45, "tick_2", -10), (0.95, "tick_1", -10), (1.45, "tick_3", -10),
    (3.28, "bassdrum", 5), (3.28, "boom", 0), (3.28, "sub", 3), (3.32, "sparkle", -8),       # WIN: the beat drops in
    (4.05, "pop_1", -6), (5.2, "error", -4), (5.45, "laugh", -6),           # business 1: everyone laughed
    (6.46, "pop_2", -6), (7.5, "error", -4), (7.55, "power_down", -8),      # business 2: dead in a month
    (8.62, "pop_3", -8),                                                     # business 3 ... nobody noticed (silence)
    (11.24, "timpani", -2), (11.24, "sub", -4),                              # 10 YEARS LATER after the drop-out
    (11.5, "tick_1", -10), (11.7, "tick_2", -10), (11.9, "tick_3", -10), (12.1, "tick_1", -8),
    (13.4, "boom", -8), (13.45, "sparkle", -8), (14.85, "pop2_1", -4),     # the only one who made it / luck
    (15.64, "bassdrum", -3), (15.64, "sub", -4),                             # BUT they only counted his wins
    (16.6, "pop_1", -6), (17.6, "pop_2", -6),
    (17.75, "coin", -12), (17.95, "coin", -12), (18.15, "coin", -10), (18.35, "coin", -10), (18.6, "cash", -10),
    (20.0, "punch", -6), (20.6, "error", -8),                                # failing is bad
    (21.46, "boom", -4), (21.46, "sub", -4), (21.84, "coin", -6), (22.56, "pop2_2", -2),   # LIFE pays you
    (24.0, "bell", -10), (24.2, "swellair", -10), (25.15, "freewheel", -12), (25.9, "crash", -2),
    (27.3, "freewheel", -10), (27.5, "bell", -12), (28.48, "punch", -4),     # LOSER.
    (29.4, "pop_1", -6), (30.6, "laugh", -14),
    (31.2, "power_down", -4), (31.22, "thud", -4),                           # STOPPED: then nothing
    (32.4, "tick_1", -12), (32.55, "tick_2", -11), (32.7, "tick_3", -10), (32.85, "tick_1", -9), (33.0, "tick_2", -8),
    (32.35, "step", -8), (32.6, "step", -9), (32.85, "step", -7), (33.1, "step", -8), (33.35, "step", -6), (33.6, "step", -7), (33.85, "step", -6), (34.1, "step", -7),
    (33.72, "swellcym", -4),                                                 # 50 times... swells into KEPT GOING
    (33.72, "bassdrum", 2), (33.72, "boom", -2), (33.72, "sub", -2), (33.76, "sparkle", -6),
    (34.56, "lowwhoosh", -12),
    (DUR - 0.02, "revcym", -8),                                              # into the loop's first heartbeat
] + [(S, f"pan_{1 + k % 3}", -12) for k, S in enumerate([4.0, 15.64, 19.34, 23.64, 29.08, 34.56])]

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
