#!/usr/bin/env python3
"""news-image-20261127 v5: one-image summary of 27 November world news.

Layout (1024x1024 PNG, pure Python stdlib only):
  - Hero (top 45%, 1024x461): Thanksgiving storm at night -- dark sky,
    rain, fallen power cables, one house window glowing warm amber.
    One caption: "961,000 WITHOUT POWER".
  - Cards (bottom 55%, y=461..1024): 2x2 grid, 512x281 each, white
    panels, one accent colour per story. No 5th card, no pull-quote,
    no chart, no ticker.
Word budget: total <= 62 words across the whole image (asserted).
Typography: hero caption 35px, card headlines 28px, card bodies 21px.
No text under 16px anywhere. Text is drawn with a hand-built 5x7
bitmap font scaled up (no font files, no PIL, no third-party imports).
Deterministic: fixed seed, no timestamps, no network.
"""

import os
import struct
import zlib

W, H = 1024, 1024
HERO_H = 461  # 45% of 1024

# ---------------------------------------------------------------- font sizes
# 5x7 glyph scaled by N gives cap height 7*N px.
HERO_SCALE = 5       # 35px >= 34px
HEADLINE_SCALE = 4   # 28px >= 22px
BODY_SCALE = 3       # 21px >= 16px
assert 7 * HERO_SCALE >= 34
assert 7 * HEADLINE_SCALE >= 22
assert 7 * BODY_SCALE >= 16

# ------------------------------------------------------------------- content
HERO_CAPTION = "961,000 WITHOUT POWER"

# (accent colour, headline, body) -- 12-15 words per card.
CARDS = [
    ("#C0392B", "KUWAIT STRIKE",
     "Two Italian technicians killed as drone hits base. Iran denies involvement."),
    ("#1F4E9C", "EU LOAN DEADLOCK",
     "Ukraine $49bn loan stalled as Czechia, Slovakia, Hungary block it."),
    ("#6C3483", "AFP CYBERATTACK",
     "Hackers hit the news agency systems, disrupting operations worldwide today."),
    ("#D35400", "BANGKOK FIRE",
     "Blaze erupts at the refinery, smoke drifts over the city."),
]

ALL_TEXT = [HERO_CAPTION] + [t for _, h, b in CARDS for t in (h, b)]
TOTAL_WORDS = sum(len(t.split()) for t in ALL_TEXT)
assert TOTAL_WORDS <= 62, "word budget exceeded: %d" % TOTAL_WORDS

# ------------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 bits ("1" = ink). Uppercase + digits + punctuation.
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ",": ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
}


def text_width(text, scale):
    """Pixel width of rendered text (uppercased)."""
    return len(text) * 6 * scale - scale


def draw_text(px, x, y, text, scale, color):
    """Draw uppercased text; top-left at (x, y). Returns width used."""
    text = text.upper()
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT[" "])
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    for dy in range(scale):
                        for dx in range(scale):
                            set_px(px, cx + c * scale + dx,
                                   y + r * scale + dy, color)
        cx += 6 * scale
    return cx - x - scale


# --------------------------------------------------------------- pixel canvas
def new_canvas():
    return bytearray(W * H * 3)


def set_px(px, x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def get_px(px, x, y):
    i = (y * W + x) * 3
    return (px[i], px[i + 1], px[i + 2])


def blend_px(px, x, y, color, alpha):
    """Blend color over existing pixel; alpha 0.0-1.0."""
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = int(px[i] * (1 - alpha) + color[0] * alpha)
        px[i + 1] = int(px[i + 1] * (1 - alpha) + color[1] * alpha)
        px[i + 2] = int(px[i + 2] * (1 - alpha) + color[2] * alpha)


def fill_rect(px, x0, y0, x1, y1, color):
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    for y in range(y0, y1):
        base = (y * W + x0) * 3
        for x in range(x0, x1):
            i = base + (x - x0) * 3
            px[i], px[i + 1], px[i + 2] = color


def blend_rect(px, x0, y0, x1, y1, color, alpha):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend_px(px, x, y, color, alpha)


def hexcol(s):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def draw_line(px, x0, y0, x1, y1, color, thick=1):
    """Bresenham line with square brush of `thick` px."""
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    x, y = x0, y0
    while True:
        for oy in range(thick):
            for ox in range(thick):
                set_px(px, x + ox, y + oy, color)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy


def draw_curve(px, p0, p1, p2, color, thick=2, steps=90):
    """Quadratic Bezier through control point p1."""
    prev = None
    for k in range(steps + 1):
        t = k / steps
        x = int((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0])
        y = int((1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
        if prev is not None:
            draw_line(px, prev[0], prev[1], x, y, color, thick)
        prev = (x, y)


def lcg(seed):
    """Deterministic pseudo-random generator (no `random` module state)."""
    state = seed & 0x7FFFFFFF
    while True:
        state = (1103515245 * state + 12345) & 0x7FFFFFFF
        yield state / 0x7FFFFFFF


# ------------------------------------------------------------------ hero scene
def draw_hero(px):
    # Night-sky vertical gradient: near-black top to storm-slate horizon.
    top = (7, 10, 20)
    bot = (24, 33, 52)
    for y in range(HERO_H):
        t = y / max(1, HERO_H - 1)
        c = tuple(int(top[i] * (1 - t) + bot[i] * t) for i in range(3))
        fill_rect(px, 0, y, W, y + 1, c)

    # Faint stars (deterministic).
    rnd = lcg(20261127)
    for _ in range(70):
        sx = int(next(rnd) * W)
        sy = int(next(rnd) * 170)
        b = 90 + int(next(rnd) * 110)
        set_px(px, sx, sy, (b, b, min(255, b + 30)))

    # Distant lightning glow, upper right.
    for r in range(150, 0, -1):
        a = 0.10 * (1 - r / 150)
        for ang in range(0, 360, 3):
            import math
            x = int(860 + r * math.cos(math.radians(ang)))
            y = int(120 + r * math.sin(math.radians(ang)) * 0.7)
            if 0 <= x < W and 0 <= y < HERO_H:
                blend_px(px, x, y, (150, 170, 220), a)

    # Ground: dark wet street at the bottom of the hero.
    fill_rect(px, 0, 420, W, HERO_H, (10, 12, 18))

    # House 1 (left): silhouette with exactly ONE lit amber window.
    fill_rect(px, 110, 300, 430, 420, (13, 16, 24))
    # Roof: proper triangle, apex at top centre (270, 215), base y=300.
    for y in range(215, 301):
        t = (y - 215) / 85.0
        half = int(160 * t)
        fill_rect(px, 270 - half, y, 270 + half, y + 1, (13, 16, 24))
    # Lit window + warm glow halo (radial falloff).
    wx, wy, ww, wh = 236, 330, 52, 64
    glow_c, win_c = (255, 170, 60), (255, 190, 90)
    for r in range(150, 0, -1):
        a = 0.28 * (1 - r / 150)
        cx, cy = wx + ww // 2, wy + wh // 2
        for xx in range(cx - r, cx + r + 1, 3):
            yy_span = int(((r * r - (xx - cx) ** 2) ** 0.5) * 0.75) if r * r >= (xx - cx) ** 2 else 0
            for yy in range(cy - yy_span, cy + yy_span + 1, 3):
                blend_px(px, xx, yy, glow_c, a)
    fill_rect(px, wx, wy, wx + ww, wy + wh, win_c)
    # Window cross frame (dark mullions).
    fill_rect(px, wx + ww // 2 - 2, wy, wx + ww // 2 + 2, wy + wh, (40, 28, 10))
    fill_rect(px, wx, wy + wh // 2 - 2, wx + ww, wy + wh // 2 + 2, (40, 28, 10))
    # Amber light spilling onto the wet ground below the window.
    for k in range(46):
        a = 0.20 * (1 - k / 46)
        blend_rect(px, wx + 6, 420 + k, wx + ww - 6, 421 + k, glow_c, a)

    # House 2 (right): dark, all windows unlit (power out).
    fill_rect(px, 640, 320, 930, 420, (11, 14, 21))
    # Roof: proper triangle, apex at top centre (785, 245), base y=320.
    for y in range(245, 321):
        t = (y - 245) / 75.0
        half = int(145 * t)
        fill_rect(px, 785 - half, y, 785 + half, y + 1, (11, 14, 21))
    fill_rect(px, 700, 348, 748, 396, (26, 34, 48))
    fill_rect(px, 800, 348, 848, 396, (26, 34, 48))

    # Leaning utility pole + sagging / fallen cables.
    draw_line(px, 520, 210, 500, 420, (20, 22, 30), 7)
    draw_line(px, 500, 210, 560, 196, (20, 22, 30), 5)  # crossarm
    cable = (60, 66, 84)
    # Cable from pole top sagging to house 1 roof.
    draw_curve(px, (505, 215), (300, 300), (150, 268), cable, 3)
    # Cable from pole top sagging to house 2 roof.
    draw_curve(px, (545, 205), (700, 285), (880, 300), cable, 3)
    # Fallen cable: draped down to the wet street, lying across it.
    draw_curve(px, (505, 230), (430, 380), (330, 448), cable, 3)
    draw_curve(px, (330, 448), (430, 456), (560, 446), cable, 3)
    # Snapped cable end hanging from the pole.
    draw_curve(px, (560, 198), (585, 300), (570, 380), cable, 2)

    # Rain streaks (deterministic, diagonal).
    rnd = lcg(961000)
    for _ in range(170):
        rx = int(next(rnd) * W)
        ry = int(next(rnd) * HERO_H)
        ln = 10 + int(next(rnd) * 14)
        for k in range(ln):
            blend_px(px, rx - k // 3, ry + k, (140, 160, 200), 0.35)

    # Hero caption: white 35px text on a translucent dark band, top centre.
    cap_w = text_width(HERO_CAPTION, HERO_SCALE)
    cap_x = (W - cap_w) // 2
    cap_y = 34
    blend_rect(px, cap_x - 26, cap_y - 18, cap_x + cap_w + 26,
               cap_y + 7 * HERO_SCALE + 18, (0, 0, 0), 0.55)
    draw_text(px, cap_x, cap_y, HERO_CAPTION, HERO_SCALE, (255, 255, 255))


# ---------------------------------------------------------------------- cards
def wrap_text(text, max_chars):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_cards(px):
    # Bottom region base (gaps between white panels).
    fill_rect(px, 0, HERO_H, W, H, (210, 212, 216))
    card_w, card_h = 512, 281
    for idx, (accent, headline, body) in enumerate(CARDS):
        cx = (idx % 2) * card_w
        cy = HERO_H + (idx // 2) * card_h
        # White panel with a small gap around it.
        fill_rect(px, cx + 4, cy + 4, cx + card_w - 4, cy + card_h - 4,
                  (255, 255, 255))
        # Accent bar across the top of the panel.
        fill_rect(px, cx + 4, cy + 4, cx + card_w - 4, cy + 14,
                  hexcol(accent))
        # Headline in accent colour, 28px.
        draw_text(px, cx + 26, cy + 34, headline, HEADLINE_SCALE,
                  hexcol(accent))
        # Body in near-black, 21px, wrapped to fit the panel.
        lines = wrap_text(body, 25)
        by = cy + 34 + 7 * HEADLINE_SCALE + 22
        for line in lines:
            draw_text(px, cx + 26, by, line, BODY_SCALE, (30, 30, 34))
            by += 7 * BODY_SCALE + 7


# ------------------------------------------------------------------ PNG output
def encode_png(px):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)  # filter: none
        raw += px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


def main():
    px = new_canvas()
    draw_hero(px)
    draw_cards(px)
    data = encode_png(px)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not os.path.isdir(out_dir):
        out_dir = os.getcwd()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes), words=%d" % (path, len(data), TOTAL_WORDS))


if __name__ == "__main__":
    main()
