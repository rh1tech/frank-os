#!/usr/bin/env python3
# Copyright (c) 2026 Mikhail Matveev <xtreme@rh1.tech>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Makes FRANK OS's own startup chime, sounds/startup.wav.

Four plucked bell notes going up and a low one under them, computed here from
sines: no samples. 8-bit unsigned mono, 22050 Hz, as src/startup_sound.c plays.

Usage: tools/mkchime.py
"""
import math
import os
import wave

RATE = 22050
SECONDS = 2.4
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sounds', 'startup.wav')

# start (s), MIDI note, loudness, decay (s)
NOTES = [(0.00, 50, .55, 1.10), (0.00, 69, .50, .50), (0.16, 74, .50, .55), (0.32, 71, .50, .60), (0.52, 78, .60, .85)]
# a bell's partials: ratio, loudness, how much faster it dies
PARTIALS = [(1, 1, 1), (2, .35, 1.8), (3.01, .16, 3), (5.4, .06, 6)]


def main():
    n = int(RATE * SECONDS)
    mix = [0.0] * n
    for start, note, loud, decay in NOTES:
        f = 440 * 2 ** ((note - 69) / 12)
        s = int(start * RATE)
        for i in range(s, n):
            t = (i - s) / RATE
            attack = min(1, t / .006)
            mix[i] += loud * attack * sum(a * math.exp(-t * k / decay) * math.sin(2 * math.pi * f * r * t) for r, a, k in PARTIALS)
    top = max(map(abs, mix))
    fade = int(.35 * RATE)
    pcm = bytearray()
    for i, v in enumerate(mix):
        v *= .8 / top * min(1, (n - 1 - i) / fade)
        pcm.append(max(0, min(255, round(128 + 127 * v))))
    with wave.open(OUT, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(1)
        w.setframerate(RATE)
        w.writeframes(bytes(pcm))


if __name__ == '__main__':
    main()
