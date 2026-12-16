"""Original stereo Foley for the short. No samples, music or network calls."""

import wave
from math import tau

import numpy as np

from timeline import DURATION

RATE = 48000


def clock(seconds):
    return np.arange(round(seconds * RATE)) / RATE


def soundtrack(path):
    rng = np.random.default_rng(1350)
    track = np.zeros((RATE * DURATION, 2))

    def add(start, mono, pan=0):
        offset = round(start * RATE)
        out = track[offset : offset + len(mono)]
        out += mono[: len(out), None] * np.sqrt([0.5 - pan / 2, 0.5 + pan / 2])

    def noise(t, n=1):
        raw = rng.normal(0, 1, len(t))
        if n == 1:
            return raw
        return np.convolve(raw, np.ones(n) / np.sqrt(n), "same")

    def bell(start, frequency, vol, decay, pan=0, metal=False):
        t = clock(5 * decay)
        overtones = [(1, 1), (2.77, 0.31), (5.42, 0.18)] if metal else [(1, 1), (2, 0.14)]
        seq = sum(
            a * np.sin(frequency * i * t * tau) * np.exp(-t * i / decay) for i, a in overtones
        )
        add(start, seq * vol * (1 - np.exp(-t / 0.002)), pan)

    def motor(start, end, speed, pan=0, vol=1):
        t = clock(end - start)
        gate = np.sin(np.pi * t / (end - start)) ** 1.42
        phase = tau * np.cumsum(99 + speed * gate * (1 + 0.023 * np.sin(12 * t))) / RATE
        tone = 0.018 * np.sin(phase) + 0.007 * np.sin(phase * 2.002) + 0.0023 * np.sin(phase * 5.11)
        add(start, (tone + 0.008 * noise(t, 11)) * gate**0.5 * vol, pan)

    def contact(start, volume=0.1, pan=0):
        t = clock(0.145)
        tap = noise(t, 5) * 0.62 + np.sin(tau * (248 - 447 * t) * t)
        add(start, tap * np.exp(-t / 0.026) * volume, pan)
        bell(start + 0.004, 775, 0.14 * volume, 0.048, pan, True)

    # Extractor hood and electrical hum, intentionally quiet between actions.
    t = clock(DURATION)
    for sign in (-1, 1):
        room = 0.0023 * noise(t, 117) + 0.0016 * noise(t, 10) + 0.0009 * noise(t, 2)
        add(0, room * (0.98 + 0.06 * np.cos(2 * t)), sign * 0.77)
    add(0, 0.0034 * np.sin(tau * 98 * t) + 0.0013 * np.sin(tau * 197 * t))
    bell(0.18, 936, 0.036, 0.057, -0.31)
    bell(0.33, 1398, 0.041, 0.068, -0.31)
    motor(0.33, 1.49, 133, -0.12)
    motor(1.39, 3.56, 211, -0.43)
    for start in (1.39, 2.63, 5.78, 6.65, 7.03, 7.36, 7.8):
        bell(start, 1089, 0.017, 0.064, -0.48, True)
        bell(start + 0.024, 1492, 0.012, 0.081, -0.36, True)
    # Fryer hiss and small, irregular pops. The tail falls off when the basket clears the oil.
    for pan in [-0.76, 0.32]:
        t = clock(6.31)
        env = np.interp(
            t, [0, 0.27, 0.68, 1, 3.21, 3.56, 4.76, 6.31], [0, 0, 0.85, 1, 0.88, 0.63, 0.15, 0]
        )
        h = noise(t)
        hi = h - np.convolve(h, np.ones(24) / 24, mode="same")
        add(2.25, (0.012 * hi + 0.009 * noise(t, 5)) * env, pan)
    for _ in range(520):
        pos = rng.uniform(2.67, 7.2)
        decay = rng.uniform(0.0016, 0.009)
        t = clock(decay * 6)
        pop = np.sin(tau * rng.uniform(780, 4810) * t) + noise(t) * 0.32
        level = rng.uniform(0.017, 0.091) * min(1, (7.25 - pos) / 1.9)
        add(pos, level * np.exp(-t / decay) * pop, rng.uniform(-0.87, 0.44))
    motor(5.56, 6.64, 226, -0.32)
    for i in range(4):
        motor(6.6 + 0.35 * i, 6.87 + 0.35 * i, 123, -0.38, 0.59)
    for _ in range(16):
        bell(rng.uniform(6.46, 8.33), rng.uniform(650, 1810), 0.009, 0.014, -0.33)
    # Parallel grippers. The shorter sounds come from the jaws opening and closing.
    for start, end, speed, pan in [
        (8.53, 9.2, 194, 0.54),
        (9.19, 9.55, 253, 0.49),
        (9.58, 10.5, 252, 0.41),
        (10.12, 11.67, 176, 0.21),
        (11.3, 12.15, 191, 0.07),
        (12.2, 12.52, 283, 0),
        (12.57, 13.93, 214, 0.34),
        (12.8, 13.92, 165, -0.41),
        (13.95, 14.27, 275, -0.5),
        (14.27, 15.16, 235, -0.38),
        (14.8, 16.06, 170, -0.21),
        (15.97, 16.96, 198, -0.08),
        (17.07, 17.38, 251, 0.03),
        (17.47, 18.46, 201, -0.21),
        (18.94, 21.56, 192, 0),
        (21.59, 22.03, 225, 0),
        (22.09, 22.91, 243, 0.22),
    ]:
        motor(start, end, speed, pan)
    for start, pan in [
        (9.51, 0.43),
        (12.15, 0),
        (12.5, 0),
        (14.26, -0.45),
        (16.95, 0),
        (17.38, 0.1),
        (18.63, 0.06),
        (21.43, -0.08),
        (22.01, 0.14),
    ]:
        contact(start, 0.045 if start < 18 else 0.057, pan)
    t = clock(2.53)
    add(18.94, (0.012 * noise(t, 52) + 0.005 * noise(t, 7)) * np.sin(np.pi * t / 2.53) ** 1.4)
    bell(21.73, 880, 0.086, 0.21, -0.08, True)
    bell(21.97, 1320, 0.083, 0.31, 0.13, True)
    for delay, gain in [(0.023, 0.12), (0.047, 0.065), (0.083, 0.049), (0.132, 0.032)]:
        offset = int(RATE * delay)
        track[offset:] += gain * track[:-offset, ::-1]
    track[:2400] *= np.linspace(0, 1, 2400)[:, None]
    track[-9600:] *= np.linspace(1, 0, 9600)[:, None]
    result = np.tanh(track * 5.7) * 0.94
    with wave.open(str(path), "wb") as f:
        f.setnchannels(2)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes((result * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    from pathlib import Path

    path = Path(__file__).resolve().parents[1] / "build/foley.wav"
    path.parent.mkdir(exist_ok=True)
    soundtrack(path)
