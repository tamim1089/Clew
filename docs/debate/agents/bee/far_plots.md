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

## Where two units can stand, and the best each set can show (calculated from true plans; sim/lab/bee_positions.py, positions.txt)
Share of ground floor inner wall metres that some unit can see square-on. Upper bound: losses through walls ignored.

| House | inner walls m | street only | street + corner, lane or neighbour's garden | street + one side in the air | street + both sides in the air |
|---|---|---|---|---|---|
| G501 | 55.2 | 49 % | 100 % | 49 % to 62 % | 49 % to 62 % |
| G502 | 32.6 | 57 % | 100 % | 57 % to 82 % | 57 % to 82 % |
| G503 | 60.1 | 38 % | 100 % | 38 % to 38 % | 38 % to 38 % |
| G504 | 60.3 | 54 % | 100 % | 54 % to 58 % | 54 % to 58 % |
| G505 | 54.7 | 44 % | 100 % | 44 % to 53 % | 44 % to 53 % |
| R01 | 36.4 | 63 % | 100 % | 68 % to 78 % | 68 % to 82 % |
| R02 | 38.4 | 55 % | 100 % | 55 % to 63 % | 55 % to 70 % |

- A side lane (2.5 to 5 m) or the neighbour's garden is a level look at short range: every wall parallel to that side counts. One side is enough for direction; the deep walls are still behind others.
- In the air over the neighbour (roof or drone): only floor corners answer, only within about 1.3 to 2.6 m of that face (deeper needs a path through our ceiling slab), and only with the drone 25 to 50 m up so his 7.5 m roof is cleared. A drone at 8 to 10 m, 20 m out, is blocked by his house.
- The fourth side of the table's last column is the back; its walls run like the street walls, which the street already has.

### Are side walls invisible from the street even as corners?
As lines, yes. A floor or ceiling corner turns the wave back only when the wall is square-on in plan; at 54 degrees or worse it sends it on into the house. What can answer is the three-way corner where a side wall meets a street-facing wall and the floor: it returns from any angle on its open side. So the street can get points at the ends of side walls, never the walls themselves (tracer has no rough scatter, so real walls may add a weak something; not known).

## With wall losses (calculated; sim/lab/bee_positions_loss.py, positions_loss.txt). This replaces the 100 %.
Level of an inner wall against the house face: -28 dB behind the outer wall only, then 19 dB less for each 10 cm block inner wall in front (crane_far_score.py's sum; our model's one-way 9.4 dB).
Detection levels: Crane -34, Fox -40, Claude's floor -46. With block inner walls only the first wall on each line clears any of them (the second is at -47). Light partitions (gypsum about 2 to 8 dB there and back, docs/materials.md) let one more through at Crane's level; brick (9 dB at 2.4 GHz) at Fox's level only.

| House | block: street only | block: street + one side | light: street only | light: street + one side |
|---|---|---|---|---|
| G501 | 27 % | 49 % | 41 % | 83 % |
| G502 | 46 % | 81 % | 57 % | 100 % |
| G503 | 25 % | 43 % | 38 % | 74 % |
| G504 | 25 % | 45 % | 46 % | 84 % |
| G505 | 27 % | 48 % | 44 % | 82 % |
| R01 | 28 % | 53 % | 44 % | 73 % |
| R02 | 21 % | 47 % | 37 % | 83 % |

Corner street at 20 m and side lane at 2.5 to 5 m give the same shares: both are square-on looks and the ratio to the face does not change with distance in this model. The lane has more signal over noise and, above the garden wall, fewer extra copies; neither is counted. No scan has tested the side-lane position. Doorways, furniture and poured-concrete columns are not counted.

## How often is there a second side? Not known
No published share of UAE villas on a corner plot, a lane or next to an empty plot was found in the pages opened tonight. Ways to find out: satellite view of the target house (a minute); the municipality's plot plan (affection plan) for it; for a general share, count 100 random villas on satellite view or on a map's building outlines.

## For the officer
Get the second man into a neighbour's garden, a side lane or a second street (the last can be about 20 m away, the first two are 3 to 6 m), or expect at best a quarter to a half of the inner walls in a block house (21 to 46 %).

## Two boxes on a normal row, for people (calculated; sim/lab/bee_split.py; 2.45 GHz, flat mirrors, boxes 2.8 m, neighbour faces in one line: worst case)
| halfway point opposite | front faces, dB against an endless wall |
|---|---|
| our house | 0 to -1 |
| the neighbour's house (Lynx's "toward one end, 16 m apart") | 0 to -1: the trick dies |
| the gap between two villas, 1.5 / 3.3 / 4.5 / 6.5 m | -8 / -14 / -18 / -20 |
| lone or corner house, 3 m past its end | -24 to -27 |

- The garden wall runs on along a row and mirrors at any halfway point: -16 dB for a 2.0 m wall and -8 for 2.5 m with 2.8 m poles; -21 and -13 with 3.5 m; -21 and -18 with 4.5 m. Lynx's sum needs this added, on lone plots too while the halfway point is in front of the plot wall.
- Gap stance, 2.0 m wall, gap 3.3 to 6.5 m: front echoes together about 12 to 17 dB down, so about 73 to 78 dB over the person instead of 90 (Lynx's corner plot: 65). Surfaces 15 to 30 m behind seen through the gap (-5 to -7 dB less the gap's own loss) can eat part of that. An annex on the plot line closes the gap and the stance dies.
- A tilt does not help: the wall mirror and the person are about 2 degrees apart.

**For the officer:** for people, stand so that the point halfway between you two is opposite the open gap beside the villa (or past a free corner), poles as high as you can; for walls, stand so that it is on the house.
