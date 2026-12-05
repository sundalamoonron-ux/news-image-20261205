# news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/sundalamoonron-ux/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/sundalamoonron-ux/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

One-page newspaper front page summing up Saturday 5 December 2026's world news: 31 dated stories across all six continents — Russian strikes hit Kyiv again, killing 25 and damaging the German embassy; Bitcoin falls below $50,000 for the first time since August 2024; India hikes its repo rate to 6%; a world map with 12 numbered pins, an IN NUMBERS strip of the day's markets, named sources on every story, and an EXCLUDED strip keeping other days' news out. Drawn entirely in code (pure Python standard library, hand-rolled 5x7 bitmap font, deterministic PNG writer) — no network, no clock, no randomness.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

This writes `out/entry.png` (1024x1024, deterministic — running it twice produces identical bytes).

---

<sub>Entered on [make.fun](https://make.fun/?ref=az67d75r&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
