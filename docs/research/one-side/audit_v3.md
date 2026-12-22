# Audit of version 3, written as an opponent would (all numbers simulated)
2026-12-22, 06:04 to 07:15. A check by one of our own agents, working against the claim. No outside reviewer has read it (project files may not leave this machine tonight).

## The numbers a professor can hold us to
Ten test villas G111 to G120, ground floor, scored once with frozen rules. n = 10 villas, so the intervals are wide. Files: results/oneside/around/real4/ci_v3_v2.txt and rescore.txt, scripts sim/lab/audit4_ci.py and audit4_stats.py.

| | Version 3 | Version 2 | Difference, paired by villa |
|---|---|---|---|
| Inner wall shown, mean of villas | 0.803 | 0.485 | +0.317 |
| 95 % interval, t | 0.66 to 0.95 | 0.23 to 0.74 | +0.18 to +0.45 |
| 95 % interval, bootstrap over villas | 0.68 to 0.92 | 0.28 to 0.69 | +0.21 to +0.43 |
| False marks, pooled | 0.105 (0.014 to 0.20) | 0.064 (0.014 to 0.12) | version 3 is not cleaner |
| Whole walls found (half their length or more) | 28 of 42 | 15 of 42 | |

Version 3 shows more wall in 10 of 10 villas (sign-flip test, two-sided p = 0.002). So "version 3 finds more wall than version 2 in these generated villas" is safe. "Version 3 finds 80 % of the walls in real villas" is not supported by anything we have.

Checks that did NOT hurt the claim
- My own scorer gives the same 0.8025 and 0.4852.
- Position tolerance: 0.766 shown at 0.05 m, 0.803 at 0.10 m (the one we use), 0.806 at 0.30 m. The score does not live off a loose tolerance.
- Luck: the plan of another villa scores 0.045.
- Marks on furniture are excused as "not false". Without that excuse 0.105 becomes 0.110.

## Ranked: what could change a headline number most
1. **The garden wall's distance (measured).** With the plot walls at 2.5 m in place of 2.0 m, the frozen rule draws 55.5 m of wrong wall in three villas, against 2.2 m in the same three at 2.0 m, and shows 0.73 against 0.85. See below.
2. **Walls near the outer walls and corridors.** The generator never makes them, and our filters delete them. The lead is scoring new villas for this (results/oneside/around/v3/close/). I rank it second because small rooms along the outside are normal in a house; I have no number yet.
3. **Doorways are drawn as wall (measured).** The 0.105 is counted at 2.7 m, above the door tops, where a wall has no holes. Against the walls at 1.0 m, where a doorway is a hole, 0.271 of the drawn marks stand where there is no wall. For a police plan the second number is the one that matters, until the open doors are cut out.
4. **The echo bands hide real walls (measured, found after the fact).** In the six dry test villas 3 of 8 walls inside the bands are found and 15 of 17 outside; 23.3 of the 31.3 lost metres are inside. Bands: own depth under 2.3 m, 3.6 to 3.93 m, 5.7 to 5.93 m. The score therefore depends on how often the generator puts a wall there.
5. **Drift of the position (measured).** 5 mm per metre walked triples the wrong wall. Random error up to 2 cm costs little. See below.
6. **Damp.** Damp villas 0.72, dry 0.86. Six dry and four damp is our choice of mix, and the mean moves with it.
7. **Windows and neighbours (one villa).** False marks go from 0.002 to 0.307 in G101. With more villas this could move up to second place.
8. **The tracer gives a wall one echo and not two** (the lead is measuring it), and the other gaps in the list further down.

## The strongest argument against us, and what we can answer
"The authors tune and test on houses from one generator that they wrote. It keeps every inner wall at least 3.0 m from the street wall, 2.5 m from the back wall and 2.2 m from the side walls and from the next parallel wall. Their filters delete echoes at exactly the distances the generator leaves empty, so the filters look free. The garden wall stands at 2.0 m in every villa, and the table of known echoes was learned at that distance; move it half a metre and the method draws false walls along the whole house. The reported false share is counted above the doors, and at walking height it is 2.6 times higher. No real wall has been scanned. The result shows that a rule fits its simulator."

- One generator, gaps that match the filters: true. Being tested by the lead tonight; until then the claim must say "walls at least 2.2 to 3 m from the outer walls".
- Garden wall distance: true, measured here.
- False share above the doors: true, measured here.
- No real wall scanned: true. Only a bench test can answer it.
- "Fits its simulator": partly answered. The rule was frozen before ten new villas and gained in 10 of 10, and it does not depend on a loose tolerance.


## Places where the generated villas avoid what our filters delete
Counted over seeds 1 to 200, ground floor (sim/lab/audit4_gen.py). No radar data in this table.

| What a filter deletes | Where in the code | In 200 generated villas |
|---|---|---|
| A wall 1.82 to 2.18 m behind a stronger one, taken for its copy (corridors, bathrooms) | lines.py real_lines, plan4.py bounces | 0 of 440 wall pairs; the closest pair is 2.21 m apart |
| A line 1.75 to 2.05 m from a stronger one | tidy.py COPY | 0 of 440 |
| A wall within 2.3 m of an outer wall, unless the strict map has it | lines.py NEAR | none near the street or back wall (smallest 3.04 and 2.50 m); near the side walls 1.3 % (smallest 2.20 m) |
| A wall 2.3 to 2.95 m behind the street wall | house_plan.py FIX | 0 of 317 |
| A wall 3.6 to 3.93 or 5.7 to 5.93 m deep needs more evidence | lines.py TRIPS | present in 0.6 to 5.4 % of walls, so this cost is in our scores |
| Free-standing wall under 2.5 m, counted as furniture | tidy.py FREE | not counted; by construction every generated wall starts at another wall |
| Doorways under 0.6 m or over 1.7 m wide | open_doors.py | all doors are 0.90 to 1.60 m wide and 2.1 m high |
| Things within 0.3 m of a found wall | things.py WALLGAP | no wardrobe, fridge or washer closer than 0.15 m to a wall; in real homes they stand against it |

All villas are also 15.0 m wide, 10.5 to 12.3 m deep, with every wall square to the street and floors 3.5 m high. Our practice and test villas come from this same generator. The test shows that the rule was not fitted to single villas. It says nothing about houses of another kind.

## Where the simulator is kinder than the world
Not measured by me unless a number is given.

| Gap | Why it helps us | State |
|---|---|---|
| The tracer works out each wall's reflection at 3.2 GHz only and uses it at all 401 tones | A simulated 10 cm block wall gives one echo. A real one gives two: front face, and back face 5 to 6 dB weaker and about 0.19 m deeper (calculated by the lead) | open; the lead is testing sim/walk_slab.py, results in results/oneside/around/slab/ |
| The outer walls have no windows on the sides and back, and no neighbour's house | Windows break the long outer wall echo and let more in; neighbours add echoes | tested on one villa, see below |
| Plot walls stand exactly 2.0 m from the house on three sides, straight and parallel | All echo bands sit at fixed depths, which the background table knows | tested, see below |
| Flat, square walls with one block type for all inner walls | Every wall echoes like a mirror along 15 m, which is what line summing needs | open |
| No parked cars, plants, water tanks, air-conditioning units or gas bottles at the sides and back | Only the street side has a car and two units | open |
| Door tops are a sharp edge at 2.1 m | An antenna at 2.0 m sees an open gap; a real wave 0.1 m under the edge also hits the wall above | open, already noted for doors |
| The street scan has no position error in the error test | Real street walks have it too | the table gives a column without the street scan |
| People: a point at 1.2 m that breathes and sways, antennas perfectly still, no fan, curtain or air conditioner moving | Everything that does not move cancels exactly; anything else that moves would be called a person or a cat | open; the shoe is silent by construction, so "shoe not called a person" is no evidence |
| People stand at least 0.35 m from walls and 0.25 m from furniture | No one sits on a sofa or lies in bed in the count of 23 of 54 | open |

## Does the truth leak into a rule?
I searched the rule files for WALLS, FURNITURE, HARD_INFO, scene_objects and the wall heights, and read each use.
- The inner walls, doors and furniture are used in the scorers only. I found no leak of the inside into a rule.
- The rules take these from the villa model without any error: house width and depth, plot wall distance (2.0 m), garden wall height, distances of the street fronts, heights of the upstairs windows. All can be measured outside, but a real tape or photo has an error, and the test has none.
- The wall constant (eps 3.5) is the design value. Each villa has its own true value within 15 % of it, and the rules do not get it. This one is fair.
- floor_check.py: its limit (0.10) was set after seeing the air duct in G114, a test villa. It may not be used to lower the 0.105 false marks of the test. That needs fresh villas.
- tidy.py: its predictions file says "before the scores of G116 to G120 were opened" and is dated 05:40:33. By the file times the version 3 scores of G116 (05:38:51) and G117 (05:40:13) were already on disk. I cannot tell if anyone had read them. Its predictions failed anyway.
- Version 3 itself is clean: the hashes match, and the predictions (05:28:35) are older than the first score (05:33:28).
- G111 to G120 are now practice villas.

## Position error and noise (simulated, 8 villas, G111 to G118)
G119 and G120 were not finished, for lack of computing time. Each walk has its own smooth error (0.3 m correlation length, same size in x, y and height); the strict and the soft map of a walk get the same one, which tools/err_sides.sh cannot do, because its seed holds the tag. One error draw per case. No foot maps in any row, so the first row is not 0.803. File real4/errors.txt.

| Case | Shown | Change, mean | Worst villa | False marks | Wrong wall drawn |
|---|---|---|---|---|---|
| no error | 0.785 | | | 0.074 | 13.2 of 230 m |
| 1 cm rms | 0.750 | -0.035 | -0.30 | 0.069 | 10.8 of 212 m |
| 2 cm rms | 0.772 | -0.013 | -0.07 | 0.077 | 10.8 of 226 m |
| 3 cm rms | 0.680 | -0.105 | -0.31 | 0.051 | 12.7 of 179 m |
| 1 cm rms and 5 mm drift per metre | 0.748 | -0.037 | -0.25 | 0.100 | 38.6 of 228 m |
| 6 dB more noise | 0.785 | 0.000 | 0.00 | 0.050 | 19.3 of 221 m |

- 1 cm scoring worse than 2 cm is luck of the draw: G118 lost a wall at 1 cm and kept it at 2 cm. Differences under about 0.05 mean nothing here.
- Version 2 went from 0.705 to 0.611 at 2 cm on other villas (G41 to G43). Version 3 loses less at 2 cm, but the villas differ, so this is not a paired comparison.
- The street maps carry no error. Without any street map the pattern is the same: 0.775, 0.736, 0.759, 0.652, 0.738, 0.775.
- What to demand of the position system: under 2 cm rms, and drift well under 5 mm per metre. Drift is the worse of the two, because it adds false walls.

## The garden wall at another distance (simulated, new traces with only that wall moved)
Three practice villas at 2.5 m (G113, G117, G118), two at 3.0 m (G113, G117). The walk stays 1.8 m from the house. No foot maps. Files: real4/gap20.jsonl, gap25_*, gap30_*, back25_*, back30_* (table: sim/lab/audit4_tab.py).

| Garden wall | Rule | Villas | Shown | Wrong wall drawn |
|---|---|---|---|---|
| 2.0 m | frozen | the same 3 | 0.85 | 2.2 m |
| 2.5 m | frozen | 3 | 0.73 | 55.5 of 156.7 m |
| 2.5 m | told the distance everywhere | 3 | 0.60 | 10.2 of 89.1 m |
| 3.0 m | frozen | 2 | 0.77 | 27.5 of 109.0 m |
| 3.0 m | told the distance everywhere | 2 | 0.47 | 26.6 of 58.3 m |

What happens. The outer wall is heard again after one, two and three trips to the garden wall, at 1, 2 and 3 times the distance, and 0.17 m less. At 2.0 m the first copy falls under the 2.3 m cut and is never drawn. At 2.5 m it lands at 2.38 m and becomes a false wall 9 to 12 m long on the west side in all three villas, and also along the east side in two.

What telling it the distance does. The false walls along the sides go. But a real wall that stands as deep as the garden wall is far away cannot be told from the copy. At 2.5 m that hides the four real walls 2.46 to 2.54 m deep (G113, G117), of which three were fully seen and one half seen at 2.0 m. In return G118 gets back two walls, 3.65 m from the east and 4.03 m from the west, that the 2.0 m bands had hidden. So the blind depths move with the garden wall. They do not disappear.

What the officer has to do: measure house to garden wall on each of the three sides, to a few centimetres, and enter it. A wall at that depth, within about 0.2 m, has to be marked "cannot be seen from this side" and not "no wall".

Learning the bands from the scan itself, with no distance: take as background what all three sides of this house show at the same own depth (a copy is on all three sides, a wall is not). At 2.0 m on ten villas it scores 0.775 shown and 0.081 false marks, against 0.788 and 0.091 for the learned table. At 2.5 m, with the tape distance given to the other rules, it shows 0.61 with 29.6 of 111.4 m wrong, worse than the moved table on false wall. It would also fail when the three garden walls stand at three distances. Promising, not finished.

Changes needed for another distance g (nothing frozen was changed; all of this is in sim/lab/audit4_gapscore.py, mode shift2):
1. plan4.GAP = g.
2. lines.TRIPS = (2g - 0.40 to 2g - 0.07) and (3g - 0.30 to 3g - 0.07).
3. lines.NEAR = g + 0.2.
4. The background table: move its bands at 1.55 to 2.5, 3.6 to 4.35 and 5.6 to 6.0 m by 1, 2 and 3 times (g - 2.0).
5. In lines.real_lines, a line in front of NEAR must still count as the cause of copies, else the copy of a hidden wall at twice its depth is drawn (G113: 15 m of false wall at 5.3 m).
6. The strict maps: run surface_spray.py with BACK = g - 1.9. It is 0.1 by default, which silently assumes a garden wall 1.9 to 2.0 m away.
Points 3 and 5 were chosen after seeing G113. At 3.0 m G113 still has 26.6 m of wrong wall with all six, and I have not found out why.

## Windows in the side and back walls, and neighbours' houses (simulated, ONE villa)
Planned on six villas, cut to two by the lead, and only G101 was ready before I had to stop: the last side of G102 waited for a processor core. The scan of G102 is on the Colab machine. Version 3 frozen, no foot maps in either column, plain street scan in both.

| G101 | Shown | False marks | Wrong wall drawn |
|---|---|---|---|
| plain | 0.67 | 0.002 | 0.0 of 24.7 m |
| windows and neighbours | 0.67 | 0.307 | 17.5 of 52.1 m |

No real wall was lost, but a false wall 15 m long appears 4.26 m from the back wall, and a real wall is drawn 2.5 m past its end. The neighbour's house front stands 4.0 m behind the back wall, so an echo from it is the likely cause of the long line; I did not test that. tidy.py does not remove it.
Predictions (real4/PREDICTIONS_real.md) were for six villas. On this one villa two fail: shown did not fall, and false marks rose by 0.30 where I had said less than 0.10. The third (no long false line in at least 5 of 6 villas) cannot be judged on one villa, and this villa has one.
One villa is a warning and not a rate. After the garden wall distance this is the next thing to run on all six.

## What I could not check
Real hardware, real walls, a second generator, and any effect listed as open above. All tests here use villas that count as practice now.

## Second villa with windows and neighbours, G102 (simulated, scored by the lead 07:21)
Shown wall unchanged: 33.7 to 33.8 of 35.9 m. False marks 27 of 1711 (0.016) without, 2041 of 3478 (0.587) with windows and neighbours. Both villas tested so far get much false wall from them.

False lines longer than 1 m, simulated. G101: one, 14.2 m long, 4.19 m from the back wall, and 2.6 m of wall past a real one. G102: eight, each 11 to 15 m long; seen from the back at 4.21, 5.26, 6.91 and 7.66 m, from the west at 4.2, 6.0 and 7.8 m, from the east at 4.35 m. The neighbours stand 4.0 m away in both, and an echo from there through the garden wall is expected at 4.0 + 0.17 = 4.17 m, so the lines at 4.2 m fit that cause in both villas. 6.0 m fits neighbour plus garden wall (4.0 + 2.0). The other depths have several possible causes and are not settled.
Prediction 3 (no long false line in at least 5 of 6 villas) FAILED: two of two villas have one, so at most 4 of 6 could be clean.
