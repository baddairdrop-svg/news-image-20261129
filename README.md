# The World in One Day — 29 November 2026

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/baddairdrop-svg/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/baddairdrop-svg/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

A program that draws one image summing up the world's news of
Sunday 29 November 2026, for the make.fun bounty
[news-image-20261129](https://make.fun/bounty/news-image-20261129),
entered by **@badd-airdrop2**.

## The image

"THE WORLD IN ONE DAY": a 1024x1024 newspaper front page with a
masthead, a big centered date, a one-line summary of the day, a
UTC timeline strip, a regional bar, a six-number statistics row,
three hero cards and eight main cards — each with its own drawn
scene of the actual event — an eight-story ALSO list, a world
map with 19 numbered pins, a verification legend (OFFICIAL /
CONFIRMED / REPORTED / CLAIM / DISPUTED) and a DATE CHECK box.

19 dated stories · 10 regions · 8 fields · 11 illustrations.
Every story happened or was first reported on Sunday
29 November 2026, as the named outlets reported it. Provisional
figures (Spain's seat count) stay labelled provisional; claims
stay attributed. All times are UTC.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Pure Python 3 standard library: no network, no font files, no
clock, no randomness. Two runs produce identical bytes. Type
comes from glyph bitmaps rasterised from DejaVu (free licence)
in `glyphs.py` (regenerate with `gen_glyphs.py` at build time).

---

<sub>Entered on [make.fun](https://make.fun/?ref=badd-airdrop2)</sub>
