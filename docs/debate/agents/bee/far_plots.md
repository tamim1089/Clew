# Is there 20 m of free ground round a UAE villa? (Bee, 2026-12-22 23:00)

Short answer: almost never on the sides and back. On the street side, about 9 to 20 m from our own garden wall.

## What the sources say (opened tonight)
| Fact | Figure | Source |
|---|---|---|
| Abu Dhabi: pedestrian lane between plots (sikka) | 2.5 to 5.0 m | [Abu Dhabi Urban Street Design Manual, 5.5.3](https://static1.squarespace.com/static/5babe62b29f2cc0c9b5103a5/t/5bd328deeef1a1d9bb2f4978/1540565222505/abudhabi+usdm+v1+excerpts-compressed1.pdf) |
| Abu Dhabi: residential access lane, plot wall to plot wall | about 9 to 12 m (my sum of Table 5.1: pavement 1.8-2.5, edge 0.15-0.5, lane 2.7-3.0, both sides) | same, Table 5.1 |
| Abu Dhabi: residential street | about 12 to 20 m (my sum, without and with parking) | same, Table 5.1 |
| Abu Dhabi: villa front setback from the street | 1.5 m | [DMT news](https://www.dmt.gov.ae/en/Media-Centre/News/Department-of-Municipalities-and-Transport-Announces-Amendments-to-Private-Villas-Regulations) |
| Dubai: minimum villa setback | 1.5 m | [Dubai Municipality](https://www.dm.gov.ae/?p=362940) |
| Dubai (Trakhees areas): one-storey annex | may stand on the plot line; up to 4.2 m high | [Trakhees code p.157](https://accreditation.trakhees.ae/regulations/BLUE_2021_FEB/files/basic-html/page157.html) |

Not found: a Sharjah figure for street width or setback; an Al Ain plot figure of its own (Al Ain is in Abu Dhabi emirate, so the manual above applies); a Dubai local street width. No plot plan showing the neighbours' houses was opened.

## One picture
Your villa is one box in a row of boxes. In front is the street. Left and right, your garden wall is also the neighbour's garden wall, and his house (or his annex) stands 0 to 3 m behind it. Behind you is the same, or a narrow lane of 2.5 to 5 m. So a man 20 m away on the side would be standing inside the neighbour's living room.

| Side | 20 m free? | Sides with it |
|---|---|---|
| Front | partly: the far pavement is 9 to 20 m from your wall | 1 |
| Corner plot, second street | partly, same | 2 |
| Other sides | no | - |
| Villa on open land, farm, edge of town | yes | up to 4 |

## The three ways round a neighbour (calculated, not simulated; block walls of our model)
- **Shoot through his house: no.** His two outer walls alone cost about 50 dB more (25 dB each, there and back), inner walls and two garden walls come on top. Our best margins are about 44 dB for an inner wall at 1 microwatt and 63 dB for a person at 25 mW (claude_far_sums.py).
- **Stand on his far side:** the same thing, his house is still between.
- **Shoot past him through the gap:** from 20 m away the gap between the two houses (about 3 to 6 m) is seen almost end-on. Your side wall is grazed, not faced.
- **Fly above:** to see 1.2 m high on your side wall over a 7.5 m neighbour, with 5 m between the houses, the line must come down at about 52 degrees (44 to 62 for 6.5 to 3.3 m). At 22 m away that means flying at about 29 m. A flat wall then throws the echo down into the ground, not back. Only corners answer. People might still be found; this needs its own scan before anyone promises it.

## What two men do
Street side from across the street. Every other side: get into the neighbour's garden (with him or by order) and work at 3 to 6 m, or look down from his roof. So "20 m all round" holds only for a villa standing alone. Our scans should say which of the two cases they are.

## One side only: what two men on the street can ever face (calculated from the true plans, sim/lab/bee_streetside.py, streetside.txt)
The men walk the street between the lines where the neighbours' plots begin, 22 m from the house face. Ground floor, inner walls.

| House | Walls facing the street | nothing in front / one wall / two or more | Sideways walls | of these, ending in a corner on a facing wall |
|---|---|---|---|---|
| G501 | 27.2 m (49 %) | 15.0 / 7.7 / 4.5 m | 28.0 m | 28.0 m |
| G502 | 18.7 m (57 %) | 15.0 / 3.7 / 0.0 m | 13.9 m | 13.9 m |
| G503 | 22.7 m (38 %) | 15.0 / 7.7 / 0.0 m | 37.5 m | 37.5 m |
| G504 | 32.4 m (54 %) | 15.0 / 13.0 / 4.4 m | 28.0 m | 28.0 m |
| G505 | 24.2 m (44 %) | 15.0 / 9.2 / 0.0 m | 30.5 m | 30.5 m |
| R01 | 23.1 m (63 %) | 10.1 / 6.1 / 6.9 m | 13.3 m | 8.1 m |
| R02 | 21.0 m (55 %) | 8.1 / 6.3 / 6.4 m | 17.4 m | 17.4 m |

A side wall is never seen closer to square than 54 degrees (median 61 to 71), so it throws no mirror echo back to the street; only its corners and ends can answer. Every room has some street-facing inner wall (count of rooms without one: 0 in all seven).
So a one-side mission can at best show the walls parallel to the street, 38 to 63 % of the inner wall metres, and 20 to 62 % of those sit behind another inner wall. It can't show rooms' side walls as lines.
