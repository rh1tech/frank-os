#!/usr/bin/env python3
# Copyright (c) 2026 Mikhail Matveev <xtreme@rh1.tech>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draws FRANK OS's own mouse cursors and writes src/cursor_bitmaps.h.

Every shape is worked out here from polygons and circles; nothing is taken
from another system's cursors. 0 = transparent, 1 = black, 2 = white.
At most 21 x 22 pixels: the overlay's save buffer in src/cursor.c.

Usage: tools/mkcursors.py
"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src', 'cursor_bitmaps.h')


def inside(poly, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
    return c


def draw(w, h, body, fill, line, round_=False):
    """body(x, y) at pixel centres, with a one-pixel outline around it"""
    b = [[body(x + .5, y + .5) for x in range(w)] for y in range(h)]
    near = [(1, 0), (-1, 0), (0, 1), (0, -1)] + ([] if round_ else [(1, 1), (1, -1), (-1, 1), (-1, -1)])

    def at(x, y):
        return 0 <= x < w and 0 <= y < h and b[y][x]
    return [[fill if b[y][x] else line if any(at(x + i, y + j) for i, j in near) else 0 for x in range(w)] for y in range(h)]


def pointer():
    # a dart: no stem, a notch at the back
    dart = [(1, 1), (1, 16.2), (5.4, 11.6), (12.2, 11.4)]
    m = draw(14, 18, lambda x, y: inside(dart, x, y), 2, 1, True)
    m[0][0] = 1
    return m


def heads(w, h, a, b):
    # two loose heads and a dot between them
    cx, cy = w / 2, h / 2
    return draw(w, h, lambda x, y: inside(a, x, y) or inside(b, x, y) or (abs(x - cx) < 1.6 and abs(y - cy) < 1.6), 1, 2)


def turn(p):
    return [(y, x) for x, y in p]


def clock():
    r = 8.5
    m = [[0] * 17 for _ in range(17)]
    for y in range(17):
        for x in range(17):
            d = ((x + .5 - r) ** 2 + (y + .5 - r) ** 2) ** .5
            m[y][x] = 1 if 6.6 < d <= 8.5 else 2 if d <= 6.6 else 0
    for i in range(5):
        m[8 - i][8] = 1            # the minute hand, at twelve
    for i in range(4):
        m[8 + (i + 1) // 2][8 + i] = 1   # the hour hand, at four
    return m


UP = [(5.5, 1), (10.4, 6.6), (0.6, 6.6)]
DOWN = [(x, 21 - y) for x, y in UP]
TL = [(1, 1), (7.6, 1), (1, 7.6)]
BR = [(16 - x, 16 - y) for x, y in TL]
flip = [[(16 - x, y) for x, y in p] for p in (TL, BR)]

# name, comment, bitmap, hotspot
CURSORS = [
    ('arrow', 'Pointer: a dart', pointer(), (0, 0)),
    ('ns', 'Resize up and down', heads(11, 21, UP, DOWN), (5, 10)),
    ('ew', 'Resize left and right', heads(21, 11, turn(UP), turn(DOWN)), (10, 5)),
    ('nwse', 'Resize by the top left or bottom right corner', heads(16, 16, TL, BR), (8, 8)),
    ('nesw', 'Resize by the top right or bottom left corner', heads(16, 16, *flip), (8, 8)),
    ('wait', 'Wait: a clock', clock(), (8, 8)),
]


def main():
    o = ['/*', ' * FRANK OS', ' * Copyright (c) 2026 Mikhail Matveev <xtreme@rh1.tech>', ' * https://rh1.tech', ' *',
         ' * SPDX-License-Identifier: GPL-3.0-or-later', ' *', ' * Made by tools/mkcursors.py: change it there.',
         ' * 0 = transparent, 1 = black, 2 = white', ' */', '', '#ifndef CURSOR_BITMAPS_H', '#define CURSOR_BITMAPS_H', '', '#include <stdint.h>', '']
    for n, text, m, (hx, hy) in CURSORS:
        w, h, N = len(m[0]), len(m), n.upper()
        assert w <= 21 and h <= 22 and hx < w and hy < h
        o += [f'/*--- {text} ({w}x{h}, hotspot {hx},{hy}) ---*/', f'#define {N}_W  {w}', f'#define {N}_H  {h}', f'#define {N}_HX {hx}', f'#define {N}_HY {hy}',
              f'static const uint8_t {n}_bitmap[{N}_H][{N}_W] = {{']
        o += ['    { ' + ','.join(map(str, r)) + ' },' for r in m] + ['};', '']
    o += ['#endif /* CURSOR_BITMAPS_H */', '']
    with open(OUT, 'w') as f:
        f.write('\n'.join(o))


if __name__ == '__main__':
    main()
