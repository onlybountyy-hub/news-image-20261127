#!/usr/bin/env python3
"""news-image-20261127 v2 — pure stdlib, no PIL.

Draws a 1024x1024 newspaper front page summing up Friday 27 November 2026:
one dominant Thanksgiving-storm hero (~68% of the canvas) plus a ticker
strip with the day's other stories. Renders at 3x supersampling, then
box-downsamples to 1024x1024 for anti-aliasing. Deterministic: fixed seed,
no time, no network, no third-party packages.

Usage:  MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py   -> out/entry.png
"""
import os
import struct
import zlib

W, H = 1024, 1024
SS = 3                      # supersampling factor
SW, SH = W * SS, H * SS

# ---------------------------------------------------------------- palette
NAVY      = (11, 31, 58)    # deep navy masthead / headline band
NAVY_DK   = (7, 20, 38)
SLATE     = (38, 56, 78)
SKY_TOP   = (16, 28, 48)
SKY_MID   = (30, 48, 70)
SKY_LOW   = (52, 70, 92)
WHITE     = (255, 255, 255)
OFFWHITE  = (238, 240, 243)
LIGHTGREY = (205, 212, 220)
ORANGE    = (255, 122, 26)  # single accent
RED       = (214, 48, 49)
YELLOW    = (255, 214, 90)  # lightning
WATER     = (24, 44, 66)
WATER_LT  = (58, 86, 112)
HOUSE     = (10, 16, 26)
POLE      = (8, 12, 20)
RAIN      = (150, 175, 200)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 chars, '#' = on. Uppercase + digits + punctuation.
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
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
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
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '\u00b7': ("00000", "00000", "00000", "01100", "01100", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
class Canvas:
    """RGB pixel buffer in supersampled space; all coords in final px."""

    def __init__(self):
        self.px = bytearray(SW * SH * 3)

    def _idx(self, x, y):
        return (y * SW + x) * 3

    def set(self, x, y, color):
        if 0 <= x < SW and 0 <= y < SH:
            i = self._idx(x, y)
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def rect(self, x0, y0, x1, y1, color):
        """Fill rect, coords in final px (floats ok)."""
        ax0 = max(0, int(round(x0 * SS)))
        ay0 = max(0, int(round(y0 * SS)))
        ax1 = min(SW, int(round(x1 * SS)))
        ay1 = min(SH, int(round(y1 * SS)))
        for y in range(ay0, ay1):
            base = (y * SW + ax0) * 3
            for x in range(ax0, ax1):
                i = base + (x - ax0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def blend_rect(self, x0, y0, x1, y1, color, alpha):
        """Fill rect with alpha (0..1) over existing pixels."""
        ax0 = max(0, int(round(x0 * SS)))
        ay0 = max(0, int(round(y0 * SS)))
        ax1 = min(SW, int(round(x1 * SS)))
        ay1 = min(SH, int(round(y1 * SS)))
        inv = 1.0 - alpha
        for y in range(ay0, ay1):
            base = (y * SW + ax0) * 3
            for x in range(ax0, ax1):
                i = base + (x - ax0) * 3
                self.px[i] = int(color[0] * alpha + self.px[i] * inv)
                self.px[i + 1] = int(color[1] * alpha + self.px[i + 1] * inv)
                self.px[i + 2] = int(color[2] * alpha + self.px[i + 2] * inv)

    def hline(self, x0, x1, y, color, thick=1.0):
        self.rect(x0, y - thick / 2.0, x1, y + thick / 2.0, color)

    def vline(self, x, y0, y1, color, thick=1.0):
        self.rect(x - thick / 2.0, y0, x + thick / 2.0, y1, color)

    def line(self, x0, y0, x1, y1, color, thick=1.0):
        """Bresenham line in supersampled space with square brush."""
        X0, Y0 = int(round(x0 * SS)), int(round(y0 * SS))
        X1, Y1 = int(round(x1 * SS)), int(round(y1 * SS))
        r = max(1, int(round(thick * SS / 2.0)))
        dx, dy = abs(X1 - X0), abs(Y1 - Y0)
        sx = 1 if X0 < X1 else -1
        sy = 1 if Y0 < Y1 else -1
        err = dx - dy
        x, y = X0, Y0
        while True:
            for by in range(y - r, y + r + 1):
                for bx in range(x - r, x + r + 1):
                    self.set(bx, by, color)
            if x == X1 and y == Y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def poly(self, pts, color):
        """Scanline polygon fill; pts = [(x, y), ...] in final px."""
        sp = [(p[0] * SS, p[1] * SS) for p in pts]
        ys = [p[1] for p in sp]
        y0, y1 = int(max(0, min(ys))), int(min(SH - 1, max(ys)))
        n = len(sp)
        for y in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, y1p = sp[i]
                x2, y2p = sp[(i + 1) % n]
                if (y1p <= y < y2p) or (y2p <= y < y1p):
                    t = (y - y1p) / (y2p - y1p)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(round(xs[k])))
                xb = min(SW - 1, int(round(xs[k + 1])))
                for x in range(xa, xb + 1):
                    self.set(x, y, color)

    def ellipse(self, cx, cy, rx, ry, color):
        """Filled ellipse, coords in final px."""
        CX, CY = int(round(cx * SS)), int(round(cy * SS))
        RX, RY = max(1, int(round(rx * SS))), max(1, int(round(ry * SS)))
        for y in range(max(0, CY - RY), min(SH, CY + RY + 1)):
            dy = (y - CY) / RY
            dx = (1.0 - dy * dy) ** 0.5
            xa = max(0, int(CX - dx * RX))
            xb = min(SW - 1, int(CX + dx * RX))
            for x in range(xa, xb + 1):
                self.set(x, y, color)

    # ------------------------------------------------------------ text
    def text_width(self, s, unit):
        """Width in final px of string s at font-unit size `unit`."""
        return len(s) * 6 * unit - unit

    def text(self, x, y, s, unit, color):
        """Draw text; (x, y) = top-left in final px.
        `unit` = final px per font pixel (float ok). Returns width drawn.
        The 5x7 font holds capitals only, so input is upper-cased here."""
        s = s.upper()
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[' '])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        px0 = cx + col * unit
                        py0 = y + row * unit
                        px1 = px0 + unit
                        py1 = py0 + unit
                        # keep at least 1 supersampled pixel per cell
                        ax0 = int(round(px0 * SS))
                        ay0 = int(round(py0 * SS))
                        ax1 = max(ax0 + 1, int(round(px1 * SS)))
                        ay1 = max(ay0 + 1, int(round(py1 * SS)))
                        for yy in range(ay0, ay1):
                            for xx in range(ax0, ax1):
                                self.set(xx, yy, color)
            cx += 6 * unit
        return cx - x - unit

    def text_center(self, cx, y, s, unit, color):
        w = self.text_width(s, unit)
        self.text(cx - w / 2.0, y, s, unit, color)
        return w


# ---------------------------------------------------------------- rng (deterministic)
_seed = [987654321]

def rnd():
    _seed[0] = (_seed[0] * 1103515245 + 12345) & 0x7FFFFFFF
    return _seed[0] / 0x7FFFFFFF


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


# ---------------------------------------------------------------- masthead
def draw_masthead(c):
    c.rect(0, 0, W, 56, NAVY)
    c.text(28, 15, "THE WORLD TODAY", 3.4, WHITE)
    date = "FRIDAY 27 NOVEMBER 2026"
    w = c.text_width(date, 2.6)
    c.text(W - 28 - w, 17, date, 2.6, ORANGE)
    c.hline(0, W, 56, ORANGE, 3)


# ---------------------------------------------------------------- hero: storm
def draw_hero(c):
    top, bot = 56, 756          # hero band: 700 px = 68% of canvas
    # sky gradient, dark stormy navy -> slate
    for y in range(top, bot, 4):
        t = (y - top) / (bot - top)
        col = lerp(SKY_TOP, SKY_LOW, t * t)
        c.rect(0, y, W, min(bot, y + 4), col)
    # storm clouds: overlapping dark ellipses along the top
    for (cx, cy, rx, ry, col) in [
        (120, 92, 190, 46, NAVY_DK), (330, 78, 230, 54, (13, 24, 42)),
        (560, 96, 210, 50, NAVY_DK), (800, 80, 240, 56, (13, 24, 42)),
        (960, 100, 170, 44, NAVY_DK), (60, 150, 150, 34, SLATE),
        (900, 160, 170, 36, SLATE),
    ]:
        c.ellipse(cx, cy, rx, ry, col)
    # lightning bolt, upper right
    bolt = [(742, 108), (712, 190), (742, 190), (700, 300), (726, 300),
            (688, 420), (742, 268), (714, 268), (756, 190), (726, 190)]
    c.poly(bolt, (255, 236, 160))
    c.poly([(742, 108), (712, 190), (742, 190), (700, 300), (726, 300),
            (688, 420), (742, 268), (714, 268), (756, 190), (726, 190)],
           YELLOW)
    # glow: a few short bright strokes around the bolt
    c.line(700, 300, 688, 420, YELLOW, 2.0)
    # rain: slanted streaks, denser toward the top
    for _ in range(420):
        x = 20 + rnd() * (W - 40)
        y = top + 6 + rnd() * (bot - top - 90)
        ln = 14 + rnd() * 26
        c.line(x, y, x - 5, y + ln, RAIN, 1.1)
    # distant houses, dark silhouettes on the horizon (y ~ 470-560)
    horizon = 560
    for (hx, hw, hh) in [(60, 150, 84), (240, 130, 66), (400, 170, 92),
                          (600, 140, 74), (770, 160, 88)]:
        c.rect(hx, horizon - hh, hx + hw, horizon, HOUSE)
        c.poly([(hx - 8, horizon - hh), (hx + hw / 2, horizon - hh - 34),
                (hx + hw + 8, horizon - hh)], HOUSE)
    # one faint lit window, most homes dark
    c.rect(96, horizon - 58, 112, horizon - 40, (120, 100, 40))
    # fallen utility pole, leaning hard, with sagging wires
    c.line(880, horizon - 10, 760, horizon - 150, POLE, 7)
    c.line(742, horizon - 168, 778, horizon - 132, POLE, 5)
    c.line(700, horizon - 150, 560, horizon - 96, (30, 40, 56), 2.0)
    c.line(700, horizon - 150, 860, horizon - 60, (30, 40, 56), 2.0)
    c.line(560, horizon - 96, 430, horizon - 60, (30, 40, 56), 1.6)
    # bent tree, wind-blown
    c.line(180, horizon, 150, horizon - 130, POLE, 6)
    c.line(150, horizon - 130, 96, horizon - 168, POLE, 4)
    c.line(150, horizon - 130, 196, horizon - 172, POLE, 4)
    c.line(150, horizon - 130, 128, horizon - 190, POLE, 3)
    # flooded street: water from horizon to bottom of hero
    c.rect(0, horizon, W, bot, WATER)
    for i in range(26):
        y = horizon + 8 + i * 7
        wdt = 60 + rnd() * 420
        x = rnd() * (W - wdt)
        c.rect(x, y, x + wdt, y + 2.2, WATER_LT)
    # reflections of the lightning in the flood water
    c.rect(690, 600, 760, 604, (150, 140, 70))
    c.rect(700, 640, 740, 643, (120, 112, 56))
    # kicker tag, top-left of hero
    c.rect(28, 78, 28 + 178, 78 + 34, RED)
    c.text(40, 85, "UNITED STATES", 2.4, WHITE)
    # headline band: dark overlay at the bottom of the hero
    c.blend_rect(0, 596, W, bot, (4, 10, 20), 0.72)
    c.hline(0, W, 596, ORANGE, 3)
    c.text(28, 612, "THANKSGIVING STORM", 7.6, WHITE)
    c.text(28, 668, "BLACKS OUT 724,000 HOMES", 6.4, ORANGE)
    c.text(28, 722, "Flooded streets. Fallen lines. Homes in the dark.",
           2.7, LIGHTGREY)


# ---------------------------------------------------------------- ticker strip
def draw_ticker(c):
    top, bot = 756, 1024        # ticker band: 268 px
    c.rect(0, top, W, bot, OFFWHITE)
    c.hline(0, W, top, RED, 4)
    # label
    c.text(28, top + 20, "ALSO TODAY", 3.0, RED)
    # one flowing ticker strip: the remaining stories, one per line,
    # separated by orange dots — a strip, not cards
    lines = [
        "Kuwait drone strike \u00b7 2 Italians killed",
        "EU approves $49bn loan \u00b7 AFP cyberattack",
        "Bangkok refinery",
    ]
    y = top + 62
    for txt in lines:
        unit = 3.8
        while c.text_width(txt, unit) > W - 56 and unit > 2.0:
            unit -= 0.1
        c.text(28, y, txt, unit, NAVY)
        y += 52
    # underline the strip
    c.hline(28, W - 28, top + 224, LIGHTGREY, 2)
    c.text(28, top + 234, "THE WORLD IN ONE IMAGE", 2.2, SLATE)


# ---------------------------------------------------------------- downsample + PNG
def downsample(c):
    """Box-average the 3x buffer down to 1024x1024 RGB bytes."""
    out = bytearray(W * H * 3)
    for y in range(H):
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * SW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += c.px[i]
                    g += c.px[i + 1]
                    b += c.px[i + 2]
            o = (y * W + x) * 3
            out[o] = r // 9
            out[o + 1] = g // 9
            out[o + 2] = b // 9
    return bytes(out)


def png_bytes(rgb):
    """Minimal deterministic PNG encoder (filter 0, zlib level 9)."""
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += rgb[y * stride:(y + 1) * stride]
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    c = Canvas()
    draw_hero(c)
    # masthead last: the hero's storm clouds reach up to the top edge and
    # must not paint over the masthead text
    draw_masthead(c)
    draw_ticker(c)
    data = png_bytes(downsample(c))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path} ({len(data)} bytes)")


if __name__ == "__main__":
    main()
