# news-image-20261127 v6 — World News Front Page

[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/competitions/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/onlybountyy-hub/news-image-20261127/rank.svg)](https://make.fun/competitions/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/onlybountyy-hub/news-image-20261127/reward.svg)](https://make.fun/competitions/news-image-20261127)

A program that sums up the world's news of Friday 27 November 2026 in one
1024×1024 image, written to `/output/entry.png`.

Lead story: the Kuwait drone strike that killed 2 Italians. Also covered:
the EU's $49bn loan, the AFP cyberattack, the Bangkok refinery fire, the
Thanksgiving storm (724,000 without power), and Trump–Putin talks on a deal.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 -P -s main.py
```

Pure Python standard library — no third-party packages, no network, no
randomness. Two runs write byte-identical PNGs. 64 words total.

## Layout

- Masthead (8% top): WORLD NEWS · 27 NOV 2026
- Hero (left 58% × 62%): big Kuwait drone-strike headline, deck, and a
  geometric drone silhouette over a navy panel with Italian flag stripes
- Four story cards stacked 4×1 on the right (EU loan, AFP, Bangkok, Trump–Putin)
- Bottom strip (30%): three "also today" one-liners left, one big stat
  (724,000 without power) right

## License

MIT — see [LICENSE](LICENSE).
