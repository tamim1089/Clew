# Prediction for R01 and R02, written 22:53 before any scan of them exists (simulated houses)

Rule scored: claude_wall_rule.py unchanged, through sim/lab/bee_score_real.py (reproduces G501 0.52 / 0.09 and G503 0.50 / 0.11 and 0.81 / 0.39; maps differ from the frozen ones by 0).

| house | front-to-back walls (west + east), shown / wrong | left-to-right walls (front + back), shown / wrong |
|---|---|---|
| R01 | 0.15 (0 to 0.40) / 0.65 | 0.15 (0 to 0.40) / 0.65 |
| R02 | 0.20 (0 to 0.45) / 0.60 | 0.15 (0 to 0.40) / 0.65 |

Chance that any of the four is alive (0.50 shown, 0.30 wrong): 5 %.

Why they differ from the made-up houses, biggest first:
1. The rule takes its reference from the outer wall's echo at depth -0.15 to 0.25 m in every lane. On a stepped house a large part of the lanes has no wall there (R01 west: 44 % of lanes; the front of both: about 60 %). Those lanes read huge against nothing, the 75th percentile lands among them and the limit goes up, and the recessed outer walls are drawn as wrong marks.
2. More left-to-right walls stand behind another (hidden from both sides 30 % and 30 %; G501 to G505 0 to 17 %).
3. Wall pieces are short: R01 3 and R02 6 ground floor pieces under 2 m (G501 to G505 0 or 1), and a mark needs 0.8 m of run.

A variant with one reference for the whole house (the median outer echo of the strongest half of the lanes) would be a new rule. It should be frozen before the R scans land, or not scored on them.

## Which made-up house is most like a real plan

G504, on these ground floor counts (only two real houses to compare with):

| house | rooms | median room m2 | rooms under 5 m2 | median spacing of parallel walls m | walls hidden both sides %, front-back / left-right |
|---|---|---|---|---|---|
| R01 | 10 | 4.3 | 5 | 1.6 | 21 / 30 |
| R02 | 10 | 3.7 | 6 | 2.2 | 1 / 30 |
| G504 | 10 | 11.2 | 3 | 2.6 | 19 / 14 |
| G501, G502, G503, G505 | 5 to 10 | 12.8 to 19.6 | 1 | 2.8 to 4.3 | 0 to 42 / 0 to 17 |

## What is wrong with the generator (villa_real.py), worst first

1. The outline is always a 15.0 m wide rectangle; both real houses are 10.1 to 11.2 m with stepped outer walls.
2. Small rooms are missing: 1 to 3 rooms under 5 m2 against 5 and 6 (toilets, wash, dressing, baths in chains).
3. Parallel walls stand too far apart (median 2.6 to 4.3 m against 1.6 and 2.2) and short wall pieces are rare.
4. Doors and windows sit at random places (bee_habit_dots.py: habits about position score at chance).
5. Rooms have no use, so furniture goes anywhere, for example a kitchen run in a bedroom.
