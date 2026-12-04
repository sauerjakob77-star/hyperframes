"""Mix real crack samples (assets/sfx/crack_src.mp3) into assets/sfx/bed.wav.

Each cut: (src_start, src_end, src_peak, target_peak) in seconds; the sample's peak lands on target_peak.
"""
import subprocess, numpy as np, soundfile as sf

CUTS = [(2.430, 2.850, 2.455, 0.25), (6.050, 6.450, 6.075, 21.6)]
SR = 48000
bed, sr = sf.read("assets/sfx/bed.wav")
assert sr == SR
raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "assets/sfx/crack_src.mp3", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
src = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
for a, b, pk, tgt in CUTS:
    seg = src[int(a * SR):int(b * SR)].copy()
    fade = int(0.08 * SR)
    seg[-fade:] *= np.linspace(1, 0, fade)
    seg[:48] *= np.linspace(0, 1, 48)
    seg = seg / (np.abs(seg).max() + 1e-9) * 0.75  # about -2.5 dBFS
    j = int((tgt - (pk - a)) * SR)
    bed[j:j + len(seg), 0] += seg
    bed[j:j + len(seg), 1] += seg
sf.write("assets/sfx/bed.wav", np.clip(bed, -0.98, 0.98).astype(np.float32), SR)
print("mixed", len(CUTS), "real cracks")
