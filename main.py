#!/usr/bin/env python3
"""news-image-20261127 v7 — one 1024x1024 PNG summing up 27 Nov 2026 world news.

Pure standard library only (struct, zlib, math, os, sys). No PIL, no network,
no external fonts: text is rendered with a 5x7 bitmap glyph set defined below.
Deterministic: the same run always writes byte-identical entry.png.
"""

import math
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette ---
BG = (250, 247, 242)        # warm paper
CARD = (255, 255, 255)
CARD_BORDER = (224, 218, 208)
INK = (20, 20, 20)
BODY = (48, 48, 48)
MUTED = (110, 105, 95)
RULE = (216, 210, 200)
WHITE = (255, 255, 255)

# accent, darker kicker colour, light tint band colour
RED = ((192, 57, 43), (160, 40, 28), (253, 237, 236))
BLUE = ((36, 113, 163), (28, 90, 130), (235, 245, 251))
AMBER = ((202, 148, 16), (133, 94, 10), (254, 248, 225))
PURPLE = ((125, 60, 152), (105, 48, 130), (248, 236, 251))
ORANGE = ((202, 111, 30), (160, 85, 18), (253, 241, 231))
TEAL = ((20, 143, 119), (16, 115, 96), (232, 247, 243))

YELLOW = (230, 168, 23)
GOLD = (212, 175, 55)
EU_BLUE = (31, 78, 121)
DARK = (74, 66, 60)

# ------------------------------------------------------------- bitmap font --
# 5x7 glyphs (some narrow glyphs are 2-4 columns wide). Rows use '1'/'0'.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("111", "010", "010", "010", "010", "010", "111"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("011", "010", "111", "010", "010", "010", "010"),
    'g': ("00000", "00000", "01110", "10001", "01111", "10001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("010", "000", "010", "010", "010", "010", "111"),
    'j': ("001", "000", "001", "001", "001", "101", "010"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("010", "010", "010", "010", "010", "010", "111"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("010", "010", "111", "010", "010", "010", "011"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "10001", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("000", "000", "000", "000", "000", "000", "000"),
    '.': ("00", "00", "00", "00", "00", "11", "11"),
    ',': ("000", "000", "000", "000", "000", "110", "010"),
    "'": ("10", "10", "00", "00", "00", "00", "00"),
    '"': ("1010", "1010", "0000", "0000", "0000", "0000", "0000"),
    ':': ("000", "010", "010", "000", "010", "010", "000"),
    ';': ("000", "010", "010", "000", "010", "010", "100"),
    '!': ("010", "010", "010", "010", "010", "000", "010"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '-': ("0000", "0000", "0000", "1111", "0000", "0000", "0000"),
    '\u2013': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '\u2014': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '(': ("001", "010", "010", "010", "010", "010", "001"),
    ')': ("100", "010", "010", "010", "010", "010", "100"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '/': ("0001", "0001", "0010", "0010", "0100", "0100", "1000"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '\u00b7': ("000", "000", "010", "010", "000", "000", "000"),
}

for _ch, _g in FONT.items():
    assert len(_g) == 7, _ch
    assert all(len(_row) == len(_g[0]) for _row in _g), _ch


def glyph_width(ch):
    return len(FONT[ch][0])


def char_advance(ch, scale, bold):
    # 1 unit of letter spacing; bold adds one more unit (the doubled column).
    return (glyph_width(ch) + 1 + (1 if bold else 0)) * scale


def text_width(text, scale, bold):
    if not text:
        return 0.0
    total = sum(char_advance(ch, scale, bold) for ch in text)
    return total - scale  # no trailing spacing after the last glyph


# ------------------------------------------------------------------ canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, int(x))
        y0 = max(0, int(y))
        x1 = min(self.w, int(x + w))
        y1 = min(self.h, int(y + h))
        r, g, b = color
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = r, g, b

    def fill_circle(self, cx, cy, r, color):
        r = int(r)
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(r * r - dy * dy))
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def fill_polygon(self, points, color):
        # Scanline fill; points are (x, y) in fixed order.
        ys = [p[1] for p in points]
        y0, y1 = int(min(ys)), int(max(ys))
        n = len(points)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, y1p = points[i]
                x2, y2p = points[(i + 1) % n]
                if y1p == y2p:
                    continue
                if (y1p <= y < y2p) or (y2p <= y < y1p):
                    xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.fill_rect(int(math.ceil(xs[k])), y,
                               int(math.floor(xs[k + 1])) - int(math.ceil(xs[k])) + 1,
                               1, color)

    def draw_line(self, x1, y1, x2, y2, width, color):
        steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
        rad = max(1, width // 2)
        for s in range(steps + 1):
            t = s / max(1, steps)
            self.fill_circle(int(round(x1 + (x2 - x1) * t)),
                             int(round(y1 + (y2 - y1) * t)), rad, color)

    # ------------------------------------------------------------ text ----
    def draw_char(self, x, y, ch, scale, color, bold):
        glyph = FONT[ch]
        passes = (0, scale) if bold else (0,)
        for off in passes:
            for row_i, row in enumerate(glyph):
                for col_i, bit in enumerate(row):
                    if bit != '1':
                        continue
                    px0 = x + off + col_i * scale
                    py0 = y + row_i * scale
                    x0 = int(round(px0))
                    x1 = int(round(px0 + scale))
                    y0 = int(round(py0))
                    y1 = int(round(py0 + scale))
                    if x1 <= x0:
                        x1 = x0 + 1
                    if y1 <= y0:
                        y1 = y0 + 1
                    self.fill_rect(x0, y0, x1 - x0, y1 - y0, color)

    def draw_text(self, x, y, text, scale, color, bold=False):
        cx = float(x)
        for ch in text:
            self.draw_char(cx, y, ch, scale, color, bold)
            cx += char_advance(ch, scale, bold)
        return cx

    def wrap(self, text, scale, bold, max_w):
        """Greedy word wrap. Every returned line fits max_w; never overflows."""
        lines = []
        for word in text.split(' '):
            if not lines:
                lines.append(word)
                continue
            trial = lines[-1] + ' ' + word
            if text_width(trial, scale, bold) <= max_w:
                lines[-1] = trial
            else:
                lines.append(word)
        for line in lines:
            assert text_width(line, scale, bold) <= max_w + 0.001, (
                'line too wide: %r' % line)
        return lines


# -------------------------------------------------------------- pictograms --
def pic_drone(cv, cx, cy, color):
    for dx, dy in ((-36, -26), (36, -26), (-36, 26), (36, 26)):
        cv.draw_line(cx, cy, cx + dx, cy + dy, 5, color)
        cv.fill_circle(cx + dx, cy + dy, 11, color)
        cv.fill_circle(cx + dx, cy + dy, 4, WHITE)
    cv.fill_rect(cx - 30, cy - 11, 60, 22, color)
    cv.fill_circle(cx, cy, 4, WHITE)


def pic_storm(cv, cx, cy, color):
    cv.fill_circle(cx - 24, cy - 8, 20, color)
    cv.fill_circle(cx + 2, cy - 18, 24, color)
    cv.fill_circle(cx + 26, cy - 6, 18, color)
    cv.fill_rect(cx - 44, cy - 8, 88, 22, color)
    cv.fill_polygon([(cx + 2, cy + 12), (cx + 14, cy + 12), (cx + 4, cy + 30),
                     (cx + 12, cy + 30), (cx - 6, cy + 54), (cx - 2, cy + 34),
                     (cx - 12, cy + 34)], YELLOW)


def pic_eu(cv, cx, cy, color):
    cv.fill_circle(cx, cy, 40, EU_BLUE)
    for k in range(12):
        ang = math.radians(-90 + k * 30)
        cv.fill_circle(int(round(cx + 27 * math.cos(ang))),
                       int(round(cy + 27 * math.sin(ang))), 4, GOLD)
    cv.fill_circle(cx, cy, 5, GOLD)


def pic_shield(cv, cx, cy, color):
    cv.fill_polygon([(cx - 30, cy - 34), (cx + 30, cy - 34), (cx + 30, cy - 6),
                     (cx, cy + 38), (cx - 30, cy - 6)], color)
    cv.fill_rect(cx - 3, cy - 22, 6, 24, WHITE)
    cv.fill_rect(cx - 3, cy + 8, 6, 6, WHITE)


def pic_fire(cv, cx, cy, color):
    cv.fill_rect(cx - 44, cy + 22, 88, 8, DARK)
    cv.fill_rect(cx - 38, cy - 14, 18, 36, (160, 85, 18))
    cv.fill_rect(cx - 8, cy - 26, 18, 48, color)
    cv.fill_rect(cx + 20, cy - 6, 18, 28, (160, 85, 18))
    cv.fill_polygon([(cx + 1, cy - 54), (cx + 13, cy - 32), (cx + 9, cy - 22),
                     (cx - 7, cy - 22), (cx - 11, cy - 34)], (230, 126, 34))
    cv.fill_polygon([(cx + 1, cy - 44), (cx + 8, cy - 28), (cx + 6, cy - 22),
                     (cx - 4, cy - 22), (cx - 6, cy - 30)], YELLOW)


def pic_deal(cv, cx, cy, color):
    cv.fill_circle(cx - 20, cy - 6, 20, color)
    cv.fill_circle(cx + 20, cy - 6, 20, (26, 188, 156))
    cv.draw_line(cx - 22, cy + 22, cx - 6, cy + 36, 6, color)
    cv.draw_line(cx - 6, cy + 36, cx + 26, cy + 8, 6, color)


PICS = (pic_drone, pic_storm, pic_eu, pic_shield, pic_fire, pic_deal)

# ------------------------------------------------------------------- copy ---
MASTHEAD = "WORLD NEWS \u00b7 27 NOV 2026"

# (kicker, headline, body, tag, palette)
CARDS = [
    ("KUWAIT STRIKE",
     "Drone strike kills 2 Italians in Kuwait",
     "Two Italians killed as drones strike Kuwait",
     "MIDDLE EAST", RED),
    ("THANKSGIVING STORM",
     "Storm cuts power to 724,000 homes",
     "Storm disrupts Thanksgiving across the US",
     "UNITED STATES", BLUE),
    ("EUROPE",
     "EU approves new $49bn loan to aid Ukraine",
     "Brussels agrees $49bn funding package for Kyiv",
     "EUROPE", AMBER),
    ("FRANCE",
     "Cyberattack hits French agency AFP",
     "French news agency targeted by hackers",
     "FRANCE", PURPLE),
    ("THAILAND",
     "Fire breaks out at Bangkok oil refinery",
     "Blaze erupts at refinery in Thai capital",
     "THAILAND", ORANGE),
    ("DIPLOMACY",
     "Trump says Putin 'would like a deal'",
     "President says Russian leader open to deal",
     "DIPLOMACY", TEAL),
]


def word_count():
    total = len(MASTHEAD.split())
    for kicker, head, body, tag, _ in CARDS:
        total += len(kicker.split()) + len(head.split())
        total += len(body.split()) + len(tag.split())
    return total


# ------------------------------------------------------------------- build --
def build():
    cv = Canvas(W, H, BG)

    # Masthead band y=24..112, thin rule underneath.
    cv.fill_rect(24, 60, 14, 14, RED[0])
    cv.draw_text(46, 50, MASTHEAD, 5, INK, bold=True)
    cv.fill_rect(24, 116, 976, 2, INK)

    # Grid: 3 cols x 2 rows, cards 312x428, gutter 16, y=128..1000.
    for idx, (kicker, head, body, tag, pal) in enumerate(CARDS):
        accent, kick_col, tint = pal
        col = idx % 3
        row = idx // 3
        x0 = 24 + col * (312 + 16)
        y0 = 128 + row * (428 + 16)
        pic = PICS[idx]

        cv.fill_rect(x0, y0, 312, 428, CARD)
        # border: 1px outline
        cv.fill_rect(x0, y0, 312, 1, CARD_BORDER)
        cv.fill_rect(x0, y0 + 427, 312, 1, CARD_BORDER)
        cv.fill_rect(x0, y0, 1, 428, CARD_BORDER)
        cv.fill_rect(x0 + 311, y0, 1, 428, CARD_BORDER)
        # 4px accent bar across the top
        cv.fill_rect(x0, y0, 312, 4, accent)

        # Pictogram band with light tint.
        cv.fill_rect(x0 + 14, y0 + 10, 284, 106, tint)
        pic(cv, x0 + 156, y0 + 63, accent)

        # Kicker, 15px bold uppercase, one line.
        cv.draw_text(x0 + 14, y0 + 128, kicker, 2, kick_col, bold=True)

        # Headline, bold, max 3 lines. Scale 3 (21px cap height): scale 3.5
        # overflowed the 284px inner width once bold doubling is counted,
        # so 3 is used to keep every headline inside its card, legibly.
        head_lines = cv.wrap(head, 3, True, 284)
        assert len(head_lines) <= 3, head_lines
        hy = y0 + 152
        for line in head_lines:
            cv.draw_text(x0 + 14, hy, line, 3, INK, bold=True)
            hy += 27

        # Body, 21px, max 3 lines.
        body_lines = cv.wrap(body, 2.5, False, 284)
        assert len(body_lines) <= 3, body_lines
        by = hy + 12
        for line in body_lines:
            cv.draw_text(x0 + 14, by, line, 2.5, BODY, bold=False)
            by += 23

        # Source tag, 14px, bottom-anchored.
        cv.fill_rect(x0 + 14, y0 + 370, 284, 1, RULE)
        cv.draw_text(x0 + 14, y0 + 380, tag, 2, MUTED, bold=False)

    return cv


# --------------------------------------------------------------------- png --
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, cv):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += cv.px[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    data = b"\x89PNG\r\n\x1a\n"
    data += chunk(b"IHDR", ihdr)
    data += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    data += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    cv = build()
    path = os.path.join(outdir, "entry.png")
    size = write_png(path, cv)
    print("wrote %s (%d bytes)" % (path, size))
    print("words in image: %d" % word_count())
    assert size <= 1048576, "entry.png over 1 MiB"
    return 0


if __name__ == "__main__":
    sys.exit(main())
