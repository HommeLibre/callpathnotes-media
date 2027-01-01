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


def noise_band(n, low, high):
    """White noise kept between two frequencies, peak 1."""
    spec, f = np.fft.rfft(rng.normal(size=n)), np.fft.rfftfreq(n, 1 / SR)
    spec *= 1 / (1 + (low / np.maximum(f, 1)) ** 4) / (1 + (f / high) ** 4)
    s = np.fft.irfft(spec, n)
    return s / np.max(np.abs(s))


def slam(e):
    """Hydraulic press: a sub drop, a metal clang and a crunch. power 0..1 makes it heavier."""
    p = e.get("power", 0.5)
    t = np.arange(int(SR * 1.1)) / SR
    sub = np.sin(2 * np.pi * (38 * t + 9 * (1 - np.exp(-t * 14)))) * np.exp(-t * (7 - 3 * p))
    clang = sum(g * np.sin(2 * np.pi * f * t + f) * np.exp(-t * d) for f, g, d in
                ((187, 0.5, 11), (311, 0.4, 14), (523, 0.3, 18), (847, 0.22, 24), (1370, 0.14, 32)))
    crunch = noise_band(len(t), 700, 5200) * np.exp(-t * 26)
    return (1.1 * sub + (0.35 + 0.3 * p) * clang + 0.7 * crunch) * np.minimum(1, t / 0.001)


def boom(e):
    t = np.arange(int(SR * 2.8)) / SR
    sub = np.sin(2 * np.pi * (30 * t + 16 * (1 - np.exp(-t * 7)))) * np.exp(-t * 2.0)
    return (1.3 * sub + 0.8 * noise_band(len(t), 60, 1500) * np.exp(-t * 4.5) + 0.4 * noise_band(len(t), 1500, 9000) * np.exp(-t * 9)) * np.minimum(1, t / 0.001)


def shatter(e):
    """Broken glass: one sharp burst, then many tiny bright pings."""
    n = int(SR * 2.4)
    t = np.arange(n) / SR
    out = 0.8 * noise_band(n, 3500, 14000) * np.exp(-t * 11)
    for _ in range(110):
        at, f, d = rng.exponential(0.42), rng.uniform(2200, 9000), rng.uniform(18, 60)
        i = int(at * SR)
        if i < n:
            u = t[: n - i]
            out[i:] += rng.uniform(0.03, 0.16) * np.exp(-at) * np.sin(2 * np.pi * f * u) * np.exp(-u * d)
    return out


def crack(e):
    t = np.arange(int(SR * 0.22)) / SR
    return noise_band(len(t), 2200, 12000) * np.exp(-t * 48) + 0.5 * np.sin(2 * np.pi * rng.uniform(2500, 4200) * t) * np.exp(-t * 60)


def riser(e):
    """Tension: a rough tone and noise that climb for e["len"] seconds and stop dead."""
    length = e["len"]
    t = np.arange(int(SR * length)) / SR
    u = t / length
    ph = 2 * np.pi * np.cumsum(e.get("from", 55) * (e.get("to", 440) / e.get("from", 55)) ** u) / SR
    tone = np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.35 * np.sin(3.01 * ph)
    return (0.5 * tone * (1 - 0.35 * np.sin(2 * np.pi * (6 + 14 * u) * t) ** 2) + 0.5 * noise_band(len(t), 900, 7000)) * u ** 1.8 * np.minimum(1, (length - t) / 0.01)


def drone(e):
    length = e["len"]
    t = np.arange(int(SR * length)) / SR
    f = hz(e["midi"])
    s = sum(g * np.sin(2 * np.pi * f * k * t + k) for k, g in ((1, 1), (1.004, 0.8), (2, 0.5), (3.003, 0.28), (4, 0.16)))
    return s * np.minimum(1, np.minimum(t, length - t) / 0.25)


def piano(e):
    """Soft felt piano: slightly stretched partials, the high ones fade first."""
    f, length = hz(e["midi"]), e.get("len", 4.0)
    t = np.arange(int(SR * length)) / SR
    s = sum(g * np.sin(2 * np.pi * f * k * np.sqrt(1 + 0.0004 * k * k) * t) * np.exp(-t * (0.9 + 0.55 * k) * (f / 262) ** 0.4)
            for k, g in ((1, 1), (2, 0.42), (3, 0.2), (4, 0.1), (5, 0.05), (6, 0.025)))
    hammer = noise_band(len(t), 150, 900) * np.exp(-t * 60) * 0.06
    return (s + hammer) * np.minimum(1, t / 0.006) * np.minimum(1, (length - t) / 0.3)


def pop(e):
    t = np.arange(int(SR * 0.16)) / SR
    f = hz(e.get("midi", 72))
    return np.sin(2 * np.pi * (f * t + f * 0.9 * (1 - np.exp(-t * 60)) / 60)) * np.exp(-t * 34) * np.minimum(1, t / 0.001)


def squeak(e):
    """Rubber toy: a nasal whistle that jumps up and falls back. up=True for the air going back in."""
    length = e.get("len", 0.34)
    t = np.arange(int(SR * length)) / SR
    u = t / length
    f = 1150 + 900 * (u if e.get("up") else np.sin(np.pi * np.minimum(1, u * 1.25)) - 0.35 * u) + 28 * np.sin(2 * np.pi * 31 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.55 * np.sin(2 * ph) + 0.4 * np.sin(3 * ph) + 0.12 * noise_band(len(t), 1500, 6000)
    return 0.6 * s * np.minimum(1, t / 0.012) * np.minimum(1, (length - t) / 0.05)


def whistle(e):
    """Steam whistle: a warm chord of three pipes with breath, a small scoop up at the start and down at the end."""
    length = e.get("len", 1.6)
    t = np.arange(int(SR * length)) / SR
    bend = 1 - 0.07 * np.exp(-t * 14) - 0.09 * np.maximum(0, (t - length + 0.35) / 0.35) ** 2
    s = np.zeros(len(t))
    for f, g in ((466, 1), (554, 0.85), (698, 0.7)):
        ph = 2 * np.pi * np.cumsum(f * bend * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * t))) / SR
        s += g * (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph))
    s = s / 2.5 + 0.25 * noise_band(len(t), 500, 4500)
    return s * np.minimum(1, t / 0.06) * np.minimum(1, (length - t) / 0.3)


def chug(e):
    """One puff of a steam engine. up=True for the heavier beat."""
    t = np.arange(int(SR * 0.34)) / SR
    return (noise_band(len(t), 180, 2400) * np.exp(-t * 15) + (0.7 if e.get("up") else 0.4) * np.sin(2 * np.pi * 62 * t) * np.exp(-t * 13)) * np.minimum(1, t / 0.012)


def hiss(e):
    length = e.get("len", 2)
    t = np.arange(int(SR * length)) / SR
    return noise_band(len(t), 1800, 9000) * np.minimum(1, t / 0.12) * (1 - t / length) ** 1.6


def squeal(e):
    """Brakes."""
    length = e.get("len", 1.2)
    t = np.arange(int(SR * length)) / SR
    f = 2300 - 500 * t / length + 25 * np.sin(2 * np.pi * 17 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.4 * np.sin(1.51 * ph)) * np.sin(np.pi * t / length) ** 0.7


def meow(e):
    """Small kitten: a buzzy voice whose mouth opens then closes ("mew"). from/to in Hz."""
    length = e.get("len", 0.45)
    t = np.arange(int(SR * length)) / SR
    u = t / length
    f = e.get("from", 650) + (e.get("to", 850) - e.get("from", 650)) * np.sin(np.pi * np.minimum(1, u * 1.15)) ** 0.8 + 9 * np.sin(2 * np.pi * 17 * t)
    ph = 2 * np.pi * np.cumsum(f) / SR
    centre = 1100 + 1500 * np.sin(np.pi * u) ** 1.2
    s = sum(np.sin(k * ph) / k ** 0.7 * (0.12 + np.exp(-((k * f - centre) / 700) ** 2)) for k in range(1, 9))
    return 0.6 * s * np.minimum(1, t / 0.035) * np.minimum(1, (length - t) / 0.14) ** 1.3


def poof(e):
    """Something soft lands in powder snow."""
    t = np.arange(int(SR * 0.5)) / SR
    return (noise_band(len(t), 250, 2600) * np.exp(-t * 13) + 0.35 * noise_band(len(t), 3000, 9000) * np.exp(-t * 9)) * np.minimum(1, t / 0.006)


def boing(e):
    """Spring: a tone that climbs while it wobbles."""
    t = np.arange(int(SR * 0.6)) / SR
    f = e.get("from", 200) * (1 + 0.9 * t / 0.6) * (1 + 0.16 * np.sin(2 * np.pi * 15 * t) * np.exp(-t * 3))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + 0.4 * np.sin(2 * ph) + 0.2 * np.sin(3 * ph)) * np.exp(-t * 6) * np.minimum(1, t / 0.003)


RICH = {f.__name__: f for f in (slam, boom, shatter, crack, riser, drone, piano, pop, squeak, whistle, chug, hiss, squeal, meow, poof, boing)}


def voice(event):
    kind = event["kind"]
    if kind == "tune":
        return tune(event["len"], event.get("phone")) * event.get("gain", 0.8)
    if kind in RICH:
        return RICH[kind](event) * event.get("gain", 0.3)
    length = {"note": 0.9, "bell": 2.2, "click": 0.05, "thud": 0.35, "whoosh": 1.3, "beep": 0.32}[kind]
    if kind == "beep" and "tone" in event:  # a steady telephone tone of "tone" seconds (ringing, busy)
        length = event["tone"]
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
    level_pad = next((e.get("gain", 0) for e in events if e["kind"] == "pad"), 0.012)
    for e in events:
        if e["kind"] == "pad":
            continue
        start = int(SR * e["t"])
        s = voice(e)[: max(0, n - start)]
        angle = (e.get("pan", 0) + 1) * np.pi / 4
        mix[start:start + len(s), 0] += s * np.cos(angle)
        mix[start:start + len(s), 1] += s * np.sin(angle)
    for gap, level in ((0.09, 0.22), (0.17, 0.13)):  # light room
        d = int(SR * gap)
        mix[d:] += level * mix[:-d, ::-1]
    t = np.arange(n) / SR
    # An event {"kind": "pad", "gain": 0} silences the pad when a template brings its own music.
    # The pad fades at both ends so that the loop has no seam.
    pad = sum(np.sin(2 * np.pi * hz(m) * t + m) * (0.6 + 0.4 * np.sin(2 * np.pi * t / (5 + i))) for i, m in enumerate((48, 55, 60, 64)))
    fade = np.minimum(1, np.minimum(t, seconds - t) / 0.8)
    mix += (level_pad * pad * fade)[:, None]
    mix = np.tanh(mix * 0.9)
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mix * 32000).astype("<i2").tobytes())


if __name__ == "__main__":
    main()
