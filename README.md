# World News — 27 November 2026

[![World News 27 Nov 2026](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/c/news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/onlybountyy-hub/news-image-20261127/rank.svg)](https://make.fun/c/news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/onlybountyy-hub/news-image-20261127/reward.svg)](https://make.fun/c/news-image-20261127)

A single 1024×1024 PNG summing up the world news of Friday 27 November 2026,
drawn by `main.py` with the Python standard library only — no PIL, no network,
no external fonts. Text is rendered with a 5×7 bitmap glyph set defined in the
program itself, and the image is encoded with `zlib`/`struct`, so two runs
write byte-identical output.

## The six stories

| Card | Story |
| --- | --- |
| Kuwait strike | Drone strike kills 2 Italians in Kuwait |
| Thanksgiving storm | Storm cuts power to 724,000 homes |
| Europe | EU approves new $49bn loan to aid Ukraine |
| France | Cyberattack hits French agency AFP |
| Thailand | Fire breaks out at Bangkok oil refinery |
| Diplomacy | Trump says Putin "would like a deal" |

Each card carries a flat vector pictogram, a kicker, a headline, a short body
and a region tag — 102 words in total. Nothing in the image goes below 14px.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
```

This writes `out/entry.png` (1024×1024, well under 1 MiB). Running it twice
into different directories produces identical SHA-256 hashes.

## Layout

Masthead "WORLD NEWS · 27 NOV 2026" on top, then a 3×2 grid of 312×428 cards
with a 4px accent bar, pictogram band, kicker, headline and body, and a
region tag at the bottom of each card.
