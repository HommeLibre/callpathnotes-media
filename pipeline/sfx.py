"""Sound effects for a custom template: turns the timed events of window.sounds() into one stereo
WAV, with a soft pad underneath. Everything is synthesised here, so there is no music licence.

  sfx.py events.json seconds out.wav
"""
import json
import sys
import wave

import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def hz(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def voice(event):
    kind = event["kind"]
    length = {"note": 0.9, "bell": 2.2, "click": 0.05, "thud": 0.35, "whoosh": 1.3}[kind]
    t = np.arange(int(SR * length)) / SR
    if kind in ("note", "bell"):
        f = hz(event["midi"])
        if kind == "note":  # marimba: fundamental plus a short fourth harmonic
            s = np.sin(2 * np.pi * f * t) * np.exp(-t * 7) + 0.25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 28)
        else:
            s = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.4) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4)
        s *= np.minimum(1, t / 0.003)
    elif kind == "click":
        f = rng.uniform(1500, 2600)
        s = np.sin(2 * np.pi * f * t) * np.exp(-t * 130) * np.minimum(1, t / 0.0008)
    elif kind == "thud":
        s = np.sin(2 * np.pi * (90 * t - 60 * t ** 2)) * np.exp(-t * 14) * np.minimum(1, t / 0.003)
    else:  # whoosh: smoothed noise that swells and fades
        noise = np.convolve(rng.normal(size=len(t)), np.ones(40) / 40, "same")
        s = noise * np.sin(np.pi * t / length) ** 2
    return s * event.get("gain", 0.3)


def main():
    events, seconds, out = json.load(open(sys.argv[1], encoding="utf-8")), float(sys.argv[2]), sys.argv[3]
    n = int(SR * seconds)
    mix = np.zeros((n, 2))
    for e in events:
        start = int(SR * e["t"])
        s = voice(e)[: max(0, n - start)]
        angle = (e.get("pan", 0) + 1) * np.pi / 4
        mix[start:start + len(s), 0] += s * np.cos(angle)
        mix[start:start + len(s), 1] += s * np.sin(angle)
    for gap, level in ((0.09, 0.22), (0.17, 0.13)):  # light room
        d = int(SR * gap)
        mix[d:] += level * mix[:-d, ::-1]
    t = np.arange(n) / SR
    # The pad fades at both ends so that the loop has no seam.
    pad = sum(np.sin(2 * np.pi * hz(m) * t + m) * (0.6 + 0.4 * np.sin(2 * np.pi * t / (5 + i))) for i, m in enumerate((48, 55, 60, 64)))
    fade = np.minimum(1, np.minimum(t, seconds - t) / 0.8)
    mix += (0.012 * pad * fade)[:, None]
    mix = np.tanh(mix * 0.9)
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32000).astype("<i2").tobytes())


if __name__ == "__main__":
    main()
