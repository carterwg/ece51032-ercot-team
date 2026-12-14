# Week 2 Submission 2 rival hypotheses

The official CSV exposes load, generation, and storage by bus. Several
teams can share a bus, so the winning team's site ownership remains
unknown. The following hypotheses use the official storage columns and
the reported $53.215B winning score.

## Winning score and candidate layout

A full 1,500 MW award with zero generation and a 1,125 MW four-hour
battery earns $53.214861B under the released Week 2 scoring model. The
official bus totals have no exact whole-bus subset with that load and
battery combination among the other zero-generation buses. The earlier
hypothesis of 15 × 100 MW with 75 MW batteries also fails at the whole-bus
level. The official CSV shows that 12 of the 23 zero-generation 100 MW
additions carried 120 MW of battery power and the other 11 carried 100 MW.

One alternative score fit uses **1,498.046 MW of awarded load**, zero
local generation, and **1,074.023 MW / 4,296.092 MWh of storage**.
It scores **$53.214856B** using these whole-bus additions:

| Awarded blocks | Buses |
| --- | --- |
| Five 150 MW blocks with 112.5 MW batteries | 2054, 2127, 5279, 5358, 8082 |
| 150 MW with a 57.5 MW battery | 5049 |
| 118.046 MW with a 129.023 MW battery | 4195 |
| 255 MW with a 125 MW battery | 7081 |
| Two 100 MW blocks with 100 MW batteries | 7406, 7414 |
| Five 5 MW blocks with zero storage | 7428, 8004, 8005, 8023, 8024 |

This grouping matches the bus totals and published winning score as a
single-team hypothesis. A joint allocation replay and the other teams'
private feedback would be needed to test its ownership and feasibility.

## Other rivals

- Two rivals tied Team 07 at $52.690B. Full 1,500 MW awards with 1,500 MW
  of four-hour storage and zero generation would fit that score. Team
  ownership is unknown. For example, four zero-generation 300 MW blocks
  and three of the 100 MW blocks with 100 MW batteries form one such bid.
- Buses 1079, 2002, and 8155 each show 650 MW of load, 500 MW of local
  generation, and 112.5 MW of battery power. Two sites at each bus,
  one 500 MW self-powered site and one 150 MW battery-backed grid site,
  could produce that recurring pattern.
- The CSV has 35 self-powered 20 MW blocks and nine self-powered 150 MW
  blocks, all with zero recorded storage. These are evidence for several
  generator-heavy strategies. The grouping into teams remains open.
- The lowest score, $7.467B, corresponds to about 204.4 MW of award if
  equipment costs were zero. Heavy curtailment is a plausible explanation.

The original nine-rival assignment used only load and generation from
the SVG. Some of its battery assignments conflict with the official
storage totals, so it remains useful as a historical hypothesis.
[Official bus results](new_installations_by_bus_w2s2.csv) ·
[Earlier nine-rival hypothesis](../../notes/week2/Saket_Week_2_Submission_2_Findings.md#official-w2s2-results-and-nine-rival-reconstruction)
