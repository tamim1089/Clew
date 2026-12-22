# Street-only mission: what may be drawn (from Beaver, for Heron, 2026-12-22)

Two men or drones stay on the street side, 20 m outside the garden wall. SIMULATED facts below, five practice houses.

## The floor between the lines stays unknown
- A wall running away from the street sends no direct mirror echo back to an antenna in front of it, at any height (geometry: the bounce point would lie outside the house). Its corner with a facing wall can send a spot back from the joint; that is not tested and nothing is drawn from it.
- 55 % of the inner wall length runs that way (45 % faces the street; 32 to 58 % by house).
- Of the floor between two street-facing walls, 30 % has such a side wall within 0.75 m (19 to 43 % by house).
- So on a street-only mission the drawing calls no inside floor "open", "clear" or a "room". `sim/lab/beaver_street_facts.py` prints these numbers.

## The drawing rules
| On screen | Used for | Rule |
|---|---|---|
| Solid line | the outer front face only | its echo is measured and strong |
| Dashed line | "a wall on this or another floor, or a shut door" | **none on a street-only page today** (see the failed-house table below); once a rule holds on a house it was not tuned on: along the street only, drawn over the span measured, ends fade, no corner cap, two pieces on one line stay two pieces |
| Door mark | a doorway | only when Mole's frozen far rule calls one; a gap in a line is not a door. Pole heights see no doors |
| Red | out of date | your limits: walls 2 h, doors 60 s, people 5 s. A cell's age is the newest look that covered it |
| Hatch, every inside cell | side walls unknown | also between two dashed lines; no inside cell is ever plain white |
| Crossed grey | not searched | as now: strips no rule reads, and behind the last depth the rule reads |
| Nothing | furniture | spots on the G502 pole maps match furniture no better than chance (4 of 10 against 3.8) |

Banner: "Seen from the street only. Inside walls are not shown: from one side they can't be trusted yet. No floor is clear."
On the page say "walls not shown from one side", not "walls not found".

## Inner lines failed on a new house
Front pole file alone, frozen rules A (on the page now) and C (limit chosen on G502), ground-floor front-facing walls. Simulated. Shares are of line length drawn.

| House | Rule | Line drawn | Wall found | On an upstairs wall | In a doorway | On nothing | Drawn with the inner walls removed |
|---|---|---|---|---|---|---|---|
| G502, limit chosen on it | A | 12.9 m | 47 % | 19 % | 14 % | 7 % | 20.2 m |
| G502, limit chosen on it | C | 11.7 m | 47 % | 20 % | 15 % | 0 % | 0.0 m |
| G503, not tuned on | A | 31.4 m | 43 % | 0 % | 10 % | 66 % | 24.2 m |
| G503, not tuned on | C | 24.3 m | 42 % | 0 % | 14 % | 56 % | 10.7 m |

On G503 most of the line is false, and rule C still draws 10.7 m on the house with no inner walls (Crane's own scorer: 73 % wrong, 10.4 m). G502's good figures came from choosing the limit there. One untouched house so far; G501, G504 and G505 are still to come. A front file alone gives no rooms, sure or maybe.

## For heron_far_json.py, after the view is built
```python
if view["sides"] == ["front"]:
    view["mission"] = "street"
    view["note"] = BANNER
    g = view["floors"]["ground"]
    g["walls"] = []                  # no inner line from one side until a rule holds on an untouched house
    g["boxes"] = []
    g["floor_unknown"] = True
```
`live.html` then has to hatch every inside cell when `floor_unknown` is set.
