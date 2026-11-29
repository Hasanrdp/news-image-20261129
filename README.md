# The World Today — Sunday 29 November 2026

[![news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Hasanrdp/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Hasanrdp/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

A one-page newspaper front page that sums up the world's news of
**Sunday 29 November 2026** in a single image, built for the
[make.fun news-image-20261129 bounty](https://make.fun/bounty/news-image-20261129).

## The image

- **Three lead stories, each with its own drawn scene:** Spain votes in a
  snap general election (PP ahead in the polls, Vox may enter national
  government for the first time since Franco, 176 seats to win); Taiwan's
  nuclear referendum passes with 62% (7.43m yes against 4.56m no), ending
  the nuclear-free policy, as the KMT wins 11 of 22 local posts; and OPEC+
  meets at 13:00 GMT to set 2027 oil quotas, with targets likely held for
  Q1 and Brent at $95.44.
- **36 stories from 10 regions** (Europe, Asia, Middle East, Africa, Latin
  America, North America, Pacific, Business, Science, Sport), each dated
  29 November 2026: mines hitting two more tankers in the Strait of Hormuz,
  drone debris killing two Italians in Kuwait, El Nino floods killing 34 in
  Ecuador, Labor losing Victoria after 12 years, Myanmar airstrikes killing
  dozens at a wedding venue, a blast beside a school in Kunar, Russia saying
  it downed 1,246 Ukrainian drones overnight, Netanyahu offering a rotating
  premiership to Eisenkot, Black Friday online sales topping $13bn — and 24
  more, from Uganda's first mRNA Ebola trial to a US Supreme Court fight
  over a seaplane seized for beer.
- **12 drawn scenes** — a ballot box, a nuclear cooling tower, an oil
  derrick, a mined tanker, a drone, a flooded house, a parliament house, an
  airstrike burst, a schoolhouse, a drone interception, a handshake and a
  Black Friday shopping bag — plus **a world map** with 10 pinned places in
  today's news and a **date-check strip**: every story happened, or was
  first reported, on 29 November 2026.
- **How sure:** every story comes from wire reports read on the morning of
  29 November 2026 (Reuters, AP, Bloomberg, CNA, Guardian, Taiwan News).
  Where reports disagreed on a number, the headline carries no number.
  Nothing is presented as fact that was not reported on 29 November 2026
  in some time zone.

## How it works

`main.py` is pure Python 3 standard library — no fonts, no image files, no
network. It draws the whole front page with a built-in 5x7 bitmap font and
a small vector canvas, then writes a PNG. Running it twice writes
byte-identical output; the program checks its own output against a pinned
SHA-256 and byte count before reporting success.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# wrote out/entry.png: 34710 bytes, sha256 633405caeb87efb1e0ec4755756a682f2fb1c971818df13918ea59a559f68e35
```

The image is 1024 x 1024 pixels and 34,710 bytes — inside the gate's
1 MiB and 1024 x 1024 limits.
