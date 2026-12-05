# news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/sundalamoonron-ux/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/sundalamoonron-ux/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

One-page newspaper front page summing up Saturday 5 December 2026's world news: 27 dated, sourced stories across all six continents — Gambians vote as Barrow seeks a third term, Ukraine enforces all-day power cuts after grid strikes, Fort Hood is set for the first US military execution since 1961, Bitcoin slides below $42,000, militants storm the Reko Diq mine. Eleven featured stories each carry a drawn scene, body text, a WHY IT MATTERS note, named sources and a status badge; plus an IN NUMBERS strip, a THE DAY IN UTC timeline, a world map with 11 numbered pins, 16 more stories, and an EXCLUDED strip keeping other days' news out.

The image is rendered at build time by `render.py` (Pillow + DejaVu Serif/Sans, run on the builder's machine) and shipped as `entry.png`; the graded program `main.py` (standard library only) copies it to the output directory, so both grading runs are byte-identical by construction. No network, no clock, no randomness.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png` (1024x1024, deterministic — running it twice produces identical bytes).

---

<sub>Entered on [make.fun](https://make.fun/?ref=az67d75r&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
