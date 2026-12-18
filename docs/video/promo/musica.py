"""Original background track for the sales video, synthesized from scratch (no samples)."""

import wave
from pathlib import Path

import numpy as np

SR, BPM, SECONDS = 44100, 104, 47.5
BEAT = 60 / BPM
# D major: I - vi - IV - V, one chord per bar.
CHORDS = [(146.83, 185.00, 220.00), (123.47, 146.83, 185.00), (98.00, 123.47, 146.83), (110.00, 138.59, 164.81)]
out = np.zeros(int(SR * SECONDS))


def add(start, signal, gain):
    i = int(start * SR)
    if i >= len(out):
        return
    out[i : i + len(signal)] += gain * signal[: len(out) - i]


def tone(freq, length, attack, decay):
    t = np.arange(int(length * SR)) / SR
    env = np.minimum(t / attack, 1) * np.exp(-t / decay) * np.minimum((length - t) / 0.05, 1)
    return (np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(4 * np.pi * freq * t)) * env


rng = np.random.default_rng(7)
for bar in range(int(SECONDS / (4 * BEAT)) + 1):
    chord, t0 = CHORDS[bar % 4], bar * 4 * BEAT
    for freq in chord:
        add(t0, tone(freq, 4 * BEAT, 0.35, 3.0), 0.10)
    for step in range(8):  # plucked arpeggio
        add(t0 + step * BEAT / 2, tone(chord[(0, 1, 2, 1)[step % 4]] * 4, 0.5, 0.005, 0.11), 0.085)
    if t0 >= 9.0:  # the beat enters with the brand
        for beat in range(4):
            t = np.arange(int(0.22 * SR)) / SR
            kick = np.sin(2 * np.pi * (52 * t + 3.0 * (1 - np.exp(-t * 30)))) * np.exp(-t / 0.07)
            add(t0 + beat * BEAT, kick, 0.42)
            hat = np.diff(rng.standard_normal(int(0.05 * SR) + 1)) * np.exp(-np.arange(int(0.05 * SR)) / (SR * 0.012))
            add(t0 + beat * BEAT + BEAT / 2, hat, 0.05)
            add(t0 + beat * BEAT, tone(chord[0] / 2, BEAT * 0.9, 0.01, 0.35), 0.22)

fade = int(2.0 * SR)
out[-fade:] *= np.linspace(1, 0, fade)
out *= 0.85 / np.abs(out).max()
with wave.open(str(Path(__file__).parent / "public" / "musica.wav"), "wb") as wav:
    wav.setnchannels(1)
    wav.setsampwidth(2)
    wav.setframerate(SR)
    wav.writeframes((out * 32767).astype(np.int16).tobytes())
print("musica.wav")
