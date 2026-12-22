# The 12 m scan for G502 (Bee, 2026-12-22 23:55; written before the file exists)

## Where
G502, **front** (street side), pole rows 2.3 and 2.8 m, **11.5 m** outside the garden wall (13.3 m from the house), walk as in the 20 m file (40 places, x -0.5 to 15.1 m). Not 12.0: G502's street is 11.97 m, so 12 m stands inside the opposite wall.

    ROWS="2.3,2.8" NEON_RAYS=8000000 python3 -u sim/lab/claude_far_card.py G502 front 11.5 far20_pole12

(The tag keeps "far20_" so the scorers read the file name; the npz's own `dist` holds the true distance. Check: crane_far_score.py matches `far20_(\w+)`, so kind = pole12.)

## Hidden height behind the 1.96 m garden wall (calculated, straight lines, front garden 1.82 m)
Lowest point seen over the wall:

| antenna | from the wall | at the house face | 5 m inside | 10 m inside |
|---|---|---|---|---|
| 2.3 m | 20 m | 1.93 m | 1.84 m | 1.76 m |
| 2.3 m | 11.5 m | 1.91 m | 1.76 m | 1.61 m |
| 2.8 m | 20 m | 1.88 m | 1.67 m | 1.46 m |
| 2.8 m | 11.5 m | 1.83 m | 1.46 m | 1.09 m |

So closer hides **less**, not more: the line comes down more steeply. At both distances almost the whole ground floor is reached only through the garden wall.

## Prediction (baseline: 20 m front pole, ground floor, frozen rules, simulated)
20 m now: rule A shown 0.51, wrong 0.43; rule B shown 0.54, wrong 0.30, of 14.5 m.
At 11.5 m: rule B shown 0.45 to 0.65, wrong 0.20 to 0.40. No gain or loss larger than 0.10. Reasons: an inner wall against the face echo does not change with distance, noise is not what limits the first wall (about 3 dB more signal), and the places along the walk are the same.
If shown moves by more than 0.15 I am wrong.

Score: `python sim/lab/crane_far_score.py results/neon/raw_hollow_G502_front_far20_pole12.npz`
