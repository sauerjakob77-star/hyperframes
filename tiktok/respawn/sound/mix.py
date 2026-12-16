#!/usr/bin/env python3
"""Builds assets/bed.wav for "Respawn" = music (Mixkit "Sci-Fi Score" by Arulo, dark electronic pulse)
+ earshot SFX, ducked under the voice.

Music starts at 13.9 s into the track, where its steady full section begins, so the hook has a bed from frame 0.
Usage: mix.py [music.mp3 offset out.wav]  (defaults: assets/music-src.mp3, 13.9, assets/bed.wav)
The music sits MUSIC_DB under the voice and dips DUCK_DB more while the voice speaks.
Each effect's peak lands one frame after its picture."""
import subprocess, sys, numpy as np
from pathlib import Path

HERE = Path(__file__).parent
A = HERE.parent / "assets"
SR, DUR, FRAME = 48000, 42.0, 1 / 30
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
fade = np.ones(N); f0, f1 = int(40.9 * SR), int(DUR * SR)
fade[f0:f1] = np.linspace(1, 0, f1 - f0) ** 1.5
fade[: int(0.03 * SR)] = np.linspace(0, 1, int(0.03 * SR))
mus *= (duck * fade)[:, None]

# ---------------- effects
CUES = [
    (0.0, "jump8", -8), (0.38, "land", 0), (0.39, "sub", -6),            # drops in at frame 0
    (0.1, "hit", -6), (0.68, "punch", -6),                                # YOU FAILED, struck
    (3.24, "respawn", -2), (3.3, "powerup", -6), (3.3, "pickup", -8),     # RESPAWN + attempt 02
    (4.24, "pan_1", -4), (4.5, "pop_1", -4),                              # save card
    (5.35, "step", -6), (5.6, "step", -6), (5.98, "lose", -4), (6.1, "whoosh_2", -8),   # into the pit
    (6.0, "error", -8), (7.15, "pop2_1", -4), (8.6, "pop2_2", -4), (9.7, "coin", -8),   # no delete, no level 1, kept
    (10.36, "pan_2", -4), (10.75, "checkpoint", -4), (10.82, "respawn", -4), (11.9, "pop2_1", -2), (12.2, "pop_2", -6),
    (12.9, "pan_3", -4), (13.1, "tick_1", -10), (13.4, "tick_2", -10), (13.7, "tick_3", -10), (14.82, "error", -4), (15.06, "pop2_2", -4),
    (15.72, "pan_1", -4), (15.67, "pop_1", -4), (16.91, "pop_2", -4), (18.31, "pop_3", -4), (19.64, "tick_1", -6),
    (20.36, "pan_2", -4), (21.5, "hurt", -6), (21.52, "sub", -4), (22.3, "menu_move", -4), (22.8, "menu_select", -2), (22.85, "power_down", -4),
    (23.95, "pop2_1", -4),
    (24.74, "pan_3", -4), (25.0, "level_up", -8), (26.1, "pop_1", -6), (26.4, "whoosh_1", -10), (27.3, "pop2_2", -4),
    (27.6, "jump8", -2), (28.05, "land", -2), (28.6, "pop_2", -6),
    (29.5, "pan_1", -4), (29.55, "lose", -2), (29.56, "sub", -2), (30.84, "punch", -4), (31.7, "pop2_1", -2), (32.25, "respawn", -8),
    (32.88, "pan_2", -4), (33.15, "pop_1", -6),
    (33.4, "tick_1", -10), (33.7, "tick_2", -10), (34.0, "tick_3", -10), (34.25, "tick_1", -8), (34.5, "tick_2", -8), (34.7, "tick_3", -8), (34.9, "tick_1", -6),
    (35.16, "pop2_2", -2), (35.2, "coin", -6),
    (36.06, "pan_3", -4), (36.16, "sub", 0), (36.17, "respawn", 0), (36.2, "powerup", -4), (36.6, "pop_1", -6),
    (37.9, "pan_1", -4), (37.86, "pop2_1", -2), (38.72, "pop2_2", -2), (38.8, "pickup", -6), (39.72, "pop2_1", 0), (39.76, "level_up", -4),
    (39.85, "step", -4), (40.05, "step", -6), (40.25, "step", -4), (40.45, "step", -6), (40.65, "step", -4), (40.85, "step", -6),
    (41.45, "win", -6), (41.8, "land", -6),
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
