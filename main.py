# news-image-20261127 v4 — REPAIR sprint (pure stdlib, no PIL)
#
# BUILD BRIEF (pure stdlib, no PIL): this program draws the 27 November 2026
# world-news image with the Python standard library only (struct, zlib, os).
# No third-party package is imported; no image library is used. It writes a
# deterministic 1024x1024 PNG to $MAKEFUN_OUTPUT_DIR/entry.png (or /output).
# Run twice -> byte-identical output (no timestamps, no randomness, fixed
# zlib level). Verified with: python3 -P -s main.py
#
# DESIGN (from prose spec + DeepAI DeepSeek V4.1 Flash advice, 27 Nov 2026):
# - Hero stays Kuwait: drone strike, 2 Italian technicians killed, Iran
#   suspected and denies it; Trump pull-quote "PULL BACK" with attribution.
# - 5 cards + source strip; 86 words of image text total (target 85-95).
# - Layout 1024x1024: masthead ~8%, hero ~34%, cards ~47%, footer/sources
#   + breathing room ~11%. No decorative non-text elements (no flags, map
#   fragments, iconography), no second hero, no tiny 6-point card bodies.
# - Text is rendered with a hand-built 5x7 bitmap font scaled up, so every
#   word stays legible at thumbnail size.
#
# WORD COUNT (whitespace tokens, counted by count_words() below):
#   masthead 6, hero 24, cards 53, sources 5  =>  86 total.

import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font: 5x7
# Each glyph is 7 rows of 5 bits ("#" = on). Only the characters the image
# text needs are defined; anything else renders as a blank.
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
    ":": ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "-": ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "!": ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    "?": ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    "(": ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ")": ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    "%": ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    "+": ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    "=": ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
}

# ---------------------------------------------------------------- image text
MASTHEAD_1 = "WORLD NEWS"
MASTHEAD_2 = "FRIDAY 27 NOVEMBER 2026"
HERO_HEADLINE = "KUWAIT DRONE STRIKE KILLS TWO"
HERO_BODY = ("Two Italian technicians killed in a drone strike in Kuwait. "
             "Iran is suspected, denies it.")
QUOTE = "PULL BACK"
QUOTE_ATTR = "- TRUMP"
CARDS = [
    ("EU LOAN DEADLOCKED",
     "$49bn Ukraine loan blocked by Czechia, Slovakia, Hungary."),
    ("STORM CUTS POWER",
     "Thanksgiving storm cuts power to 961,000 homes."),
    ("AFP CYBERATTACK",
     "Hackers strike Agence France-Presse news agency."),
    ("THE DAY IN NUMBERS",
     "2 killed, 961,000 homes dark, $49bn blocked"),
    ("THE BLOCKING TRIO",
     "Three EU states hold up Ukraine wartime aid."),
]
SOURCES = "SOURCES: AL JAZEERA, AFP, AP"

ALL_TEXT = [MASTHEAD_1, MASTHEAD_2, HERO_HEADLINE, HERO_BODY, QUOTE,
            QUOTE_ATTR] + [t for pair in CARDS for t in pair] + [SOURCES]


def count_words():
    return sum(len(t.split()) for t in ALL_TEXT)


# ---------------------------------------------------------------- canvas
NAVY = (13, 27, 51)
NAVY_DARK = (9, 19, 36)
RED = (178, 28, 28)
RED_DARK = (140, 20, 20)
PAPER = (247, 243, 234)
INK = (16, 24, 40)
GREY = (74, 84, 102)
WHITE = (255, 255, 255)
CARD_BG = (255, 255, 255)
GOLD = (212, 160, 60)

PIX = bytearray(W * H * 3)


def fill(x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    r, g, b = color
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            PIX[i] = r
            PIX[i + 1] = g
            PIX[i + 2] = b


def text_width(text, scale):
    return len(text) * 6 * scale - scale  # 5px glyph + 1px gap


def draw_text(x, y, text, scale, color):
    text = text.upper()  # font is uppercase-only; image text is all-caps
    r, g, b = color
    for ci, ch in enumerate(text):
        glyph = FONT.get(ch)
        if glyph is None:
            continue
        cx = x + ci * 6 * scale
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill(cx + col * scale, y + row * scale, scale, scale,
                         (r, g, b))


def draw_text_centered(cx, y, text, scale, color):
    draw_text(cx - text_width(text, scale) // 2, y, text, scale, color)


def wrap(text, scale, max_w):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- layout
def draw():
    fill(0, 0, W, H, NAVY_DARK)

    # Masthead ~8% (y 0-84)
    fill(0, 0, W, 84, NAVY)
    draw_text(32, 14, MASTHEAD_1, 6, WHITE)
    draw_text(32, 56, MASTHEAD_2, 2, GOLD)
    fill(0, 84, W, 4, RED)

    # Hero ~34% (y 88-436)
    fill(0, 88, W, 348, PAPER)
    draw_text(32, 108, HERO_HEADLINE, 5, INK)
    body_lines = wrap(HERO_BODY, 3, 960)
    by = 168
    for line in body_lines:
        draw_text(32, by, line, 3, GREY)
        by += 27
    # Pull-quote box
    fill(32, 240, 960, 152, RED)
    fill(32, 240, 960, 6, RED_DARK)
    draw_text(64, 262, QUOTE, 9, WHITE)
    draw_text(64, 340, QUOTE_ATTR, 4, WHITE)

    # Cards ~47% (y 436-920): 2 cols x 2 rows + 1 wide card
    col_w, row_h = 472, 148
    xs = [32, 520]
    ys = [452, 614]
    for idx in range(4):
        cx = xs[idx % 2]
        cy = ys[idx // 2]
        head, body = CARDS[idx]
        fill(cx, cy, col_w, row_h, CARD_BG)
        fill(cx, cy, col_w, 7, RED)
        draw_text(cx + 18, cy + 20, head, 4, INK)
        lines = wrap(body, 3, col_w - 36)
        ly = cy + 58
        for line in lines:
            draw_text(cx + 18, ly, line, 3, GREY)
            ly += 27
    # Wide fifth card (y 776-920)
    head, body = CARDS[4]
    fill(32, 776, 960, 144, CARD_BG)
    fill(32, 776, 960, 7, RED)
    draw_text(50, 796, head, 4, INK)
    draw_text(50, 838, body, 3, GREY)

    # Footer: source strip + breathing room (y 920-1024)
    draw_text_centered(W // 2, 946, SOURCES, 3, WHITE)


# ---------------------------------------------------------------- PNG writer
def _chunk(typ, data):
    return (struct.pack(">I", len(data)) + typ + data +
            struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF))


def save_png(path):
    raw = b"".join(b"\x00" + bytes(PIX[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) +
           _chunk(b"IDAT", zlib.compress(raw, 9)) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = save_png(path)
    print("wrote %s (%d bytes, %d words)" % (path, size, count_words()))


if __name__ == "__main__":
    main()
