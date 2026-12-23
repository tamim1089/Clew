# Why rule C failed on G501 and G504 (street side). Diagnosis with the true plan, simulated, not a score
Street test result (NIGHT 07:23): G501, G504, G505 all failed; G505 is not diagnosed here.
Script sim/lab/crane_far_why.py, full output far_why.txt. Scans: raw_hollow_{G501,G504,G502}_front_far20_pole_back10.npz.

## The weak face: the garden wall is as high as the pole
| house | garden wall | row 2.3 m: face, extra depth | row 2.8 m: face, extra depth |
|---|---|---|---|
| G501 | 2.57 m | -18.9 dB, +0.15 m | -8.4 dB, 0.00 m |
| G504 | 2.64 m | -18.9 dB, +0.16 m | -11.1 dB, 0.00 m |
| G502 | 1.96 m | -2.9 dB, 0.00 m | +2.6 dB, +0.01 m |

dB are against the mirror law (simulated). The 2.3 m row is below the wall top, so it hears the house through 20 cm of damp block: weaker and 0.15 m late.
The 2.8 m row clears the top by 0.16 to 0.23 m, less than the beam needs (first Fresnel radius about 0.5 m there, calculated, 3.2 GHz).
The loss is the same all along the walk, so no door, window or car at the face causes it. Untested cure: rows at least 0.5 m above the garden wall.

## Metres of inner wall, both floors, by what stops it (first cause that applies)
| cause | G501 (41.0 m) | G504 (37.4 m, as if the face gate had passed) | G502 (24.6 m) |
|---|---|---|---|
| shown | 7.5 | 11.8 | 9.4 |
| (a) no echo peak at its depth | 3.5 | 4.0 | 1.3 |
| (b) peak under the -32 dB limit | 0.5 | 7.1 | 3.6 |
| (c) over the limit, too few lanes or placed off | 3.5 | 0.4 | 0.0 |
| (d) a or b with metal in front (duct, water heater, fridge, oven, door) | 0.0 | 4.6 | 2.7 |
| (e) upstairs, not shown | 19.8 | 9.5 | 7.6 |
| in the strips not looked at | 6.2 | 0.0 | 0.0 |

(d) is weak evidence: 19 to 26 in 100 of the shown places also have metal in front (simulated). No car or garden-wall copy was named as a cause.
(e) is a label, not a proof that the pole is too low: see the ceiling upstairs.

## Ceiling: best any depth-peak rule could show on these files
Wall counted if its true depth stands 6 dB above both sides 0.3 to 0.6 m away in half its lanes (truth used).
| house | ceiling | ground, upstairs | walls moved 1.0 m, 2.5 m |
|---|---|---|---|
| G501 | 9.7 of 41.0 m (0.24) | 8.9, 0.8 | 0.0, 0.8 |
| G504 | 16.4 of 37.4 m (0.44) | 4.5, 11.9 | 0.0, 0.0 |
| G502 | 4.0 of 24.6 m (0.16) | 3.1, 0.9 | 0.0, 0.0 |

The ceiling is a strict test (6 dB both sides), so a rule with a looser one can show more: G502 shows 9.4 m against a ceiling of 4.0 m.
So it is not an upper bound for rules. It says how much wall stands out clearly: under half on all three.
Front view gives depth only, so G504's upstairs 11.9 m may be ground walls at the same depth (not separated).

## Height needed, written before the higher-row scans were read (calculated, knife edge, ITU-R P.526; sim/lab/crane_far_edge.py, far_edge.txt)
Antenna height above the garden wall top so the face echo loses under 1 dB there and back (wall 1.8 to 3.7 m from the face, radar 20 m outside it):
| | 1.6 GHz | 3.2 GHz | 4.8 GHz |
|---|---|---|---|
| ground floor | 0.71 to 0.73 m | 0.50 to 0.52 m | 0.41 to 0.42 m |
Antenna height from the ground, ground floor, all of the band (1.6 GHz decides): garden wall 2.0 m: 2.7 m; 2.5 m: 3.2 m; 3.0 m: 3.7 m.
Upper floor (ray to the face 3.5 m up): a 2.0 or 2.5 m garden wall does not limit it. A 3.0 m wall 3.7 m from the face needs antennas at 1.7 to 2.7 m, less than the ground floor needs.
Check against the simulated rows at 3.2 GHz, predicted then read: G501 2.8 m -6.7 and -8.4 dB; G504 2.8 m -8.5 and -11.1 dB; G502 2.3 m -4.2 and -2.9 dB.
Prediction for the scans at top + 0.5 and top + 1.0 m: face within 3 dB of the mirror law on all five houses, so G504 passes the face gate. Wall scores are not predicted.
