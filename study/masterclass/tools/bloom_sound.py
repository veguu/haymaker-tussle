"""Bloom's sound: one soft instrument, one key, and notes that climb while the flower grows.

Learned from Valorant's Mystbloom (the owner's reference): its sounds are notes with soft starts and long tails, every kill in a
row plays a higher one, and nearly nothing is above 5 kHz. The sources are ElevenLabs takes (a kalimba note, a breeze, a choir chord).
python tools/bloom_sound.py  ->  out/sfx/mix.wav
"""
import wave
import numpy as np

SR = 48000
LENGTH = 7.0
E = {n: 440 * 2 ** ((m - 69) / 12) for n, m in dict(E2=40, B2=47, E3=52, Fs3=54, Gs3=56, B3=59, E4=64, Fs4=66, Gs4=68, B4=71, Cs5=73, E5=76, Fs5=78, Gs5=80, B5=83, E6=88, Gs6=92).items()}


def load(name):
    w = wave.open("out/sfx/%s.wav" % name)
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    x = np.interp(np.arange(0, len(x), w.getframerate() / SR), np.arange(len(x)), x)
    loud = np.abs(x) > 0.02 * np.abs(x).max()
    return x[max(0, int(loud.argmax()) - 200) :] / np.abs(x).max()


def pitch(x):
    """the note a take really plays"""
    s = np.abs(np.fft.rfft(x[:SR] * np.hanning(len(x[:SR])), SR * 4))
    s[: 100 * 4] = 0
    return s.argmax() / 4


def band(x, lo=None, hi=None, soft=1.0):
    """keep what lies between lo and hi, with gentle edges"""
    f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6
    g = np.ones_like(f)
    if lo:
        g *= 1 / (1 + (lo / f) ** (4 * soft))
    if hi:
        g *= 1 / (1 + (f / hi) ** (4 * soft))
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


KAL, AIR, CHOIR, PURE = load("kal2"), load("breeze2"), load("glow1"), load("note2")
KAL_HZ, PURE_HZ = pitch(KAL), pitch(PURE)
mix = np.zeros((int(LENGTH * SR), 2))


def put(x, frame, volume, pan=0.0, peak=None):
    """lay a sound in at a frame of the film (60 a second). peak = the frame its loudest moment should land on instead"""
    at = int(frame / 60 * SR)
    if peak is not None:
        env = np.convolve(np.abs(x), np.ones(2400) / 2400, "same")
        at = int(peak / 60 * SR) - int(env.argmax())
    if at < 0:
        x, at = x[-at:], 0
    x = x[: len(mix) - at]
    mix[at : at + len(x), 0] += x * volume * np.sqrt(0.5 * (1 - pan))
    mix[at : at + len(x), 1] += x * volume * np.sqrt(0.5 * (1 + pan))


def note(name, frame, volume, pan=0.0, hi=4200, start=0.004, src=None):
    x, hz = (KAL, KAL_HZ) if src is None else src
    k = E[name] / hz
    y = np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)
    ramp = np.minimum(1, np.arange(len(y)) / (start * SR))
    # a kalimba's bright overtone (6.3 times its note) is in no scale: fine alone, sour in a chord
    put(band(y * ramp, hi=min(hi, 3.6 * E[name])), frame, volume, pan)


# the touch, then the seed: each one higher than the last
note("E4", 25, 0.62, 0.1)
note("Gs4", 48, 0.5)
note("B4", 70, 0.56)
# seven petals, seven notes up the scale, with the air they push
for i, n in enumerate(("E4", "Fs4", "Gs4", "B4", "Cs5", "E5", "Gs5")):
    note(n, 88 + 4.2 * i, 0.3 + 0.025 * i, (-1) ** i * 0.1 * i / 2, hi=3600)
put(AIR, 0, 0.2, peak=122)
# it shuts: low and cushioned
note("E3", 137, 0.5, hi=1200, start=0.02)
note("B3", 138, 0.26, hi=1500, start=0.02)
# the light inside: a soft low pulse that climbs, then the whole garden breathes in
for n, f, v in (("E3", 146, 0.24), ("Fs3", 158, 0.28), ("Gs3", 167, 0.32), ("B3", 174, 0.36)):
    note(n, f, v, hi=900, start=0.015)
breath = AIR[::-1][-int(0.85 * SR) :] * np.linspace(0, 1, int(0.85 * SR)) ** 1.5
breath[-600:] *= np.linspace(1, 0, 600)
put(breath, 179 - 51, 0.3)
# it opens: one warm chord rolled upwards, a soft deep floor under it, a sigh of air and a choir that fades for two seconds
note("E2", 179, 0.85, hi=420, start=0.012)
for i, n in enumerate(("E3", "B3", "E4", "Gs4", "B4", "E5", "Gs5")):
    note(n, 179.5 + 0.9 * i, 0.5 - 0.035 * i, (i - 3) * 0.12)
put(AIR, 0, 0.5, peak=187)
choir = CHOIR * np.minimum(1, np.arange(len(CHOIR)) / (0.05 * SR))
put(band(choir, lo=120, hi=3800), 180, 0.3)
for i, n in enumerate(("B5", "E6", "Gs6")):  # a little shimmer on top, all in the chord
    note(n, 184 + 3 * i, 0.07, (-1) ** i * 0.5, hi=6000, src=(PURE, PURE_HZ))
# the lights drift down like lanterns
for n, f, v, p in (("B5", 216, 0.1, -0.5), ("Gs5", 229, 0.11, 0.4), ("E5", 243, 0.12, -0.3), ("B4", 258, 0.13, 0.2)):
    note(n, f, v, p, start=0.01)
# the last one lands in the hand: the first note again, an octave up
note("E5", 282, 0.42, 0.15, start=0.008)
note("E5", 282, 0.14, 0.15, src=(PURE, PURE_HZ))

# a little room, so it all stands in the same garden
rng = np.random.RandomState(3)
n = int(1.6 * SR)
wet = np.zeros_like(mix)
for c in (0, 1):
    ir = band(rng.randn(n) * np.exp(-np.arange(n) / (0.36 * SR)), lo=200, hi=2600)
    ir[: int(0.012 * SR)] = 0
    ir /= np.sqrt((ir**2).sum())
    size = len(mix) + n
    wet[:, c] = np.fft.irfft(np.fft.rfft(mix[:, c], size) * np.fft.rfft(ir, size), size)[: len(mix)]
mix = mix + 0.3 * wet
mix = np.tanh(mix / np.abs(mix).max() * 1.15) * 0.82
fade = int(0.8 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.5
with wave.open("out/sfx/mix.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((mix * 32767).astype(np.int16).tobytes())
print("kalimba plays %.1f Hz" % KAL_HZ)
