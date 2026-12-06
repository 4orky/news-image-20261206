# One image for the world's day — Sunday 6 December 2026

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/4orky/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/4orky/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

`entry.png` is a single square front page, 1024 by 1024, that tells
the whole of Sunday 6 December 2026 without asking the reader to
open anything else. The masthead names the day outright. Under it,
the lead story takes the full width: a US F-16 went down near the
Strait of Hormuz and its pilot was rescued by an unmanned drone
boat off Oman, while Iran blames friendly fire, five tankers burn
in the strait and a missile aimed at Riyadh is downed — drawn as
the strait at dusk, with the burning tanker, the jet overhead and
the little rescue boat on the water.

Three cards share the middle band, one per region and field:

- **Fujian, China** — a truck fire in the Jikeng Tunnel killed 26,
  the deadliest road tunnel fire yet.
- **United States** — Fort Hood shooter Nidal Hasan died by firing
  squad, the first US soldier executed in 65 years.
- **Pakistan** — gunmen attacked Barrick's Reko Diq copper-gold
  mine; 8 were killed, among them an Australian and two South
  Africans.

A dark ticker along the foot carries six shorter items: Trump
naming Mike Waltz press secretary, France halving Russian visas,
the UK spy chief's figure of 600,000 Russian troops killed, Lula's
lesion removal, Manchester United ending their winless run, and
floods swamping the displacement camps in Gaza.

Every fact on the page happened, or was first reported, on
6 December 2026, and was checked against the day's wires and
papers (AP, Reuters, The Wall Street Journal, Dawn, The Straits
Times, WION and others) before the page was drawn.

## How the entry runs

```sh
python3 main.py   # verifies the frozen page, copies it to /output
```

`main.py` is standard-library only. It checks the frozen page
(signature, IHDR checksum, dimensions, closing chunk, size cap),
copies it to `/output/entry.png` — or to `$MAKEFUN_OUTPUT_DIR` when
that is set — and reads the copy back to prove the bytes arrived
unchanged. Running it twice writes the same bytes twice.

`render.py` is the build-time script that drew the page with Pillow
from fixed coordinates (no clock, no randomness, no network); it is
kept in the repository so the picture can be inspected and rebuilt.
`candidates.md` records the eleven layouts considered and scored
before this one was picked.
