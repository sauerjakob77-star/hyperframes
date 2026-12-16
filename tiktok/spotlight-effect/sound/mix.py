#!/usr/bin/env python3
"""Builds assets/bed.wav = music (Mixkit "Vampires in the City" by Michael Ramir C., dark film score)
+ earshot SFX, ducked under the voice.

Music starts at 3.93 s into the track: its first build (track 12.8 s) lands on the pan at 8.88 s and its
full entry (track 25.55 s) on the SPOTLIGHT EFFECT title (video 21.62 s). The quieter intro is lifted
INTRO_LIFT_DB so the hook still has a bed.
Usage: mix.py [music.mp3 offset out.wav]  (defaults: assets/music-src.mp3, 3.93, assets/bed.wav)
The music sits MUSIC_DB under the voice and dips DUCK_DB more while the voice speaks.
Each effect's peak lands one frame after its picture."""
import subprocess, sys, numpy as np
from pathlib import Path

HERE = Path(__file__).parent
A = HERE.parent / "assets"
SR, DUR, FRAME = 48000, 61.0, 1 / 30
MUSIC_SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else A / "music-src.mp3"
MUSIC_OFFSET = float(sys.argv[2]) if len(sys.argv) > 2 else 3.93
OUT = Path(sys.argv[3]) if len(sys.argv) > 3 else A / "bed.wav"
INTRO_LIFT_DB = 5.0 if len(sys.argv) <= 1 else 0.0   # lift before the full entry at 21.62 s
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
fade = np.ones(N); f0, f1 = int(59.3 * SR), int(DUR * SR)
fade[f0:f1] = np.linspace(1, 0, f1 - f0) ** 1.5
fade[: int(0.03 * SR)] = np.linspace(0, 1, int(0.03 * SR))
mus *= (duck * fade)[:, None]

# ---------------- effects
CUES = [
    (0.42, "thud", -2), (0.45, "pop_1", -2),                # trip + MISTAKE tag
    (2.5, "sub", -4),                                       # 100 %
    (4.3, "pan_1", -4), (4.6, "whoosh_2", -10),             # camera pan, curtains
    (7.6, "sub", -6),                                       # bright spotlight
    (8.88, "pan_2", -4),
    (9.5, "pop_2", -2), (11.3, "pop_3", -2), (12.95, "pop2_1", -2),   # worries
    (14.74, "pan_3", -4), (14.85, "pop_1", -4),
    (17.75, "tick_1", 0), (17.9, "tick_2", 0), (17.83, "tick_3", 0), (17.97, "tick_1", 0),  # their beams switch on
    (19.5, "sub", -2),                                      # 0 eyes on you
    (20.42, "pan_1", -4),
    (21.62, "sub", 0), (21.63, "hit", -6),                  # SPOTLIGHT EFFECT
    (23.0, "whoosh_1", -10), (23.85, "hit", -4),            # rope snaps taut
    (24.6, "pop2_2", -2),                                   # risks taken 0
    (26.04, "pan_2", -4), (26.6, "step", -8), (27.0, "step", -8),
    (28.85, "step", -4), (29.1, "spill", 0), (29.15, "pop_2", -4),  # spill
    (32.2, "whoosh_2", -12),                                # face turns red
    (33.1, "tick_1", -2), (33.4, "tick_2", -2), (33.7, "tick_3", -2), (34.0, "tick_1", -2),  # stares
    (36.1, "clock", -2), (36.3, "pop_1", -4),               # +10 min
    (39.0, "pop_3", -4), (39.5, "pop2_1", -6), (39.68, "pop2_2", -6), (39.86, "pop2_1", -6), (40.04, "pop2_2", -6),
    (41.56, "pan_3", -4), (42.0, "shutter", -2),            # REC
    (44.2, "whoosh_1", -8), (45.05, "pop_1", -2),           # EXTRA
    (47.32, "pan_1", -4), (47.33, "sub", -2),               # drop: Stop
    (48.5, "pop2_1", -6), (49.6, "pop_2", -2), (49.68, "pop_3", -2), (49.76, "pop_1", -2),  # judges pop
    (50.1, "pop2_2", -2), (51.05, "pop2_1", -2), (51.95, "pop2_2", -2),   # checklist
    (50.55, "step", -4),
    (53.7, "pan_2", -4), (53.85, "pop_1", -4),
    (55.5, "tick_1", 0), (56.03, "tick_2", 0), (56.56, "tick_3", 0), (57.1, "tick_1", 0),  # countdown
    (57.2, "whoosh_2", -8),                                 # card dissolves
    (58.7, "sub", 0), (58.71, "hit", -5), (58.75, "chime", -2),   # FREE.
    (59.15, "step", -6),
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
# café ambience under the café scenes (26.0–41.9), faded
cafe = take("cafe"); amb = np.zeros(N, dtype=np.float32)
a0, a1 = int(26.2 * SR), int(41.9 * SR)
seg = np.tile(cafe, 2)[: a1 - a0]
ramp = np.minimum(1, np.minimum(np.arange(len(seg)), len(seg) - np.arange(len(seg))) / (0.8 * SR))
amb[a0:a1] = seg * ramp * 10 ** (-2 / 20)

bed = mus + (fx + amb)[:, None]
mix = bed + vo_st
pk = np.max(np.abs(mix))
lim = 0.89 / pk if pk > 0.89 else 1.0
bed *= lim
print(f"voice {L_vo:.1f} LUFS | music {lufs(mus):.1f} | bed {lufs(bed):.1f} | full mix {lufs(mix * lim):.1f} LUFS, peak {20*np.log10(np.max(np.abs(mix*lim))):.1f} dBFS (vo scaled {lim:.2f} at render: set data-volume)")
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", str(OUT)],
               input=bed.astype(np.float32).tobytes(), check=True)
