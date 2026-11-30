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
masthead, a six-number stat strip, colour region chips, a UTC
timeline, three hero cards with drawn scenes of the actual
events (Spain's election result, the Hormuz mine claim, Beijing's
answer to Taiwan's vote), twelve grid cards each with its own
drawn scene, a world map with numbered pins, a 22-story ALSO
list, and a red DATE CHECK box.

37 dated stories · 10 regions · 15 fields. Every story happened
or was first reported on Sunday 29 November 2026, as the named
outlets reported it; items that only look like Sunday news are
listed in DATE CHECK with their real dates. All times are UTC.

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
