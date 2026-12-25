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


def tune(length, phone):
    """A short original tune (bass, chords, bright bells, hat). phone=True squeezes it like a phone line."""
    n, beat = int(SR * length), 0.25
    out = np.zeros(n)

    def add(at, s):
        i = int(SR * at)
        out[i:i + len(s)] += s[: max(0, n - i)]

    def tone(midi, seconds, decay, partials):
        t = np.arange(int(SR * seconds)) / SR
        return sum(g * np.sin(2 * np.pi * hz(midi) * k * t) for k, g in partials) * np.exp(-t * decay) * np.minimum(1, t / 0.004)

    chords = ((36, (60, 64, 67)), (33, (57, 60, 64)), (41, (60, 65, 69)), (43, (59, 62, 67)))
    melody = (84, 0, 88, 91, 0, 88, 84, 86, 88, 0, 84, 81, 0, 84, 86, 83)
    for i in range(int(length / beat) + 1):
        bass, chord = chords[(i // 4) % 4]
        if i % 2 == 0:
            add(i * beat, 0.5 * tone(bass, 0.6, 5, ((1, 1), (2, 0.35))))
        if i % 4 in (0, 3):
            for m in chord:
                add(i * beat, 0.13 * tone(m, 0.7, 4, ((1, 1), (2, 0.5), (3, 0.3), (5, 0.12))))
        if melody[i % 16]:
            add(i * beat, 0.2 * tone(melody[i % 16], 0.6, 6, ((1, 1), (3, 0.25), (4, 0.3))))
        hat = np.diff(rng.normal(size=int(SR * 0.05) + 1)) * np.exp(-np.arange(int(SR * 0.05)) / SR * 90)
        add(i * beat, 0.06 * hat)
    if phone:
        # Voice band only, then a crude low-bitrate effect: each short window keeps its few loudest tones.
        size, hop = 1920, 960
        win, padded, res = np.hanning(size + 1)[:-1], np.concatenate([out, np.zeros(size)]), np.zeros(n + size)
        freq = np.fft.rfftfreq(size, 1 / SR)
        for i in range(0, n, hop):
            spec = np.fft.rfft(padded[i:i + size] * win)
            spec[(freq < 300) | (freq > 3000)] = 0
            level = np.abs(spec)
            spec[level < np.sort(level)[-7]] = 0
            res[i:i + size] += np.fft.irfft(spec, size) * (0.55 if rng.random() < 0.18 else 1)
        out = np.tanh(res[:n] * 5) * 0.32
        out = np.round(out * 24) / 24
        out *= 0.9
    t = np.arange(n) / SR
    return out * np.minimum(1, np.minimum(t, length - t) / 0.03)


def voice(event):
    kind = event["kind"]
    if kind == "tune":
        return tune(event["len"], event.get("phone")) * event.get("gain", 0.8)
    length = {"note": 0.9, "bell": 2.2, "click": 0.05, "thud": 0.35, "whoosh": 1.3, "beep": 0.32}[kind]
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
    elif kind == "beep":  # telephone key: two pure tones
        s = 0.5 * sum(np.sin(2 * np.pi * f * t) for f in event["f"]) * np.minimum(1, np.minimum(t, length - t) / 0.004)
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
