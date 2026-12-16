#!/usr/bin/env python3
"""Builds assets/bed.wav for "Time speeds up" = music (Mixkit "Sci-Fi Score" by Arulo, dark electronic pulse)
+ earshot SFX, ducked under the voice.

Music starts at 13.9 s into the track, where its steady full section begins, so the hook has a bed from frame 0.
Usage: mix.py [music.mp3 offset out.wav]  (defaults: assets/music-src.mp3, 13.9, assets/bed.wav)
The music sits MUSIC_DB under the voice and dips DUCK_DB more while the voice speaks.
Each effect's peak lands one frame after its picture."""
import subprocess, sys, numpy as np
from pathlib import Path

HERE = Path(__file__).parent
A = HERE.parent / "assets"
SR, DUR, FRAME = 48000, 56.6, 1 / 30
MUSIC_SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else A / "music-src.mp3"
MUSIC_OFFSET = float(sys.argv[2]) if len(sys.argv) > 2 else 13.9
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else A / "bed.wav"
INTRO_LIFT_DB = 0.0   # optional lift before 21.62 s, for tracks with a quiet intro
MUSIC_DB = -8.0      # music loudness relative to the voice, before ducking
DUCK_DB = 4.0        # extra dip while the voice is speaking
SFX_DB = -13.0       # effects base level (each cue adds its own gain)

def load(path, mono=True, ss=0.0, t=None):
    cmd = ["ffmpeg", "-loglevel", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", str(path), "-ac", "1" if mono else "2", "-ar", str(SR), "-f", "f32le", "-"]
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, dtype=np.float32).copy()
    return x if mono else x.reshape(-1, 2)

def lufs(x):
    """Rough integrated loudness via ffmpeg ebur128 on a mono/stereo float buffer."""
    st = x if x.ndim == 2 else np.repeat(x[:, None], 2, axis=1)
    out = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                         input=st.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(out.split("Summary:")[1].split("I:")[1].split("LUFS")[0])

N = int(SR * DUR)
vo = load(A / "vo.mp3")
vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]
vo_st = np.repeat(vo[:, None], 2, axis=1)
L_vo = lufs(vo_st)

# ---------------- music
mus = load(MUSIC_SRC, mono=False, ss=MUSIC_OFFSET, t=DUR)
mus = np.pad(mus, ((0, max(0, N - len(mus))), (0, 0)))[:N]
tt = np.arange(N) / SR
lift = 10 ** (INTRO_LIFT_DB * np.clip((21.62 - tt) / 0.4, 0, 1) / 20)
mus *= lift[:, None]
mus *= 10 ** ((L_vo + MUSIC_DB - lufs(mus)) / 20)
# voice envelope -> ducking gain (attack 80 ms, release 350 ms)
hop = 480
env = np.array([np.sqrt((vo[i:i + hop] ** 2).mean()) for i in range(0, N, hop)])
speech = (20 * np.log10(env + 1e-9) > -38).astype(float)
g = np.zeros_like(speech); a_up, a_dn = 1 - np.exp(-hop / SR / 0.08), 1 - np.exp(-hop / SR / 0.35)
for i in range(len(speech)):
    prev = g[i - 1] if i else 0
    g[i] = prev + (speech[i] - prev) * (a_up if speech[i] > prev else a_dn)
duck = 10 ** (-DUCK_DB * g / 20)
duck = np.interp(np.arange(N), np.arange(len(duck)) * hop, duck)
fade = np.ones(N); f0, f1 = int(55.3 * SR), int(DUR * SR)
fade[f0:f1] = np.linspace(1, 0, f1 - f0) ** 1.5
fade[: int(0.03 * SR)] = np.linspace(0, 1, int(0.03 * SR))
mus *= (duck * fade)[:, None]

# ---------------- effects
CUES = [
    (0.05, "tick_1", -4), (0.6, "tick_2", -4), (1.1, "tick_3", -4), (1.5, "tick_1", -4), (1.85, "tick_2", -4), (2.15, "tick_3", -4),
    (2.4, "tick_1", -4), (2.62, "tick_2", -4), (2.82, "tick_3", -4), (3.0, "tick_1", -4), (3.15, "tick_2", -2),   # clock racing
    (4.0, "shutter", 0), (4.02, "sub", -2),                 # NOT RECORDING
    (5.42, "pan_1", -4), (5.5, "pop_1", -6),
    (6.1, "whoosh_1", -14), (6.74, "whoosh_1", -14), (7.46, "whoosh_1", -14),
    (6.1, "pop_2", -4), (6.74, "pop_3", -4), (7.46, "pop2_1", -4),   # 1-year bars
    (8.3, "pop2_2", -2),                                    # LIFE GETS BUSIER?
    (9.86, "pan_2", -4), (9.95, "pop_1", -4),
    (10.94, "sub", -4), (11.56, "pop_2", -2),               # brain, TIME = NEW MEMORIES
    (12.76, "shutter", -6), (12.92, "shutter", -6), (13.08, "shutter", -6), (13.24, "shutter", -6),   # memories pop out
    (14.68, "pan_3", -4),
    (15.0, "tick_1", -6), (15.08, "tick_2", -6), (15.16, "tick_3", -6), (15.24, "tick_1", -6), (15.32, "tick_2", -6), (15.4, "tick_3", -6), (15.48, "tick_1", -6),
    (16.9, "zap", -12), (17.0, "punch", -12), (17.1, "punch", -14), (17.2, "punch", -14), (17.3, "punch", -14), (17.4, "punch", -14), (17.5, "punch", -14),   # days deleted
    (18.2, "shimmer", -8),                                  # save energy
    (19.4, "pan_1", -4),
    (20.0, "step", -12), (20.48, "step", -14), (20.96, "step", -12), (21.44, "step", -14), (21.92, "step", -12), (22.4, "step", -14), (22.88, "step", -12), (23.36, "step", -14), (23.84, "step", -12),
    (19.82, "pop_1", -4), (20.17, "pop2_1", -6), (21.04, "pop_2", -4), (21.39, "pop2_2", -6), (22.18, "pop_3", -4), (22.53, "pop2_1", -6),   # same, same, same
    (23.62, "sub", -2), (23.63, "hit", -8),                 # AUTOPILOT
    (24.94, "pan_2", -4), (25.0, "whoosh_2", -10), (25.76, "chime", -6),   # new city
    (27.6, "tick_1", -4), (27.78, "tick_2", -4), (27.96, "tick_3", -4), (28.14, "tick_1", -4),   # 4 days
    (29.6, "shutter", -2), (30.56, "shutter", -2), (31.0, "shutter", -2),   # street, meal, view
    (33.2, "whoosh_1", -10), (33.3, "shutter", -8), (33.5, "shutter", -8), (33.7, "shutter", -8), (33.9, "shutter", -8), (34.1, "shutter", -8),  # records everything
    (35.44, "pan_3", -4),
    (36.6, "pop_1", -4), (37.3, "whoosh_2", -10), (38.34, "pop_2", -6), (39.6, "pop2_2", -2),   # 4 days > 30 days
    (40.82, "pan_1", -4), (40.83, "hit", -8),               # REPETITION
    (41.3, "whoosh_1", -6),                                 # erased
    (43.4, "sub", 0), (43.41, "hit", -6), (43.92, "whoosh_2", -6), (44.0, "chime", -6),   # NOVELTY stretches
    (45.42, "pan_2", -4),
    (46.22, "pop_1", -4), (46.75, "punch", -10), (47.14, "pop_2", -4), (47.7, "punch", -10),   # struck through
    (47.9, "pop_3", -4), (48.0, "clock", -6),               # the clock slows
    (49.58, "pan_3", -4),
    (50.02, "chime", -8), (50.78, "chime", -8), (51.16, "chime", -8),   # new moments
    (52.74, "whoosh_2", -8),                                # the year fills
    (54.1, "sub", 0), (54.11, "hit", -5), (54.15, "chime", -2),   # FULL. + Y pose
    (54.65, "step", -6),
]

def take(name):
    return load(HERE / "sfx" / f"{name}.wav")

fx = np.zeros(N, dtype=np.float32)
cache = {}
for t, name, gain in CUES:
    x = cache.setdefault(name, take(name))
    peak = int(np.argmax(np.abs(x)))
    s = int((t + FRAME) * SR) - peak
    y = x if s >= 0 else x[-s:]
    s = max(0, s)
    e = min(N, s + len(y))
    fx[s:e] += y[: e - s] * 10 ** ((gain + SFX_DB) / 20)
amb = np.zeros(N, dtype=np.float32)

bed = mus + (fx + amb)[:, None]
mix = bed + vo_st
pk = np.max(np.abs(mix))
lim = 0.89 / pk if pk > 0.89 else 1.0
bed *= lim
print(f"voice {L_vo:.1f} LUFS | music {lufs(mus):.1f} | bed {lufs(bed):.1f} | full mix {lufs(mix * lim):.1f} LUFS, peak {20*np.log10(np.max(np.abs(mix*lim))):.1f} dBFS (vo scaled {lim:.2f} at render: set data-volume)")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", str(OUT)],
               input=bed.astype(np.float32).tobytes(), check=True)
