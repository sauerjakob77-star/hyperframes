"""Synthesise every sound effect for "Papas Kuchen" from code (numpy only).

Run:  python3 sound/make_sfx.py > /tmp/tags.html
Writes assets/sfx/*.wav (44.1 kHz mono, 16-bit) and prints the <audio> tags
for index.html. Deterministic: all noise comes from a fixed seed.
"""

import os
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "sfx")
rng = np.random.default_rng(1712)
MASTER = 1.2


# ---------------------------------------------------------------- helpers
def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def osc(freq, kind="sine"):
    freq = np.asarray(freq, dtype=float)
    ph = 2 * np.pi * np.cumsum(freq) / SR
    if kind == "sine":
        return np.sin(ph)
    if kind == "saw":
        return 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    if kind == "tri":
        return 2 * np.abs(2 * ((ph / (2 * np.pi)) % 1.0) - 1) - 1
    if kind == "square":
        return np.tanh(4 * np.sin(ph))
    raise ValueError(kind)


def env_ad(n, attack, decay):
    t = np.arange(n) / SR
    return np.clip(t / max(attack, 1e-4), 0, 1) * np.exp(-np.maximum(t - attack, 0) / decay)


def fade(x, fin=0.003, fout=0.012):
    x = x.copy()
    i, o = min(int(fin * SR), len(x)), min(int(fout * SR), len(x))
    if i:
        x[:i] *= np.linspace(0, 1, i)
    if o:
        x[-o:] *= np.linspace(1, 0, o)
    return x


def lowpass(x, cutoff):
    c = np.broadcast_to(np.asarray(cutoff, dtype=float), x.shape)
    a = 1 - np.exp(-2 * np.pi * c / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def bandpass(x, lo, hi):
    return lowpass(highpass(x, lo), hi)


def noise(dur):
    return rng.standard_normal(int(dur * SR))


def place(buf, sig, at):
    i = int(at * SR)
    end = min(len(buf), i + len(sig))
    if end > i:
        buf[i:end] += sig[: end - i]


def save(name, x, peak_db=-3.0):
    x = fade(np.asarray(x, dtype=float))
    x = x / (np.max(np.abs(x)) or 1.0) * 10 ** (peak_db / 20)
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    return len(x) / SR


# ---------------------------------------------------------------- voice (cartoon gibberish)
FORMANTS = {"a": (800, 1250), "e": (450, 2100), "i": (320, 2500), "o": (520, 900), "u": (350, 800), "m": (250, 900)}


def syllable(f0a, f0b, vowel, dur, grit=0.0, breath=0.0):
    t = t_axis(dur)
    f0 = np.linspace(f0a, f0b, len(t)) * (1 + 0.015 * np.sin(2 * np.pi * 5.5 * t))
    ph = 2 * np.pi * np.cumsum(f0) / SR
    f1, f2 = FORMANTS[vowel]
    x = np.zeros_like(t)
    for k in range(1, 26):
        fk = k * f0.mean()
        if fk > 6000:
            break
        amp = np.exp(-(((fk - f1) / 240) ** 2)) + 0.6 * np.exp(-(((fk - f2) / 360) ** 2)) + 0.05 / k
        if vowel == "m":
            amp *= 1.5 if k == 1 else 0.25
        x += amp * np.sin(k * ph)
    if grit:
        x = np.tanh(x * (1 + 3 * grit))
    if breath:
        x += breath * bandpass(noise(dur), 800, 4000) * 2
    return x * env_ad(len(t), 0.015, dur * 0.6)


def speech(parts, gap=0.03):
    out = []
    for p in parts:
        out.append(syllable(*p[:4], **(p[4] if len(p) > 4 else {})))
        out.append(np.zeros(int(gap * SR)))
    return np.concatenate(out)


# ---------------------------------------------------------------- sounds
def sizzle(dur=2.6):
    """Burnt cake still crackling: sparse pops over a soft hiss."""
    x = 0.15 * bandpass(noise(dur), 2500, 7000)
    for _ in range(int(dur * 22)):
        at = rng.uniform(0, dur - 0.01)
        b = highpass(noise(0.008), 3000) * np.exp(-np.arange(int(0.008 * SR)) / SR / 0.0015)
        place(x, b * rng.uniform(0.3, 1.0), at)
    t = t_axis(dur)
    return x * np.minimum(1, t / 0.2)


def tada():
    """Dad's proud fanfare: two brassy stabs (saw + low-pass), the second held."""
    x = np.zeros(int(1.0 * SR))
    for at, notes, d in [(0.0, (392, 494, 587), 0.14), (0.18, (523, 659, 784), 0.7)]:
        t = t_axis(d)
        chord = sum(osc(np.full(len(t), f) * (1 + 0.004 * np.sin(2 * np.pi * 5 * t)), "saw") for f in notes)
        cut = 800 + 2600 * np.exp(-t / 0.12)
        place(x, lowpass(chord, cut) * env_ad(len(t), 0.02, d * 0.7), at)
    return x


def thud():
    t = t_axis(0.35)
    body = np.sin(2 * np.pi * (70 + 60 * np.exp(-t / 0.03)) * t) * np.exp(-t / 0.09)
    crunch = bandpass(noise(0.35), 600, 3500) * np.exp(-t / 0.04)
    plate = 0.25 * np.sin(2 * np.pi * 2350 * t) * np.exp(-t / 0.12)
    return body + 0.5 * crunch + plate


def clink():
    t = t_axis(0.25)
    return (np.sin(2 * np.pi * 3100 * t) + 0.6 * np.sin(2 * np.pi * 4870 * t)) * np.exp(-t / 0.05)


def chomp():
    t = t_axis(0.12)
    return bandpass(noise(0.12), 300, 2500) * np.exp(-t / 0.025) + 0.6 * np.sin(2 * np.pi * 140 * t) * np.exp(-t / 0.03)


def crunch_chew(dur, rate=2.4, hardness=1.0):
    """Crunchy chewing of a charcoal cake: one gritty burst per chew."""
    x = np.zeros(int(dur * SR))
    n = int(dur * rate) + 1
    for i in range(n):
        at = 0.03 + i / rate + rng.uniform(0, 0.02)
        if at < 0 or at > dur - 0.05:
            continue
        b = np.zeros(int(0.14 * SR))
        for _ in range(int(18 * hardness)):
            g = highpass(noise(0.006), 1800) * np.exp(-np.arange(int(0.006 * SR)) / SR / 0.0012)
            place(b, g * rng.uniform(0.3, 1.0), rng.uniform(0, 0.12))
        place(x, b, at)
    return x


def gulp():
    t = t_axis(0.22)
    f = 180 + 260 * np.exp(-((t - 0.07) / 0.04) ** 2)
    return osc(f) * env_ad(len(t), 0.01, 0.07)


def forced_mmhm():
    # "Mm-HMM!" — tight, too-high, too-cheerful
    return speech([(330, 360, "m", 0.12), (380, 470, "m", 0.22, {"grit": 0.2})], gap=0.06)


def sting():
    """Uh-oh realisation: a low muted 'bwomp' (falling tri + soft noise)."""
    t = t_axis(0.55)
    f = 220 * (0.6 ** (t / 0.55))
    return lowpass(osc(f, "tri"), 1200) * env_ad(len(t), 0.02, 0.28)


def hurk():
    return speech([(260, 180, "u", 0.14, {"grit": 0.7, "breath": 0.3})])


def pfft():
    t = t_axis(0.3)
    x = bandpass(noise(0.3), 700, 5000) * env_ad(len(t), 0.005, 0.08)
    x += 0.4 * lowpass(osc(np.full(len(t), 95.0), "saw"), 600) * env_ad(len(t), 0.005, 0.06)
    return x


def bleh():
    return speech([(300, 240, "e", 0.32, {"grit": 0.5, "breath": 0.15})])


def sniffs():
    x = np.zeros(int(0.6 * SR))
    for i in range(4):
        d = 0.09
        t = t_axis(d)
        s = bandpass(noise(d), 1500, 6000) * np.sin(np.pi * t / d) ** 2
        place(x, s, i * 0.14)
    return x


def whine():
    t = t_axis(0.75)
    f = 900 - 350 * t / 0.75 + 30 * np.sin(2 * np.pi * 7 * t)
    x = osc(f) + 0.3 * osc(f * 2)
    return lowpass(x, 3000) * env_ad(len(t), 0.06, 0.35)


def flop():
    t = t_axis(0.25)
    return lowpass(noise(0.25), 500) * np.exp(-t / 0.05) + 0.5 * np.sin(2 * np.pi * 85 * t) * np.exp(-t / 0.06)


def hmph():
    return speech([(170, 150, "m", 0.2, {"breath": 0.25})])


def mmm_yum():
    # smug "Mmmm~" while chewing
    return speech([(150, 175, "m", 0.35), (175, 160, "m", 0.35)], gap=0.0)


def squeak():
    t = t_axis(0.22)
    f = 900 + 1300 * (t / 0.22)
    return osc(f) * env_ad(len(t), 0.01, 0.1)


def hehe():
    return speech([(260, 250, "e", 0.09, {"breath": 0.2}), (250, 240, "e", 0.09, {"breath": 0.2})], gap=0.06)


def scrape():
    t = t_axis(0.5)
    x = bandpass(noise(0.5), 900, 3200) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))
    return x * np.sin(np.pi * t / 0.5)


def scramble():
    x = np.zeros(int(0.9 * SR))
    for i in range(12):
        d = 0.03
        t = t_axis(d)
        place(x, highpass(noise(d), 1200) * np.exp(-t / 0.006) * (1 - i / 14), i * 0.07)
    t = t_axis(0.9)
    x += 0.35 * lowpass(noise(0.9), 1500 + 2500 * t / 0.9) * np.sin(np.pi * t / 0.9)
    return x


def laugh(f0=300, n=6, seed_off=0.0):
    parts = []
    for i in range(n):
        f = f0 * (1.08 - 0.03 * i) + seed_off
        parts.append((f, f * 0.92, "a", 0.08, {"breath": 0.35}))
    return speech(parts, gap=0.05)


SOUNDS = {
    "sizzle": sizzle,
    "tada": tada,
    "thud": thud,
    "clink": clink,
    "chomp": chomp,
    "crunch-mom": lambda: crunch_chew(0.75, 2.4, 1.0),
    "gulp": gulp,
    "mmhm": forced_mmhm,
    "crunch-kid": lambda: crunch_chew(0.45, 2.4, 1.2),
    "sting": sting,
    "hurk": hurk,
    "pfft": pfft,
    "bleh": bleh,
    "sniffs": sniffs,
    "whine": whine,
    "flop": flop,
    "hmph": hmph,
    "crunch-dad": lambda: crunch_chew(0.75, 2.4, 1.4),
    "mmm": mmm_yum,
    "squeak": squeak,
    "hehe": hehe,
    "scrape": scrape,
    "scramble": scramble,
    "laugh-mom": lambda: laugh(330, 6),
    "laugh-kid": lambda: laugh(430, 7, 10),
}

FRAME = 1 / 30
# (sound, picture time, volume)
CUES = [
    ("sizzle", 0.0, 0.35),
    ("tada", 0.55, 0.55),
    ("thud", 2.75, 0.9),
    ("clink", 4.22, 0.45),
    ("chomp", 4.25, 0.7),
    ("crunch-mom", 4.42, 0.75),
    ("gulp", 5.2, 0.6),
    ("mmhm", 5.72, 0.8),
    ("clink", 7.24, 0.45),
    ("chomp", 7.27, 0.7),
    ("crunch-kid", 7.4, 0.8),
    ("sting", 7.85, 0.6),
    ("hurk", 8.38, 0.7),
    ("pfft", 8.55, 0.85),
    ("bleh", 8.92, 0.75),
    ("sniffs", 9.95, 0.6),
    ("whine", 10.9, 0.55),
    ("flop", 11.72, 0.6),
    ("hmph", 12.2, 0.7),
    ("clink", 12.96, 0.45),
    ("chomp", 13.0, 0.75),
    ("crunch-dad", 13.15, 0.85),
    ("mmm", 13.2, 0.45),
    ("gulp", 14.15, 0.6),
    ("squeak", 14.35, 0.5),
    ("hehe", 14.9, 0.7),
    ("scrape", 16.0, 0.5),
    ("scramble", 16.48, 0.6),
    ("laugh-mom", 16.8, 0.6),
    ("laugh-kid", 16.88, 0.55),
]


def main():
    durs = {name: save(name, fn()) for name, fn in SOUNDS.items()}
    lanes = []
    tags = []
    for i, (name, at, vol) in enumerate(CUES):
        start = round(at + FRAME, 3)
        dur = round(min(durs[name], 17.5 - start), 3)
        lane = next((k for k, e in enumerate(lanes) if e <= start), None)
        if lane is None:
            lanes.append(0)
            lane = len(lanes) - 1
        lanes[lane] = start + dur
        tags.append(
            f'      <audio id="sfx-{i:02d}-{name}" src="assets/sfx/{name}.wav" data-start="{start}" '
            f'data-duration="{dur}" data-track-index="{lane + 1}" data-volume="{round(vol * MASTER, 3)}"></audio>'
        )
    print("\n".join(tags))


if __name__ == "__main__":
    main()
