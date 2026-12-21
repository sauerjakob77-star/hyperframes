"""Split Orbit 04 "Orbit Gates" - calm SFX mix from the simulation cue list (sound/events.json).
After the user's sound reference: a warm pad bed that opens up as the arena fills, soft swells while a swarm
hunts, a round sub pop + bubble + bell chord when a jaw bites, gentle pentatonic plinks on collisions, and one
loud hit when the arena breaks, then silence.
Run: node sound/events.cjs && python3 sound/mix.py <sfx-bank-dir> assets/sfx/mix.wav
"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
BANK, OUT = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
E = json.load(open(os.path.join(HERE, "events.json")))
SR = 48000; DUR = E["DUR"]; TB = E["TB"]; N = int(DUR * SR)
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

def bank(name):
    for d in [os.path.join(BANK, name + ".wav"), os.path.join(os.path.dirname(BANK), "sfx37", name + ".wav"), os.path.join(os.path.dirname(BANK), "gsfx", name + ".wav")]:
        if os.path.exists(d): return dec(d)
    raise SystemExit("missing " + name)
def noise_riser(dur):
    n = int(dur * SR); u = np.arange(n) / n
    x = rng.standard_normal(n); y = np.zeros(n); a = 0.0
    for k in range(0, n, 256):                  # a one-pole low-pass that opens up as it rises
        c = 0.02 + 0.5 * u[k] ** 2; seg = x[k:k + 256]; o = np.empty_like(seg)
        for m in range(len(seg)): a += c * (seg[m] - a); o[m] = a
        y[k:k + 256] = o
    return y * (0.15 + 0.85 * u ** 2) / (np.abs(y).max() + 1e-9)
def thump(f0=58):
    n = int(0.28 * SR); tt = np.arange(n) / SR
    f = f0 + 70 * np.exp(-tt / 0.03); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.tanh(2.2 * np.sin(ph)) * np.exp(-tt / 0.09) * (1 - np.exp(-tt / 0.002))

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "shared"))
import calmkit as ck
POP = bank("pop")
counts = E["counts"]; fps = E["fps"]
ev = E["ev"]
booms = [e for e in ev if e[1] == "boom"]
spawns = [e for e in ev if e[1] == "spawn"]
fill = lambda t: min(1.0, counts[min(len(counts) - 1, int(t * fps))] / 1350)

# ---- 1. the bed: a warm pad that opens up as the arena fills, gone just before the break
bed = ck.pad(TB + 0.2, lambda t: 0.15 + 0.85 * fill(t))
k = int(0.5 * SR); bed[-k:] *= np.linspace(1, 0, k)
put(bed, 0, -27)

# ---- 2. collisions: soft bells on a pentatonic scale, faster hits ring higher
last = -1
for e in ev:
    t, kind = e[0], e[1]
    if kind not in ("wall", "ring", "pair") or t > TB: continue
    gap = 0.11 - 0.07 * fill(t)
    if t - last < gap: continue
    last = t
    v = min(1.0, e[2] / 600); idx = min(len(ck.PENTA) - 1, int(v * 6 + rng.random() * 5))
    put(ck.plink(ck.PENTA[idx]), t, -28 + 4 * v - 3 * fill(t), pan=(rng.random() - 0.5) * 0.8)

# ---- 3. a ball slips through a gate: outer gate low, inner gate high - the climb toward the core
lastP = [-1, -1, -1]
for e in ev:
    t, kind = e[0], e[1]
    if kind != "pass" or t > TB: continue
    k = e[2]
    if t - lastP[k] < 0.18: continue
    lastP[k] = t
    put(ck.plink(ck.PENTA[3 + 3 * k], 0.7), t, -21 + 2 * k, pan=(rng.random() - 0.5) * 0.4)

# ---- 4. a wave streams in through the ports: a soft pop and a swell into the next burst;
#         in the last wave the hungry core drains the other colours with small bubbles
for w, sp in enumerate(spawns):
    t0 = sp[0]; t1 = next((b[0] for b in booms if b[0] > t0), TB)
    put(POP, t0, -18)
    put(ck.swell(max(0.3, t1 - t0), 110 * 2 ** ((w % 5) / 12)), t0, -28 + 0.3 * w)
lastE = -1
for e in ev:
    if e[1] != "eat" or e[0] > TB or e[0] - lastE < 0.06: continue
    lastE = e[0]; put(ck.bloop(300 + 200 * rng.random(), 140, 0.18), e[0], -22)

# ---- 5. the burst: round sub pop + bubble + a rising bell chord
for n_, b in enumerate(booms[:-1]):
    t = b[0]
    put(ck.soft_pop(170, 48, 0.8), t, -6)
    put(ck.bloop(340, 120, 0.35), t + 0.01, -12)
    for j, step in enumerate((0, 2, 4)):
        put(ck.plink(ck.PENTA[(n_ % 4) + step] * 0.5, 0.9), t + 0.06 * j, -20)

# ---- 6. the break: a short hush, then one loud hit and silence
for name, dt, g in [("explode", 0, 2), ("boom", 0, 0), ("sub", 0, 1)]:
    put(bank(name), TB + dt, g)
put(ck.soft_pop(120, 38, 1.6), TB, 0)
fade = np.ones(N); i = int((DUR - 0.6) * SR); fade[i:] = np.linspace(1, 0, N - i)
mix *= fade[:, None]
mix /= max(1e-9, np.abs(mix).max()) / 0.9
sf.write(OUT, mix.astype(np.float32), SR)
print("ok", OUT)
