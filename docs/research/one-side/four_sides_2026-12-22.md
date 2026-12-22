# Walking all four sides (all numbers simulated)
Written 2026-12-22 04:37. Tuning villas G41 to G46 only; the test on G101 to G120 is recorded in results/oneside/around/.

| Step | Inner wall shown | False marks | Worst villa |
|---|---|---|---|
| Street scan alone (walls facing the street only) | 0.588 | 0.132 | |
| Version 1: four sides, 2.0 to 2.8 m | 0.763 | 0.063 | 0.51 |
| + fixed street bounce dropped | 0.763 | 0.048 | 0.51 |
| + foot scan 0.35 to 0.65 m as third height | 0.824 | 0.097 | 0.69 |
| + plot-wall bounce dropped from foot scan | 0.859 | 0.046 | 0.69 |
| Version 2: both bounces dropped everywhere | 0.859 | 0.035 | 0.69 |

What we learned
- Street marks 2.4 to 2.9 m deep were false in 20 of 40 villas and true in 0 (G41 to G80). It is a bounce at a fixed depth. The generator never puts a wall within 3.0 m of the street or
  2.5 m of the back, so the cost of this filter (a real wall there is hidden) cannot be seen in these villas.
- Doors: above 2.1 m a wall is solid; at foot height an open doorway gives no echo (7 of 7 open doorways where the wall itself was seen). A shut wooden leaf echoes at 0.7 to 0.95 of the block
  wall in most cases, too close to the wall's own spread: marking "weaker echo" as a shut door was wrong half the time, dropped.
- Furniture: hard things (fridge, washer, metal chair) echo at foot height from the side that faces them. Foam sofas and mattresses mostly do not. The simulator has sofas as foam without metal
  springs or a wood frame, so real sofas may echo more. Not tested.
- Looking for "weaker" or "fainter" things failed; strong and dense blobs are right 73 percent of the time against 29 percent by luck (thresholds picked on the same six villas).
- Doors, version 2 (04:44): compare a door-wide stretch with the wall beside it, and drop gaps that have something hard standing in front (their shadow; all 9 wrong marks of the
  first try had furniture in front). Tuning: 14 of 39 doors found, 1 of 15 marks wrong. Whether a door is open or shut cannot be told (9 of 14 right, same as always saying shut).
- People test: the ray tracer finds slightly different paths on every run (up to 100 percent change on some antennas), so two looks at a person must be traced in one batch, or the
  difference looks like motion. The first script had them in different batches; fixed before any result was read.
- Idea for a bench test, not simulated: a block wall has a second echo from its back face (0.10 m at eps 3.5 is 0.187 m of extra path, our resolution is about 0.047 m). A 0.04 m wooden leaf
  has its second echo at about 0.06 m. So a shut door should show as a stretch where the wall's back-face echo is missing. The simulator treats each wall as one surface and cannot show it.
- Furniture by shadow (04:54): behind a sofa, bed or wardrobe the wall goes dark at foot height (wall behind a long sofa or bed seen over 2 to 7 percent of its width, free wall 84 percent).
  Dark from a side walk and from a street or back walk at once = something stands there. Tuning: 9 boxes with no echo block, 7 right (chance 0.30). With the echo blocks: 23 of 31 marks right, 22 of 53
  pieces (echo alone 16). It needs found walls behind the furniture on two sides, so it gives nothing in villas where the walls are missed.
- What position error does, 3 practice villas (G41 to G43), 7 side maps, no street maps, plan version 2. Each walk has its own error.

| Case | Inner wall shown | False marks |
|---|---|---|
| no error | 0.705 | 0.012 |
| 1 cm rms | 0.678 | 0.016 |
| 2 cm rms | 0.611 | 0.022 |
| 3 cm rms | 0.524 | 0.012 |
| 1 cm rms + 5 mm drift per metre | 0.754 | 0.168 |
| 6 dB more noise | 0.692 | 0.011 |

  Random error makes the map lose walls and adds few false ones. Drift added false lines in one villa of three (G41: at 0.6 m and 1.1 m from real walls); the higher "shown" figure there comes with them.
  One noise draw per case, so differences under about 0.05 may be luck.

## Why the test villas lose walls, and one idea dropped (simulated, written 05:13)
- Same scan traced twice gives the same map (G104 back: 12,099 and 12,132 dots; middle wall 0.3 m of it seen both times). With the damp set to 0 and nothing else changed, 6.5 m of that wall shows. Damp outer walls are the cause in this villa.
- 8 dB less noise on G101, G104 and G106 (all sides, no street maps): 0.345 shown before, 0.347 after. Longer listening does not bring the walls back.
- Straight-through lines, one unit on each side of the house (idea from CT scanning), G104: at 1 microwatt and 0.5 s per line, 40 % of the side-to-side lines and 10 % of the front-to-back lines are heard.
  With 100 times the listening time 82 % and 64 % are heard, but only 11 % and 3 % of the delays are within 3 cm of what the real walls would give (one inner wall adds about 8 cm). Dropped. Not checked: whether the strongest path or my delay check causes the mismatch.

## Upper floor, first practice villas (simulated, written 05:14)
Antennas at 5.5 to 6.3 m on all four sides, same rule as the ground floor. G41 to G43: 0.561 shown, 0.163 false. From the street side a line sits at 4.25 m in all three houses, and marks deeper than 9 m were wrong in G41 and G43.
Version 3 drops 4.0 to 4.6 m from the street side upstairs and uses that side only to 8.5 m: 0.572 shown, 0.025 false on the same three villas (they were used to choose the cut).
Cost: a real upstairs wall 4.0 to 4.6 m behind the street front can then only be seen from the back. The cause of the 4.25 m line is not known.
Check, written before all maps of G44 to G46 were in: false marks upstairs stay under 0.08 and shown stays above 0.45 on those three.

## Version 3 of the wall rule (simulated, written 05:35)
What went wrong in the damp villas, found by switching the map filters off one at a time:
- The check that two antenna rows see a mark at the same depth, and the coherence limit, each delete a weak wall dot by dot (G104, wall 6.0 m from the back: 0.3 m left; 3.9 m without the row check).
- The repeat filter deletes everything 1.65 to 1.98 m and 3.55 to 3.88 m behind the outer wall as an echo of the plot wall. In G106 a real wall stands at 3.57 m: about 300 of 300 columns at all six heights without the filter, none with it.
- Less noise and lower detection thresholds change nothing (0.345, 0.347, 0.347 shown on G101, G104 and G106).
The new rule (sim/lab/lines.py) adds up marks and missing marks along each possible wall line, over six antenna heights and both opposite sides, against a background learned from 48 practice scans, and decides on the total
(track before detect, known from sonar and radar tracking). Copies 2.0 m behind a found wall or at twice its depth are dropped.
Practice villas G41 to G46 and G101 to G110: 0.851 shown, 0.043 false, worst 0.49 (version 2: 0.673 shown). Frozen at 05:28, tested once on G111 to G120.
Furniture (things.py, things_fit.py): front faces at foot height with a score fitted on the same 16 villas. On villas left out of the fit: 88 blocks, 0.68 right, 56 of 143 pieces. Old rule on the same villas: 38 of 143, about 0.73 right.
Doors from foot height, same method: at most 0.41 right at useful counts. Dropped. With the 2.0 m row, just under the 2.1 m door tops: 47 marks, 0.53 right, 22 of 108 doors. Scans at 1.5 and 1.8 m are queued to test this properly.
Warning: at 2.0 m the simulator is kinder than the real world, because a real wave 0.1 m under the door top also hits the wall above it.

## Version 3 on the ten test villas (simulated, written 05:58)
Scored once each, G111 to G120: 0.803 of the inner wall shown, against 0.485 for version 2 on the same villas. Better in 10 of 10. Worst 0.41 (G112, 6.0 dB of damp), middle 0.83. Damp villas 0.72, dry 0.86.
Four of five predictions held. The one on false marks failed: 0.105 against the predicted 0.08.
Almost all of the false marks are single long lines in two villas. In G114 the line is a real metal air duct above the ceiling (1.4 to 11.4 m along, back face at 7.24 m; drawn at 7.12 m, 1.1 to 11.7 m). In G119 the cause is not known.
A wall reaches the floor and a duct does not, so floor_check.py asks for marks at 0.35 to 0.65 m on every line the strict map does not have. G114's duct scores -0.15, the weakest of 80 real walls 0.23. G119's line passes the check and stays.
tidy.py (no two walls closer than 0.35 m, no free-standing wall under 2.5 m, no copy 1.75 to 2.05 m behind a stronger line) looked good on 21 villas (wrong wall 53 m to 24 m) but failed its three predictions on G116 to G120 (16.2 m to 14.8 m wrong, 2.2 m of real wall lost).

## Doors (simulated)
Open doorways are plain in the soft maps: no echo at 0.35, 0.50, 0.65, 1.50 and 1.65 m, wall above at 2.55 to 2.80 m, edges sharp to 0.1 to 0.2 m (see G42 g_x1). Shut wooden doors echo within a few dB of the wall beside them.
Earlier rules failed because they looked for both kinds at once and because the 1.80 m row still sees the lintel. Dead end: the wall behind a doorway does not look brighter (0.52 to 0.54, chance is 0.50).
open_doors.py, practice: 9 of 21 open doorways, 10 of 13 marks right. Waits for the door-height scans of G111 to G120.

## Upper floor, version 3 (simulated)
Same line rule on soft upstairs maps with a background learned upstairs, walls facing the street from the back only (the street scan upstairs added 30 m of false wall). Practice, villa left out each time: 0.842 shown, 0.034 false (old rule 0.664, 0.039). Test on G101 to G110 is running.

## People: weighting the slow patterns by breathing rate (simulated, practice villas G41 to G43, 60 s per place, written 06:11)
| | bodies seen | called person | false people | cat called person |
|---|---|---|---|---|
| one person alone, flat | 21 of 36 | 19 of 36 | 2 in 36 houses | no cat |
| one person alone, weighted | 26 of 36 | 21 of 36 | 7 in 36 houses | no cat |
| three people, cat and shoe, flat | 31 of 54 | 23 of 54 | 2 in 18 houses | 1 of 18 |
| three people, cat and shoe, weighted | 35 of 54 | 24 of 54 | 4 in 18 houses | 1 of 18 |
Same draws for both. The weighting sees more bodies, but most of the gain is lost at the height decision and it draws more false people. Not adopted as it stands.
The people agent finds the same cause: the height reading fails on strong signals too, because bounces off walls and floor spoil it, so more listening time does not fix it.
GPU queue: 16 jobs in 4.5 minutes with 4 at a time (3.5 a minute, partly shorter scans), against 2.2 to 3.2 a minute with 6.

## A minimum gap between walls (simulated, 26 practice villas, written 06:21)
Many false lines of version 4 stand 0.3 to 0.6 m behind a real wall. Rule: of two parallel lines closer than G, the weaker loses the shared part.
| threshold | G = 0 | 0.6 m | 0.9 m | 1.1 m |
|---|---|---|---|---|
| 200 | 0.950 shown, 196 m wrong | 0.949, 137 m | 0.948, 104 m | 0.947, 88 m |
| 300 | 0.928 shown, 157 m wrong | 0.928, 110 m | 0.926, 78 m | 0.926, 69 m |
Chosen: 0.9 m, because corridors can be about 1.1 to 1.2 m wide. Cost: a built-in closet less than 0.9 m deep loses one of its two walls. The generator has no such closets, so these villas cannot show that cost.

## Version 4 of the wall rule, one-time test (simulated, written 07:17)
Eight clean test villas (G47 to G54), all scored once: version 4 shows 0.884 of the walls on average, version 3 with tidy 0.859. Wrong wall 34.2 of 309.8 m (0.111) against 32.3 of 305.1 m (0.106). Three villas are bad under version 4: G54 13.2 m, G52 10.95 m, G50 7.85 m wrong.
Two villas with walls close to the outer walls. G301: version 4 50.9 of 52.05 m shown, 1.75 m wrong; version 3 with tidy 48.55 m, 1.7 m wrong. G302 (2.0 dB damp): version 4 30.15 of 47.25 m shown and 15.6 m wrong, version 3 with tidy 30.25 m shown and 1.55 m wrong. Version 5 equals version 4 on both.
Broken predictions: under 0.06 wrong (0.111), no villa over 10 m wrong (G52, G54, G302).
Decision: version 4 is not accepted. The page stays on version 3 with tidy.
Causes read from the maps: a line that runs through two walls standing end to end; a real wall drawn on past the middle wall (G54, 5.4 to 5.5 m too far); a plot wall copy that the strict map also draws (G52). Next to build: cut each line where it crosses another found wall and judge each piece alone.

## Doors and furniture (simulated, one-time tests)
- Old open doorway rule, G111 to G120: 14 of 15 marks right, 8 of 25 open doorways found.
- things4 rule 1, same villas: 25 of 33 door marks right, open 9 of 25, shut 16 of 38. Furniture boxes 67, 0.66 on furniture, 40 of 86 pieces.
- things4 rule 2, G47 to G50: 15 of 25 marks right, open 7 of 9, shut 8 of 22, 19 of 37 pieces. G51 to G54 not scored.
- No names for furniture (fridge 6 of 14 right). Person-size boxes are a standing person about half of the time.

## People, detector v3 (simulated, one-time test on G101 to G109, 120 s at 10 places)
- 424 of 540 people found and called a person (0.79), old detector 319 of 540. False people 57 in 180 houses by the agent's count, 64 by a separate count from the same records. Cat called a person 15 of 180.
- Sure marks: 297 of 540, 14 false.
- All this is for a radar that stands still. Uncorrected movement of 0.02 mm rms already gives 3.6 false people per house (practice, G41 and G42). With the outer wall as reference the sure marks stay at 0 to 0.1 false per house up to 0.5 mm.

## Shut doors by the shape of the echo (simulated, villa G41, written 07:18)
Idea: a block wall echoes from its front and its back face, a wooden door does not. Calculated for a bare wall: the second echo at -5 to -6 dB for wall and -13.5 to -15 dB for a door.
Traced with both faces in the furnished villa (sim/lab/shut_doors.py, west and east low scans, 4 shut doors): second echo at the doors -17.2, -5.8, -3.4, -5.6 dB, at the plain wall beside them -16.1, -7.0, -7.0, -11.7 dB. No door shows the calculated pattern, so the idea is dropped as it stands. Other echoes of the furnished house fall on the same depth.
What does hold: the front echo is 4.6 and 5.7 dB weaker at two of the four doors (calculated 5.0 to 6.5 dB), 0.7 and 0 dB at the other two. That is the dip the things4 rule already uses.

## Cutting lines at crossings (simulated, first look, written 07:21)
Version 3 with tidy, each line cut where it crosses another found line, each piece kept only with evidence of 20 or more per metre. Practice (26 villas): wrong wall 38.9 to 22.1 m, real wall 766.8 to 765.9 m. G47 to G54 (already used, so no test): wrong 31.9 to 26.3 m, real 269.2 to 263.8 m. The threshold was picked on the same practice villas. A small gain, not adopted yet.

## Walls close to each other, version 3 with tidy (scored by 07:40, simulated, G301 to G303 only)
| Walls | Shown |
|---|---|
| nearer than 2.5 m to another wall | 20 of 44 m (46 %) |
| all others | 88 of 107 m (82 %) |
| corridors 1.5 to 1.6 m wide, both walls | 0 of 9 m |

12 of 121 drawn metres are wrong. The older villas had no corridors, so their 81 % flatters the rule. The new villas (G401 on) have corridors of 1.0 to 1.5 m, closets and small baths. The corridor villas G311 to G314 and G325 to G328 of the prediction file were not scanned in time, so predictions 3 and 4 stay open.

## Upper floor, rule up4, one-time test on G111 to G120 (simulated)
291 of 346 m shown (84 %), 47 of 372 drawn metres wrong (13 %). Rule version 3 before: 68 % shown, 7 % wrong. The prediction "wrong under 15 % of the marks" failed (17.8 % of the marks). Of 2127 false marks 1124 are walls drawn twice, 703 come from ducts, 300 from other things.

## Working notes
At 07:27 a start command of mine kept the scan runner on Colab waiting and it quit; 2.5 minutes of scan time lost, runner changed so that it no longer waits. Maps are now made on the Colab machine (tools/colab/farm.py), 11 to 35 s each, identical to laptop maps on the 10 that were compared.
