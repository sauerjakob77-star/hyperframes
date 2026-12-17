"""Synthesise every sound effect for the Pip short from code (numpy only).

Run:  python3 sound/make_sfx.py
Writes assets/sfx/*.wav (44.1 kHz mono, 16-bit) and prints the <audio> tags
for index.html. Deterministic: all noise comes from a fixed seed.
"""

import os
import wave

import numpy as np

SR = 44100
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "sfx")
rng = np.random.default_rng(20261201)


# ---------------------------------------------------------------- helpers
def t_axis(dur):
    return np.arange(int(dur * SR)) / SR


def osc(freq, wave_="sine"):
    """freq: array of instantaneous frequencies (Hz)."""
    ph = 2 * np.pi * np.cumsum(freq) / SR
    if wave_ == "sine":
        return np.sin(ph)
    if wave_ == "saw":
        return 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    if wave_ == "square":
        return np.tanh(4 * np.sin(ph))
    if wave_ == "tri":
        return 2 * np.abs(2 * ((ph / (2 * np.pi)) % 1.0) - 1) - 1
    raise ValueError(wave_)


def env_ad(n, attack, decay_tau):
    t = np.arange(n) / SR
    a = np.clip(t / max(attack, 1e-4), 0, 1)
    d = np.exp(-np.maximum(t - attack, 0) / decay_tau)
    return a * d


def fade(x, fin=0.003, fout=0.01):
    n = len(x)
    i = min(int(fin * SR), n)
    o = min(int(fout * SR), n)
    x = x.copy()
    if i:
        x[:i] *= np.linspace(0, 1, i)
    if o:
        x[-o:] *= np.linspace(1, 0, o)
    return x


def lowpass(x, cutoff):
    """One-pole low-pass; cutoff may be scalar or per-sample array."""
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


def noise(dur):
    return rng.standard_normal(int(dur * SR))


def place(buf, sig, at):
    i = int(at * SR)
    end = min(len(buf), i + len(sig))
    buf[i:end] += sig[: end - i]


def note(name):
    names = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
    pitch, octave = name[:-1], int(name[-1])
    midi = 12 * (octave + 1) + names[pitch]
    return 440.0 * 2 ** ((midi - 69) / 12)


def marimba(f, dur=0.45):
    t = t_axis(dur)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.03)
    return x * env_ad(len(t), 0.002, 0.12)


def bell(f, dur=0.9):
    t = t_axis(dur)
    x = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.15)
    x += 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.06)
    return x * env_ad(len(t), 0.002, 0.28)


def save(name, x, peak_db=-3.0):
    x = fade(np.asarray(x, dtype=float))
    peak = np.max(np.abs(x)) or 1.0
    x = x / peak * 10 ** (peak_db / 20)
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((x * 32767).astype("<i2").tobytes())
    return len(x) / SR


# ---------------------------------------------------------------- voice
FORMANTS = {"a": (800, 1250), "e": (450, 2100), "i": (320, 2500), "o": (520, 900), "u": (350, 800)}


def syllable(f0_start, f0_end, vowel, dur, bright=1.0, grit=0.0):
    t = t_axis(dur)
    f0 = np.linspace(f0_start, f0_end, len(t)) * (1 + 0.012 * np.sin(2 * np.pi * 6 * t))
    ph = 2 * np.pi * np.cumsum(f0) / SR
    f1, f2 = FORMANTS[vowel]
    x = np.zeros_like(t)
    for k in range(1, 24):
        fk = k * f0.mean()
        if fk > 6000:
            break
        amp = np.exp(-(((fk - f1) / 260) ** 2)) + 0.7 * np.exp(-(((fk - f2) / 380) ** 2)) + 0.08 * bright / k
        x += amp * np.sin(k * ph)
    if grit:
        x = np.tanh(x * (1 + 3 * grit))
    return x * env_ad(len(t), 0.012, dur * 0.55)


def speech(parts, gap=0.02):
    """parts: list of (f0_start, f0_end, vowel, dur, kwargs)."""
    out = []
    for p in parts:
        f0s, f0e, v, d = p[:4]
        kw = p[4] if len(p) > 4 else {}
        out.append(syllable(f0s, f0e, v, d, **kw))
        out.append(np.zeros(int(gap * SR)))
    return np.concatenate(out)


# ---------------------------------------------------------------- sounds
def ring_boss():
    dur = 2.75
    t = t_axis(dur)
    gate = ((t % 0.5) < 0.34).astype(float)
    gate = lowpass(gate, 60)
    buzz = osc(np.full(len(t), 165.0), "square") * (0.6 + 0.4 * np.sin(2 * np.pi * 33 * t))
    buzz = lowpass(buzz, 1800) * gate * 0.55
    x = buzz
    for i, n in enumerate(["E4", "C4"] * 3):
        place(x, 0.8 * marimba(note(n)), i * 0.5)
    return x


def ring_bff():
    t = t_axis(0.6)
    buzz = lowpass(osc(np.full(len(t), 175.0), "square"), 1800) * 0.4
    for i, n in enumerate(["C6", "E6", "G6", "C7"]):
        place(buzz, 0.9 * marimba(note(n), 0.3), i * 0.1)
    return buzz


def alert():
    t = t_axis(0.3)
    f = 320 + 700 * (1 - np.exp(-t / 0.05)) + 30 * np.sin(2 * np.pi * 25 * t)
    return osc(f, "tri") * env_ad(len(t), 0.003, 0.09)


def rage():
    t = t_axis(0.75)
    f = 85 + 25 * np.sin(2 * np.pi * 3 * t)
    x = osc(f, "saw") + 0.6 * osc(f * 1.51, "saw")
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 13 * t)
    x = np.tanh(2.5 * x)
    x = lowpass(x, 2200) + 0.3 * lowpass(noise(0.75), 400)
    return x * env_ad(len(t), 0.04, 0.35)


def steam(seed_shift=0):
    dur = 0.65
    t = t_axis(dur)
    hiss = highpass(noise(dur), 2500)
    whistle = 0.35 * np.sin(2 * np.pi * np.cumsum(2700 + 500 * t / dur + seed_shift) / SR)
    return (hiss * 0.6 + whistle) * env_ad(len(t), 0.03, 0.22)


def breath():
    dur = 0.36
    t = t_axis(dur)
    x = lowpass(noise(dur), 900 + 900 * t / dur)
    return x * np.clip(t / dur, 0, 1) ** 1.6


def pop(f0=650):
    t = t_axis(0.09)
    f = f0 * (1 + 1.2 * (1 - np.exp(-t / 0.015)))
    return osc(f) * env_ad(len(t), 0.001, 0.025)


def click():
    t = t_axis(0.12)
    tick = highpass(noise(0.12), 3000) * np.exp(-t / 0.004)
    thunk = np.sin(2 * np.pi * 140 * t) * np.exp(-t / 0.03)
    return 0.7 * tick + thunk


def chime():
    x = np.zeros(int(0.95 * SR))
    for i, n in enumerate(["G6", "B6", "D7", "G7"]):
        place(x, bell(note(n), 0.8), i * 0.05)
    return x


def sparks():
    dur = 0.18
    x = np.zeros(int(dur * SR))
    for _ in range(14):
        at = rng.uniform(0, dur - 0.012)
        b = highpass(noise(0.01), 4000) * np.exp(-np.arange(int(0.01 * SR)) / SR / 0.002)
        place(x, b * rng.uniform(0.5, 1.0), at)
    t = t_axis(dur)
    x += 0.25 * osc(np.full(len(t), 120.0), "square") * np.exp(-t / 0.06)
    return x


def sad_trombone():
    parts = [("A#3", 0.15), ("A3", 0.15), ("G#3", 0.15), ("G3", 0.5)]
    out = []
    for i, (n, d) in enumerate(parts):
        t = t_axis(d)
        vib = 1 + (0.03 * np.sin(2 * np.pi * 6 * t) if i == 3 else 0)
        f = note(n) * vib * (1 - 0.06 * t / d if i == 3 else np.ones_like(t))
        x = lowpass(osc(f, "saw"), 1400)
        x *= env_ad(len(t), 0.02, d * 0.9)
        out.append(x)
    return np.concatenate(out)


def whoosh(rise=True):
    dur = 0.32
    t = t_axis(dur)
    cut = 400 + 4000 * (t / dur if rise else (1 - t / dur))
    x = lowpass(noise(dur), cut)
    return x * np.sin(np.pi * t / dur) ** 2


def slide_up():
    t = t_axis(0.32)
    f = 480 * (1800 / 480) ** (t / 0.32) * (1 + 0.02 * np.sin(2 * np.pi * 7 * t))
    return (osc(f) + 0.15 * osc(f * 2)) * env_ad(len(t), 0.01, 0.4)


def boing(base=230):
    t = t_axis(0.34)
    f = base + 160 * np.sin(2 * np.pi * 16 * t) * np.exp(-t / 0.09) + 90 * t / 0.34
    return osc(f, "tri") * env_ad(len(t), 0.002, 0.12)


def thump():
    t = t_axis(0.2)
    f = 110 * np.exp(-t / 0.05) + 55
    return osc(f) * np.exp(-t / 0.05) + 0.3 * lowpass(noise(0.2), 900) * np.exp(-t / 0.015)


def twinkle():
    x = np.zeros(int(0.9 * SR))
    for i in range(7):
        f = rng.choice([note("E7"), note("G7"), note("B7"), note("D8")])
        place(x, 0.5 * bell(f, 0.35), i * 0.09)
    return x


def voice_boss():
    # "How can | I help | you?" — sugary, high, sing-song
    w1 = speech([(560, 620, "a", 0.08), (620, 560, "a", 0.08)])
    w2 = speech([(600, 680, "a", 0.08), (680, 620, "e", 0.1)])
    w3 = speech([(600, 760, "u", 0.16)])
    x = np.zeros(int(1.05 * SR))
    place(x, w1, 0.0)
    place(x, w2, 0.35)
    place(x, w3, 0.75)
    return x


def voice_bff():
    # "WHAT DO YOU WANT?!" — loud, gritty, rising
    return speech(
        [
            (300, 330, "o", 0.14, {"grit": 0.6}),
            (320, 340, "u", 0.11, {"grit": 0.6}),
            (330, 350, "u", 0.11, {"grit": 0.6}),
            (340, 470, "a", 0.26, {"grit": 0.8}),
        ],
        gap=0.03,
    )


def voice_chat():
    # excited chatter + laugh, matching the talk/yell mouth flaps 8.5–9.4
    x = np.zeros(int(1.0 * SR))
    place(x, speech([(380, 420, "a", 0.09), (420, 380, "e", 0.08)]), 0.0)
    place(x, speech([(460, 420, "a", 0.08), (440, 400, "a", 0.08), (420, 380, "a", 0.08)], gap=0.04), 0.2)
    place(x, speech([(400, 440, "o", 0.09), (440, 400, "e", 0.08)]), 0.4)
    place(x, speech([(480, 430, "a", 0.08), (450, 410, "a", 0.08), (430, 390, "a", 0.1)], gap=0.04), 0.6)
    return x


# ---------------------------------------------------------------- build
FRAME = 1 / 30
SOUNDS = {
    "ring-boss": ring_boss,
    "ring-bff": ring_bff,
    "alert": alert,
    "rage": rage,
    "steam-a": lambda: steam(0),
    "steam-b": lambda: steam(300),
    "breath": breath,
    "pop-a": lambda: pop(650),
    "pop-b": lambda: pop(480),
    "click": click,
    "chime": chime,
    "sparks": sparks,
    "sad": sad_trombone,
    "whoosh-a": lambda: whoosh(True),
    "whoosh-b": lambda: whoosh(False),
    "slide": slide_up,
    "boing-a": lambda: boing(220),
    "boing-b": lambda: boing(250),
    "boing-c": lambda: boing(280),
    "thump": thump,
    "twinkle": twinkle,
    "voice-boss": voice_boss,
    "voice-bff": voice_bff,
    "voice-chat": voice_chat,
}

# (sound, picture time in s, volume)
CUES = [
    ("ring-boss", 1.0, 0.8),
    ("alert", 1.15, 0.7),
    ("rage", 1.6, 0.75),
    ("steam-a", 1.8, 0.45),
    ("steam-b", 2.55, 0.45),
    ("breath", 3.3, 0.5),
    ("click", 3.8, 0.6),
    ("chime", 4.1, 0.55),
    ("pop-a", 4.3, 0.6),
    ("sparks", 4.3, 0.5),
    ("voice-boss", 4.45, 0.9),
    ("sparks", 4.85, 0.5),
    ("sparks", 5.3, 0.5),
    ("sad", 5.7, 0.6),
    ("click", 5.88, 0.6),
    ("whoosh-a", 6.0, 0.45),
    ("ring-bff", 6.35, 0.75),
    ("slide", 6.65, 0.6),
    ("boing-a", 6.9, 0.6),
    ("twinkle", 6.9, 0.4),
    ("pop-b", 6.95, 0.6),
    ("voice-bff", 6.97, 1.0),
    ("thump", 7.25, 0.7),
    ("boing-b", 7.45, 0.6),
    ("thump", 7.8, 0.7),
    ("boing-c", 8.0, 0.6),
    ("thump", 8.35, 0.7),
    ("voice-chat", 8.5, 0.8),
    ("click", 9.8, 0.6),
    ("whoosh-b", 10.45, 0.45),
]


def main():
    durs = {name: save(name, fn()) for name, fn in SOUNDS.items()}
    lanes_end = []
    tags = []
    for i, (name, at, vol) in enumerate(CUES):
        start = round(at + FRAME, 3)
        dur = round(durs[name], 3)
        lane = next((k for k, e in enumerate(lanes_end) if e <= start), None)
        if lane is None:
            lanes_end.append(0)
            lane = len(lanes_end) - 1
        lanes_end[lane] = start + dur
        tags.append(
            f'      <audio id="sfx-{i:02d}-{name}" src="assets/sfx/{name}.wav" '
            f'data-start="{start}" data-duration="{dur}" data-track-index="{lane + 1}" '
            f'data-volume="{round(vol * 0.78, 3)}"></audio>'
        )
    print("\n".join(tags))


if __name__ == "__main__":
    main()
