#!/usr/bin/env python3
"""news-image-20261127 v6: one-page world-news front page, 1024x1024.

Pure stdlib. Renders to a bytearray RGB buffer and writes a PNG with
zlib + struct (IHDR/IDAT/IEND, filter 0 per scanline, CRC32).
Hand-coded 5x7 bitmap font, integer scaling. No randomness, no network,
no third-party imports. Deterministic: two runs write identical bytes.

Layout (spec v6, DeepSeek V4.1 Flash consultation 27 Nov 2026):
  masthead 8% top, hero left 58% x 62% (Kuwait drone strike),
  4 story cards stacked 4x1 on the right, bottom strip 30%
  (three one-liners left, one big stat right). 64 words total.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# --- palette: high contrast only, ONE accent colour (red) ---
INK = (17, 17, 17)        # near-black
PAPER = (255, 255, 255)   # white
GREY = (242, 242, 242)    # card fill
NAVY = (27, 42, 74)       # hero illustration panel
STEEL = (220, 224, 232)   # rotor discs / light silhouette parts
ACCENT = (198, 12, 48)    # the single accent: hero + stat number
GREEN = (0, 146, 70)      # Italian flag stripe (flag colours, not accent)
FLAGRED = (206, 43, 55)   # Italian flag stripe

# --- 5x7 bitmap font: '#' = on, '.' = off. Uppercase + digits + punctuation.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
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
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ',': ("00000", "00000", "00000", "00000", "00100", "00100", "01000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ';': ("00000", "00100", "00000", "00000", "00100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
}


def char_advance(scale):
    """Horizontal advance per glyph: 5 scaled columns + 1 scaled gap."""
    return 5 * scale + max(1, scale // 4)


def text_width(text, scale):
    return len(text) * char_advance(scale) - max(1, scale // 4)


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def fill_rect(self, x, y, w, h, color):
        r, g, b = color
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i] = r
                self.buf[i + 1] = g
                self.buf[i + 2] = b

    def fill_circle(self, cx, cy, rad, color):
        for dy in range(-rad, rad + 1):
            dx = math.isqrt(rad * rad - dy * dy)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, color)

    def fill_polygon(self, pts, color):
        """Scanline fill of a simple polygon given as [(x, y), ...]."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j]))
                xb = int(math.floor(xs[j + 1]))
                if xb >= xa:
                    self.fill_rect(xa, y, xb - xa + 1, 1, color)

    def draw_char(self, ch, x, y, scale, color):
        glyph = FONT.get(ch.upper(), FONT['?'])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    self.fill_rect(x + col * scale, y + row * scale,
                                   scale, scale, color)

    def draw_text(self, text, x, y, scale, color):
        adv = char_advance(scale)
        for i, ch in enumerate(text):
            self.draw_char(ch, x + i * adv, y, scale, color)

    def draw_text_centered(self, text, cx, y, scale, color):
        self.draw_text(text, cx - text_width(text, scale) // 2, y, scale, color)


def png_chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, canvas):
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter 0: none
        raw += canvas.buf[y * stride:(y + 1) * stride]
    data = zlib.compress(bytes(raw), 9)
    png = b"\x89PNG\r\n\x1a\n"
    png += png_chunk(b"IHDR", ihdr)
    png += png_chunk(b"IDAT", data)
    png += png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)

# --- All rendered copy. Word budget 55-65 total; asserted in main().
# Facts used (only these): Kuwait drone strike, 2 Italians killed;
# EU $49bn loan; AFP cyberattack; Bangkok refinery; Thanksgiving storm,
# 724,000 without power; Trump-Putin "would like a deal".
MASTHEAD_LEFT = "WORLD NEWS"            # 2 words
MASTHEAD_RIGHT = "27 NOV 2026"          # 3 words
HERO_LINES = ["KUWAIT DRONE", "STRIKE KILLS", "2 ITALIANS"]  # 7 words
DECK = "Drone attack hits base; Rome confirms deaths"        # 7 words
CARDS = [
    (["EU approves $49bn", "Ukraine loan"], "Loan backs Kyiv"),       # 5+3
    (["AFP hit by", "cyberattack"], "News agency targeted"),          # 4+3
    (["Bangkok refinery", "fire contained"], "Blaze at oil plant"),   # 4+4
    (["Trump, Putin seek", "Ukraine deal"], "Both want deal"),         # 5+3
]
ONE_LINERS = [
    "Storm cuts power: 724,000",   # 4 words
    "Italy mourns two dead",       # 4 words
    "Kyiv gets $49bn lifeline",    # 4 words
]
STAT_NUMBER = "724,000"             # 1 word
STAT_LABEL = "WITHOUT POWER"        # 2 words


def all_texts():
    texts = [MASTHEAD_LEFT, MASTHEAD_RIGHT, DECK, STAT_NUMBER, STAT_LABEL]
    texts += HERO_LINES
    for lines, sub in CARDS:
        texts += lines
        texts.append(sub)
    texts += ONE_LINERS
    return texts


def word_count():
    return sum(len(t.split()) for t in all_texts())


def draw_drone(cv, cx, cy):
    """Top-down quadcopter silhouette, white/steel on the navy panel."""
    # rotor discs at the four corners
    for (rx, ry) in ((cx - 118, cy - 62), (cx + 118, cy - 62),
                     (cx - 118, cy + 62), (cx + 118, cy + 62)):
        cv.fill_circle(rx, ry, 34, STEEL)
        cv.fill_circle(rx, ry, 8, NAVY)
    # arms: thick diagonal bars from body to rotors
    for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        ex, ey = cx + sx * 118, cy + sy * 62
        cv.fill_polygon([(cx + sx * 18, cy + sy * 8),
                         (cx + sx * 8, cy + sy * 18),
                         (ex + sx * 8, ey + sy * 18),
                         (ex + sx * 18, ey + sy * 8)], PAPER)
    # central body + nose
    cv.fill_rect(cx - 58, cy - 18, 116, 36, PAPER)
    cv.fill_polygon([(cx + 58, cy - 18), (cx + 96, cy), (cx + 58, cy + 18)],
                    PAPER)
    cv.fill_rect(cx - 78, cy - 8, 20, 16, PAPER)
    # red accent dot: camera / strike marker
    cv.fill_circle(cx, cy, 10, ACCENT)
    cv.fill_circle(cx, cy, 4, PAPER)


def build():
    cv = Canvas(W, H, PAPER)

    # ---- masthead: 8% top (~82px). Black bar, white type, red rule.
    cv.fill_rect(0, 0, W, 78, INK)
    cv.draw_text(MASTHEAD_LEFT, 24, 22, 5, PAPER)
    cv.draw_text(MASTHEAD_RIGHT, W - 24 - text_width(MASTHEAD_RIGHT, 5),
                 22, 5, PAPER)
    cv.fill_rect(0, 78, W, 4, ACCENT)

    # ---- hero: left 58% x 62% (~594 x 635). Headline ~64px (scale 9).
    hx, hy = 24, 106
    for i, line in enumerate(HERO_LINES):
        cv.draw_text(line, hx, hy + i * 70, 9, INK)
    cv.fill_rect(hx, 326, 120, 6, ACCENT)
    # deck, 2 lines, ~22px (scale 3)
    cv.draw_text("Drone attack hits base; Rome", hx, 352, 3, INK)
    cv.draw_text("confirms deaths", hx, 380, 3, INK)

    # hero illustration: navy panel with drone silhouette + flag stripes
    px, py, pw, ph = 24, 420, 562, 280
    cv.fill_rect(px, py, pw, ph, NAVY)
    cv.fill_rect(px, py, pw, 3, INK)
    cv.fill_rect(px, py + ph - 3, pw, 3, INK)
    cv.fill_rect(px, py, 3, ph, INK)
    cv.fill_rect(px + pw - 3, py, 3, ph, INK)
    draw_drone(cv, 305, 545)
    # Italian flag stripes, bottom-left of the panel
    fy = py + ph - 44
    cv.fill_rect(px + 20, fy, 28, 44, GREEN)
    cv.fill_rect(px + 48, fy, 28, 44, PAPER)
    cv.fill_rect(px + 76, fy, 28, 44, FLAGRED)

    # ---- story cards: right 38% x 62%, stacked 4x1 (NOT a 2x2 grid).
    cx0, cw = 618, 390
    for i, (lines, sub) in enumerate(CARDS):
        cy0 = 94 + i * 160
        cv.fill_rect(cx0, cy0, cw, 150, GREY)
        cv.fill_rect(cx0, cy0, cw, 3, INK)
        cv.fill_rect(cx0, cy0 + 147, cw, 3, INK)
        cv.fill_rect(cx0, cy0, 3, 150, INK)
        cv.fill_rect(cx0 + cw - 3, cy0, 3, 150, INK)
        cv.fill_rect(cx0, cy0, 8, 150, INK)
        tx = cx0 + 26
        for j, line in enumerate(lines):
            cv.draw_text(line, tx, cy0 + 18 + j * 34, 4, INK)
        cv.draw_text(sub, tx, cy0 + 18 + len(lines) * 34 + 12, 3, INK)

    # ---- bottom strip: 30% height. Black band, one-liners left,
    # one big stat (white box, red number) right. Replaces any ticker.
    cv.fill_rect(0, 730, W, 294, INK)
    for i, line in enumerate(ONE_LINERS):
        ly = 782 + i * 75
        cv.fill_rect(24, ly + 5, 12, 12, PAPER)
        cv.draw_text(line, 48, ly, 3, PAPER)
    # stat box
    sx0, sy0, sw, sh = 638, 754, 362, 246
    cv.fill_rect(sx0, sy0, sw, sh, PAPER)
    cv.draw_text_centered(STAT_NUMBER, sx0 + sw // 2, sy0 + 52, 9, ACCENT)
    cv.draw_text_centered(STAT_LABEL, sx0 + sw // 2, sy0 + 150, 4, INK)
    return cv


def main():
    total = word_count()
    print("words:", total)
    assert 55 <= total <= 65, "word budget 55-65 violated: %d" % total
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path, build())
    print("wrote", path, size, "bytes")
    assert size <= 1048576, "entry.png over 1 MiB"
    with open(path, "rb") as f:
        head = f.read(24)
    w, h = struct.unpack(">II", head[16:24])
    print("dimensions:", w, "x", h)
    assert (w, h) == (1024, 1024), "must be 1024x1024"


if __name__ == "__main__":
    main()
