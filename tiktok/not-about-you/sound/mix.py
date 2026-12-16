#!/usr/bin/env python3
"""Builds assets/bed.wav for "It's not about you" = music (Mixkit "Sci-Fi Score" by Arulo, dark electronic pulse)
+ earshot SFX, ducked under the voice.

Music starts at 13.9 s into the track, where its steady full section begins, so the hook has a bed from frame 0.
Usage: mix.py [music.mp3 offset out.wav]  (defaults: assets/music-src.mp3, 13.9, assets/bed.wav)
The music sits MUSIC_DB under the voice and dips DUCK_DB more while the voice speaks.
Each effect's peak lands one frame after its picture."""
import subprocess, sys, numpy as np
from pathlib import Path

HERE = Path(__file__).parent
A = HERE.parent / "assets"
SR, DUR, FRAME = 48000, 60.0, 1 / 30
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
fade = np.ones(N); f0, f1 = int(58.6 * SR), int(DUR * SR)
fade[f0:f1] = np.linspace(1, 0, f1 - f0) ** 1.5
fade[: int(0.03 * SR)] = np.linspace(0, 1, int(0.03 * SR))
mus *= (duck * fade)[:, None]

# ---------------- effects
CUES = [
    (0.05, "punch", -6), (0.1, "zap", -10),                 # the yell at frame 0, he flinches
    (2.6, "whoosh_1", -12), (3.25, "sub", -4), (3.2, "pop_1", -2),   # 100% -> 3%, NOT ABOUT YOU
    (4.06, "pan_1", -4),
    (5.7, "punch", -8), (5.6, "pop_2", -4), (6.92, "punch", -8), (6.82, "glass", -10), (7.96, "punch", -6), (7.86, "pop_3", -4),  # three darts
    (8.6, "sub", -6),
    (9.72, "pan_2", -4), (10.0, "pop2_1", -4),
    (10.4, "tick_1", -4), (10.8, "tick_2", -4), (11.2, "tick_3", -4), (11.6, "tick_1", -4), (12.0, "tick_2", -4), (12.4, "tick_3", -4),  # replays
    (11.86, "pop_1", -6),
    (13.64, "pan_3", -4), (13.75, "pop_2", -4),
    (16.46, "sub", 0), (16.47, "hit", -6),                  # MIRROR
    (17.68, "pop2_2", -4), (17.85, "rumble", -6),           # the storm inside them
    (19.04, "pan_1", -4),
    (19.68, "pop_1", -4), (20.82, "pop_2", -4), (21.68, "pop_3", -4),   # the glass fills
    (22.8, "spill", -2), (22.9, "whoosh_2", -10),           # spill onto him
    (25.08, "pop2_1", -4),
    (26.48, "pan_2", -4), (26.7, "step", -8), (27.0, "step", -8),
    (27.32, "thud", -2), (27.33, "pop_1", -6),              # BUMP
    (28.6, "steam", -10), (29.5, "pop2_2", -2),             # boiling
    (31.3, "spill", 0), (31.32, "hit", -8),                 # SPILL!
    (32.75, "pop_2", -4), (33.5, "whoosh_1", -10), (33.55, "punch", -10),  # struck through
    (34.6, "pop_3", -4), (35.45, "spill", -12), (35.75, "chime", -6),   # COFFEE. NOT YOU.
    (37.0, "pan_3", -4),
    (37.4, "pop_1", -6), (37.52, "pop_2", -6), (37.64, "pop_3", -6),
    (39.78, "pop2_1", -2), (40.56, "pop2_2", -2), (41.2, "pop2_1", -2),   # anger, fear, exhaustion
    (42.4, "pan_1", -4), (42.6, "zap", -6),                 # sharp tone
    (43.4, "glass", -4), (43.62, "zap", -8),                # mirror, bounces back
    (44.0, "rumble", -8), (44.28, "pop_1", -4),
    (46.0, "pop_2", -4), (46.95, "pop2_2", -2),             # UNCHANGED
    (47.78, "pan_2", -4),
    (48.2, "whoosh_1", -10), (48.4, "rumble", -8),
    (48.85, "shimmer", -4), (49.1, "punch", -10), (49.2, "punch", -12), (49.3, "punch", -12),   # shield, clouds bounce
    (50.4, "pop_3", -4),
    (52.2, "sub", 0), (52.21, "hit", -5), (52.25, "chime", -4),   # PEACE
    (53.26, "pan_3", -4),
    (53.9, "whoosh_2", -10), (54.6, "thud", -10),           # lifts the box
    (56.6, "box", 0), (56.62, "thud", -4),                  # drops it
    (57.85, "sub", 0), (57.86, "hit", -6), (57.9, "chime", -2),   # LIGHT. + Y pose
    (58.45, "step", -6),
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
