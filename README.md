# makefun-news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/rendyhermawan22222-source/makefun-news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/rendyhermawan22222-source/makefun-news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

A dense 1024×1024 newspaper front page summing up Thursday 3 December
2026's world news in a single image: **42 verified stories, 14 regions,
38 fields, 13 drawn scenes** — every one of them first reported on that
day (UTC).

## What's on the page

- Thin top bar with the story/region/field counts
- Giant serif date masthead: "Thursday 3 December 2026", with the three
  biggest headlines as the subtitle
- "THE DAY IN UTC" strip — 7 time-stamped events
- "THE DAY IN NUMBERS" strip — 24 killed in Ukraine strikes, 5,366 dead
  in Nepal floods, 85.8% Iran inflation, PNG 81–25, gold $3,673, Doncic's
  91 triple-doubles
- 3 lead cards: Berlin summons envoy as Kyiv toll hits 24; Nobel chair
  ousted 8 days before ceremony; Papua riots toll rises to 10 — each with
  an informative illustration carrying a fact (toll bars, Nobel medal,
  burning building) and a "Why it matters" line
- "THE DAY IN TEN MORE": Rubio warns the Ukraine war could spread, Iran
  vows to break the US blockade, PNG rejects Bougainville independence,
  Pentagon confirms China's space-weapon test, Nepal declares ~4,000 flood
  missing dead, China flies combat patrols near Japan, 122 bodies found in
  a Cape Town funeral home, UAE quits the Sudan Quad, US defines
  ultra-processed food, Doncic's 91st triple-double lifts the Lakers
- "WHERE IT HAPPENED": a real world map (drawn in code) with numbered
  pins for the 13 card stories, dots for the rest, plus a region legend
  with counts
- "ALSO ON THURSDAY — 29 MORE STORIES": two columns of numbered one-liners
- "DATE CHECK": stories left out because they were first reported on
  another day (Buffett dies 1 Dec, Caine dies 1 Dec, British envoy
  residence hit 1 Dec, Spain's final results 30 Nov, Qatar GP race
  30 Nov, Davis Cup final 30 Nov, Saudi–Qatar defence pact 2 Dec, Black
  Friday sales) plus "Not yet" items for Friday 4 December
- Confidence legend: CONFIRMED (2+ outlets) / OFFICIAL (on record) /
  REPORTED (one outlet) / CLAIM (one side's word); every card carries its
  confidence badge with the source named in the badge.

## Sources

Every story was verified against wire and major-outlet reporting for
3 December 2026 (Reuters, AP, BBC, Al Jazeera, AFP, The Guardian, SCMP,
The Hindu, Field Level Media and others). Casualty figures use "at least"
and are never rounded up. Stories that happened on another day are not
counted as 3 December stories — they are listed in DATE CHECK instead.

## How to run

```sh
python3 render.py       # draws entry.png (needs Pillow + DejaVu fonts)
python3 main.py         # validates entry.png and writes output/entry.png
```

Requirements: Python 3.12+ and Pillow (DejaVu fonts vendored in `fonts/`).
The render is deterministic: running it twice produces a byte-identical
PNG (verified: same SHA-256 on repeated runs). Output is exactly
1024×1024 and under 1 MiB. Everything on the page — illustrations and
the map — is drawn in code with Pillow; there are no photos.
---

<sub>Entered on [make.fun](https://make.fun/?ref=731kem14&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>

## How the program works

`main.py` is the graded program and uses the Python standard library only
(the grader installs nothing): it checks that the committed `entry.png` is
a complete PNG (signature, chunk CRCs, IEND present, 1024×1024) and
writes it, byte for byte, to `$MAKEFUN_OUTPUT_DIR/entry.png`.
The page itself is drawn in code by `render.py` (Pillow, run locally;
deterministic, same bytes every run), which produced the committed `entry.png`.
