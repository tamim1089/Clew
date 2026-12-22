# Corner rule: wall corner against door jamb, stairs and furniture (draft, 2026-12-16 20:08)

Everything here is simulated or modelled unless marked source. Written before the final run; numbers marked "run" are filled in below.

## What the data on this laptop allow

The pole scans (rows 3.0 and 3.4 m) exist only as saved corner images (`data/oneside/pauli_pole_new_{A,B}.npz`: |HH-VV|^2 and |HH+VV|^2 on rows within 0.15 m of the plan walls, summed over walk positions). The raw pole walks are on the lab PC, which I may not use. So these tests cannot be run on the pole scans: phase of HH against VV, number of walk positions that see a corner, frequency slope. They are written as a recipe in the table and must be recomputed on corrected scans.

## Table of differences (corner of two tall walls against jamb, stair edge, furniture corner)

| # | Difference | Physics (modelled) | Measured here (simulated) | Verdict |
|---|---|---|---|---|
| 1 | Echo level over the noise floor | Corner echo grows with height squared times face width squared over wavelength squared; an edge grows with length squared only. Hand estimate: wall corner 7 dB over a metal oven corner, 20 dB or more over sofa or bed corners, 30 dB or more over a jamb | Pole image: true corners 31.6 to 32.4 dB (A x=6, x=10; B x=7.95). Door jambs 9.4 to 16.8 dB (A), 14.3 to 16.2 dB (B). Stairs 9.4 dB (A), 28.6 dB (B x=10.1). Furniture or same-x-as-column peaks 19 to 27 dB. | Works against jambs (15 dB gap). Thin against furniture and stairs in B (gap 3 to 4 dB). Kept. |
| 2 | Height of the echo | A corner is 3.5 m tall, a jamb 2.1 m: 20 log(3.5/2.1) = 4.4 dB at most | Pole minus low row level cannot be used: the 2.5 m garden wall costs about 27 dB on the low rows | Killed (4.4 dB is smaller than the scatter of 5 dB between corners). |
| 3 | Walk positions that see it | A flipped corner is seen only 28 to 62 degrees off the wall normal (Brewster 61.9 degrees for permittivity 3.5; corner_geom.py). An edge is seen from every lit position | Old low walk, no noise (run, `raw2_A.txt`, `raw2_B.txt`): true corners have 1 or 2 of 10 walk stretches within 6 dB of their peak | Cannot test the jamb side without the raw pole scan. Recipe kept. |
| 4 | Phase HH against VV | Dihedral: HH and VV opposite signs inside the 28 to 62 degree window, same sign outside. Edge (Keller): HH = -(1+sec a), VV = 1-sec a, same sign | Old low walk, strongest stretch: 0, -15 and -99 degrees at A corners, 4 and 7 degrees at the B corner, not 180 | Killed as a separator: the strongest stretch is outside the window. |
| 5 | Ratio |HH-VV|^2 to |HH+VV|^2 | Dihedral inside the window +0.6 to +3 dB; outside it -3 to -7 dB. Edge: cos^2 of the angle from the face, -3 to -15 dB. Gap only 3 to 6 dB | Pole image, odd minus dbl: true corners 7.2 to 9.5 dB; jambs 15 to 25 dB; stairs -0.9 (B); back-wall furniture 1.7 to 2.4 dB; B sofa 8.0 dB and A column-x peak 10.0 dB sit inside the true range | Killed as an extra test: it follows the level and does not separate furniture. |
| 6 | Image at 3.0 m against 3.4 m against lower rows | Same corner, same height range | Only the sum of both pole rows was saved | Cannot test. |
| 7 | Echo slope over 1.6 to 4.8 GHz | Corner and flat plate amplitude grow with f (9.5 dB over the band); edge and point stay flat | The simulator holds every path at its 3.2 GHz amplitude (MISTAKES 23) | Cannot test in simulation. Bench test with the LibreVNA. |
| 8 | Which side the walker stands on | A corner exists only on the side where the facing wall is; a jamb shows from both | Old low walk: B corner (8, 4.25) peaks west of it; A (6, 5) peaks on both sides (T junction) | Cannot test the jamb side. |
| 9 | A second corner on the same wall | A door gives two jambs 0.9 to 1.6 m apart with similar level | A row y=5: peaks 1.7 and 2.85 (1.15 m), 7.0 and 8.4 (1.4 m), 11.85, 12.5, 13.05, all within 8 dB of each other. True corners have no partner within 1.7 m within 8 dB | Marks jambs only. Not needed once rule 1 is used. Dropped. |
| 10 | Level expected for the row | Block wall two-way loss 14 dB per inner wall (repo, plan_map.py comment) plus range: back-wall corner about 25 dB under a front corner | B true corner (11.5, 12): 5.1 dB, as predicted. Back-wall peaks at x = 1.0, 1.8, 2.2, 12.95, 13.35, 14.05 read 33.5 to 37.2 dB in both villas, 28 dB too strong for corners | They are not corners. The tracer returns pi d^2 for any flat facet, so metal boxes echo 20 to 50 dB too strong (facet_test.json, measured). |

Where the false length comes from (before the rule, pole_new, run, see the JSON): in A, door jambs and the oven; in B, sofa, column-x, stairs. Jambs are not the main cause in B: no jamb corner was drawn there.

## Rule R1 (frozen before any G villa; fitted on A and B, so A and B are not held-out)

Keep a CFAR corner only if (1) no inner facing wall stands in front of it, and (2) its level is at least 29.5 dB over the noise floor. Two constants. 29.5 dB sits between the weakest true corner (31.6) and the strongest false first-row peak inside the true wall span (27.3, B sofa). The margin is 2 dB each way. A false B peak at 28.6 dB (stairs) sits 0.9 dB under it.

Failure: the rule fails if, on the generated villas, the median false share is 0.5 or more, or if found is not above the 5 m column baseline, or if 29.5 dB has to be moved.

Cap: first-row corners can reach at most 0.574 of side-wall length in A and 0.332 in B (the other side walls lie behind the first inner wall or on the wrong plan row). B cannot pass the pass mark of more than half found, whatever the rule.

## Results (run)

Run 20:07, `sim/lab/corner_rule.py score --villa A|B` on `pauli_pole_new_{A,B}.npz` (simulated). Found = share of true side-wall length drawn, false = share of drawn length that is not true side wall (tolerance 0.15 m, same as pauli.py). JSON: `results/oneside/corner_rule/score_pole_new_{A,B}.json`.

| Villa | Step | Corners drawn | Found | False | Drawn length |
|---|---|---|---|---|---|
| A | before (CFAR) | 6 | 0.574 | 0.747 | 32.0 m |
| A | after R1 | 2 (x = 6.0, 10.05) | 0.574 | 0.190 | 10.0 m |
| B | before (CFAR) | 6 | 0.332 | 0.889 | 30.25 m |
| B | after R1 | 1 (x = 7.95) | 0.332 | 0.212 | 4.25 m |

The remaining false share is the door gaps inside true side walls (A: 1.9 m of 10 m; B: 0.9 m of 4.25 m). The rule draws each wall solid from the facade, so it cannot remove them.

False length before the rule, by class (m): A: door jambs 15.0, oven 7.0, door gaps in true walls 1.9. B: furniture 17.5 (sofa, oven, back-wall peaks), same x as a column 4.25, stairs 4.25, door gaps 0.9.

## Blind guesses (same scoring, 20,000 draws, first facing wall, x from 1 to 14 m)

| Guess | A found | A false | B found | B false |
|---|---|---|---|---|
| Random, 2 corners in A, 1 in B (same count as R1) | 0.026 | 0.964 | 0.007 | 0.984 |
| Random, 6 corners (same count as the old step) | 0.078 | 0.963 | 0.045 | 0.983 |
| Side wall at every 5 m column (x = 5 and 10) | 0.291 | 0.590 | 0.000 | 1.000 |
| A wall every 0.3 m (draws everything) | 0.574 | 0.963 | 0.332 | 0.983 |

R1 beats random and the 5 m grid in A (0.574 / 0.19 against 0.291 / 0.59) and in B (0.332 / 0.21 against 0.000 / 1.00). The 5 m grid works in A only because x = 10 is a true wall on a column line. With 3 true side walls in A and 2 in B this is weak evidence. R1 draws 2 of 2 and 1 of 1 true corners, and nothing else.

## What failed and what was dropped

- Pass mark (found above 0.5, false under 0.5, both villas): A passes, B fails on found (0.332), which is the cap for first-row corners. The true corner (8, 6.5) in B reads 22.4 dB, the same as false peaks, so no level rule finds it.
- The threshold 29.5 dB was set by looking at A and B. Its margin is 2.2 dB on the weak side and 0.9 dB against the B stairs peak (28.6 dB). It is not tested on other villas.
- Levels apply to pole rows only. On the low rows (5 to 9 dB corners) the rule would remove every corner; the constant must be set again for any other scan.
- Furniture, stairs and the oven peaks are probably inflated by the tracer's mirror echo from flat faces (facet_test.json, measured). On corrected scans the false furniture share should fall and the jamb share (A: 15 of 23.9 m of false length) will matter more. Recompute every number here on corrected scans of A and B.
- Edge echoes change by 21 dB between two ray seeds (villas20 note), so the jamb levels (9 to 17 dB) may move. Not tested.
- Not done: phase, walk-position count, frequency slope and side-of-corner on pole scans (raw walk is on the lab PC); mirror-image route (facing walls that stop or jump at one x); a coded physics model (table values are hand arithmetic, modelled); old-scan transfer test.

## Note from the main session, 20:08

The pole images used here were traced before the duplicate-path fix of 2026-12-16 evening. The 29.5 dB limit has to be checked on corrected scans of A and B before it is used on G1 to G20. Until then the result is a fit to two villas.
