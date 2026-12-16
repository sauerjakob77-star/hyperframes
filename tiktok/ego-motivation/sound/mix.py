#!/usr/bin/env python3
"""Places the earshot effects on their picture moments and writes assets/sfx.wav.
Each cue: (time the picture hits, file, gain dB, max length s). The file's peak lands 1 frame after the picture."""
import subprocess, numpy as np
from pathlib import Path

HERE = Path(__file__).parent
SR, DUR = 48000, 57.4
FRAME = 1 / 30

CUES = [
    (0.95, "glass", -6, None),        # hourglass flips
    (2.24, "pop_1", 0, None),         # = YOUR EGO
    (2.6, "whoosh_2", -8, None),      # dome draws
    (3.75, "hit", -4, None),          # FAILING bounces off the dome
    (4.95, "pop2_1", -4, None),       # crowd
    (6.32, "pop_2", -2, None),        # bulb
    (7.6, "fly", -8, None),           # block falling
    (7.82, "sub", -2, None),          # HARD TASK lands
    (7.84, "thud", 0, None),
    (9.25, "pop_3", -3, None),        # IN REALITY
    (12.1, "hit", -8, None),          # CLEVER stamp
    (12.4, "whoosh_1", -8, None),     # card flips to EXCUSE
    (14.05, "step", -6, None), (14.3, "step", -7, None),
    (16.32, "pop2_2", -2, None),      # ?
    (18.0, "lock", -4, None),         # SAFE
    (20.0, "pop_1", 0, None),         # speech bubble
    (23.11, "box", 0, None), (23.12, "sub", -8, None),  # shoe box lands
    (23.35, "pop_2", -3, None),       # $180
    (24.85, "pop2_1", -4, None),      # video
    (26.05, "tick_1", -2, None), (26.27, "tick_2", -2, None), (26.49, "tick_3", -2, None), (26.71, "tick_1", -2, None),
    (27.55, "cushion", -6, 1.2),      # sits on the couch
    (27.35, "pop_3", -4, None),       # PRODUCTIVE
    (29.7, "whoosh_2", -10, None),    # door
    (30.45, "sub", -4, None),         # 0 runs
    (32.0, "pop2_2", -4, None),       # crown
    (32.2, "tick_1", -3, None), (32.5, "tick_2", -3, None), (32.8, "tick_3", -3, None),
    (33.1, "tick_1", -3, None), (33.4, "tick_2", -3, None), (33.7, "tick_3", -3, None),
    (33.55, "whoosh_2", -10, None), (34.3, "whoosh_1", -12, None),  # strike-throughs
    (34.45, "hit", -3, None),         # PRIDE
    (35.0, "clink", -6, 0.8),         # crown hits the floor
    (36.5, "pop_1", -4, None),        # orb outline
    (37.2, "pop2_1", -4, None),       # X
    (39.35, "pop_2", -4, None),
    (40.75, "step", -6, None), (41.1, "step", -6, None), (41.62, "step", -3, None),  # the messy step
    (41.3, "pop_3", -3, None),        # MESSY
    (42.05, "fly", -3, None),         # orb flies in
    (42.23, "sub", 0, None), (42.24, "hit", -6, None),  # orb hits the chest
    (43.88, "dumbbell", 0, None), (43.9, "sub", -4, None),  # barbell dropped
    (46.25, "pop_1", 0, None),        # EASY
    (47.7, "pop_2", -3, None), (48.35, "pop_3", -3, None), (49.4, "pop2_2", -3, None),
    (50.6, "sub", -2, None), (50.62, "hit", -8, None),  # REAL DRIVE
    (52.1, "step", -4, None),         # skid stop
    (52.9, "whoosh_2", -8, None),     # strike FEEL READY
    (54.35, "pop_1", -2, None),       # SOMETHING NEW
    (55.35, "sub", 0, None), (55.36, "hit", -5, None),  # TODAY
    (55.4, "chime", -4, None),
    (55.95, "step", -6, None),        # lands from the jump
]

def load(name):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(HERE / "sfx" / f"{name}.wav"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()

out = np.zeros(int(SR * DUR), dtype=np.float32)
cache = {}
for t, name, gain, maxlen in CUES:
    if name not in cache:
        cache[name] = load(name)
    x = cache[name].copy()
    if maxlen:
        p0 = max(0, int(np.argmax(np.abs(x))) - int(0.3 * SR))
        x = x[p0: p0 + int(maxlen * SR)]
        fade = min(len(x), int(0.08 * SR))
        x[-fade:] *= np.linspace(1, 0, fade)
    peak = int(np.argmax(np.abs(x)))
    start = int((t + FRAME) * SR) - peak
    if start < 0:
        x, start = x[-start:], 0
    end = min(len(out), start + len(x))
    out[start:end] += x[: end - start] * (10 ** ((gain - 14) / 20))

pk = np.max(np.abs(out))
if pk > 0.89:
    out *= 0.89 / pk
stereo = np.repeat(out[:, None], 2, axis=1)
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le",
                str(HERE.parent / "assets" / "sfx.wav")], input=stereo.astype(np.float32).tobytes(), check=True)
print("wrote assets/sfx.wav, peak", round(float(pk), 3))
