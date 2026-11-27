# news-image-20261127 — v5

[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/onlybountyy-hub/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/onlybountyy-hub/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

One-image summary of 27 November's world news, rendered as a 1024×1024
poster by `main.py` (pure Python standard library — no PIL, no network,
deterministic output).

## Layout

- **Hero (top 45%, 1024×461):** a Thanksgiving storm at night — dark sky,
  rain, sagging and fallen power cables, and one house window glowing warm
  amber. One caption: "961,000 WITHOUT POWER".
- **Cards (bottom 55%, 2×2 grid, 512×281 each):** white panels, one accent
  colour per story —
  1. Kuwait drone strike (2 Italian technicians killed, Iran denies involvement),
  2. EU $49bn Ukraine loan deadlocked (Czechia, Slovakia, Hungary blocking),
  3. AFP cyberattack,
  4. Bangkok refinery fire.

## Word budget

53 words total across the whole image (hero caption + 4 cards), asserted
in `main.py` (`TOTAL_WORDS <= 62`). Hero caption 35px, card headlines
28px, card bodies 21px — no text under 16px.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
```

Writes `entry.png` (1024×1024) to `$MAKEFUN_OUTPUT_DIR`.
