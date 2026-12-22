# Which lines are ghosts: what changes between two looks (Otter, 23:10)

All calculated unless said. Depth is metres behind the house face; the face echo is depth 0; spreading is taken out of the map.

| line | radar 1 m further back | 2.3 m to 2.8 m high | 4.5 to 10 m high | 1 to 2 GHz (tones 2.5 MHz) | told apart by |
|---|---|---|---|---|---|
| true ground floor wall | same depth, same level | same, within a few dB | gone above the wall (no mirror echo) | same depth (15 cm blur), about 10 dB stronger behind the outer wall, 16 behind one inner | stays |
| garden wall ping-pong, depth g and 2g (2.49, 4.98 m west) | same, same | same depth, 7 dB weaker (-32 to -39 dB) | nearly gone at 4.5 m | same depth, edge loss smaller, so stronger | height |
| fold of a thing fixed between radar and house or beside it | same, same | same | changes with its own height | moves (repeat 60 m instead of 18.74) | tone step or band |
| fold or copy of a thing behind the radar | moves 2 m | same | changes | moves | distance, tone step |
| leak and ground under the man (lands 15.0 m) | moves 1 m | level changes | changes | moves | distance |
| upstairs wall, seen from below by its foot corner | same | depth moves a few cm, level changes | strong at 4.5 and 6 m, weak at 8 | same depth | height |
| bounce between face and inner wall (depth twice the wall) | same | same | same as the wall | same depth | not by looks; only by sums of depths and its weakness |

Second distance or second height: **height**. Moving 1 m back moves only the things that travel with the men (behind, leak), and a 4 MHz tone step removes those folds without a second walk. It cannot touch the garden copy, upstairs or the double bounce. One pole file already holds two heights (2.3 and 2.8 m). No new queue line needed.

## Keep rule (sim/lab/otter_far_pair.py)
Keep a place if both looks are over -34 dB within 0.15 m in depth, and the levels agree (same band: 4 dB; low band against full: low not more than 3 dB weaker).

## Prediction, before the split was run (I had read Crane's printed scores for both rows together: B 0.77 shown, 0.63 wrong, 16.3 m with walls cut)
G502 west, 2.3 against 2.8 m: shown 0.60 (0.45 to 0.75), wrong 0.50 (0.40 to 0.60), with walls cut 9 m drawn (5 to 13). It does NOT reach 0.30 wrong: two heights 0.5 m apart see the same double bounces and folds.
Line for the rule: alive only if wrong is 0.30 or less with 0.50 shown or more, and walls-cut length is under half that of one look.
Better pair when it lands: pole against 1-2 GHz (folds move, true walls rise). Prediction for that pair: wrong 0.35.
54d49720df07520d311704dc2e7f059f48a798737d1694c34679a1b300c6d1f8  sim/lab/otter_far_pair.py

## Result on G502 west pole (23:13, simulated, practice house, output far_pair_west_pole.txt)
| | shown of 11.2 m | wrong share | drawn | walls cut: drawn |
|---|---|---|---|---|
| 2.3 m row alone | 0.66 | 0.79 | 35.4 m | 26.1 m |
| 2.8 m row alone | 0.49 | 0.69 | 17.7 m | 10.7 m |
| both agree | 0.07 | 0.00 | 0.8 m | 0.0 m |
| depth only, no level test (chosen after seeing, not the rule) | 0.40 | 0.64 | 12.6 m | 6.6 m |

**The rule fails:** 0.07 shown, under 0.50. My prediction (0.60 shown, 0.50 wrong) was wrong. The 4 dB level test throws out true walls with the ghosts: wall strength differs by more than 4 dB between rows 0.5 m apart. Without the level test the two rows keep the same ghosts.
The code had two faults that I fixed after the first output (the frozen rule, its numbers and the prediction unchanged): peaks were picked after masking, and the second look was widened before peak picking. Both drew more metres for "both" than for either look. First output: far_pair_west_pole_first_bad.txt. Frozen hash before the fixes 54d49720, after ec08db68.
Not yet run: pole against 1-2 GHz, the pair the table says should separate folds (prediction 0.35 wrong stands).
Dead. Not tuned. (coordinator, 23:14)

## What is left wrong after Crane's rule C (G502 west and front pole, 23:15, simulated, practice house; sim/lab/otter_far_name.py, far_name_out.txt)
| side | lane | depth | length | what it is | rows 2.3 / 2.8 m |
|---|---|---|---|---|---|
| west | 4.3-5.4 | 13.32 m | 1.1 m | shut wooden door in the doorway of g_y_street0 (13.35 m) | -26 / -30 dB |
| west | 10.1-10.9 | 6.15 m | 0.8 m | kitchen wall units (face 6.18 m, only part of these lanes) or the upstairs door of f_y_back0; not settled | -24 / -34 dB |
| front | 9.1-9.8, 10.3-10.9, 13.6-14.4 | 7.98 m | 2.1 m | shut wooden doors in the two doorways of g_x_cross2 (8.01 m) | -21 to -24 / -26 to -33 dB |

3.2 of 4.0 m wrong are shut doors. None of it is a garden bounce, a fold or a double bounce. The score calls them wrong because doorway lanes are not counted as wall. If a shut door counted as real, rule C's wrong share would be about 5 % west and 0 % front (worked out after seeing; the frozen score stays as it is).
Which physical change removes most: none. Height, band, polarisation, side and a longer walk do not remove a real door. The change is to name it "door".
Door against wall by the two pole rows: no. True-wall lines are also 6 dB (median) stronger at 2.3 than at 2.8 m, 68 to 74 % of them by 5 dB or more. Telling a shut door from a wall is not shown.

Correction (23:43): the traced far scans do not show the garden copy fading with height as the table and my rows said: at 2.49 m west -47 dB (2.3 m row), -40 dB (2.8 m), -48 dB (drone); beside it -47 to -60 (far_copy_out.txt, simulated). The edge model was wrong.
