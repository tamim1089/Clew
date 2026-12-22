# Can a wrong outside model be fitted back from the scan alone? (Raven, 20:45)

## Prediction, written before the run
- Error that is one shift and one strength per standing place: the fit has exactly those two unknowns, so I expect over 20 dB removed and under 2 dB lost on walls. This is the easy case.
- Garden part and neighbour part wrong separately: one shift removes under 12 dB; a fit with two parts removes over 12 dB.
- A further 3 mm that differs between antenna pairs (a shape error a shift cannot follow): about 8 to 10 dB, under the line.
Kill line: under 12 dB removed, or more than 2 dB lost on a real wall.

## Verdict
The fit works only when the model is wrong in a way it has unknowns for. A photographed yard is not shown to be wrong in that way, so "photograph the yard, no curtain" stays `test`.

- Passes: one shift and strength per standing place, 10, 20 or 30 mm: 24 to 29 dB removed, three real walls unchanged, 76 % of walls (the same as the exact model).
- Passes: garden and neighbour parts wrong separately, fitted with two shifts per place (4 unknowns): 21 to 25 dB, 74 %.
- Fails the line: the same two-part error fitted with one shift: 3 to 6 dB (57 % at 10 mm, 0 % at 30 mm).
- Fails the line: one shift per half metre of walk, so two places share it: 7 to 11 dB, 64 to 65 %.
- Fails the line: a further difference between antenna pairs that no shift follows: 1 mm 16 to 17 dB (passes), 2 mm 11 dB, 3 mm 8 dB. So the model's shape must be right to about 1.5 mm after the fit.

Walls show 67 to 72 % in the 2 and 3 mm cases although under 12 dB is removed, because my leftover was random from pair to pair and smears out. A real wall drawn 2 cm off would leave a leftover that repeats and does not smear, so do not count on those percentages.

## Real walls
No wall of the three scored ones (g_y_step, g_y_street0, g_y_back0) got more than 0.5 dB weaker in any case.
g_x_closet0 is NOT tested. It runs across the east and west view, only front and back see it square, and there is no stored 1.0 m scan of those sides with and without the yard.

## What this does not cover
The wrong model was made by moving the exact echo itself. It has the right paths, materials and ground. A model built from a photograph does not. One villa, east and west, simulated. Wall score limit picked with the true plan. Errors were random per place, not a slow drift.
My first run had the shift sign wrong and showed no removal; it was fixed and the exact-shift case then gave 24 dB, which is the check that the fit works.

## Next test
Make the model wrong by moving the garden wall, its foot and the neighbour by 1 to 3 cm in the tracer, not by editing the echo, then fit the same way. Needs a trace; not possible here. For g_x_closet0, trace the back side at 1.0 m with and without the yard.

## Table (run output, sim/lab/raven_fitted.py; case = error mm : error kind : fit)
```
run      10:one:place: shown at wrong up to 0.50/0.20/0.10/0.01  0.80/0.76/0.64/0.18  walls moved 2.5 m 0.00 | at the limit that shows 0.63: 8 m drawn, 1 m wrong, 0 m of them mirrored yard (11.2 m of wall)
  10:one:place west: outside removed 24.3 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 +0.0, g_y_back0 +0.0
  10:one:place east: outside removed 26.8 dB; wall level lost (dB, + = weaker): g_y_step -0.1, g_y_street0 +0.0, g_y_back0 -0.0
run      30:one:place: shown at wrong up to 0.50/0.20/0.10/0.01  0.80/0.76/0.64/0.19  walls moved 2.5 m 0.00 | at the limit that shows 0.63: 8 m drawn, 1 m wrong, 0 m of them mirrored yard (11.2 m of wall)
  30:one:place west: outside removed 24.2 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 +0.0, g_y_back0 +0.0
  30:one:place east: outside removed 27.8 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 +0.0, g_y_back0 -0.0
run      20:one:place: shown at wrong up to 0.50/0.20/0.10/0.01  0.80/0.76/0.65/0.18  walls moved 2.5 m 0.00 | at the limit that shows 0.62: 8 m drawn, 1 m wrong, 0 m of them mirrored yard (11.2 m of wall)
  20:one:place west: outside removed 24.2 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 +0.0, g_y_back0 +0.0
  20:one:place east: outside removed 28.6 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 +0.0, g_y_back0 -0.0
run      10:one:half : shown at wrong up to 0.50/0.20/0.10/0.01  0.73/0.64/0.55/0.18  walls moved 2.5 m 0.00 | at the limit that shows 0.62: 8 m drawn, 1 m wrong, 1 m of them mirrored yard (11.2 m of wall)
  10:one:half west: outside removed 9.6 dB; wall level lost (dB, + = weaker): g_y_step +0.0, g_y_street0 -0.0, g_y_back0 -0.0
  10:one:half east: outside removed 10.8 dB; wall level lost (dB, + = weaker): g_y_step -0.9, g_y_street0 +0.2, g_y_back0 -0.0
run      30:one:half : shown at wrong up to 0.50/0.20/0.10/0.01  0.72/0.65/0.62/0.18  walls moved 2.5 m 0.00 | at the limit that shows 0.62: 8 m drawn, 1 m wrong, 0 m of them mirrored yard (11.2 m of wall)
  30:one:half west: outside removed 7.1 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 -0.0, g_y_back0 +0.0
  30:one:half east: outside removed 8.8 dB; wall level lost (dB, + = weaker): g_y_step -1.6, g_y_street0 +0.2, g_y_back0 -0.0
run      10:two:place: shown at wrong up to 0.50/0.20/0.10/0.01  0.71/0.57/0.31/0.31  walls moved 2.5 m 0.00 | at the limit that shows 0.57: 8 m drawn, 1 m wrong, 1 m of them mirrored yard (11.2 m of wall)
  10:two:place west: outside removed 5.8 dB; wall level lost (dB, + = weaker): g_y_step +0.0, g_y_street0 +0.0, g_y_back0 -0.0
  10:two:place east: outside removed 4.2 dB; wall level lost (dB, + = weaker): g_y_step -0.1, g_y_street0 +0.5, g_y_back0 -0.0
run      30:two:place: shown at wrong up to 0.50/0.20/0.10/0.01  0.47/0.00/0.00/0.00  walls moved 2.5 m 0.00 | at the limit that shows 0.60: 97 m drawn, 89 m wrong, 23 m of them mirrored yard (11.2 m of wall)
  30:two:place west: outside removed 3.0 dB; wall level lost (dB, + = weaker): g_y_step +0.0, g_y_street0 -0.0, g_y_back0 +0.0
  30:two:place east: outside removed 3.8 dB; wall level lost (dB, + = weaker): g_y_step -0.4, g_y_street0 +0.5, g_y_back0 -0.0
run      10:two:two  : shown at wrong up to 0.50/0.20/0.10/0.01  0.79/0.74/0.65/0.19  walls moved 2.5 m 0.00 | at the limit that shows 0.64: 8 m drawn, 1 m wrong, 0 m of them mirrored yard (11.2 m of wall)
  10:two:two west: outside removed 21.2 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 -0.0, g_y_back0 +0.0
  10:two:two east: outside removed 24.7 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 +0.1, g_y_back0 -0.0
run      30:two:two  : shown at wrong up to 0.50/0.20/0.10/0.01  0.79/0.74/0.65/0.19  walls moved 2.5 m 0.00 | at the limit that shows 0.64: 8 m drawn, 1 m wrong, 0 m of them mirrored yard (11.2 m of wall)
  30:two:two west: outside removed 21.0 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 -0.0, g_y_back0 +0.0
  30:two:two east: outside removed 24.4 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 +0.1, g_y_back0 -0.0
run      10:rough:place: shown at wrong up to 0.50/0.20/0.10/0.01  0.69/0.67/0.60/0.18  walls moved 2.5 m 0.00 | at the limit that shows 0.60: 7 m drawn, 1 m wrong, 0 m of them mirrored yard (11.2 m of wall)
  10:rough:place west: outside removed 7.7 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 +0.0, g_y_back0 -0.0
  10:rough:place east: outside removed 8.0 dB; wall level lost (dB, + = weaker): g_y_step -0.4, g_y_street0 +0.1, g_y_back0 +0.0
run      30:rough:place: shown at wrong up to 0.50/0.20/0.10/0.01  0.69/0.67/0.60/0.18  walls moved 2.5 m 0.00 | at the limit that shows 0.60: 7 m drawn, 1 m wrong, 0 m of them mirrored yard (11.2 m of wall)
  30:rough:place west: outside removed 7.7 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 +0.0, g_y_back0 -0.0
  30:rough:place east: outside removed 8.0 dB; wall level lost (dB, + = weaker): g_y_step -0.4, g_y_street0 +0.1, g_y_back0 +0.0
run      10:rough1:place: shown at wrong up to 0.50/0.20/0.10/0.01  0.79/0.74/0.65/0.19  walls moved 2.5 m 0.00 | at the limit that shows 0.63: 8 m drawn, 1 m wrong, 0 m of them mirrored yard (11.2 m of wall)
  10:rough1:place west: outside removed 15.7 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 +0.0, g_y_back0 -0.0
  10:rough1:place east: outside removed 16.8 dB; wall level lost (dB, + = weaker): g_y_step -0.1, g_y_street0 +0.0, g_y_back0 +0.0
run      10:rough2:place: shown at wrong up to 0.50/0.20/0.10/0.01  0.75/0.72/0.65/0.19  walls moved 2.5 m 0.00 | at the limit that shows 0.56: 7 m drawn, 0 m wrong, 0 m of them mirrored yard (11.2 m of wall)
  10:rough2:place west: outside removed 10.8 dB; wall level lost (dB, + = weaker): g_y_step -0.0, g_y_street0 +0.0, g_y_back0 -0.0
  10:rough2:place east: outside removed 11.3 dB; wall level lost (dB, + = weaker): g_y_step -0.2, g_y_street0 +0.1, g_y_back0 +0.0
run      30:two:none : shown at wrong up to 0.50/0.20/0.10/0.01  0.00/0.00/0.00/0.00  walls moved 2.5 m 0.00 | at the limit that shows 0.60: 122 m drawn, 114 m wrong, 23 m of them mirrored yard (11.2 m of wall)
  30:two:none west: outside removed -2.9 dB; wall level lost (dB, + = weaker): g_y_step +0.0, g_y_street0 +0.0, g_y_back0 +0.0
  30:two:none east: outside removed -2.9 dB; wall level lost (dB, + = weaker): g_y_step -3.2, g_y_street0 -0.5, g_y_back0 +0.0
```

# Part 2: curtain plus fit, and a garden built from geometry (20:57)
Step back, three weakest claims, worst first: (1) the wrong models were made from the true echo, so they were too easy; (2) one villa, two sides, drawing limit picked with the true plan; (3) wall loss was judged by the peak level near the wall only.
The question that changes what we build: with the curtain we can really hang, does a model of the garden still have to be good to millimetres, or at all?
This is a case of cancelling a known strong signal with an imperfect copy. Radios that send and receive at once solve it the same way: block first, subtract second, and the two add in dB only as far as the copy is right (from my own knowledge, no source opened).

## Worked by hand, before running
Fit gain for a shape error s (rms) at 3.2 GHz: F = -10 log(1 - exp(-(4 pi s / 93.7 mm)^2)). It gives 17.5, 11.6, 8.0, 4.4, 0.8 dB at 1, 2, 3, 5, 10 mm.
Target: curtain C plus F at least 15 dB (uniform removal of 15 dB showed 66 %, 20 dB 73 %, all gone 76 %).
| curtain C | fit must give | shape error allowed |
| 5 dB | 10 dB | 2.4 mm |
| 8 dB | 7 dB | 3.5 mm |
| 11 dB | 4 dB | 5.3 mm |
| 14 dB | 1 dB | 9 mm |
| 15 dB or more | nothing | any: no model needed |
So a curtain that really takes 20 to 30 dB needs no model at all. The model matters only for a curtain between about 5 and 14 dB.
Predictions: every mix adding to 15 dB shows at least 66 %. 11 dB curtain with 10 mm error (total 12 dB) shows about 40 %. A garden built from the scene geometry (flat faces at the measured distances, with ground bounce, one strength per part and per standing place) removes under 3 dB of the traced garden. A 5 mm bow is taken up by the per place shift (over 20 dB); a gate 10 cm deeper is not (under 6 dB near the gate).
Kill line: a mix is dead under 60 % at 20 % wrong. The geometry model is dead under 12 dB removed, or more than 2 dB lost on a real wall.

## Part 2 results (simulated, G502 east and west, 1 m, limit picked with the true plan)
Every case scored twice, as Gecko's finding requires: all walls (11.2 m), and only g_y_back0, the wall no garden copy falls on. Control with no radar (plain lines at 13.21 and 8.77 m): 0 and 0 at 20 % wrong; it reaches 78 % of wall metres only with 57 % of the drawing wrong.

| curtain (same dB everywhere) | model | fit removes | all walls | g_y_back0 only |
| 10 dB | none | 0 dB | 0 % | 0 % |
| 11 dB | none | 0 | 18 | 0 |
| 12 dB | none | 0 | 46 | 40 |
| 13 dB | none | 0 | 51 | 40 |
| 20 dB | none (10 mm rough, unfitted) | -1 | 74 | 96 |
| 5 dB | edited echo, 2.4 mm rough, fitted | 9 dB | 74 | 96 |
| 8 dB | 3.5 mm, fitted | 6 | 72 | 92 |
| 11 dB | 5.3 mm, fitted | 3.5 | 72 | 92 |
| 11 dB | 10 mm, fitted | 0.7 | 46 | 40 |
| 14 dB | 10 mm, fitted | 0.5 | 67 | 76 |
| 11 dB | two parts 10 or 30 mm, one shift | 3 to 5 | 73 to 74 | 96 |
| 0 dB | tape measure model, small (4 strengths per place) | 1 to 2 | 0 | not scored |
| 9, 10 dB | tape measure model, small | under 2 | 64, 65 | 92, 92 |
| 11, 14 dB | tape measure model, small | under 2 | 70, 71 | 92, 96 |
| 11 dB | tape measure model, rich (24 strengths per place) | 0.5 | 0 | 0 |

My 46 % did not come from the copies. At 12 dB the untouched wall shows 40 % alone and the control shows 0. So this result gives no reason to call G502 the wrong house. A second villa is still wanted, because one wall of about 2.5 m is a thin judge.

## Predictions against results
- Mixes adding to 15 dB show at least 66 %: held (72 to 74 %).
- 11 dB curtain, 10 mm error: said about 40 %, got 46 %.
- Tape measure model removes under 3 dB: held (1 to 2 dB; the same code removes 21 dB of a garden made of its own parts). By my kill line it is dead.
- 5 mm bow taken up by the shift: held (27 dB; 20 mm bow 16 dB). Gate 10 cm deeper: said under 6 dB near the gate, got 3.4 dB (11 dB over the walk). Both are twin tests with simple flat faces, not the tracer.
- Not predicted: the small tape measure model behind a 9 to 11 dB curtain shows 64 to 70 % although it takes off under 2 dB. The rich one shows 0 at 11 dB.

## Strongest case against, and the check that settles it
The curtain here is the true garden echo made weaker by one number. A real curtain leaks under its lower edge and round its ends, along other paths, so the leftover is uneven and no model describes it. That is the same mistake as my first model test: I edited the answer instead of building the thing. And the small model result sits on the steep part of the curve (10 dB 0 %, 12 dB 46 % with no model), where small changes flip the score, and it was one of two variants. Check: the real curtain scan, with the frozen small model, no curtain at all as control, on G502 and one other villa.

## Three rules
1. Behind a curtain that takes 15 dB or more, a model is not needed (15 dB uniform showed 66 %, 20 dB 74 %).
2. A fitted copy of the true echo adds -10 log(1 - exp(-(4 pi error / wavelength)^2)) dB to the curtain (worked by hand 17.5, 11.6, 8 dB at 1, 2, 3 mm; run 16, 11, 8).
3. A tape measure model is not a copy: it takes 1 to 2 dB of energy. Do not plan on it until the 64 to 70 % behind a real curtain is seen twice.

Scripts: sim/lab/raven_fitted.py, raven_geom.py, raven_geom_check.py, raven_score2.py. Run output below.
```
TWICE zero:10            at 20 % wrong: all walls 0.00 | only g_y_back0 0.00
TWICE zero:11            at 20 % wrong: all walls 0.18 | only g_y_back0 0.00
TWICE zero:12            at 20 % wrong: all walls 0.46 | only g_y_back0 0.40
TWICE zero:13            at 20 % wrong: all walls 0.51 | only g_y_back0 0.40
TWICE small:11           at 20 % wrong: all walls 0.70 | only g_y_back0 0.92
TWICE rich:11            at 20 % wrong: all walls 0.00 | only g_y_back0 0.00
TWICE 0:rough2.4:place:5 at 20 % wrong: all walls 0.74 | only g_y_back0 0.96
TWICE 0:rough3.5:place:8 at 20 % wrong: all walls 0.72 | only g_y_back0 0.92
TWICE 0:rough5.3:place:11 at 20 % wrong: all walls 0.72 | only g_y_back0 0.92
TWICE 0:rough10:place:11 at 20 % wrong: all walls 0.46 | only g_y_back0 0.40
TWICE 0:rough10:place:14 at 20 % wrong: all walls 0.67 | only g_y_back0 0.76
TWICE 0:rough10:place:20 at 20 % wrong: all walls 0.74 | only g_y_back0 0.96
TWICE 10:two:place:11    at 20 % wrong: all walls 0.74 | only g_y_back0 0.96
TWICE 30:two:place:11    at 20 % wrong: all walls 0.73 | only g_y_back0 0.96
TWICE 0:rough10:none:20  at 20 % wrong: all walls 0.74 | only g_y_back0 0.96
TWICE small:9            at 20 % wrong: all walls 0.64 | only g_y_back0 0.92
TWICE small:10           at 20 % wrong: all walls 0.65 | only g_y_back0 0.92
TWICE small:14           at 20 % wrong: all walls 0.71 | only g_y_back0 0.96
twin, bow 5 mm: removed 27.5 dB over the walk, 25.5 dB within 0.6 m of the gate place
twin, bow 20 mm: removed 16.5 dB over the walk, 14.0 dB within 0.6 m of the gate place
twin, gate 1 m wide, 10 cm deeper: removed 11.4 dB over the walk, 3.4 dB within 0.6 m of the gate place
```
