# voice + Mixkit music (under the voice, lifted in the outro) + earshot SFX -> 48 kHz stereo
import numpy as np, soundfile as sf, subprocess, sys
SR = 48000; DUR = 35.1; N = int(DUR * SR)
P = "/home/user/hyperframes/tiktok/train-wheel/assets/"
def dec(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-t", str(DUR), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
    return np.pad(x, ((0, max(0, N - len(x))), (0, 0)))[:N]
music_file, music_lufs, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
vo, sfx, mu = dec(P + "voice/vo.wav"), dec("../sfx/sfx_track.wav") * 10 ** (3 / 20), dec(music_file)
t = np.arange(N) / SR
g = np.full(N, -31.5 - music_lufs)                       # ~15 LU under the voice (-16.2 LUFS)
VEND = 33.57
g += 6 * np.clip((t - VEND) / 0.5, 0, 1)                  # lift after the last word
env = 10 ** (g / 20) * np.clip((DUR - t) / 1.4, 0, 1)      # fade out over the last 1.4 s
env *= np.clip(t / 0.05, 0, 1)
mix = vo + sfx + mu * env[:, None]
sf.write(out, mix, SR, subtype="FLOAT")
