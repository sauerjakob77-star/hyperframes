#!/usr/bin/env python3
"""Builds assets/bed.wav for "Two weeks until 2027" = music (Mixkit "Sci-Fi Score" by Arulo, dark electronic pulse)
+ earshot SFX, ducked under the voice.

Music starts at 13.9 s into the track, where its steady full section begins, so the hook has a bed from frame 0.
Usage: mix.py [music.mp3 offset out.wav]  (defaults: assets/music-src.mp3, 13.9, assets/bed.wav)
The music sits MUSIC_DB under the voice and dips DUCK_DB more while the voice speaks.
Each effect's peak lands one frame after its picture."""
import subprocess, sys, numpy as np
from pathlib import Path

HERE = Path(__file__).parent
A = HERE.parent / "assets"
SR, DUR, FRAME = 48000, 35.8, 1 / 30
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
fade = np.ones(N); f0, f1 = int(34.6 * SR), int(DUR * SR)
fade[f0:f1] = np.linspace(1, 0, f1 - f0) ** 1.5
fade[: int(0.03 * SR)] = np.linspace(0, 1, int(0.03 * SR))
mus *= (duck * fade)[:, None]

# ---------------- effects
CUES = [
    (0.05, "tick_1", -6), (0.55, "tick_2", -6), (1.05, "tick_3", -6), (1.55, "tick_1", -6), (2.05, "tick_2", -6), (2.55, "tick_3", -6), (3.05, "tick_1", -6), (3.55, "tick_2", -6), (4.05, "tick_3", -6),                                            # the clock runs from frame 0
    (0.92, "sub", -4), (2.6, "pop2_2", -2),                 # 2027, BE HONEST
    (4.28, "pan_1", -4), (4.6, "pop_1", -4), (5.9, "chime", -8),   # the promise card, sparkles
    (7.2, "whoosh_1", -12), (7.3, "pop2_1", -2),            # DID IT CHANGE?
    (8.18, "pan_2", -4),
    (8.3, "pop_1", -4), (9.48, "pop_2", -4), (10.38, "pop_3", -4),   # body, bank account, mindset
    (11.68, "pan_3", -4), (12.2, "pop_1", -6), (13.5, "pop2_2", -2),  # DONE: 0
    (14.48, "pan_1", -4), (14.6, "pop_1", -6),
    (15.1, "punch", -8), (15.9, "pop_2", -6), (16.96, "punch", -8),   # struck through
    (17.88, "pan_2", -4), (18.0, "sub", 0), (18.01, "hit", -6),       # ?
    (18.9, "thud", -4),                                     # 0
    (19.88, "pan_3", -4), (20.2, "whoosh_2", -12), (21.1, "tick_1", -8), (21.5, "tick_2", -8), (21.9, "tick_3", -8),   # loading stuck
    (22.36, "pan_1", -4),
    (22.7, "tick_1", -2), (22.9, "tick_2", -2), (23.1, "tick_3", -2), (23.3, "tick_1", -2), (23.5, "tick_2", 0),   # days run out
    (23.55, "rumble", -6), (24.1, "hit", -2), (24.11, "sub", -2),   # STOP
    (25.7, "pop_2", -6), (26.34, "punch", -6),              # unlimited time, struck
    (26.9, "pan_2", -4), (27.1, "sub", -2), (27.11, "hit", -8),     # 2027
    (28.44, "punch", -6), (29.2, "pop2_1", -2),             # struck, ANY DAY
    (30.0, "pan_3", -4), (30.3, "sub", 0), (30.31, "hit", -5), (30.35, "chime", -4),   # TODAY.
    (31.7, "pop_1", -4),
    (33.3, "sub", 0), (33.31, "hit", -5), (33.32, "whoosh_2", -6),   # MOVE.
    (33.4, "step", -4), (33.6, "step", -6), (33.8, "step", -4), (34.0, "step", -6), (34.2, "step", -4), (34.4, "step", -6),
    (34.8, "chime", -2), (35.2, "step", -6),                # Y pose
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
