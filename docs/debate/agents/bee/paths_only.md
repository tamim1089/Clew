# Bee: what walking paths draw with no plan (simulated geometry; radar join on G502)

## Written before the first run (2026-12-22 20:40:39)
Prediction: with 25 walks at 0.6 m error, fewer than half of the ground floor doorways are found, and the paths delete fewer than 10 of the 40 wrong metres in every 100 of Crane's R1 map.
Kill line: fewer than half the doorways after 25 walks at 0.6 m, or fewer than 10 of the 40 wrong metres removed.
Fixed now: errors are smooth along the path (correlation length 1.5 m). A radar mark is deleted when 2 or more different walks pass through it.

## Result: both kill lines hit (run 20:41 to 20:47)

All numbers are simulated. Walks are made from the floor plans, not from radar. No plan is given to the method. The plans are used to score and to make the walks. G501 to G505, ground floor. "Lost 30 %" means random 1 m stretches are missing. "Ant gaps" means heard 0.8 / 0.5 / 0.2 / 0.07 behind 0 / 1 / 2 / 3 walls (Ant's guess, not measured).

Paths alone, lost 30 %, error 0.6 m:

| Walks | Free floor seen | Drawn that is not free | Doorways found (luck) | False doorways per house | Rooms of 8.2 |
|---|---|---|---|---|---|
| 5 | 16 % | 9 % | 20 % (16 %) | 22 | 0.0 |
| 12 | 31 % | 10 % | 31 % (20 %) | 26 | 0.0 |
| 25 | 49 % | 11 % | 24 % (16 %) | 20 | 0.0 |
| 50 | 66 % | 11 % | 36 % (16 %) | 23 | 0.1 |

- At 25 walks, 0.3 / 0.6 / 1.0 m: doorways 19 / 24 / 17 %. With Ant gaps: 28 / 33 / 21 %. Half is never reached in any of the 24 runs (best 40 %).
- Coverage is not the reason. 25 error-free walks pass 96 % of doorways (12 walks: 85 %). The doorway finder cannot place them: a 0.3 to 1.0 m error is as wide as a door. The finder is a small network trained on 30 generator villas, threshold set on 10 others. A better finder may do better.
- Rooms cannot be drawn: drawn floor leaks through walls and through missed doors.

Joined with Crane's R1 map (G502 only; alone: 0.80 shown, 0.40 wrong). Mark deleted when 2 walks pass through it, mean of 10 draws:

| Walks, error | Wrong metres removed per 100 drawn (of 40) | Shown after | Wrong share after |
|---|---|---|---|
| 12, 0.6 m | 1.4 | 0.80 | 0.39 |
| 25, 0.3 m | 7.2 | 0.80 | 0.35 |
| 25, 0.6 m | 4.9 (Ant gaps 6.8) | 0.77 | 0.37 |
| 25, 1.0 m | 4.6 | 0.74 | 0.39 |
| 50, 0.3 m | 15.8 | 0.79 | 0.29 |
| 50, 0.6 m | 13.0 | 0.73 | 0.33 |

- Rule "1 walk is enough" at 25 walks, 0.6 m removes 14.6 but shown falls to 0.65. It was not the fixed rule. It does not count.
- The idea itself is sound if tracks were exact: 60 error-free walks (1 walk deletes) remove 26.8 of the 40, leaving 0.79 shown at 0.18 wrong. 80 % of wrong marks stand on walkable floor. The track error is what stops it.
- No row reaches 0.20 wrong. The wall limit still has no working rule.

## How many walks in 20 minutes at night

Probably 0 or 1. Estimate: 1.4 toilet trips per person per night (self-reported, seen only in a search summary of https://pmc.ncbi.nlm.nih.gov/articles/PMC3578689, page not opened), 2 walks per trip, an 8 hour night, 6 people (my assumption). That is about 0.7 walks in 20 minutes. 25 walks would take about 12 hours of night. Evenings have more walks; I have no number.

## What makes these numbers too kind

Walks go between random points, so they spread over the house. Real people repeat a few routes. One walker at a time, no false tracks, no mixed-up identities. The join is one villa.

Code: sim/lab/bee_paths.py, bee_paths_eval.py, bee_paths_join.py. Full tables: paths_random.txt, paths_ant.txt, paths_join.txt, marks in r1_marks.npz.
