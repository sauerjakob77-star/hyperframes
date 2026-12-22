"""Split Orbit 12 "The Press" - calm SFX mix from the simulation cue list (sound/events.json).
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
finalT = next(e[0] for e in ev if e[1] == "final")
fill = lambda t: min(1.0, counts[min(len(counts) - 1, int(t * fps))] / 2750)

# ---- 1. the bed: a warm pad that opens up as the arena fills, gone just before the break
bed = ck.pad(TB + 0.2, lambda t: 0.15 + 0.85 * fill(t))
k = int(0.5 * SR); bed[-k:] *= np.linspace(1, 0, k)
put(bed, 0, -27)

# ---- 2. collisions: soft bells, faster hits ring higher
last = -1
for e in ev:
    t, kind = e[0], e[1]
    if kind not in ("pair", "wall") or t > TB: continue
    gap = 0.14 - 0.08 * fill(t)
    if t - last < gap: continue
    last = t
    v = min(1.0, e[2] / 700); idx = min(len(ck.PENTA) - 1, int(v * 6 + rng.random() * 5))
    put(ck.plink(ck.PENTA[idx]), t, -30 + 4 * v - 3 * fill(t), pan=(rng.random() - 0.5) * 0.8)

# ---- 3. the press: a soft heavy thump on every slam; a hit adds a little cascade of pops (one per split, up to 7)
slams = [e for e in ev if e[1] == "slam" and e[0] <= TB]
esc = [e for e in ev if e[1] == "crush" and e[0] <= TB]
for s in slams:
    t = s[0]
    put(thump(52), t, -12)
    put(ck.soft_pop(140, 45, 0.5), t, -16)
    cr = [e for e in esc if abs(e[0] - t) < 0.02]
    if not cr:
        put(ck.plink(ck.PENTA[1], 0.5), t + 0.05, -26)  # a miss: just a light ring
        continue
    for k_ in range(min(7, len(cr))):
        e = cr[k_]; idx = min(len(ck.PENTA) - 1, 1 + min(7, int(e[3])))
        tk = t + 0.03 + k_ * 0.028
        put(ck.bloop(ck.PENTA[idx] * 0.75, ck.PENTA[idx] * 0.5, 0.2), tk, -19, pan=(rng.random() - 0.5) * 0.9)
    if s[4] <= 6: put(ck.plink(ck.PENTA[2 + s[4] % 5] * 2, 0.8), t + 0.04, -17)

# ---- 3b. the inlet: soft bubbly blips while the doubled balls shoot in
lastI = -1
for e in ev:
    if e[1] != "in" or e[0] > TB: continue
    if e[0] - lastI < 0.09: continue
    lastI = e[0]
    f0 = ck.PENTA[min(len(ck.PENTA) - 1, 3 + int(rng.random() * 4))]
    put(ck.bloop(f0, f0 * 0.6, 0.12), e[0], -27 + 3 * min(1, e[2] / 6), pan=-0.6)

# ---- 4. the packed disc swells into the break
put(ck.swell(max(0.5, TB - finalT + 0.6), 98), finalT - 0.6, -20)

# ---- 5. the break: a short hush, then one loud hit and silence
for name, dt, g in [("explode", 0, 2), ("boom", 0, 0), ("sub", 0, 1)]:
    put(bank(name), TB + dt, g)
put(ck.soft_pop(120, 38, 1.6), TB, 0)
fade = np.ones(N); i = int((DUR - 0.6) * SR); fade[i:] = np.linspace(1, 0, N - i)
mix *= fade[:, None]
mix /= max(1e-9, np.abs(mix).max()) / 0.9
sf.write(OUT, mix.astype(np.float32), SR)
print("ok", OUT)
