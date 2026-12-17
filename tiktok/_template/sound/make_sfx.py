"""Opening hit (whoosh + impact) and a quiet music bed, generated in code.

Writes assets/sfx/bed.wav, the same length as the film. Deterministic (seeded noise).
Usage: python3 sound/make_sfx.py <duration_seconds>
"""
import sys, os
import numpy as np, soundfile as sf

SR = 48000
dur = float(sys.argv[1])
n = int(dur * SR)
t = np.arange(n) / SR
rng = np.random.default_rng(7)
out = np.zeros(n)

# (no opening whoosh/boom by default: the film starts straight into the story)

# music bed: soft minor pad (A2 E3 A3 C4) with slow swell and a gentle 100 bpm pulse
pad = np.zeros(n)
for f, g in [(110, 1.0), (164.81, 0.7), (220, 0.6), (261.63, 0.45)]:
    pad += g * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t + 0.5))
pad *= (0.75 + 0.25 * np.sin(2 * np.pi * 0.25 * t))
beat = 60 / 100
ph = (t % beat) / beat
pulse = np.sin(2 * np.pi * 70 * t) * np.exp(-ph * 9) * 0.6
bed = (pad / 4 + pulse) * 0.066  # the music bed is the film's guiding line: clearly audible under the voice
fade_in = np.clip(t / 0.6, 0, 1)
fade_out = np.clip((dur - t) / 1.5, 0, 1)
out += bed * fade_in * fade_out

out = np.clip(out, -0.98, 0.98)
os.makedirs("assets/sfx", exist_ok=True)
sf.write("assets/sfx/bed.wav", np.stack([out, out], axis=1).astype(np.float32), SR)
print("wrote assets/sfx/bed.wav", round(dur, 2), "s")
