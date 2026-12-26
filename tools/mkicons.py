#!/usr/bin/env python3
# Copyright (c) 2026 Mikhail Matveev <xtreme@rh1.tech>
# SPDX-License-Identifier: GPL-3.0-or-later
"""Draws FRANK OS's own icons and puts them where they are used.

Every icon is drawn here from plain shapes; nothing is taken from another
system's icons. Coordinates are on a 32 x 32 grid; the 16 x 16 size is the
same drawing at half the scale, or a drawing of its own where S.small says so.

Writes the arrays in src/*_icons.c, src/default_icon.c, src/desktop_icon.c and
apps/source/paintbrush/pb_icons.c, and the .ico files of the programs (in
apps/source and sdcard/fos). Needs Pillow.

Usage: tools/mkicons.py [--sheet FILE.png]
"""
import os
import re
import struct
import sys

from PIL import Image, ImageDraw

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
CLEAR = 0xFF
BLACK, BLUE, GREEN, CYAN, RED, MAGENTA, BROWN, LGRAY, DGRAY, LBLUE, LGREEN, LCYAN, LRED, LMAGENTA, YELLOW, WHITE = range(16)
CGA = [(0, 0, 0), (0, 0, 170), (0, 170, 0), (0, 170, 170), (170, 0, 0), (170, 0, 170), (170, 85, 0), (170, 170, 170),
       (85, 85, 85), (85, 85, 255), (85, 255, 85), (85, 255, 255), (255, 85, 85), (255, 85, 255), (255, 255, 85), (255, 255, 255)]
# the order of a .ico file's colours (tools/convert_ico_16.py)
WIN_TO_CGA = [0, 4, 2, 6, 1, 5, 3, 7, 8, 12, 10, 14, 9, 13, 11, 15]


class S:
    """A canvas: shapes in 32-grid units, lines one pixel wide unless told"""

    def __init__(self, size):
        self.n = size
        self.small = size == 16
        self.im = Image.new('L', (size, size), CLEAR)
        self.d = ImageDraw.Draw(self.im)

    def c(self, v):
        return int(v * self.n / 32)

    def pts(self, p):
        return [(self.c(x), self.c(y)) for x, y in p]

    def rect(self, x0, y0, x1, y1, fill, line=None):
        # x1, y1 are the last pixels at 32
        self.d.rectangle([self.c(x0), self.c(y0), self.c(x1), self.c(y1)], fill=fill, outline=line)

    def round(self, x0, y0, x1, y1, fill, line=None, r=4):
        self.d.rounded_rectangle([self.c(x0), self.c(y0), self.c(x1), self.c(y1)], radius=max(1, self.c(r)), fill=fill, outline=line)

    def ell(self, x0, y0, x1, y1, fill, line=None):
        self.d.ellipse([self.c(x0), self.c(y0), self.c(x1), self.c(y1)], fill=fill, outline=line)

    def poly(self, p, fill, line=None):
        self.d.polygon(self.pts(p), fill=fill, outline=line)

    def line(self, p, col, w=1):
        self.d.line(self.pts(p), fill=col, width=max(1, self.c(w)) if w > 1 else 1)

    def arc(self, x0, y0, x1, y1, a, b, col, w=1):
        self.d.arc([self.c(x0), self.c(y0), self.c(x1), self.c(y1)], a, b, fill=col, width=max(1, self.c(w)))

    def art(self, x, y, rows, col):
        """Pixels as they are, from x, y in pixels"""
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != ' ':
                    self.im.putpixel((x + i, y + j), col)

    def tile(self, fill, line=BLACK):
        self.round(1, 1, 30, 30, fill, line, 6)


# ---- files and places -------------------------------------------------------

def folder(s):
    s.round(2, 5, 14, 14, BROWN, BLACK, 3)
    s.round(2, 9, 29, 27, YELLOW, BLACK, 3)
    s.rect(4, 22, 27, 24, BROWN)


def open_folder(s):
    s.round(2, 5, 14, 14, BROWN, BLACK, 3)
    s.rect(2, 9, 26, 26, BROWN, BLACK)
    s.rect(6, 7, 23, 20, WHITE, BLACK)
    if not s.small:
        s.line([(9, 11), (20, 11)], LBLUE)
    s.poly([(2, 27), (7, 15), (30, 15), (26, 27)], YELLOW, BLACK)


def page(s, head=LBLUE):
    s.round(5, 1, 26, 30, WHITE, BLACK, 3)
    s.rect(7, 4, 24, 7, head)


def document(s):
    page(s)


def text_doc(s):
    page(s, GREEN)
    for i, w in enumerate((22, 18, 21, 15)):
        s.line([(9, 12 + i * 4), (w, 12 + i * 4)], DGRAY)


def unknown(s):
    page(s, DGRAY)
    if s.small:
        s.art(6, 6, [' ## ', '#  #', '   #', '  # ', '    ', '  # '], RED)
    else:
        s.arc(10, 11, 21, 20, 180, 80, RED, 3)
        s.rect(14, 19, 16, 22, RED)
        s.rect(14, 25, 16, 27, RED)


def application(s):
    s.tile(BLUE)
    a, b = ((7, 13), (18, 24)) if not s.small else ((8, 12), (18, 22))
    for (x0, x1), (y0, y1), col in ((a, a, WHITE), (b, a, LCYAN), (a, b, LCYAN), (b, b, YELLOW)):
        s.rect(x0, y0, x1, y1, col)


def sd_card(s):
    s.poly([(5, 2), (20, 2), (26, 8), (26, 29), (5, 29)], LBLUE, BLACK)
    for x in (8, 12, 16) if not s.small else (8, 12, 16):
        s.rect(x, 5, x + 1, 10, YELLOW)
    s.rect(8, 16, 23, 25, WHITE)
    if not s.small:
        s.line([(10, 19), (20, 19)], DGRAY)
        s.line([(10, 22), (17, 22)], DGRAY)


def terminal(s):
    s.tile(BLACK, DGRAY)
    if s.small:
        s.art(3, 4, ['#   ', ' #  ', '  # ', ' #  ', '#   '], LGREEN)
        s.rect(16, 20, 23, 20, LGREEN)
    else:
        s.line([(7, 9), (13, 15), (7, 21)], LGREEN, 3)
        s.rect(15, 21, 24, 23, LGREEN)


def compass(s):
    s.ell(1, 1, 30, 30, LCYAN, BLACK)
    s.ell(4, 4, 27, 27, WHITE, CYAN)
    s.poly([(22, 9), (18, 18), (13, 13)], RED)
    s.poly([(9, 22), (18, 18), (13, 13)], BLUE)


def monitor(s, screen=CYAN):
    s.round(1, 3, 30, 23, DGRAY, BLACK, 3)
    s.rect(4, 6, 27, 20, screen)
    s.rect(13, 24, 18, 26, DGRAY)
    s.rect(8, 27, 23, 28, BLACK)


def desktop(s):
    monitor(s)
    s.rect(6, 8, 9, 11, WHITE)
    s.rect(6, 14, 9, 17, YELLOW)
    s.rect(4, 19, 27, 20, LGRAY)


# ---- the navigator's buttons ------------------------------------------------

def back(s):
    s.poly([(3, 16), (15, 4), (15, 11), (28, 11), (28, 21), (15, 21), (15, 28)], LBLUE, BLACK)


def up(s):
    s.poly([(15, 2), (28, 15), (21, 15), (21, 28), (11, 28), (11, 15), (3, 15)], LGREEN, BLACK)


def cut(s):
    s.line([(6, 3), (20, 21)], DGRAY, 3)
    s.line([(25, 3), (11, 21)], BLACK, 3)
    s.ell(4, 20, 12, 28, None, RED)
    s.ell(19, 20, 27, 28, None, RED)


def copy(s):
    s.rect(3, 2, 18, 21, LGRAY, BLACK)
    s.rect(11, 9, 27, 29, WHITE, BLACK)
    s.line([(14, 14), (24, 14)], LBLUE)
    s.line([(14, 18), (24, 18)], LBLUE)
    s.line([(14, 22), (20, 22)], LBLUE)


def paste(s):
    s.round(3, 4, 25, 29, BROWN, BLACK, 3)
    s.rect(9, 1, 19, 6, LGRAY, BLACK)
    s.rect(9, 11, 28, 29, WHITE, BLACK)
    s.line([(12, 16), (24, 16)], LBLUE)
    s.line([(12, 21), (21, 21)], LBLUE)


def bin_(s):
    s.rect(12, 1, 19, 4, None, BLACK)
    s.rect(4, 4, 27, 8, LRED, BLACK)
    s.poly([(6, 9), (25, 9), (23, 29), (8, 29)], RED, BLACK)
    for x in (12, 18):
        s.line([(x, 13), (x, 25)], WHITE)


def compiler(s):
    s.tile(MAGENTA)
    if s.small:
        s.art(4, 4, [' #####', '##    ', '##    ', '##    ', '##    ', '##    ', ' #####'], WHITE)
    else:
        s.arc(7, 7, 24, 24, 45, 315, WHITE, 4)


def speaker(s):
    s.poly([(3, 11), (9, 11), (17, 4), (17, 27), (9, 20), (3, 20)], LBLUE, BLACK)
    s.arc(14, 10, 23, 21, 300, 60, BLACK, 2)
    s.arc(14, 5, 29, 26, 300, 60, BLACK, 2)


# ---- the network ------------------------------------------------------------

def nodes(s):
    s.line([(8, 23), (16, 8), (24, 23), (8, 23)], DGRAY, 2)
    for x, y, col in ((16, 7, LRED), (7, 24, LGREEN), (24, 24, LBLUE)):
        s.ell(x - 6, y - 6, x + 5, y + 5, col, BLACK)


def traffic(tx, rx):
    def f(s):
        s.poly([(8, 3), (15, 13), (11, 13), (11, 28), (5, 28), (5, 13), (1, 13)], LGREEN if tx else LGRAY, BLACK)
        s.poly([(23, 28), (30, 18), (26, 18), (26, 3), (20, 3), (20, 18), (16, 18)], YELLOW if rx else LGRAY, BLACK)
    return f


# ---- settings ---------------------------------------------------------------

def sliders(s):
    s.tile(LGRAY)
    for x, y, col in ((8, 19, RED), (16, 9, GREEN), (24, 15, BLUE)):
        s.line([(x, 5), (x, 26)], BLACK)
        s.rect(x - 3, y, x + 2, y + 4, col, BLACK)


def set_sound(s):
    s.tile(LCYAN)
    s.poly([(6, 13), (10, 13), (16, 7), (16, 24), (10, 18), (6, 18)], BLUE)
    s.arc(12, 11, 21, 20, 300, 60, BLUE, 2)
    s.arc(11, 7, 26, 24, 300, 60, BLUE, 2)


def set_display(s):
    monitor(s, BLACK)
    for i, col in enumerate((LRED, YELLOW, LGREEN, LCYAN, LBLUE, LMAGENTA)):
        s.rect(4 + i * 4, 6, 7 + i * 4, 20, col)


def set_system(s):
    for i in range(5):
        k = 6 + i * 5
        s.line([(k, 1), (k, 30)], DGRAY)
        s.line([(1, k), (30, k)], DGRAY)
    s.round(4, 4, 27, 27, BLACK, DGRAY, 2)
    s.rect(9, 9, 22, 22, GREEN)
    s.rect(12, 12, 14, 14, YELLOW)


def set_mouse(s):
    s.line([(16, 1), (16, 6)], BLACK, 2)
    s.round(7, 6, 24, 30, WHITE, BLACK, 9)
    s.line([(7, 16), (24, 16)], BLACK)
    s.line([(16, 6), (16, 16)], BLACK)
    s.rect(14, 9, 17, 13, LRED, BLACK)


def set_clocks(s):
    s.ell(1, 3, 30, 32, WHITE, BLACK)
    s.arc(4, 6, 27, 29, 180, 270, LGREEN, 4)
    s.arc(4, 6, 27, 29, 270, 320, YELLOW, 4)
    s.arc(4, 6, 27, 29, 320, 360, LRED, 4)
    s.line([(15, 18), (22, 11)], BLACK, 2)
    s.ell(13, 16, 18, 21, BLACK)
    s.rect(0, 25, 31, 31, CLEAR)
    s.line([(3, 24), (28, 24)], BLACK)


def set_language(s):
    s.round(1, 2, 21, 17, LBLUE, BLACK, 4)
    s.poly([(5, 17), (11, 17), (5, 22)], LBLUE, BLACK)
    s.round(11, 12, 30, 26, YELLOW, BLACK, 4)
    s.poly([(21, 26), (27, 26), (27, 30)], YELLOW, BLACK)
    s.art(5, 5, ['  ##  ', ' #  # ', ' #  # ', ' #### ', ' #  # ', ' #  # '], WHITE)
    s.art(18, 16, [' #### ', '#   # ', '#   # ', ' #### ', '  # # ', ' #  # '], BLACK)


# ---- messages ---------------------------------------------------------------

def info(s):
    s.round(1, 1, 30, 30, LBLUE, BLUE, 8)
    s.rect(14, 6, 17, 9, WHITE)
    s.rect(12, 13, 17, 15, WHITE)
    s.rect(14, 13, 17, 24, WHITE)
    s.rect(11, 23, 20, 25, WHITE)


def warning(s):
    s.poly([(16, 0), (31, 15), (16, 31), (0, 15)], YELLOW, BROWN)
    s.rect(14, 7, 17, 18, BLACK)
    s.rect(14, 21, 17, 24, BLACK)


def error(s):
    s.poly([(10, 1), (21, 1), (30, 10), (30, 21), (21, 30), (10, 30), (1, 21), (1, 10)], RED, BLACK)
    s.rect(7, 13, 24, 18, WHITE)


# ---- the programs -----------------------------------------------------------

def basic(s):
    s.tile(LBLUE)
    if s.small:
        s.art(3, 3, [' #  ##', '## # #', ' # # #', ' # # #', ' # ## '], WHITE)
        s.rect(8, 22, 23, 23, YELLOW)
    else:
        s.art(6, 6, ['  ##   #### ', ' ###  ##  ##', '  ##  ##  ##', '  ##  ##  ##', '  ##  ##  ##', '  ##  ##  ##', ' ####  #### '], WHITE)
        s.rect(6, 17, 21, 18, YELLOW)
        s.rect(6, 22, 16, 23, YELLOW)
        s.rect(19, 21, 23, 24, WHITE)


def calculator(s):
    s.round(5, 1, 26, 30, DGRAY, BLACK, 4)
    s.rect(8, 4, 23, 10, LGREEN)
    for j in range(3):
        for i in range(3):
            x, y = 8 + i * 6, 13 + j * 5
            s.rect(x, y, x + (1 if s.small else 3), y + (1 if s.small else 2), LRED if (i, j) == (2, 2) else WHITE)


def dendy(s):
    s.round(0, 8, 31, 24, LGRAY, BLACK, 6)
    s.rect(4, 15, 12, 17, BLACK)
    s.rect(7, 12, 9, 20, BLACK)
    s.ell(17, 15, 22, 20, RED)
    s.ell(24, 12, 29, 17, RED)


def digger(s):
    s.poly([(9, 14), (22, 14), (28, 20), (15, 31), (3, 20)], LGREEN, BLACK)
    s.line([(3, 20), (28, 20)], GREEN)
    s.line([(11, 20), (15, 30)], GREEN)
    s.line([(20, 20), (15, 30)], GREEN)
    s.line([(12, 12), (26, 1)], BROWN, 3)
    s.arc(8, 0, 34, 22, 185, 285, DGRAY, 3)


def frankamp(s):
    s.tile(BLACK, DGRAY)
    for i, h in enumerate((9, 16, 12, 19, 7)):
        x = 5 + i * 5 if not s.small else 4 + i * 5
        for y in range(25, 25 - h, -4 if s.small else -3):
            s.rect(x, y, x + (2 if s.small else 3), y + (0 if s.small else 1), LRED if y < 10 else YELLOW if y < 16 else LGREEN)


def kickstart(s):
    s.poly([(11, 23), (20, 23), (16, 31)], YELLOW, LRED)
    s.poly([(4, 24), (10, 14), (10, 23)], RED, BLACK)
    s.poly([(27, 24), (21, 14), (21, 23)], RED, BLACK)
    s.poly([(16, 0), (22, 9), (22, 23), (9, 23), (9, 9)], WHITE, BLACK)
    s.ell(12, 9, 19, 16, LCYAN, BLUE)


def manul(s):
    # a manul is a cat: round, with low ears
    s.ell(1, 3, 11, 13, BROWN, BLACK)
    s.ell(20, 3, 30, 13, BROWN, BLACK)
    s.ell(1, 5, 30, 29, LGRAY, BLACK)
    s.rect(9, 12, 12, 15, YELLOW, BLACK if not s.small else None)
    s.rect(19, 12, 22, 15, YELLOW, BLACK if not s.small else None)
    s.poly([(14, 18), (18, 18), (16, 20)], LRED, BLACK if not s.small else None)
    if not s.small:
        for y in (0, 3):
            s.line([(3, 19 + y), (10, 20 + y)], WHITE)
            s.line([(22, 20 + y), (28, 19 + y)], WHITE)
        s.line([(12, 7), (13, 10)], DGRAY)
        s.line([(16, 6), (16, 10)], DGRAY)
        s.line([(20, 7), (19, 10)], DGRAY)
        s.line([(16, 21), (13, 24)], BLACK)
        s.line([(16, 21), (19, 24)], BLACK)


def minesweeper(s):
    s.rect(1, 1, 30, 30, LGRAY, BLACK)
    s.line([(16, 1), (16, 30)], DGRAY)
    s.line([(1, 16), (30, 16)], DGRAY)
    s.rect(17, 17, 29, 29, WHITE)
    s.line([(11, 5), (11, 26)], BLACK, 2)
    s.poly([(13, 4), (27, 10), (13, 16)], RED, BLACK)
    s.rect(6, 25, 17, 27, BLACK)


def nettools(s):
    s.tile(GREEN)
    s.arc(5, 5, 26, 26, 0, 360, LGREEN, 1)
    s.arc(10, 10, 21, 21, 0, 360, LGREEN, 1)
    s.poly([(15, 15), (25, 7), (26, 14)], LGREEN)
    s.rect(9, 19, 11, 21, YELLOW)


def notepad(s):
    s.round(3, 3, 24, 30, YELLOW, BLACK, 3)
    for y in (10, 15, 20, 25):
        s.line([(6, y), (21, y)], BROWN)
    s.poly([(25, 1), (30, 6), (17, 21), (11, 23), (13, 17)], LRED, BLACK)
    s.poly([(13, 17), (17, 21), (11, 23)], WHITE, BLACK)


def paintbrush(s):
    s.arc(1, 14, 22, 32, 90, 250, LMAGENTA, 5)
    s.arc(2, 21, 26, 31, 20, 110, LMAGENTA, 5)
    s.poly([(27, 1), (30, 4), (19, 17), (15, 13)], BROWN, BLACK)
    s.poly([(15, 13), (19, 17), (13, 21), (9, 23), (11, 17)], LCYAN, BLACK)


def pshell(s):
    s.tile(BLUE)
    if s.small:
        s.art(5, 3, ['  #  ', ' ####', '# #  ', ' ### ', '  # #', '#### ', '  #  '], WHITE)
    else:
        s.art(9, 6, ['      ##      ', '   ########   ', '  ##########  ', ' ###  ##  ### ', ' ###  ##      ', ' ###  ##      ', '  #########   ',
                     '   #########  ', '      ##  ### ', '      ##  ### ', ' ###  ##  ### ', '  ##########  ', '   ########   ', '      ##      '], WHITE)


def solitaire(s):
    s.round(1, 6, 15, 27, RED, BLACK, 3)
    s.round(9, 2, 29, 30, WHITE, BLACK, 3)
    s.poly([(19, 6), (26, 16), (12, 16)], BLACK)
    s.ell(12, 13, 19, 20, BLACK)
    s.ell(19, 13, 26, 20, BLACK)
    s.poly([(19, 16), (23, 25), (15, 25)], BLACK)


def video(s):
    s.rect(1, 4, 30, 27, BLACK)
    for x in range(3, 30, 5 if not s.small else 4):
        s.rect(x, 6, x + (2 if not s.small else 1), 7, WHITE)
        s.rect(x, 24, x + (2 if not s.small else 1), 25, WHITE)
    s.rect(3, 10, 28, 21, LBLUE)
    s.poly([(12, 11), (21, 15.9), (12, 20)], WHITE)


def zxspectrum(s):
    s.round(0, 6, 31, 25, BLACK, DGRAY, 3)
    for j in range(3):
        for i in range(5):
            x, y = 3 + i * 4, 10 + j * 4
            s.rect(x, y, x + (0 if s.small else 2), y + (0 if s.small else 1), LGRAY)
    for i, col in enumerate((RED, YELLOW, GREEN, CYAN)):
        s.poly([(22 + i * 2, 24), (25 + i * 2, 24), (30, 24 - 0), (30, 9 + i * 4)], col)


# ---- the paint program's tools (16 x 16; colour 7 is the button) -------------

def art16(*parts):
    def f(s):
        for col, rows in parts:
            s.art(0, 0, rows, col)
    return f


def t(f):
    def g(s):
        f(s.d)
    return g


TOOLS = {
    'free_select': t(lambda d: [d.point([(x, y)], BLACK) for i, (x, y) in enumerate(
        [(3, 8), (3, 6), (4, 4), (6, 3), (8, 3), (10, 4), (12, 5), (13, 7), (13, 9), (12, 11), (10, 12), (8, 12), (6, 12), (4, 10)])]),
    'select': t(lambda d: [d.point([p], BLACK) for p in [(x, y) for x in range(2, 14, 2) for y in (3, 12)] + [(x, y) for y in range(3, 13, 2) for x in (2, 13)]]),
    'eraser': t(lambda d: (d.rounded_rectangle([2, 5, 13, 11], 2, LRED, BLACK), d.rectangle([3, 6, 6, 10], WHITE), d.line([7, 5, 7, 11], BLACK), d.line([1, 14, 9, 14], DGRAY))),
    'fill': t(lambda d: (d.polygon([(3, 6), (12, 6), (11, 13), (4, 13)], LGRAY + 8, BLACK), d.arc([4, 1, 11, 10], 180, 360, BLACK), d.rectangle([4, 7, 11, 9], LBLUE), d.line([14, 8, 14, 12], LBLUE), d.point([(13, 12), (15, 12)], LBLUE))),
    'picker': t(lambda d: (d.line([3, 12, 9, 6], BLACK, 3), d.line([4, 11, 9, 6], LCYAN), d.line([8, 4, 12, 8], BLACK), d.ellipse([10, 1, 14, 5], RED, BLACK), d.point([(2, 14)], BLUE))),
    'magnifier': t(lambda d: (d.ellipse([1, 1, 10, 10], LCYAN, BLACK), d.line([10, 10, 14, 14], BROWN, 2), d.line([4, 5, 7, 5], BLACK), d.line([5, 4, 5, 7], BLACK))),
    'pencil': t(lambda d: (d.polygon([(11, 1), (14, 4), (6, 12), (3, 9)], YELLOW, BLACK), d.polygon([(3, 9), (6, 12), (2, 13)], WHITE, BLACK))),
    'brush': t(lambda d: (d.line([13, 1, 8, 7], BROWN, 2), d.polygon([(6, 7), (9, 10), (6, 13), (1, 14), (3, 10)], LBLUE, BLACK))),
    'airbrush': t(lambda d: (d.rounded_rectangle([7, 6, 13, 14], 1, LGREEN, BLACK), d.rectangle([9, 3, 11, 5], DGRAY), d.point([(6, 3), (4, 2), (4, 4), (2, 1), (2, 3), (2, 5), (0, 2), (0, 4)], BLACK))),
    'text': t(lambda d: (d.rectangle([3, 2, 12, 3], BLACK), d.rectangle([7, 2, 8, 13], BLACK), d.line([3, 4, 3, 5], BLACK), d.line([12, 4, 12, 5], BLACK), d.line([5, 13, 10, 13], BLACK))),
    'line': t(lambda d: (d.line([3, 12, 12, 3], BLACK), d.rectangle([1, 12, 3, 14], LBLUE), d.rectangle([12, 1, 14, 3], LBLUE))),
    'curve': t(lambda d: (d.arc([2, 3, 13, 22], 180, 360, BLACK), d.rectangle([1, 11, 3, 13], LBLUE), d.rectangle([12, 11, 14, 13], LBLUE))),
    'rect': t(lambda d: d.rectangle([2, 4, 13, 11], None, BLACK)),
    'polygon': t(lambda d: d.polygon([(7, 2), (13, 7), (11, 13), (4, 13), (2, 7)], None, BLACK)),
    'ellipse': t(lambda d: d.ellipse([1, 4, 14, 11], None, BLACK)),
    'round_rect': t(lambda d: d.rounded_rectangle([2, 4, 13, 11], 3, None, BLACK)),
}

# file: {array: (drawing, size)}; size None: a whole .ico file, both sizes; 0: its 16 x 16 only
ARRAYS = {
    'src/fn_icons.c': {
        'fn_icon32_folder': (folder, 32), 'fn_icon32_open_folder': (open_folder, 32), 'fn_icon32_document': (document, 32),
        'fn_icon32_text_doc': (text_doc, 32), 'fn_icon32_application': (application, 32), 'fn_icon32_drive': (sd_card, 32),
        'fn_icon32_unknown': (unknown, 32), 'fn_icon16_folder': (folder, 16), 'fn_icon16_open_folder': (open_folder, 16),
        'fn_icon16_document': (document, 16), 'fn_icon16_text_doc': (text_doc, 16), 'fn_icon16_application': (application, 16),
        'fn_icon16_drive': (sd_card, 16), 'fn_icon16_unknown': (unknown, 16), 'fn_icon16_back': (back, 16), 'fn_icon16_up': (up, 16),
        'fn_icon16_cut': (cut, 16), 'fn_icon16_copy': (copy, 16), 'fn_icon16_paste': (paste, 16), 'fn_icon16_cc_app': (compiler, 16),
        'fn_icon32_cc_app': (compiler, 32), 'fn_icon16_default_app': (application, 16), 'fn_icon32_default_app': (application, 32),
        'fn_icon16_delete': (bin_, 16), 'ico_navigator': (compass, None), 'ico_terminal': (terminal, None), 'ico_desktop': (desktop, None),
        'ico_volume': (speaker, 0),
    },
    'src/cp_icons.c': {
        'cp_icon16': (sliders, 16), 'cp_icon32': (sliders, 32), 'cp_snd_icon32': (set_sound, 32), 'cp_disp_icon32': (set_display, 32),
        'cp_sys_icon32': (set_system, 32), 'cp_mouse_icon32': (set_mouse, 32), 'cp_freq_icon32': (set_clocks, 32), 'cp_lang_icon32': (set_language, 32),
    },
    'src/net_icons.c': {
        'ico_connect': (nodes, None), 'ico_net_noact': (traffic(0, 0), 0), 'ico_net_tx': (traffic(1, 0), 0), 'ico_net_rx': (traffic(0, 1), 0),
        'ico_net_tx_rx': (traffic(1, 1), 0),
    },
    'src/dialog_icons.c': {'icon_info_32x32': (info, 32), 'icon_warning_32x32': (warning, 32), 'icon_error_32x32': (error, 32)},
    'src/desktop_icon.c': {'desktop_icon_16x16': (desktop, 16)},
    'src/default_icon.c': {'default_icon_16x16': (application, 16)},
    'apps/source/paintbrush/pb_icons.c': {'icon_' + k: (f, 'tool') for k, f in TOOLS.items()},
}
PROGRAMS = {'basic': basic, 'calculator': calculator, 'dendy': dendy, 'digger': digger, 'frankamp': frankamp, 'kickstart': kickstart, 'manul': manul,
            'minesweeper': minesweeper, 'nettools': nettools, 'notepad': notepad, 'paintbrush': paintbrush, 'pshell': pshell, 'solitaire': solitaire,
            'videoplayer': video, 'zxspectrum': zxspectrum}


def pixels(f, size):
    s = S(size)
    f(s)
    return list(s.im.tobytes())


def ico(f, sizes):
    """A 16-colour .ico file"""
    to_win = {c: i for i, c in enumerate(WIN_TO_CGA)}
    images = []
    for n in sizes:
        px = pixels(f, n)
        rows = [px[y * n:y * n + n] for y in range(n - 1, -1, -1)]
        xor = b''.join(bytes((to_win.get(r[x], 0) << 4) | to_win.get(r[x + 1], 0) for x in range(0, n, 2)) for r in rows)
        mask = b''.join(int(''.join('1' if v == CLEAR else '0' for v in r), 2).to_bytes(n // 8, 'big').ljust(4, b'\0') for r in rows)
        pal = b''.join(bytes((CGA[c][2], CGA[c][1], CGA[c][0], 0)) for c in WIN_TO_CGA)
        images.append(struct.pack('<IiiHHIIiiII', 40, n, n * 2, 1, 4, 0, len(xor) + len(mask), 0, 0, 0, 0) + pal + xor + mask)
    head = struct.pack('<HHH', 0, 1, len(sizes))
    at = 6 + 16 * len(sizes)
    for n, im in zip(sizes, images):
        head += struct.pack('<BBBBHHII', n, n, 16, 0, 1, 4, len(im), at)
        at += len(im)
    return head + b''.join(images)


def body(v, per):
    return ''.join('    ' + ' '.join(f'0x{b:02X},' for b in v[i:i + per]) + '\n' for i in range(0, len(v), per))


def main():
    sheet = []
    for path, arrays in ARRAYS.items():
        p = os.path.join(ROOT, path)
        with open(p, encoding='utf-8') as fh:
            s = fh.read()
        for name, (f, size) in arrays.items():
            if size == 'tool':
                v = [LGRAY if b == CLEAR else b for b in pixels(f, 16)]
            elif size:
                v = pixels(f, size)
            else:
                v = ico(f, (32, 16) if size is None else (16,))
            for z in ((32, 16) if size is None else (16,) if size in (0, 'tool') else (size,)):
                sheet.append((name, f, z))
            per = size if size in (16, 32) else 16
            s, n = re.subn(r'(const uint8_t %s\[[^\]]*\] = \{\n).*?(\};)' % name, lambda m: m.group(1) + body(v, per) + m.group(2), s, flags=re.S)
            assert n == 1, (path, name, n)
        with open(p, 'w', encoding='utf-8') as fh:
            fh.write(s)
    for name, f in PROGRAMS.items():
        data = ico(f, (32, 16))
        out = [f'apps/source/{name}/{name}.ico', f'sdcard/fos/{name}.ico'] + (['sdcard/fos/video.ico'] if name == 'videoplayer' else [])
        for o in out:
            with open(os.path.join(ROOT, o), 'wb') as fh:
                fh.write(data)
        sheet += [(name, f, 32), (name, f, 16)]
    if '--sheet' in sys.argv:
        cols, w, h = 12, 108, 116
        im = Image.new('RGB', (cols * w, (len(sheet) + cols - 1) // cols * h), (170, 170, 170))
        d = ImageDraw.Draw(im)
        for k, (name, f, z) in enumerate(sheet):
            i = Image.new('RGBA', (z, z))
            i.putdata([(0, 0, 0, 0) if v == CLEAR else CGA[v] + (255,) for v in pixels(f, z)])
            i = i.resize((96, 96), 0)
            im.paste(i, (k % cols * w + 6, k // cols * h + 2), i)
            d.text((k % cols * w + 2, k // cols * h + 101), name.replace('fn_icon', '').replace('icon', '')[:17], fill=(0, 0, 0))
        im.save(sys.argv[sys.argv.index('--sheet') + 1])


if __name__ == '__main__':
    main()
