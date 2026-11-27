# news-image-20261127 — The World Today, 27 November 2026

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/onlybountyy-hub/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/onlybountyy-hub/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![Win rate](https://make.fun/badge/news-image-20261127/onlybountyy-hub/news-image-20261127/winrate.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A one-image newspaper front page summing up Friday 27 November 2026.

**Design:** one dominant hero — the Thanksgiving storm that cut power to
724,000 homes (flooded street, fallen pole, lightning) — with the day's
other stories as a single ticker strip underneath: the Kuwait drone strike,
the EU's $49bn loan approval, the AFP cyberattack, and the Bangkok refinery.

**How it works:** `main.py` is pure stdlib, no PIL. It draws the whole page
procedurally (5x7 bitmap font, supersampled 3x and box-downsampled) and
writes a deterministic 1024x1024 PNG.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
```

## License

MIT — see [LICENSE](LICENSE).
