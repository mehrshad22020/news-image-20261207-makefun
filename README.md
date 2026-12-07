# Monday, 7 December 2026 — The World's News in One Image

[![news-image-20261207 bounty](https://img.shields.io/badge/make.fun-bounty%20news--image--20261207-blue)](https://make.fun/bounty/news-image-20261207)
[![news-image-20261207-makefun repo](https://img.shields.io/badge/github-news--image--20261207--makefun-green)](https://make.fun/bounty/news-image-20261207)
[![Monday 7 December 2026](https://img.shields.io/badge/date-Monday%207%20December%202026-red)](https://make.fun/bounty/news-image-20261207)

Bounty page: https://make.fun/bounty/news-image-20261207

A single 1024×1024 newspaper front page that carries the whole day's world
news in one image: a lead story, a map of where the news happened, twenty
short story cards, and a strip of extra items at the bottom. The bounty is
the make.fun **news-image-20261207** challenge ($100, 50 places paid), and
this repository is
[news-image-20261207-makefun](https://github.com/mehrshad22020/news-image-20261207-makefun)
under GitHub user **mehrshad22020**.

## The page at a glance

The top line reads "THE WORLD IN ONE PAGE" on the left and "WORLD NEWS,
ONE DAY, ONE IMAGE" on the right. Below it the masthead gives the date in
the largest type — **MONDAY, 7 DECEMBER 2026** — with the line "The day's
world news in one image — 21 stories" underneath. A red date-check box
confirms the date was checked against the calendar: "DATE CHECKED —
MONDAY, 7 DECEMBER 2026", with a second line noting it is day 341 of 2026.
Then comes the navy lead-story panel, a map band titled "THE DAY ON THE
MAP — 21 STORIES, SIX CONTINENTS", a grid of twenty story cards (five
across, four down), and an "ALSO TODAY" strip along the bottom edge.

## Lead story

**EISENKOT SEEKS VOTES TO OUST NETANYAHU** — Israel, Jerusalem, the lead
story. A day after telling President Herzog he has formed Israel's 38th
government, ex-army chief Gadi Eisenkot spent Monday hunting for votes.
His 47-seat bloc faces a Knesset confidence vote that could end
Netanyahu's record-long run. Sources: Reuters, AP — announced 6 Dec; vote
due within a week. A large gold ballot box with a white check mark is drawn
on the right side of the navy panel, because the story is about counting
votes.

## The twenty grid stories

Each card carries a coloured region tag, a small flat glyph drawn for that
story, a headline, and a Why line with its source.

1. **SAUDI ARABIA — HOUTHI DRONE HITS RIYADH TOWER.** Faisaliah Tower
   struck; limited damage, no injuries. Source: AP. Glyph: a tower.
2. **GAZA — ISRAEL KILLS HAMAS MILITARY CHIEF.** Nafiz Sobaih dies in a
   Gaza City strike with three commanders. Sources: IDF, AP. Glyph: a burst.
3. **NIGERIA — AT LEAST 80 KILLED IN PLATEAU RAIDS.** Gunmen torch 1,000+
   homes; Tinubu sends in troops. Sources: Reuters, AP. Glyph: a flame.
4. **UKRAINE — 5 KILLED IN ZAPORIZHZHIA STRIKES.** 40 wounded, six of them
   children; Zelenskyy visits London. Source: Moscow Times. Glyph: a missile.
5. **USA — TESLA-SPACEX MERGER TALKS COLLAPSE.** Valuation deadlock ends
   the deal; Tesla shares sink 10%. Source: Reuters. Glyph: a lightning bolt.
6. **USA — SCHUMER TO QUIT SENATE IN 2028.** Senate leader ends a
   half-century in public service. Sources: NYT, AP. Glyph: a capitol dome.
7. **TECH — NVIDIA: 'MATERIAL WEAKNESSES' FOUND.** Chip giant cannot file
   its quarterly report on time. Source: CNBC. Glyph: a chip.
8. **MARKETS — WALL ST STARTS 23-HOUR TRADING.** US stocks trade almost
   round the clock from Monday. Source: Frequent Business Traveler. Glyph:
   a clock.
9. **IRAN — F-16 WAS FRIENDLY FIRE, CENTCOM SAYS.** US jet wrongly
   targeted near Hormuz; pilot safe. Sources: CENTCOM, AP. Glyph: a jet.
10. **IRAN — TRUMP: WAR A 'SMALL PRICE TO PAY'.** He defends the Iran war
    after midterm losses. Source: NYT. Glyph: a podium.
11. **GAMBIA — BARROW WINS THIRD TERM.** 39% to Darboe's 34% in
    Saturday's vote. Source: Electoral Commission. Glyph: a ballot box.
12. **CHINA — CHINA TESTS SPACE WEAPON, US SAYS.** First space-weapon use;
    intercept outcome unknown. Source: NYT. Glyph: a satellite.
13. **CHINA — TIANWEN-2 BRINGS ASTEROID SAMPLE.** China becomes the third
    nation to collect one. Source: Xinhua. Glyph: a rock.
14. **INDONESIA — PAPUA UNREST LEAVES 62 DEAD.** 11,000 displaced as
    violence spreads. Source: News wires. Glyph: a warning triangle.
15. **PHILIPPINES — DUTERTE ON TRIAL AT THE ICC.** Ex-president faces the
    court in The Hague. Source: News wires. Glyph: a gavel.
16. **GULF — US DISABLES TANKER IN GULF OF OMAN.** M/T Fogas hit for
    breaching the Iran blockade. Source: CENTCOM. Glyph: a ship.
17. **UK — STORM SHADOWS FOR UKRAINE IN JANUARY.** PM Burnham pledges a
    new long-range missile package. Source: AP. Glyph: a shield.
18. **USA — NAVAJO CODE TALKER BEGAY DIES AT 101.** One of the last two
    Code Talkers; he kept WWII secrets in Navajo. Source: American Legion.
    Glyph: a star.
19. **GAZA / SUDAN — TWO FAMINES IN ONE YEAR.** French minister: never in
    20 years have two hit at once. Source: French Foreign Ministry. Glyph:
    wheat.
20. **ITALY — HANDMADE BOMBS ROCK ROME.** Waves of blasts; no one has
    claimed them. Source: NYT. Glyph: a bomb.

## Also today

Doha Forum voices frustration over the Iran war; Ukraine combat deaths down
25%, army chief says; Apple eyes an App Store for AI agents; US: the Moon
could be a $300B business; Le Pen meets Meloni in Rome.

## The map

The map band is a schematic world map drawn from coarse continent outlines,
with the six regions labelled NORTH AMERICA, SOUTH AMERICA, EUROPE, AFRICA,
ASIA and OCEANIA. Crimson dots mark where the news happened: Jerusalem,
Riyadh, Gaza, Jos, Zaporizhzhia, Washington, New York, London, Banjul,
Beijing, Papua, The Hague, the Gulf of Oman, Rome and Albuquerque.

## How the two programs work

- `render.py` draws the whole page with Pillow and the Liberation fonts
  installed on this machine (Serif for the masthead and lead headline, Sans
  for the cards and labels). It first measures every headline and Why line
  against its box and stops with an error if any headline would need more
  than three lines, any Why line more than three, the lead headline more
  than two, or the lead body more than three — so a broken layout can never
  be rendered by accident. Then it draws the page top to bottom (top line,
  masthead, date-check box, lead panel, map, card grid, Also Today strip)
  and writes `entry.png` next to itself. The output is deterministic: the
  same code always produces the same bytes.
- `main.py` is the entrypoint the grader runs. It uses only the standard
  library. It copies `entry.png` from beside itself into the directory named
  by the `MAKEFUN_OUTPUT_DIR` environment variable (default `/output`),
  creating the directory if needed. It reads the PNG's size from the file's
  first bytes and prints a warning to standard error if the file is over
  1,048,576 bytes, is not a PNG, or is larger than 1024×1024 pixels. It
  exits 0 on success and 1 if `entry.png` is missing.

Run the renderer, then the entrypoint:

```sh
python3 render.py
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

## Verify

Re-render and compare hashes — the output is deterministic, so the bytes
must not change between runs:

```sh
python3 render.py && sha256sum entry.png
python3 render.py && sha256sum entry.png
```

Check the size limits with `ls -l entry.png` (must stay under 1,048,576
bytes) and confirm the image is 1024×1024. Open `entry.png` and read every
card: no headline or Why line may touch its card's bottom edge, and no map
label may sit under a crimson dot.

## Design notes

The page is a broadsheet in miniature: a serif masthead for the date, a
navy lead panel so the biggest story reads first, and a tight grid so all
twenty stories fit without crowding. Colour does the organising — each
region tag has its own colour, the date-check box is the only red element
above the fold, and the map dots are crimson so the eye can match a dot to
its card. Every glyph is a flat shape drawn from scratch for its story
(tower, burst, flame, missile, bolt, dome, chip, clock, jet, podium,
ballot box, satellite, rock, warning triangle, gavel, ship, shield, star,
wheat, bomb), kept small so the headline and the Why line keep the room
they need. The whole page stays inside 1024×1024 pixels and under 1 MiB.
