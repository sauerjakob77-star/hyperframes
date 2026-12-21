"""Ball Arena 01 - SFX mix from the simulation's cue list (sound/events.json).
Synth plops for hits (pitch by what was hit), a sub drop on every new colour, a rising sweep while the
core pulls a ball in, and real recordings (explosion, glass, boom) for the break.
Run: node sound/events.cjs 33.6 && python3 sound/mix.py <sfx-bank-dir> assets/sfx/mix.wav
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
SR = 48000; DUR = 33.6; N = int(DUR * SR)
BANK, OUT = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "events.json")))
mix = np.zeros((N, 2))
rng = np.random.default_rng(7)

def dec(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)
def put(x, t0, gain_db, pan=0.0):
    if x.ndim == 1: x = np.stack([x, x], 1)
    i = int(t0 * SR); j = min(N, i + len(x))
    if j <= i: return
    pg = np.array([min(1.0, 1 - pan), min(1.0, 1 + pan)])
    mix[i:j] += x[: j - i] * 10 ** (gain_db / 20) * pg
def plop(f0, f1, dur, bright=0.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = f1 + (f0 - f1) * np.exp(-tt / (dur * 0.25))
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + bright * np.sin(2.76 * ph) * np.exp(-tt / 0.01)
    env = (1 - np.exp(-tt / 0.0015)) * np.exp(-tt / (dur * 0.3))
    return x * env
def sweep(f0, f1, dur):
    n = int(dur * SR); tt = np.arange(n) / SR; u = tt / dur
    f = f0 * (f1 / f0) ** u; ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    return x * np.clip(u * 3, 0, 1) * (0.4 + 0.6 * u)
def sub(dur=0.9):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 42 + 90 * np.exp(-tt / 0.07); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.tanh(1.6 * np.sin(ph)) * np.exp(-tt / 0.32) * (1 - np.exp(-tt / 0.002))
    nz = rng.standard_normal(n) * np.exp(-tt / 0.012) * 0.5
    return x + nz
def stutter(dur=0.18):
    x = plop(1600, 700, 0.03, 0.4); out = np.zeros(int(dur * SR)); k = 0
    while k < len(out) - len(x): out[k:k + len(x)] += x; k += int(SR * 0.028)
    return out

# ---- collisions: at most one hit per kind every 1/45 s, louder and denser as the arena fills
counts = E["counts"]; fps = E["fps"]
last = {}
SPEC = {"wall": (980, 520, 0.07, 0.2, -27), "rod": (2400, 1500, 0.035, 0.6, -31), "core": (1300, 760, 0.05, 0.4, -29),
        "arm": (1700, 900, 0.045, 0.5, -30), "shell": (1700, 900, 0.045, 0.5, -31), "plate": (1300, 760, 0.05, 0.4, -31), "pair": (620, 330, 0.06, 0.1, -31)}
for e in E["ev"]:
    t, kind = e[0], e[1]
    if kind not in SPEC or t > DUR - 0.05: continue
    if t - last.get(kind, -1) < 1 / 45: continue
    last[kind] = t
    f0, f1, d, br, g = SPEC[kind]
    v = min(1.0, e[2] / 600)
    n = counts[min(len(counts) - 1, int(t * fps))]
    dens = min(1.0, n / 600)
    k = 0.85 + 0.3 * rng.random()
    put(plop(f0 * k, f1 * k, d, br), t, g + 10 * np.log10(0.25 + v) - 4 * dens, pan=(rng.random() - 0.5) * 0.7)

# ---- the machine: a slide and a metal clunk when the ring shuts, a rising sweep while it presses,
# sub drop + glitch on the hit, a slide when it opens, bubbling where the new balls come out
def bank(name):
    for d in [os.path.join(BANK, name + ".wav"), os.path.join(os.path.dirname(BANK), "gsfx", name + ".wav")]:
        if os.path.exists(d): return dec(d)
    raise SystemExit("missing " + name)
CLUNK, WHOOSH = bank("hit"), bank("whoosh")
w = 0
for e in E["ev"]:
    t, kind = e[0], e[1]
    if t > DUR - 0.1: continue
    if kind == "shut":
        put(WHOOSH, t - 0.42, -27)
        put(CLUNK, t, -16)
        put(plop(160, 70, 0.18, 0.0), t, -14)
        put(sweep(80, 190 + 8 * w, 0.32), t, -25 + 0.5 * w)
    elif kind == "boom":
        w += 1
        put(sub(), t, -13 + 0.3 * w)
        put(stutter(), t + 0.02, -24)
    elif kind == "empty":
        put(plop(140, 60, 0.15), t, -18)
    elif kind == "open":
        put(WHOOSH, t, -30)
    elif kind == "emit":
        put(plop(500 + 60 * (e[2] % 5), 260, 0.05, 0.2), t, -30, pan=(rng.random() - 0.5))

# ---- the break: tension sweep, then explosion + glass + boom, then the spill fades
TB = next(e[0] for e in E["ev"] if e[1] == "break")
put(sweep(60, 240, 2.2) * 0.8, TB - 2.2, -22)
for name, dt, g in [("explode", 0, 2), ("boom", 0, 0), ("glass", 0.02, -4), ("sub", 0, 1)]:
    for d in [os.path.join(BANK, name + ".wav"), os.path.join(os.path.dirname(BANK), "gsfx", name + ".wav")]:
        if os.path.exists(d): put(dec(d), TB + dt, g); break
fade = np.ones(N); i = int((DUR - 0.6) * SR); fade[i:] = np.linspace(1, 0, N - i)
mix *= fade[:, None]
mix /= max(1e-9, np.abs(mix).max()) / 0.9
sf.write(OUT, mix.astype(np.float32), SR)
print("ok", OUT)
