"""Bloom's sound: seven moments, five kinds of sound, silence in between, and only the bloom is loud.

Two versions were turned down: one rough (a flower with a creak and a boom), one with about thirty notes of a single instrument
("wayyy too much going on", "too loud", "all the sounds are way too similar"). Real Roblox cutscenes play about one sound a
second, each a different kind of noise. Check with tools/cues.py. The takes are from ElevenLabs.
python tools/bloom_sound.py  ->  out/sfx/mix.wav
"""
import wave
import numpy as np

SR, LENGTH = 48000, 7.0
mix = np.zeros((int(LENGTH * SR), 2))


def load(name):
    w = wave.open("out/sfx/%s.wav" % name)
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    return np.interp(np.arange(0, len(x), w.getframerate() / SR), np.arange(len(x)), x)


def band(x, lo=None, hi=None, order=4):
    f = np.fft.rfftfreq(len(x), 1 / SR) + 1e-6
    g = np.ones_like(f)
    if lo:
        g /= 1 + (lo / f) ** order
    if hi:
        g /= 1 + (f / hi) ** order
    return np.fft.irfft(np.fft.rfft(x) * g, len(x))


def pitch(x, k):
    return np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)


def tail(x, seconds, gone):
    """let it ring for a while, then get out of the way"""
    n = int((seconds + gone) * SR)
    x = np.pad(x, (0, max(0, n - len(x))))[:n].copy()
    x[int(seconds * SR) :] *= np.cos(np.linspace(0, np.pi / 2, n - int(seconds * SR)))
    return x


def put(x, frame, db, silent_before=None):
    """its loudest moment lands on that frame of the film (60 a second), at that level"""
    env = np.sqrt(np.convolve(x**2, np.ones(960) / 960, "same"))
    top = int(env.argmax())
    at = int(frame / 60 * SR) - top
    x = x / np.abs(x).max() * 10 ** (db / 20)
    if at < 0:
        x, at = x[-at:], 0
    x = x[: len(mix) - at].copy()
    if silent_before is not None:  # nothing may leak into the quiet before it
        k = int(silent_before / 60 * SR) - at
        if k > 0:
            x[:k] = 0
            x[k : k + 720] *= np.linspace(0, 1, 720)
    mix[at : at + len(x)] += x[:, None]


# 1 a chime: the seed. It comes back once, at the very end, so the ear knows it is the same thing
chime = tail(pitch(load("kal3"), 2.0), 0.45, 0.5)
# 2 a heartbeat: the only low sound before the flower opens (bent a little, so small speakers can play it)
heart = band(np.tanh(load("heart1")[: int(0.3 * SR)] * 2.5), hi=420)
# 3 leaves: the only rustle
leaves = band(pitch(load("leaf2"), 0.62), lo=250, hi=4200)
# 4 a soft clap: the only short, dry one
clap = band(pitch(tail(load("clap4"), 0.07, 0.07), 0.72), lo=170, hi=3000)
# 5 the bloom: one push of air, with one chord ringing out of it
opens = load("open4")
push = band(opens, hi=160) * 0.42 + band(opens, lo=160, hi=5200) * 1.6
chord = load("glow1")
chord = chord * np.minimum(1, np.arange(len(chord)) / (0.09 * SR))
chord = tail(band(chord, lo=170, hi=3600), 0.4, 1.0)

put(chime, 25, -20)
put(heart, 48, -25)
put(heart, 70, -21)
put(leaves, 104, -19)
put(clap, 138, -18)
put(heart, 167, -22)
put(push, 183, -9, silent_before=179)
put(chord[int(0.3 * SR) :], 196, -16, silent_before=180)
put(chime, 283, -19)

mix *= 1.4  # the whole thing: about half as loud as the version that was too loud (-25 LUFS against -17)
fade = int(0.5 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
with wave.open("out/sfx/mix.wav", "wb") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((np.clip(mix, -1, 1) * 32767).astype(np.int16).tobytes())
