# Predictions for the five-version scan (G502, east and west, 1.0 m, rows 0.5, 0.8, 1.2, 1.5 m, no yard)

Written by Beaver on 2026-12-22 at 20:12 (laptop clock), before any `_low_` scan file was on this laptop
(checked 20:08: only older files in `results/neon/`). Nothing below may be changed after the data arrives.
All numbers are predictions. The basis is calculated (`sim/lab/things_physics.py`) or judgement.

## How the scorer counts (fixed now, in `sim/lab/things_score.py`)
- **Door score**: along a true wall line, the echo strength beside a door-wide window minus the echo inside it (dB). Rows are combined by power.
- **Against solid wall**: the share of solid places on the same walls that score lower than the real doorway (0.5 = coin toss). Solid places: every 0.1 m, same width, 0.3 m clear of real doorways, 0.2 m clear of wall ends, not behind an outer door or window.
- **Open against shut**: the same place in the "doors open" scan and in the "as it is" scan.
- **Furniture**: from one scan alone. The part of the raw data that is the same at every position is taken out, the rest is focused. Marks = the strongest N places, N = the number of ground floor pieces (18). Found = the mark's box middle (face + 0.3 m) within 0.4 m of the piece's middle.
- Only 2 inner doorways face east and west: `g_y_street0` (1.41 m, 1.6 m deep from east) and `g_y_back0` (0.70 m, 3.7 m deep from east, washer in front of it). Two doorways are an anecdote, not a rate.

## Predictions

| # | What | East | West | All four looks together |
|---|---|---|---|---|
| 1 | Open doorway against solid wall | street0 0.90 or more, back0 0.70 | 0.5 | 0.70 |
| 2 | Shut door against solid wall | street0 0.75, back0 0.60 | 0.5 | 0.60 |
| 3 | Open scores higher than shut at the same door | 2 of 2 | 1 of 2 | 3 of 4 |

4. Furniture, one scan alone: **5 of 18** pieces found (range 3 to 7); about 70 % of the marks wrong.
5. The same marks rule on the "no furniture" scan hits 2 of 18 piece places by luck (range 0 to 4).
6. Controls: doorways moved 1.5 m score 0.5 (0.3 to 0.7 pooled). No radar signal: doors 0.5, furniture 1 of 18 or less.
7. Difference "as it is" minus "no furniture" (not possible in the field): fridge, washer, wardrobe and metal chair stand 20 dB or more above the noise of the picture; sofas and bed 10 dB or more; table tops under 10 dB.
8. Shadow: the wall behind the fridge loses 6 dB or more; behind a sofa 3 dB or less.
9. Rows 1.2 and 1.5 m do better for doors than rows 0.5 and 0.8 m on the back0 doorway (washer in front of it).

**What would prove me wrong:** open `street0` from east under 0.75; furniture found above 7 of 18 or under 3; a sofa shadow of 6 dB or more.

Gemini's guess in the test queue (Q1): open 0.90, shut 0.75, tall furniture 90 %, beds and sofas 50 %. Mine is lower on doors and furniture.
