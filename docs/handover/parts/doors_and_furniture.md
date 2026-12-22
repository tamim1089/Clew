# Doorways and furniture

Written 2026-12-22, from the log, the result files and the code. Everything is **simulated** unless a line says calculated, source or measured. Nothing here was ever checked on a real wall.

Main source: `docs/agents/2026-12-22/doors_furniture.md` (the log, called LOG below, with the time of each entry). Where no other file is named, the number stands in LOG at that time.

Words used here:
- **Foot rows**: antennas at 0.35, 0.50, 0.65 m. **Low rows** (scan name `low`): 1.50, 1.65, 1.80 m. **Plain rows**: 2.0, 2.15, 2.3 m and 2.9, 3.05, 3.2 m (before 08:53 on 2026-12-22 the top ones were 2.55, 2.67, 2.80 m).
- **Sides**: west, east, back, front (the street side).
- **Tells from solid**: the chance that a true doorway scores higher than a piece of solid wall. 0.5 is a coin toss, 1.0 is perfect.
- **Right**: a doorway mark within 0.5 m of a real doorway's middle on the same wall, or a box whose middle is within 0.4 m of a real piece.
- **Left out**: the villa that is scored was not used to fit the rule.

## 1. Goal and pass mark

The user: "i want an accuracy of 99%" and "all these weakneses are ... horrible they all must be fixed" (quoted in `docs/agents/2026-12-22/BRIEF99.md`).

The marks set from that (`docs/prompt-99.md`, `docs/research/one-side/test_protocol_99.md`, `GATES_99.md` G3 and G4):
- Doorways: 99 % found, open and shut counted apart, with the right state.
- Furniture: 99 % found, with the right place, size and type.
- Scored once, on G401 to G440. Nobody opens those villas before.

## 2. Where it stands

**99 % is not reached. No doorway number and no furniture number from sound scans exists.** Every score below was made on scans that were later found faulty. The one test on sound scans is ready and has not been run (section 5).

The best numbers that were ever scored, all with the old faulty edge echoes:

| What | Result | Test | File |
|---|---|---|---|
| Doorway marks that are right, rule 2 | 15 of 25 | 4 villas G47 to G50, once | `results/oneside/around/things4/PREDICTIONS.md`, `score2.txt` |
| Open doorways found, rule 2 | 7 of 9 | same | same |
| Shut doorways found, rule 2 | 8 of 22 | same | same |
| Furniture pieces found by place, rule 2 | 19 of 37 | same | same |
| Boxes that stand on furniture, rule 2 | 0.71 of 31 | same | same |
| Doorways found, rule 1 | open 9 of 25, shut 16 of 38, 25 of 33 marks right | 10 villas G111 to G120, once | `score1.txt` |
| Furniture, right place, size and type together | never scored as one number | | |

**Without radar** a guess gets this far (made-up houses G700 to G799, habits learned on G600 to G699, knows only the outline and the outer openings; `sim/lab/guess_things.py`, `docs/agents/2026-12-22/realism.md` 14:40):

| With as many marks as there are real ones | Found | Wrong |
|---|---|---|
| Doorways | 0.113 | 0.864 |
| Furniture, place | 0.136 | 0.758 |
| Furniture, place and type | 0.027 | 0.942 |
| Furniture, place and size | 0.022 | 0.950 |

At 1 % and at 5 % wrong the guess finds nothing. Of the real doorways in these houses 0.732 are shut, so "always say shut" is right 73 % of the time. Any claim about telling open from shut has to beat that.

**Do not quote any more:**
- Rules 1 and 2, `open_doors.py`, `things.py`, all "practice" numbers, both networks, `doors5_path.py`, `things5_fit.py`. They come from scans made before 08:13 on 2026-12-22. The sign of the edge echo was wrong there.
- 0.98, 0.94, 0.90, 0.87, 0.70 for open doorways on G501. One villa, two open doorways, scans with most paths cut off, and the solver was changed while looking at it.
- "Receiver noise is not the limit" and the depth check of G501. Same cut scans.
- "Shut doors can be told with 0.94" (LOG 06:03). Four villas, at the true place, on the true wall, old edges.
- Any weights fitted before 08:13. Do not use them on new scans.

**Two limits on whatever comes next:**
- Doorways can be found only on walls that were found. With version 4 walls 157 of 181 doorways (0.87) lay on a found wall (LOG 08:41, old edges, walls tuned on those villas).
- Our scans make shut doors too easy to see from the side. See section 4, trap 2.

## 3. Trial and error, in order of time

### 3.1 First looks, 16 December: doors from the street side only
- **Idea:** a side wall seen by a standing transmitter and a walking receiver should show a dip at a door.
- **Result:** at the door (wall x 6.0 m, villa A) the echo was 10.1 dB lower, but 7 places without a door were 9.2 dB lower too. The other door was lit by no standing place.
- **Verdict:** failed, closed. **File:** `GATES_leftbehind.md` (21:23), `docs/research/problems/3_doors.md`. That note also calculates why: a door fills about one Fresnel zone, so the dip is 5 to 13 dB, only for bounces 0.7 to 1.4 m high, and 0 dB at 3 m.

### 3.2 doors.py: foot rows, "weaker echo is a shut door" (22 December, before 04:44)
- **Idea:** in the foot rows compare a door-wide piece of wall with the wall beside it. No echo is open, weaker echo is shut.
- **Prediction:** at least 65 % of marks right and 30 % of open doorways found on G101 to G120 (`results/oneside/around/PREDICTIONS_G101_G120.md`).
- **Result, tuning villas G41 to G46:** weaker echo as "shut" was wrong half the time and was dropped. All 9 wrong marks of the first try had furniture in front, so gaps with something hard in front are dropped. Then 14 of 39 doorways found, 1 of 15 marks wrong. Open or shut right in 9 of 14, the same as always saying shut.
- **Test on G101 to G110, once per villa:** version 1 (frozen 04:32) 18 marks, 7 right, 7 of 69 doorways. Version 2 (frozen 04:43) 14 marks, 7 right, 7 of 69. Predicted at least 0.65 and 0.75 right: both FAILED. Marks with no echo at all: 3 of 4 right. The furniture blocks of 3.3 held: 30 marks, 22 right (0.73, chance 0.17), 22 of 90 pieces.
- **Verdict:** replaced. **Files:** `sim/lab/doors.py`, `docs/research/one-side/four_sides_2026-12-22.md`.

### 3.3 furniture.py and shadows.py: blobs and shadows
- **Idea A:** what is left at foot height after walls and known echoes are taken away is furniture.
- **Result A, G41 to G46:** 22 blocks, 73 % on furniture, 27 % by luck, 16 of 53 pieces. Same six villas for choosing the limits.
- **Idea B:** a sofa hardly echoes but hides the wall behind it. Dark from two directions means something stands there.
- **Result B, tuning:** 9 boxes with no echo block, 7 right (chance 0.30). With the blocks 23 of 31 marks right, 22 of 53 pieces. The wall behind a long sofa or bed was seen over 2 to 7 % of its width, free wall over 84 %.
- **Test on G101 to G110 (nine villas counted):** shadow boxes 2 of 7 right, FAILED, taken off the page as written in advance. Blocks and shadows together 23 of 35 right (0.66), 0.28 of the pieces (0.30 to 0.45 predicted). Floor called clear: 0.26 of the floor, 0.029 of it under furniture, held.
- **Why it is weak:** it needs found walls behind the piece on two sides.
- **Verdict:** in reserve. The shadow idea was never tried on sound scans. **Files:** `sim/lab/furniture.py`, `sim/lab/shadows.py`, `four_sides_2026-12-22.md`, scores in `results/oneside/around/PREDICTIONS_G101_G120.md`.

### 3.4 doors_fit.py: a learned score on foot rows
- **Idea:** ten clues per place, straight-line weights, villas left out.
- **Result:** at most 0.41 right at useful counts with foot rows. With the 2.0 m row, just under the door tops, 47 marks, 0.53 right, 22 of 108 doorways.
- **Why:** foot rows alone say too little. The 2.0 m row is too kind in the simulator, because a real wave 0.1 m under the door top also hits the wall above it.
- **Verdict:** closed. This result is why the low rows at 1.5 to 1.8 m were ordered. **Files:** `sim/lab/doors_fit.py`, `four_sides_2026-12-22.md`.

### 3.5 things.py and things_fit.py (the first version of the "things" rules)
- **Idea:** search front faces instead of blobs, with the same line evidence as the wall rule.
- **Result:** villas left out, 88 blocks, 0.68 right, 56 of 143 pieces. The blob rule on the same villas: 38 of 143, about 0.73 right.
- **Verdict:** replaced by things4. Frozen, do not edit. **Files:** `sim/lab/things.py`, `sim/lab/things_fit.py`.
- There are no files named things2 or things3. The step after `things.py` was called things4, to match wall version 4.

### 3.6 Shut door by the missing back face, traced
- **Idea:** a block wall echoes from its front and its back, a thin door does not. Calculated second echo: minus 5 to 6 dB for wall, minus 13.5 to 15 dB for a door.
- **Result, G41, 4 shut doors:** second echo at the doors -17.2, -5.8, -3.4, -5.6 dB, on plain wall beside them -16.1, -7.0, -7.0, -11.7 dB. No door shows the pattern. Other echoes fall on the same depth. The front echo was 4.6 and 5.7 dB weaker at two doors and 0.7 and 0 dB at the other two.
- **Verdict:** closed as built. **Files:** `sim/lab/shut_doors.py`, `four_sides_2026-12-22.md`.

### 3.7 open_doors.py: only open doorways, low rows
- **Idea:** open doorway means no echo at 0.35 to 1.65 m while the wall goes on above.
- **Practice:** 9 of 21 open doorways, 10 of 13 marks right.
- **Prediction for G111 to G120:** at least 0.60 of marks right, open 0.25 to 0.60. **Result:** 14 of 15 marks on real doorways, 8 of 25 open found. Both held. 6 of the 14 right marks sat on shut doors, so it does not tell open from shut.
- **Why it missed 12 of 21 in practice, one by one (LOG 06:25):** 3 by the shadow condition, 5 because the wall gives no mark at low height from any side, 2 because the dark piece was wider than 1.7 m, 1 wall not found, 1 echo went on across the opening. For the five no rule on those maps can work.
- **Verdict:** clean but finds a third. Old edges, so not valid. **Files:** `sim/lab/open_doors.py` (frozen), `things4/frozen_open_doors`.

### 3.8 things4, rule 1: edges of the doorway, faces of the furniture (06:00 to 06:38)
- **Idea, doors:** every doorway, shut ones too, breaks the wall echo at both edges. Score over all places and widths, both sides, at most one doorway per wall piece.
- **Idea, furniture:** cut a face where its echo is 6 dB under its plateau. Remove copies at twice the depth or 2.0 m deeper. Join a side face and a back face at a corner.
- **Practice, 12 villas left out:** 53 marks, 0.72 right, open 15 of 21, shut 23 of 59. Furniture 91 boxes, 0.66 right, 56 of 107 pieces.
- **Frozen 06:23:20. Test G111 to G120, once:**

| Prediction | Result | |
|---|---|---|
| at least 0.55 of door marks right | 25 of 33, luck 0.09 | held |
| open at least 0.45 | 9 of 25 | FAILED |
| shut at least 0.25 | 16 of 38 | held |
| at least 0.58 of boxes right | 0.66 of 67 | held |
| at least 0.40 of pieces | 40 of 86 | held |
| width error at most 0.25 m | 0.15 m, depth error 0.20 m | held |
| low or tall right at least 0.78 | 40 of 44 | held |

- **Worst:** G112, a very damp house (6.0 dB). 0 of 9 doorways, 1 of 10 pieces.
- **Size:** width comes from the echo (one fixed width would give 0.35 m error). Depth is mostly a fixed 0.6 m. Only 12 boxes were seen from two sides, with 0.10 m depth error.
- **Tried and dropped:** boosted trees (0.48 right against 0.52), leaf at another depth than the wall (0.53 against 0.59, and a habit of the simulator), depth from "evidence of a far edge".
- **Files:** `sim/lab/doors4*.py`, `sim/lab/things4*.py`, `results/oneside/around/things4/{PREDICTIONS.md,frozen1,score1.txt,v1}`.

### 3.9 Names (type) of furniture (06:24 and 06:27)
- **Idea:** tell the type from width, height and strength.
- **Result on 87 real faces, left out:** five names right 0.62 against 0.34 for the commonest. Said only when sure: fridge 10 of 11, small metal thing 20 of 24. Bed, sofa and wardrobe cannot be told apart (4 of 11, 8 of 12, 7 of 18).
- **Result on all boxes, wrong ones too:** fridge 5 of 9, small metal thing 12 of 24.
- **Verdict:** no names on the page. Every fridge has one size in the generator, so even this is too easy. Do not judge names on real pieces only. **File:** `sim/lab/things4_name.py`.

### 3.10 The boxes that were people (06:32)
- Wrong "tall, narrow" boxes 0.5 m wide kept coming back. They stood within 0.3 m of a standing or walking person, who stands still in a side scan.
- The bodies are flat boxes in these scans and echo like mirrors, so this is no proof that a real person shows in a wall scan.
- **Fix:** people, cat and staircase count as "something real" in the fit. Tall boxes at most 0.65 m wide carry the flag `person_size`. 12 of 25 such boxes were a person.

### 3.11 things4, rule 2 (frozen 06:41:37)
- **New:** doorways on version 4 walls, a second doorway per wall piece if its score is over 0.5, 23 villas for the fit.
- **Practice, left out:** 127 marks, 0.69 right, open 31 of 49, shut 57 of 101, together 88 of 150. 190 boxes, 0.63 on furniture, 105 of 202 pieces. The same boxes laid over the wrong villa hit furniture 0.19 of the time.
- **Test G47 to G50, once:** marks 15 of 25 right (predicted at least 0.58, held barely). Open 7 of 9 (held). Shut 8 of 22 = 0.36 against 0.38 predicted, FAILED. 31 boxes, 0.71 on furniture, 0.87 on something real, 19 of 37 pieces, width error 0.22 m, low or tall 19 of 22.
- G51 to G54 were never scored with it. G50 had wrong walls with doorways drawn on them.
- **Verdict:** the best rule that was ever tested here. It must be fitted again and tested again on sound scans before any number may be used. It also ignores everything within 0.3 m of a found wall, and in the newer villas (G401 on, G501 on) most pieces stand 0.02 to 0.10 m from a wall, so it would miss them.
- **Files:** `things4/{frozen2,score2.txt,practice2.txt,v2,page,test_G47_G50.png}`.

### 3.12 The ceiling by one number (07:33 to 07:45)
- **Question:** at the TRUE places, is there anything to see in the unfiltered picture?
- **Result, 27 old villas:** a dip above chance at 33 of 58 open and 8 of 124 shut doorways. The wall beside the doorway stands 3 dB over its surroundings at 55 of 58 and 121 of 124, so the places are lit. Middle dip 9 dB open, 1.5 dB shut. Bare wall wobbles by up to 9 dB.
- **Pieces, 149 of 293 show a front face:** washer 0.81, metal chair 0.70, fridge 0.70, bed 0.59, wardrobe 0.56, bookshelf 0.37, long sofa 0.26, tables 0.15 to 0.22.
- **Verdict:** this is the limit of one hand-made number, no true ceiling. Useful reading: weak echo is the limit, not hiding. **Files:** `sim/lab/doors5_vol.py`, `doors5_ceiling.py`, stacks `data/doors_vol/`.

### 3.13 Table tops (08:06, calculated)
- A 4 to 5 cm board edge level with the antennas is 22 to 30 dB weaker than a block wall there. The surroundings are only 10 to 24 dB under a wall. So the edge drowns nearly everywhere.
- The simulator cannot test this, because it gives small flat faces 17 to 25 dB too much. No scan was spent.
- **Verdict:** dining table and low table are likely not in the scan. Four chairs around an empty place may point to a table, but that is a guess and must be drawn as one. **File:** `sim/lab/doors5_table.py`.

### 3.14 Network on the whole plan (08:24)
- **Idea:** a network reads all sides, 12 heights and all depths.
- **Result, 27 villas in three folds, left out:** 19 of 181 doorways at 0.70 right. 58 of 293 pieces at 0.70 right with any name, 19 with right name and size.
- **Why:** training loss fell from 7.5 to under 0.1. With 18 villas it learned them by heart.
- **Verdict:** closed. **Files:** `sim/lab/doors5_net.py`, `things5/net2/left_out.json`.

### 3.15 Network sliding along each wall (08:30 to 08:41)
- **Idea:** one small network for every place on every wall, about 1300 m of wall to learn from.
- **Prediction, true walls, at 0.69 right:** open 0.65, shut 0.50, together 0.55. **Result:** 160 marks, 0.71 right, open 43 of 58, shut 70 of 123, together 113 of 181. At random places on their own lines 0.18 right.
- **Prediction, found walls:** 0.55 of 150, no win over rule 2. **Result:** 63 of 150 at 0.69 right. Rule 2 had 88 of 150 on the same villas.
- **Verdict:** second failure of networks, closed. Lesson: wall errors cost doorways as much as the weak door echo does. **Files:** `sim/lab/doors5_wall.py`, `things5/wall1_old_edges.json`, `wall3_found_old_edges.json`.

### 3.16 Place by place numbers with weights (doors5_path.py, 08:42 to 08:49)
- **Idea:** the best path of solid, door, solid along the wall, from a few measured numbers.
- **First two runs VOID:** `curves()` read the strip in the wrong order (place and aperture swapped). It was found because the dip at true open doorways looked like chance (0.51) while the ceiling check had seen it. My first explanation ("wall ends win") was a guess and was withdrawn.
- **After the fix, found walls, of 150 at 0.69 right:** Gaussian levels 30, straight weights 3 and 3, small trees 9 and 36. Predicted 45, 65, 80, 60, 70. All lose to 88.
- The dip itself tells open from solid at 0.82 and shut at 0.71. That is too little when about 60 solid places stand against each doorway.
- **Verdict:** closed. **Files:** `sim/lab/doors5_path.py`, `things5/path3*`, `path4*`. `path1*` and `path2*` are void.

### 3.17 Whole furniture shapes with known sizes (things5_fit.py, 08:44 to 08:54)
- **Idea:** lay ten shapes with the generator's exact sizes at every place and turn, read four height bands from three sides. This is the only attempt at place, size and type at once.
- **Prediction, at 0.63 right:** 125 of the pieces, 140 with "at most one of each".
- **Result, 23 villas left out:** 36 of 184 pieces, name right for 30. With at most one of each 42 of 184, name right for 32. Chance 0.01. Fridge 12 of 23, washer 8, chair 6, bed 5, wardrobe 5, both sofas and the bookshelf 0.
- The few it is sure of are good: over 0.7, 23 of 26 right, 20 with the right name.
- **Why:** not checked. Too few examples or blurred features are guesses.
- **Verdict:** failed by far, closed as built. **Files:** `sim/lab/things5_fit.py`, `things5/fit1_found_old_edges.json`.

### 3.18 Old against corrected edges (08:30)
- On G501 the number of marks changed by -10 to +3 % per scan. The wardrobe lost 12 dB in one view and one person 17 dB. No second equal run existed, so this could not be told from the tracer's own scatter. **File:** `things5/edges_G501.txt`. Decides nothing.

### 3.19 Solving the wall from raw data, first form (doors6_solve.py, 09:02 to 09:10)
- **Idea, from oil exploration:** solve for the echo strength of each 0.1 m strip of a wall from the raw data, so that neighbours no longer smear into each other. Then compare beside and inside. No learned weights.
- **Self test on a computed wall:** an open hole comes out 35 to 39 dB down, a leaf set to -5.0 dB comes out as -5.0.
- **Prediction, G501, true walls, low rows over top rows:** open 0.85, shut 0.65, 3 of the 8 strongest marks right. Killed under 0.70.
- **Result:** open 0.60, shut 0.51, 2 of 8 right. All four predictions failed.
- **Verdict:** killed as built. The scans were cut (section 4), so this kill rests on bad data. **File:** `results/cpu_logs/doors_w6new.log`.

### 3.20 The repaired solver = FROZEN VERSION 1 (09:18 to 09:30)
- **Change:** all low rows share one solution. False lines before and behind the wall get their own layers. The front face depth is fixed. Each row gets a weight from how well it shows the wall (0 at 2 dB, 1 at 6 dB). A wall whose low rows weigh under 0.5 is "cannot tell" and is counted apart.
- **Debug runs on G501, cut scans, 2 open and 6 shut doorways (decide nothing):**

| Run | Low rows alone, open / shut | Low over top, open / shut |
|---|---|---|
| no weights | 0.98 / 0.62 | 0.85 / 0.52 |
| no weights, no receiver noise | 0.90 / 0.58 | 0.78 / 0.54 |
| old solver, no noise | 0.61 / 0.59 | 0.63 / 0.55 |
| with weights (the frozen form) | 0.94 / 0.60, 5 of 12 marks right | 0.87 / 0.62 |

- **Main score:** low rows alone. That was chosen on G501, after looking.
- **Verdict:** frozen 09:30, waiting for its test. **Files:** `things5/frozen_solver/`, `things5/solve_G501_*.json`, `results/cpu_logs/doors_w7.log`, `doors_w8.log`.

### 3.21 Shut leaf by the shape of its band (doors7_band.py, 09:31, calculated)
- **Question:** can a 3 to 5 cm leaf be told from the wall by how its echo changes over 1.6 to 4.8 GHz?
- **Result:** to reach 0.90 on solid block it needs the wall 10 to 15 dB over clutter, or 3 to 9 dB if the clutter keeps step over the band. On hollow block 4 to 11 dB, or 5 and less.
- **Verdict:** first dropped for the hallway wall of G501, but the wall strengths came from cut scans, so it is OPEN again. **File:** `things5/band_shape_calc.txt`.

### 3.22 Ceiling and floor corner (doors8_ceiling.py, 11:51, calculated)
- An open doorway stays 14 to 38 dB under the wall beside it, with ceiling and floor counted. A leaf set to -5 dB reads -5.1 to -5.8. So ceiling and floor are not the limit. Closed.

### 3.23 Only places in front = FROZEN VERSION 2 (doors9_front.py, 13:14 to 13:35)
- **Why:** our scans make shut doors too loud from the side. So each strip is solved only from walking places within 0.4 m.
- **How much came from the side in version 1 (cut G501, a guide only):** open 0.62 (3 views), shut 0.35 (10 views), solid wall 0.28 (25 views).
- **Self test at 5, 8, 11 m:** hole -21.3, -19.9, -16.7 dB, leaf -4.8, -4.1, -3.8 (true -5.0). Version 1: hole -26.8, -27.3, -23.2.
- **Trial on cut G501 after the freeze:** low rows alone open 0.70, shut 0.42, 3 of 17 marks right. So most of the good number on G501 goes away without the side places. Either the side echoes were the false ones, or there are now too few pairs per strip. This run cannot tell.
- **Verdict:** frozen 13:29, waiting for its test. **Files:** `sim/lab/doors9_front.py`, `things5/solve_G501_front_cut.json`, `results/cpu_logs/doors_share.log`, `doors_ftry.log`.

## 4. Traps

**In the simulator**
1. **Ten rounds of repair in one day.** All on 2026-12-22: edge sign (08:13), too few rays through walls (08:39), seams (08:50), list of paths cut at 1,000,000 per sender (09:43), table for duplicates too small (09:58), edge echoes with a later touch 6 dB too weak (10:13), edges of thin sheets (10:36), joints and box corners (10:45), edges per tone and hollow rims (11:18), corner double bounces under 1 cm dropped (11:40:40). **Only scans started after 11:40:40 count.** Notice it: `made()` in `sim/lab/scan_check.py` reads the marks inside each raw file and names what is missing. Looking at the picture is not enough: it passed two of three cut back scans of G502 before the marks were checked.
2. **Shut doors too loud from the side.** Change from shut to open, full field against our scans: in front +6.9 against +7.5 dB (field along) and +7.5 against +12.6 (field across). 1 m beside it +0.8 against +9.6 and -1.6 against +6.8. So a pass of the frozen test is not proof. `sim/lab/doorway_recount.py`.
3. **Small flat faces echo like endless mirrors.** Everything under about 0.3 to 0.7 m (chair, washer, oven, a standing person) is too strong. Finding rates for them are upper bounds.
4. **Known gaps that remain:** the edge where an inner wall ends on an outer wall is missing (at most 14 dB under the echo, 12 places in G501). Open doors have no leaf standing in the room. Inner walls are all 10 cm.
5. **Doors in the villa files** are boxes 0.04 m thick in the middle of the wall, with 0.015 to 0.03 m gap at each side, 0.01 to 2.09 m high.

**In our code**
6. Array order: `strip()` gives (aperture, place, height). `doors5_path.py` read it as (place, aperture). Test every new reader on a place where the answer is known.
7. **The first starter would have waited for ever.** It asked for 12 scans per villa, with a plain `front`. That scan does not exist. The plain street scans are stored as `pole` and `boom`. It is 11 scans. The freeze note in LOG (09:30) says "all twelve" and has the same mistake. The frozen scorer skips files that are not there, so the frozen code is not touched by this. But it also skips a missing file **silently**: always check the 11 names first.
8. A starter that shuts a refused villa out for good. Files get replaced by better ones, so test again when a file changes.

**In scoring and thinking**
9. On true walls everything looks better: 113 of 181 against 63 of 150 for the same network. Always say which walls.
10. "How well a row shows the wall" is wall plus clutter over clutter. 2 to 6 dB there means a real ratio of about -3 to +4 dB.
11. One villa has 2 open doorways. One of them moves the number by up to a half. The villa is the unit.
12. I gave causes before I had tested them, three times (wall ends, false lines, joints at shut doors). All three were withdrawn.
13. I queued 660 scans before I had read the newest note in the brief. Read the brief again before using shared machines.

## 5. Unfinished: the frozen doorway test

**What I stopped on 2026-12-22 at 16:12:** one program of mine, the starter on the laptop. It would have scored each of G502 to G505 once, as soon as its scans were home, plus G501 again as a debug run. Its question: does the wall solver tell doorways from solid wall on sound scans? It had printed nothing. **No villa was scored. I opened no doorway or furniture picture of G502 to G505.** Nothing of mine was running on Colab.

**State:** the small copies of all 11 scans of all four villas came home by 16:12 (`results/oneside/around/profile/G50[2-5]_*.npz`). The last one was G505 frontlow. The test itself needs the RAW files.

**Frozen before any score:**

| | Version 1, `doors6_wall.py` | Version 2, `doors9_front.py` |
|---|---|---|
| Places used | all | within 0.4 m in front |
| Main score: low rows alone, G502 to G505 together, true walls | open 0.82, shut 0.58 (an older prediction from 09:30 says 0.80 and 0.58; judge both) | open 0.74, shut 0.55 |
| Second score: low over top | open 0.75, shut 0.56 | none |
| Right marks | under half | none |
| **Kill limit** | open under 0.70 | open under 0.70 |

**How to read it (fixed before the score):**
- Under 0.70 for open: that version is dead. If both are, the solver family is closed.
- 0.70 or more: "not yet shown". Our scans make doors too easy from the side. It has to pass again on scans where that is repaired.
- Even a pass is far from 99 %. Shut doorways are expected near chance.
- True walls are used. After a pass, repeat on found walls (`WALLS=<folder>`) with a new prediction.

**Start command.** The script was written for this handover and has NOT been run. Only its syntax was checked.
```
# on the machine that holds the raw scans, from the repo root (on Colab: /content/clew, scans in data/oneside)
tools/colab/doors_frozen_test.sh check data/oneside     # checksums, 11 names per villa, marks in the raw files. Opens no score.
tools/colab/doors_frozen_test.sh go    data/oneside     # scores each villa once with both versions, then pools the four
```
It refuses if a frozen file changed, a scan is missing or faulty, or a score exists already. On Colab one version took about 6 minutes for one villa with 3 threads (LOG 13:35, with ten scans). It writes `things5/solve_G50x_true_frozen.json` and `solve_G50x_front_frozen.json`. The pooled ranges come from drawing villas again (`sim/lab/doors6_pool.py`).

**The raw scans exist ONLY on the Colab machine** (checked 2026-12-22 16:15 by the clock here): `/content/clew/data/oneside/walk_A_bnd_h_<scan>_v<villa>.npz`, all 44 files are there, 16 to 41 MB each, about 1 GB together. `<scan>` is west, westfoot, westlow, east, eastfoot, eastlow, back, backfoot, backlow, frontfoot, frontlow. `<villa>` is G502, G503, G504, G505. **If that machine ends, the test cannot run until the scans are traced again.** The laptop had 3.9 GB free at 16:15. The copies in `profile/` are too small for this solver. I checked names and sizes only. The marks inside the files are read by the `check` step.

If raw scans have to be traced again, take G502 to G505 with the same settings (`rays` 8,000,000, one sender per trace, all marks of `scan_check.py`). The tracer does not repeat exactly, which is fine: nobody has looked at these villas for doorways.

**Optional debug, after the test:** G501 again on sound scans with the same ten scans as the old run (no `frontlow`). The old job is `sim/lab/doors_jobs/doors_frozen_job.txt`. Its raw check asks for the plain `front` scan and must be cut to 11 names first.

## 6. Not tried yet, best first

1. **Run the frozen test.** It decides if solving from raw data is worth more work. About an hour of processor time (estimate).
2. **Fit rule 2 (things4) again on sound scans.** It is the best rule we had, and nobody knows what is left of it. Cheapest test: G501 to G510, each left out in turn, same scorer. First allow pieces nearer than 0.3 m to a wall.
3. **Fit a door's few numbers to the raw data** (place, width, open or shut), instead of free strips. Fewer unknowns than the solver. Test on the same true walls. Guess: helps open doorways most.
4. **Best path of solid, door, solid on the solved strips.** `doors5_path.py` tried it on blurred stacks only. Needs a pass in point 1.
5. **Two sides must agree.** A doorway is a hole from both sides, a shadow only from one. Cheap to add to any rule.
6. **Shut leaf by band shape on hollow block.** Calculated need: 4 to 11 dB over clutter. Each raw file also holds `H_hollow`, the same scan with hollow blocks. First measure how far each wall stands over its clutter on sound scans. Stop if few walls reach 10 dB.
7. **Fringes between the two door edges over frequency.** The spacing gives the width. Guess: drowned in clutter.
8. **Furniture by shadow** (3.3) with sound scans. It failed its test (2 of 7 right) on old scans with old walls, but it is the only idea that can show sofas and beds that do not echo.
9. **Furniture from changes in the wall behind plus its front face, together.** Guess.
10. **Doorways upstairs.** Never tried. The goal counts both floors.

What I would tell the user: 99 % for shut doors and for furniture with size and type has no support in anything we saw. A missing echo is drawn as "not seen", never as "no door".

## 7. Files

| What | Where |
|---|---|
| Log with all times | `docs/agents/2026-12-22/doors_furniture.md` |
| Frozen test: code and checksums | `results/oneside/around/things5/frozen_solver/` with `SHA256SUMS` (made at the handover; the first 16 characters match LOG 09:30 and 13:29) |
| Start script, never run | `tools/colab/doors_frozen_test.sh` |
| Pooling | `sim/lab/doors6_pool.py` |
| Old job scripts, as they were sent | `sim/lab/doors_jobs/` (`doors_start.sh` and `doors_frozen_job.txt` hold the 12 scan mistake; paths to a temporary folder no longer work) |
| Job logs | `results/cpu_logs/doors_*.log` |
| First door and furniture rules: predictions and scores | `results/oneside/around/PREDICTIONS_G101_G120.md` |
| Rules 1 and 2: predictions, frozen code, scores, boxes, page files | `results/oneside/around/things4/` |
| 99 % run: results | `results/oneside/around/things5/` |
| Older rules | `sim/lab/{doors,doors_fit,open_doors,shut_doors,furniture,shadows,things,things_fit}.py` |
| Guess without radar | `sim/lab/guess_things.py`, `sim/lab/guess_walls.py` |
| Picture stacks of 27 old villas (old edges, invalid) | `data/doors_vol/` |
| Stack of G501 (cut scans, invalid) | `data/doors_fix/G501.npz` |
| Doorway numbers of our scans against the full field | `sim/lab/doorway_recount.py`, `sim/lab/doorway_table.py` |

Do not edit: `sim/lab/{open_doors,things,things_fit,floor_check}.py`, `things4/frozen1`, `things4/frozen2`, `things5/frozen_solver`, `sim/villa_real.py`.
