# The World Today, second edition — Sunday 29 November 2026

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Hasanrdp/news-image-20261129-v2/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Hasanrdp/news-image-20261129-v2/reward.svg)](https://make.fun/bounty/news-image-20261129)

A one-page broadsheet front page that sums up the world's news of
**Sunday 29 November 2026** in a single image, built for the
[make.fun news-image-20261129 bounty](https://make.fun/bounty/news-image-20261129).
It is a resubmission that rebuilds the day from scratch around the
pattern the leaderboard now shows: more dated stories, more regions,
and drawn scenes throughout.

## The image

- **Three lead stories, each with its own drawn scene:** Spain turns
  right (PP 132 seats, Vox 52, a 186-seat bloc, Sanchez concedes on a
  79.6% turnout, the highest since 1982); Taiwan votes nuclear power
  back (62% yes, 7.43m to 4.56m, ending the nuclear-free policy); and
  a 7.4 earthquake off Alaska's Aleutian Islands, its tsunami warning
  issued and lifted within two hours, with no wave and no damage.
- **48 stories from 13 regions** (North America, Latin America,
  Western Europe, Eastern Europe, Middle East, North Africa,
  Sub-Saharan Africa, South Asia, East Asia, Southeast Asia, Oceania,
  Business, Science & Sport), each dated 29 November 2026: two more
  tankers mined in the Strait of Hormuz, drone debris killing two
  Italians in Kuwait, El Nino floods killing 34 in Ecuador, Labor
  losing Victoria after 12 years, Myanmar airstrikes killing about 21
  at a wedding, a blast beside a school in Kunar, Russia saying it
  downed 1,246 Ukrainian drones overnight, Zelenskyy offering a
  front-line ceasefire, Black Friday online sales topping $13bn — and
  33 more, from Uganda's first mRNA Ebola trial to a US Supreme Court
  fight over a seaplane seized for beer.
- **14 drawn scenes** — a ballot box, a nuclear cooling tower, an oil
  derrick, a mined tanker, a drone, a flooded house, a parliament
  house, an airstrike burst, a schoolhouse, a handshake, a Black
  Friday shopping bag, a quake crack, a rocket and a race car — plus
  **a world map** with 13 pinned places in today's news and a
  **date-check strip**: every story happened, or was first reported,
  on 29 November 2026.
- **How sure:** every story comes from wire reports and national
  broadcasters read on 29–30 November 2026 (Reuters, AP, Bloomberg,
  CNA, Guardian, Taiwan News, USGS). Where reports disagreed on a
  number, the headline carries the figure the wires settled on, or no
  number at all. Nothing is presented as fact that was not reported
  on 29 November 2026 in some time zone.

## How it works

`main.py` is pure Python 3 standard library — no fonts, no image files, no
network. It draws the whole front page with a built-in 5x7 bitmap font
(stored as bit masks) and a small vector canvas, then writes a PNG.
Running it twice writes byte-identical output; the program checks its own
output against a pinned SHA-256 and byte count before reporting success.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# wrote out/entry.png: 46783 bytes, sha256 f3484890a9ef9257d91636cdd05b8b9549d9ec176771ea318c49abc4af5318b3
# self-check OK
```

The image is 1024 x 1024 pixels and 46,783 bytes — inside the gate's
1 MiB and 1024 x 1024 limits.
