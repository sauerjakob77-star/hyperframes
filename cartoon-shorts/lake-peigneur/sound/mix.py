"""Sound mix for the Lake Peigneur short: voice + real recordings (+ optional music bed). No synthesized sounds.

usage: python3 mix.py <folder with recordings> <out.wav> [music file]
Recordings are NOT in the repo (see SOURCES.md). Times are seconds of the video, taken from studio/src/videos/lake/shots.ts.
"""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, resample_poly

SR, DUR = 48000, 75.2
HERE = os.path.dirname(os.path.abspath(__file__))
REC, OUT = sys.argv[1:3]
MUSIC = sys.argv[3] if len(sys.argv) > 3 else None
N = int(DUR * SR)
cache = {}


def load(path):
    if path not in cache:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
        cache[path] = np.frombuffer(r, np.float32).reshape(-1, 2).astype(np.float64)
    return cache[path]


def filt(x, kind, hz):
    return sosfilt(butter(2, hz, kind, fs=SR, output="sos"), x, axis=0)


def rms_db(x):
    """loudness of the loudest 400 ms"""
    n = min(len(x), int(0.4 * SR))
    c = np.cumsum(np.r_[0, (x**2).mean(1)])
    return 10 * np.log10((c[n:] - c[:-n]).max() / n + 1e-12)


sfx = np.zeros((N, 2))


def put(name, t, db, start=0.0, dur=None, pitch=1.0, lp=None, hp=None, fin=0.004, fout=0.12, pan=0.0, onset=False):
    """place a cut of a recording so that its loudest 400 ms sits at db (dBFS rms); onset: align the attack with t"""
    f = next(os.path.join(REC, name + e) for e in (".ogg", ".mp3") if os.path.exists(os.path.join(REC, name + e)))
    x = load(f)
    a = int(start * SR)
    x = x[a : a + int(dur * pitch * SR) if dur else None].copy()
    if pitch != 1:
        x = resample_poly(x, 100, int(round(100 * pitch)), axis=0)
    if hp: x = filt(x, "high", hp)
    if lp: x = filt(x, "low", lp)
    if onset:
        m = np.abs(x).max(1)
        i = max(0, int(np.argmax(m > 0.25 * m.max())) - int(0.003 * SR))
        x = x[i:]
    x *= 10 ** ((db - rms_db(x)) / 20)
    k = min(int(fin * SR), len(x) // 2); x[:k] *= np.linspace(0, 1, k)[:, None]
    k = min(int(fout * SR), len(x) // 2); x[len(x) - k :] *= np.linspace(1, 0, k)[:, None] ** 1.5
    x *= [min(1, 1 - pan), min(1, 1 + pan)]
    i = max(0, int(t * SR)); x = x[: N - i]
    sfx[i : i + len(x)] += x


def bed(name, a, b, db, start=0.0, **k):
    put(name, a, db, start, b - a, **{"fin": 0.12, "fout": 0.25, **k})


# 1 hook: the whirlpool runs from the first frame, no hit
bed("f698306", 0, 3.62, -29, 3, lp=5000, fin=0.03)
bed("f774653", 0, 3.6, -30, 10.5, pitch=0.6, fin=0.03)
put("1529", 1.72, -27, onset=True, pitch=0.9)
# 2 quiet lake, the drill hums
bed("0222", 3.5, 9.6, -37, 20)
bed("0791", 4.9, 7.5, -35, 24, pitch=0.8, lp=2500, fin=0.7, fout=0.5)
bed("0791", 7.4, 10.54, -34, 28, pitch=0.8, lp=2500, fin=0.4, fout=0.03)
put("f403507", 8.33, -27, 7.5, 0.6, onset=True, pan=0.15)
# 3 stuck, they pull
put("m3076", 10.52, -23, 0.0, 0.8, onset=True)
put("1806", 10.52, -25, onset=True, pitch=1.3)
put("f172411", 11.35, -25, 9.9, 2.0, fin=0.1)
put("f59160", 12.2, -26, 55.9, 1.2, fin=0.08)
# 4 pops, then the tower leans
for t, n, p, pan in ((13.86, "1808", 1.0, 0.3), (14.12, "1807", 0.9, -0.2), (14.42, "1806", 0.8, 0.1)):
    put(n, t, -19, onset=True, pitch=p, pan=pan)
    put("1529", t + 0.04, -27, onset=True, pitch=1.1, pan=pan)
put("f59160", 14.75, -23, 1.6, 2.1, fin=0.15, fout=0.4, pitch=0.8)
# 5 lifeboat
bed("m3077", 16.72, 18.12, -26, 0, pitch=1.9)
put("1529", 16.9, -28, onset=True); put("1529", 17.5, -28, onset=True, pitch=1.15)
# 6 the tower goes under
bed("0222", 18.05, 25.95, -38, 60)
for t, n, p, db in ((19.35, "1520", 0.8, -26), (19.9, "1521", 0.8, -23), (20.9, "1519", 0.75, -21), (21.9, "f560886", 0.8, -25)):
    put(n, t, db, onset=True, pitch=p, fout=0.6)
put("f59160", 19.3, -24, 57.6, 2.6, pitch=0.7, fin=0.2, fout=0.5)
bed("1074", 22.2, 23.0, -31, 18.0, pitch=0.7)
# 7 how?
put("0211", 23.55, -29, 0, 0.35, onset=True, pitch=1.2)
put("f403507", 25.25, -29, 0.4, 0.5, onset=True)
# 8 down to the mine
bed("0222", 25.9, 27.6, -35, 75, fout=0.6)
bed("0791", 25.95, 32.6, -31, 24, pitch=0.7, lp=1800, fout=0.05)
bed("3179", 26.95, 29.0, -29, 2.5, lp=400, fin=0.5, fout=0.7)
# 9 breakthrough
put("1807", 32.6, -18, onset=True, pitch=0.7)
put("1022", 32.62, -21, 16.5, 1.6, fout=0.5)
put("1022", 32.85, -25, 11.6, 1.3, fout=0.4, pan=0.25)
bed("f698306", 33.12, 34.3, -26, 29.5, fin=0.05, fout=0.15)
# 10 bathtub
put("0211", 34.93, -22, 0, 0.5, onset=True, pitch=0.9)
put("1529", 34.96, -27, onset=True, pitch=1.2)
bed("f774653", 35.0, 41.75, -27, 10.0, fin=0.3)
for i, t in enumerate((38.75, 39.2, 39.7, 40.2, 40.7)):
    put("1022", t, -31 + i, (1.6, 13.1, 11.6, 16.5, 1.6)[i], 0.5, pitch=1.5, fout=0.2, pan=(-0.3, 0.3)[i % 2])
put("f403507", 41.0, -26, 7.5, 0.5, onset=True, pitch=1.1)
# 11 whirlpool eats everything
bed("f698306", 41.65, 48.8, -27, 12, lp=6000, fin=0.25)
bed("3179", 41.7, 44.5, -30, 1.0, lp=300, fin=0.4, fout=0.8)
bed("f774653", 41.7, 48.8, -29, 18.0, pitch=0.55)
for i, t in enumerate((44.92, 45.3, 45.75, 46.76)):
    put(("1521", "1519", "1520", "1521")[i], t, (-23, -22, -25, -21)[i], onset=True, pitch=(0.9, 0.8, 0.9, 0.7)[i], pan=(-0.2, 0.2, 0, 0.1)[i])
put("f59160", 45.0, -28, 60.6, 1.6, pitch=0.8, fin=0.1, fout=0.4)
for t in (47.25, 47.75, 48.25): put("1519", t, -26, onset=True, pitch=1.0)
bed("0222", 48.7, 50.3, -37, 100)
# 13 canal runs backwards, then falls
bed("f432798", 50.2, 53.4, -32, 14, fout=0.4)
bed("f698306", 52.45, 53.6, -30, 20, fin=0.8)
bed("f578073", 53.2, 57.75, -27, 4.5, fin=0.3)
bed("f698306", 53.3, 57.75, -26.5, 28, fin=0.4)
# 14 flooded mine
bed("f698306", 57.7, 59.4, -29, 5, lp=1800)
# 15 everyone is safe
bed("2480", 59.35, 63.1, -27, 0.6, fout=0.7, fin=0.15)
# 16 the barges come back
bed("0222", 63.0, 70.1, -37, 110)
bed("f774653", 62.95, 65.3, -28, 19.0, pitch=0.6, fin=0.2, fout=1.4)
bed("f698306", 62.95, 64.9, -31, 8, lp=4000, fin=0.2, fout=1.4)
bed("1074", 65.3, 66.25, -28, 10.5, pitch=0.8)
for i in range(9):
    t = 66.24 if i == 0 else 67.1 + (i - 1) * 0.17
    put("0211", t, -21 - 4 * (i > 0), 0, 0.3, onset=True, pitch=0.75 + 0.05 * i, pan=0.3 * ((i % 3) - 1))
    put(("1521", "1519", "f560886")[i % 3], t, -21 - 4 * (i > 0), onset=True, pitch=0.9 + 0.03 * i, pan=0.3 * ((i % 3) - 1))
put("f403507", 68.76, -21, 7.5, 0.9, onset=True, pitch=0.7)
put("1519", 68.7, -24, onset=True)
# 17/18 shore, then down into the lake
bed("0222", 70.0, 72.6, -36, 130, fout=0.5)
put("1521", 72.35, -25, onset=True, pitch=0.9, fout=0.8)
bed("1074", 72.6, 75.2, -32, 10.0, pitch=0.6, fin=0.3, fout=0.6)
bed("f432798", 72.5, 75.2, -33, 3, lp=500, fin=0.4, fout=0.6)

voice = load(os.path.join(HERE, "..", "voice", "voice.mp3"))
v = np.zeros((N, 2)); v[: min(N, len(voice))] = voice[:N]
v = filt(v, "high", 70)


def lufs(x):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    s = p[p.rindex("Summary:") :]
    g = lambda k: float(s.split(k)[1].split()[0])
    return g("I:"), g("LRA:"), g("Peak:")


# the take gets quieter toward the end: slow gain ride (4 s window, 75 % of the way to -18 dB speech level)
act = (np.convolve(np.abs(v).max(1), np.ones(2400) / 2400, "same") > 0.01).astype(float)
box = lambda z: np.convolve(z[::480], np.hanning(401), "same")
lvl = 10 * np.log10((box(np.convolve((v**2).mean(1) * act, np.ones(480) / 480, "same")) + 1e-9) / (box(act) + 1e-3))
ride = np.interp(np.arange(N), np.arange(len(lvl)) * 480, np.clip(0.75 * (np.median(lvl) - lvl), -5, 6))
v *= 10 ** (ride[:, None] / 20)
v *= 10 ** ((-16 - lufs(v)[0]) / 20)
# the recordings step back a little while someone speaks
env = np.abs(v).max(1)
w = int(0.03 * SR); env = np.convolve(env, np.ones(w) / w, "same")
speak = np.clip(env / 0.05, 0, 1)
k = int(0.18 * SR); speak = np.convolve(speak, np.hanning(k) / np.hanning(k).sum(), "same")[:, None]
mix = v + sfx * 10 ** (2.0 / 20) * (1 - 0.4 * speak)
if MUSIC:
    m = load(MUSIC)[:N].copy()
    m *= 10 ** ((-16 - 11.0 - lufs(m)[0]) / 20)
    k = int(1.2 * SR); m[-k:] *= np.linspace(1, 0, k)[:, None]
    mix[: len(m)] += m * (1 - 0.3 * speak[: len(m)])


def limit(x, ceil):
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    pk = np.abs(resample_poly(x, 4, 1, axis=0)).max(1).reshape(-1, 4).max(1)
    n = int(0.005 * SR)
    g = np.minimum(1, ceil / np.maximum(maximum_filter1d(pk, 2 * n + 1), 1e-9))
    return x * uniform_filter1d(g, n)[:, None]


gain = 1.0
for _ in range(4):
    y = limit(mix * gain, 10 ** (-1.7 / 20)); i = lufs(y)[0]; gain *= 10 ** ((-14.5 - i) / 20)
y = limit(mix * gain, 10 ** (-1.7 / 20))
print("LUFS / LRA / true peak:", lufs(y))
pcm = (np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", OUT], input=pcm, check=True)
# per-shot balance: voice against everything else while speaking
rest = mix - v
sp = speak[:, 0] > 0.5
cuts = [0, 3.56, 9.42, 13.34, 16.76, 18.1, 23.02, 25.94, 31.36, 34.24, 41.72, 48.72, 50.24, 57.72, 59.36, 63.06, 70.04, 71.86, DUR]
db = lambda z: 10 * np.log10((z**2).mean() + 1e-12)
for n, (a, b) in enumerate(zip(cuts, cuts[1:]), 1):
    s = slice(int(a * SR), int(b * SR)); q = sp[s]
    print(f"shot {n:2d}: voice {db(v[s][q]):6.1f}  rest {db(rest[s][q]):6.1f}  distance {db(v[s][q]) - db(rest[s][q]):5.1f} dB")
