# Garden wall copies: ten ideas from other fields, and the first test (2026-12-22, 08:52, simulated)

Problem in one line: the garden wall stands behind the radar like a mirror, so the outer wall shows up again at depth GAP (G501 back: 2.87 m) at -26 to -30 dB under the outer wall. True inner walls are at -54 to -61 dB there.

Read: Shen et al. 2023, https://www.mdpi.com/2072-4292/15/13/3250 (text in full, not every figure); Dragoset et al. 2010, doi 10.1190/1.3475413 (without the reference list); Cheng, Wang, Alkhalifah 2025, https://arxiv.org/abs/2505.00419 (text in full, figures not looked at).

| # | Field | How they do it there | Here |
|---|---|---|---|
| 1 | oil exploration at sea | predict copies from the measurement itself, subtract with a fitted filter | echo5b, to be improved with one filter for a whole side |
| 2 | oil exploration at sea | sensors at changing depth, so the copy's delay changes and the reflector's does not | change the distance to the wall along the walk; moves the first copy, not the one at GAP |
| 3 | astronomy (angular differential imaging) | turn the telescope: errors of the optics stay, the planet moves | change the antenna height: copies change, walls stay. TESTED |
| 4 | crystal X-rays (Renninger scan) | turn the crystal about the reflection: a true reflection stays, one made by two bounces changes | same as 3, for the choice of heights |
| 5 | speech (removing room echo) | one long delay filter, learned over a whole sentence | one garden wall filter learned over a whole walk |
| 6 | bats | clutter from the side has other frequencies than the target ahead | the copy has the colour of the outer wall squared, an inner wall the colour of two passes through the wall. Not tested |
| 7 | ultrasound | equally spaced lines are known as false; press or tilt and they move | depths GAP, 2 GAP, GAP + neighbour known beforehand |
| 8 | sonar | two sensors one behind the other tell front from back | two receivers 3 cm apart in depth: raises front to back ratio, no help at GAP |
| 9 | MRI | presaturation: silence a region before the picture is taken | absorber behind the walker. Calculated: 1 m x 1 m gives only about 3 dB, because the wave bends round it |
| 10 | oil exploration on land | combine recordings from two depths (up and down waves) | keep only what both antenna heights see |

Picked: 3 (cheapest), 10 (follows from 3), 6.

## Test of 3 (sim/lab/height_fade.py, G501 back, garden wall 2.57 m high, antennas 2.79 m from the house, x = 2 and 6 m, 600,000 rays)
Prediction before the test: copy at GAP 11 dB weaker at 2.8 m and 15 dB at 3.0 m, hallway wall changes by less than 3 dB.

| antenna height | copy at GAP | hallway wall 7.14 m | 3.2 to 4.2 m | 6.2 to 6.9 m |
|---|---|---|---|---|
| 2.0 m | -29.2 | -51.2 | -46.9 | -64.7 |
| 2.3 m | -30.3 | -49.8 | -48.0 | -56.2 |
| 2.67 m | -44.0 | -60.0 | -35.3 | -34.7 |
| 2.8 m | -48.8 | -60.1 | -33.3 | -33.1 |
| 3.0 m | -57.0 | -57.7 | -32.5 | -29.3 |

(dB under the outer wall, middle of 6 places)
- The copy falls by 28 dB. That is more than theory allows: an edge 0.48 m below the ray leaves -15.7 dB (half plane, whole band). The simulator probably misses part of the echo from the garden wall's upper edge. Count on 12 to 16 dB in reality.
- The hallway wall changed by 6 to 10 dB, so the second half of the prediction failed. At 2.0 and 2.3 m something else adds to it.
- New lines at 3.38 and 6.17 m: the neighbour's house (6.34 m away, 7 m high) shows over the garden wall.
- So low and high antennas have their copies at different depths and only real walls in common. Hence rule 10: a wall counts when both heights see it.
From 08:53 the upper row of all new villas is at 2.9 and 3.2 m in place of 2.55 and 2.8 m.

## Third paper: Cheng, Wang, Alkhalifah 2025, arXiv 2505.00419
What they do: predict the copies once from the measurement (measurement folded with itself), add them once more to the measurement, and train a small network to get back from "more copies" to "as measured". Then the network's output is the new target, again and again. No clean example is needed. Training 10 to 140 minutes on one graphics card.
What they show: false layers disappear in two computed cases and one sea survey. The paper gives no number for how many dB are removed.
Its weak point, in their words: the strength with which copies are added is set by hand; too strong removes real layers too.
For Clew: possible per house, on that house's own scan, because it needs no floor plan. Backup if `sim/lab/echo5c.py` (prediction and subtraction in 3 rounds) removes less than 10 dB on G501.

## What a rule on wall echoes can reach at best (09:07, counted from the plans of G501 to G510, no radar in it, sim/lab/firstline.py)
Of 446.5 m of inner wall downstairs, 357 m (80 %) are the first wall in line from at least one of the four sides; 440.6 m (98.7 %) have at most one inner wall in front. Between the villas the first share runs from 65 % (G509) to 100 % (G502).
- A rule that sees nothing through an inner wall stops at about 80 %.
- A rule that sees through one inner wall stops at about 98.7 %, just under the target of 99 %.
First test of "both heights" on new G501 maps (walls agent, simulated, three sides): empty floor 0.01 to 0.04 marked, walls with nothing in front 0.35 to 0.83, walls with one wall in front 0.00. So it is a safe yes, and no answer for the deep walls.

## Test of idea 6, colour of the echo (09:12, prediction before the run; sim/lab/colour.py, raw G501 scans, simulated)
Calculated: crossing the 20 cm outer wall there and back costs 3.5 dB more in the upper half of the band than in the lower half; one more 10 cm inner wall adds 1.8 dB.
Prediction: walls with nothing in front have a tilt 3 to 4 dB above that of copies; one place alone tells them apart with 0.70 (0.5 = chance), because single places scatter by several dB. Dropped if under 0.60.

### Result (09:16, G501, all four sides, 2 million rays, simulated; sim/lab/colour2.py on the small copies in results/oneside/around/profile)
| Low row (2.0 to 2.3 m) | places | tilt, middle | middle half of the places |
|---|---|---|---|
| copies by the garden wall | 627 | 0.0 dB | -0.3 to 0.4 |
| copies by the neighbour | 413 | 0.2 dB | -0.3 to 1.0 |
| empty floor | 568 | 0.4 dB | -0.2 to 2.1 |
| wall, nothing in front | 204 | 2.5 dB | 0.4 to 4.1 |
| wall, one in front | 92 | 1.9 dB | 0.8 to 4.1 |

One place alone tells a wall from a loud copy (over -65 dB): west 0.77, east 0.93, back 0.79, front 0.88 (0.5 = chance). Predicted 0.70, so the idea stays.
High row (2.9 to 3.2 m): west 0.86, front 0.87, but east 0.29 and back 0.48. On those two sides the neighbour's copies are at -32 dB and drown the walls (about -56 dB).
Read it as a copy detector: a loud line with the outer wall's own frequency shape is a copy. The reverse is weaker, since empty floor between lines also scatters.
Caution: in the simulator the block reflects nearly the same at all frequencies. Real hollow blocks may not. Then the measured outer wall echo squared has to be the yardstick, in place of "flat".
The first run on the back side only (0.82) used a script that read the wrong axis on west and east; it is replaced by colour2.py.

## Rays (09:10, sim/lab/pass_share.py, G501 back, 2 places, one antenna pair, simulated)
Share of the known echo power found, in dB, for echoes behind two inner walls (6 walls passed): equal shares 2 and 8 million rays: not found; 80 % through: 2 million not found, 8 million -0.1, 16 million 0.0. Behind one inner wall (4 passed): -0.9 at 2 million with either share, -0.3 at 8 million. Two bounces with 2 or 3 passes: -0.25 (equal, 2 million), -0.4 (80 %, 2 million), -0.06 (80 %, 8 million).
Seconds per place on Colab: 12 for equal shares with 2 million, 4 for 80 % with 8 million.
Predictions: 1 failed (2 million at 80 % do not match 8 million at equal shares behind two walls; both miss the echo), 2 and 3 held.
Decision: 80 % through and 4 million rays for all villa scans from 09:17 on (a full scan needs 2.7 GB at 4 million; 8 million was not measured for a full scan, the test broke on a file name of mine).

## Doubt about the frequency test (09:22, calculated)
The test rests on an outer wall that reflects evenly at all frequencies. The simulator's block does (0.4 dB between the four band parts). A hollow block does not:
| Wall | spread between the band parts | source |
|---|---|---|
| simulator, outer wall | 0.4 dB | sim/lab/block_shape.py |
| hollow block, eight variants | 3.0 to 10.6 dB | sim/lab/block_shape.py (webs calculated in full) |
| hollow block, three variants, webs smeared | 3.7 to 4.3 dB | sim/lab/block_check.py (second, simpler calculation) |

No measured reflection of hollow block in 1.6 to 4.8 GHz was found. Measured once through 194 mm dry hollow block (Stone 1997, [NISTIR 6055](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir6055.pdf)): -10.9 dB at 1.6 GHz, -15.0 at 3.0, -14.8 at 4.8; the time gate used there hides ripple.
So the separation of 0.77 to 0.93 holds in the simulator only. Under test now: three yardsticks (flat; outer wall squared; outer wall squared times the garden wall's echo, measured on site by turning the radar round). Until then every wall score is given with and without the band features, and the one without counts.
Side finding: our outer wall lets 8 to 9 dB less through, one way, than NIST's dry block. It is modelled damp.

### Answer (09:23, simulated echoes of G501 with ripple added afterwards; results/oneside/around/profile/colour_third.txt)
| Score per place against garden wall copies (0.5 = chance) | flat | outer wall squared | both walls measured on site |
|---|---|---|---|
| nothing added | 0.84 | 0.85 | 0.85 |
| 2 dB ripple on all walls | 0.83 | 0.96 | 1.00 |
| 2 dB ripple on garden wall and neighbour only | 0.51 | 0.52 | 0.96 |
| the same, garden wall measured 1 dB wrong per part | 0.49 | 0.49 | 0.93 |

Tilt alone falls from 0.78 to 0.65 at 2 dB on all walls: dropped. The shape over all four band parts holds when the officer also measures the garden wall. It can delete a false line and cannot confirm a wall (empty floor passes too).
Limit: the ripple was added with the copy law itself, so the law is assumed here. A scan with hollow blocks in the simulator is being built to test it.

### Taking the neighbour's false lines out (09:23, G501 high row, simulated; sim/lab/up_subtract.py)
**CUT PATH LIST: these scans lost echoes (list of paths was full). Numbers kept for the record, not to be quoted; repeated on new scans.**
Pattern = outer wall echo at the same place, moved to the copy's depth, one complex number per side. Copies drop 23 to 29 dB (agent, summed over 2 m); my own code without that sum: from -31 to -32 down to -45 to -53 dB. Of three real walls near a copy one comes out clearly, one weakly, one does not. A walk that wobbles by 10 mm costs 3 to 5 dB once the wobble is read from the outer wall echo.

### Neighbour subtraction on G502, scored once (09:33, simulated, frozen rule; results/oneside/around/profile/SUBTRACT_G502.txt)
**CUT PATH LIST: these scans lost echoes (list of paths was full). Numbers kept for the record, not to be quoted; repeated on new scans.**
Copies at d - a and d: from -29 to -33 dB down to -54 to -63 dB on west, east and back (25 to 30 dB off; predicted 22 to 32). Copies at 2d - a: 18 to 31 dB off. My own simpler code: 11 to 16 dB off.
Real walls within 40 cm of a copy: 1 of 4 shows, and it showed before. With G501: 1 of 7 became visible. So it cleans false lines and does not bring walls back.
