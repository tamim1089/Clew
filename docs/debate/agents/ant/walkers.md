# Ant: can walking people check a plan? (simulated and calculated)

## Predictions, written 20:39 before any run
- A walker is placed (two or more places hear it in 1 s) behind 0 inner walls in 0.8 of spots, 1 wall 0.5, 2 walls 0.2, 3 walls under 0.1.
- With honest errors Bee's ranking puts the true plan first in at most 1 of 5 villas with 3 walks.
- Paths alone draw less than 10 % of inner wall metres with at least half of the claims right.

## Kill line for Bee's join
Dropped if, with honest errors and 3 walks, the true plan is not in the first 10 of 201 in at least 3 of 5 villas.

## Steelman (Bee's join)
Nobody walks through a wall, so a path is evidence about walls that needs no wall echo. A walker changes the whole echo between looks, so still things cancel. Geometry alone beats our wall echo match by a wide margin.

## Weakest point: the track itself

Who is heard (G501 saved echo levels, 1 s look, one radar, 13 dB over noise). Simulated levels, walking scaled from breathing by calculation (1 s for 60 s is -17.8 dB, whole echo moving is +6.5 dB). Saved before the 11:40 repairs, old distances, so treat as rough.

| inner walls between radar and walker | 1 microwatt | 100 times more (+20 dB) |
|---|---|---|
| 0 | 0.34 | 0.72 |
| 1 | 0.00 | 0.06 |
| 2 | 0.00 | 0.01 |
| 3 | 0.00 | 0.00 |

One inner wall costs about 30 dB there and back in that run (median 5, -27, -55, -81 dB). Three later saved floors agree in kind: behind any inner wall the stored level rounds to zero. Only G501 has saved levels for many spots; G502 to G505 use the G501 shares with their own walls.

Wall delay: a radar that hears the walker almost never has an inner wall in the way, so the 9 cm per 10 cm wall rarely applies. The outer 20 cm block adds about 17 cm to every radar alike (calculated) and can be subtracted. Delay is not the weak point.

Position when heard: the saved detector marks for still people sit a median 0.29 to 0.33 m from the truth, 90th percentile 0.50 to 0.57 m, and 5 % land 1 to 3 m off (G501, 120 cases). Bee assumed 0.6 m per axis, which is worse than this. No walking track has ever been run through the detector.

Radars at once: a walker can only be placed by radars that listen at the same moment. 32 standing places visited in turn do not count. Eight radars is the realistic case.

Walks in 20 minutes: asleep, five adults get up about 0.55 times each a night (calculated from 28, 18 and 9 % of adults up one, two, three times; search summary only, https://pubmed.ncbi.nlm.nih.gov/20620395/ and the other results of that search). That is about 0.1 trips, 0.2 one-way walks, in 20 minutes over 8 hours. Awake captors: no source; 3 walks is my guess. Bee's 12 walks is not a night.

## Bee's ranking redone (one random draw, G501 to G505, 201 plans)
Script sim/lab/ant_walkrank.py, output walkrank_output.txt. Path kept continuous over unheard stretches (best case for Bee). "Tied" counts rivals within 1 point of the true plan; a rank of 1 with 159 tied means nothing.

| track | walks | path heard | true plan rank, G501 to G505 | tied rivals | villas with true plan in first 10, ties counted |
|---|---|---|---|---|---|
| Bee as given, 0.6 m, no gaps | 3 | 100 % | 5, 10, 3, 9, 3 | 4, 18, 4, 10, 4 | 3 of 5 |
| 32 radars at once | 3 | 55 to 97 % | 3, 13, 7, 1, 9 | 3, 13, 8, 0, 8 | 4 of 5 |
| 8 radars, 1 microwatt | 3 | 4 to 35 % | 1, 33, 1, 30, 1 | 159, 46, 182, 48, 91 | 0 of 5 |
| 8 radars, +20 dB | 3 | 36 to 84 % | 9, 14, 28, 22, 5 | 13, 18, 49, 41, 4 | 1 of 5 |
| 32 radars at once | 12 | 61 to 98 % | 1, 1, 5, 1, 1 | 0, 0, 4, 0, 0 | 5 of 5 |
| 32 radars, two people | 12 | 61 to 94 % | 6, 1, 1, 1, 1 | 5, 0, 0, 0, 0 | 5 of 5 |

Two people: only the swap of names when they come within 1 m is modelled. One person hiding the other, and false marks, are not. Each radar's luck is drawn on its own, which flatters many radars.

## Verdict
Dropped for a realistic kit today: with 8 radars and 3 walks the true plan is in the first 10 in 0 of 5 villas at 1 microwatt and 1 of 5 with 100 times more power. The kill line was 3 of 5.
It passes with 32 radars listening at once (4 of 5 with 3 walks, 5 of 5 with 12). So the idea is sound and the number of radars decides it.

Predictions: first place with 3 walks in at most 1 of 5 held. "Walker heard behind one wall in half the spots" was wrong; it is near zero. Paths alone under 10 % of walls with half the claims right held.

## Paths alone, no plan (sim/lab/ant_pathmap.py, pathmap_output.txt, geometry only, 0.6 m cells)

| walks | path error | wall places found | claims that are right |
|---|---|---|---|
| 3 | 0.25 m | 0.00 | 0.08 |
| 12 | 0.25 m | 0.02 | 0.06 |
| 100 | 0 m | 0.35 | 0.19 |
| 100 | 0.25 m | 0.17 | 0.18 |

No. "Nobody walked between these two spots" is mostly not a wall. With 100 noisy walks, 47 % of true wall places are also walked through by the path's error. Without walls I did not try to name doorways or rooms. These walks are perfect and complete; heard gaps would make it worse.

## What would change the answer
A real or traced walking person behind one inner wall, run through the detector, with 8 radars. Kill: under half of 1 s looks placed. No walking track has been through the detector yet.
