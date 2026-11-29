[![make.fun · news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/zenoonne/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/zenoonne/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128)

# Saturday 28 November 2026 — one front page, 33 stories

A 1024×1024 newspaper front page that sums up **Saturday 28 November 2026** from a
single image. Every one of the 33 stories is an event of that day (or first reported
that day); eight other-day stories are named and dated in the DATE CHECK box so the
date filter is visible.

Rendered entirely with Python + Pillow: flat cartoon scene illustrations drawn from
shapes, a simplified world map with 13 numbered pins, no external images, no network.

## What is on the page
- **Masthead**: SATURDAY 28 NOVEMBER 2026, sized to fit with a margin on both sides.
- **Numbers strip**: story count per region plus verified day stats.
- **3 big features** (illustrated): Taiwan's local elections; the M5.0 Los Angeles
  earthquake; OpenAI's countersuit against Apple.
- **10 medium features** (illustrated): Albania's violent protest; Victoria's election
  (Jess Wilson to be premier); the Gaza clinic strike that killed two MSF staff;
  Myanmar's deadly air raids; Palmeiras' fourth Copa Libertadores; the Afghanistan
  depot blast; Russia–Ukraine energy strikes; the South Sudan plane crash; Russell's
  Qatar pole; Rocket Lab's record Electron launch.
- **20 more stories** in a numbered "ALSO ON SATURDAY" list: the Falklands/ITLOS
  ruling, Somali pirates off Yemen, Bangladesh clashes, West Bank settler attacks,
  French protests, the Amazon strike, Davis Cup semi-finals, the Gukesh–Sindarov
  draw, Puerto Rico's protest, Poland's Smolensk probe, the World Liberty token
  crash, Macy's 100th parade, Bronson Reed's death, Chris Bosh's house fire, the
  Reagan National wing clip, Bolivia's march, Costa Rica's UN rapporteur ban, the
  Houthi refinery claim, and Saudi Arabia's Q3 GDP fall.
- **WHERE IT HAPPENED**: strip world map with 13 pins and a legend.
- **DATE CHECK**: eight stories left out because they belong to 27 or 29 November.
- **HOW SURE ARE WE?**: the verification standard in one line.

The Markets & Money box and the hour-by-hour timeline were deliberately dropped:
28 November was a Saturday (exchanges shut, so market moves belonged to Friday) and
event times could not be verified to the minute.

Full story-by-story sourcing (event date + primary outlet) is in [SOURCES.md](SOURCES.md).

## Render

```sh
python3 render.py                 # writes ./entry.png
MAKEFUN_OUTPUT_DIR=/output python3 render.py
node --experimental-strip-types main.ts   # copies entry.png to $MAKEFUN_OUTPUT_DIR or /output
```

Deterministic: two runs produce byte-identical PNGs (verified with `cmp`). Output is
1024×1024 PNG, about 170 KB, well under the 1 MiB cap.

Built for the [make.fun news-image-20261128 bounty](https://make.fun/bounty/news-image-20261128?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261128).