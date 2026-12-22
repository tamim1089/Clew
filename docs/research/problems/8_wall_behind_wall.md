# A wall behind another wall (22 December 2026)

Why it matters: from the plans of G501 to G510, 80 % of the inner wall metres downstairs are first in line from some side, and 98.7 % have at most one inner wall in front. Walls can reach 99 % only if a wall behind another one is found almost as well as the first.
First number (made-up walls, exact echoes, one place, no scan, from the wall agent, before the ceiling echo was in the model): the true depth beats the wrong depths 0.92 of the time for the first wall and 0.64 for the second.

## Read in full
1. R. Soubaras, US 9,322,943 B2 (2016), marine deghosting. https://patents.google.com/patent/US9322943B2
   The sea surface gives every echo a ghost with opposite sign. One picture is made along the direct path and one along the ghost path. A true reflector stands at the same depth in both; what is left of the ghost comes after it in one and before it in the other. Solving both together has one solution even where the ghost cancels some frequencies completely. Receivers at several depths make it work.
2. C.-S. Mei and M.-L. Li, arXiv 2308.14451 (2023), ultrasound. https://arxiv.org/abs/2308.14451
   Pictures made along the ghost paths are compared with the main picture, and the likeness is used as a weight. Strongest false mark 23 dB weaker (simulated, one point target).
3. H. A. Oyekan, arXiv 2608.05214 (2026), review of the Marchenko method. https://arxiv.org/abs/2608.05214 (pages 1, 12, 17, 22, 24 and 28 read)
   Removes bounces between layers from data of one side. It assumes a medium without loss and the right absolute strength, and it cannot light up what the direct wave does not reach.

## Tested by calculation: a second picture along the ground path
No prediction was written down before this calculation. The question was whether the ground echo of an inner wall is strong enough for a second picture. It is not, for vertical antennas. Echo over dry ground, dB under the wall's own echo, 3.2 GHz, antenna pattern and spreading included (calculated):
| Antenna height | wall 4 m away, vertical / horizontal | 6 m | 9 m |
|---|---|---|---|
| 0.50 m | -9 / -1 | -6 / -1 | -4 / 0 |
| 1.10 m | -34 / -3 | -15 / -2 | -9 / -1 |
| 1.65 m | -18 / -5 | -34 / -3 | -15 / -2 |
| 2.15 m | -17 / -8 | -21 / -4 | -25 / -2 |
| 3.05 m | -18 / -13 | -17 / -7 | -22 / -4 |
Vertical waves are hardly reflected by the ground at 14 to 15 degrees (Brewster's angle). At 0.50 m the ghost is strong but only 1 to 3 cm behind the wall, too close for a second line.
What follows: the second picture is dropped. Vertical antennas are the right choice for walls, because their ground ghosts are weaker. The Marchenko method is not tried now: block walls lose too much for its assumption.

## Open, with the wall agent
Fit both walls in one solution; add up over 1 and 2 m of wall; use all antenna rows together; take the best side for each wall; find which echo hides the second wall most.

## Method 5 (family fit) stopped, 2026-12-22 12:50, simulated

| Test | Needed | Got |
|---|---|---|
| second walls in made-up houses, 5 mm errors, at most 5 false metres per 100 m | 0.40 found | 0.00 found (6 houses) |
| G502 with the known plan, east, 2 m rows: outer shell and walls explain | 10 dB | 4.2 dB; 10.6 dB without the stretch beside the outside door |
| the same: true walls add | 3 dB | 0.5 dB; 0.7 dB without that stretch |
| the same: better than the best of 12 wrong plans by | 2 dB | worse than it (0.7 against 1.1 dB) |

The strong unknown echo on that side is the ground echo of the outside door (6.34 to 7.25 m along the wall). Its depth follows the ground line in five of six antenna pairs. Only between 1.5 and 2.5 m deep do the true walls add more (4.0 dB) than the best wrong plan (2.4 dB).

Next: method 6. One unit sends and the other receives on the opposite side of the house. The direct path arrives first, before all copies. The first test is a top view of G502 in the full-field solver, and it asks whether 0, 1, 2 or 3 walls in the way can be told apart.

### Best case for method 6 (`sim/lab/cross_ceiling.py`, calculated with straight lines, 2026-12-22 12:54)

| Data | G502 shown | G502 wrong | G501 shown | G501 wrong |
|---|---|---|---|---|
| exact losses | 0.80 | 0.01 | 0.81 | 0.01 |
| blurred, 3.5 dB noise per line | 0.37 | 0.00 | 0.48 | 0.02 |
| the same with furniture | 0.34 | 0.12 | 0.48 | 0.08 |
| same noise, house without inner walls | nothing drawn | | nothing drawn | |

Shown = share of the inner walls' metres. Wrong = share of the drawn metres. My prediction (0.70 shown, 0.15 wrong with noise) missed on both. These are upper limits for this solver: the noise is independent from line to line and all walls cost the same, which no real house does.

### Method 6 stopped as carrier, tried as judge (2026-12-22 13:17)

- **Single line, full field of G502** (walls agent, `results/oneside/around/v10/step1_G502_shut.txt`): 1, 2 and 3 walls cost 9.4, 18.6 and 24.1 dB with spreads of 6.3, 4.3 and 6.5 dB. One wall cannot be told from two on one line. Failed.
- **Many lines with that error** (`cross_ceiling.py`, COR=1, calculated, with furniture): G502 0.31 shown and 0.21 wrong, 0.28 and 0.35 with a second error seed; G501 0.43 and 0.07. Over my limits of 0.30 and 0.20 on G502. Stopped as carrier.
- **As judge** (`cross_judge.py`, calculated): echoes propose walls, the lines through the house decide. On G502 0.61 of the true pieces stay and 0.01 of the false ones, with the threshold set on G501. Passes the limit (0.60 and 0.10) by 0.01. About 12 different true pieces, so 0.61 is uncertain by about 0.15.
- **Next:** the same judge on the full-field levels of G502.

## Ceiling of the wall echoes (2026-12-22 13:18, `sim/lab/wall_ceiling.py`, simulated)

Share of inner wall metres with an echo of their own from one side, 2.0/2.3 m row, garden wall and neighbour echoes subtracted, plain outer wall, G501, G502 and G504 (107.9 m; G502 run again by the lead with the same numbers):

| | no noise | noise 70 dB under the outer wall | noise 55 dB under it |
|---|---|---|---|
| all | 0.52 | 0.36 | 0.19 |
| first wall in line | 0.63 | 0.63 | 0.34 |
| second | 0.49 | 0.04 | 0.00 |
| further back | 0.20 | 0.02 | 0.00 |
| depths without a wall | 0.03 | 0.02 | 0.01 |

- 3 % per depth means about two false metres for each true one without noise (117 to 56 m), because each place has 40 to 50 depths.
- Behind windows only 10.4 of 33.0 m could be compared, and none had an own echo.
- This is the ceiling for rules that look at this level in one side and one row. Joining sides, rows and band parts is being tested, judged at 0.3 % false per depth.
- LibreVNA noise, calculated: 56 dB (smallest data sheet value) to 76 dB (typical) under the outer wall at 0.4 s for each place and antenna pair, 10 dB lower at 4 s.

Judge (method 6) with fewer sender places (`cross_senders.py`, calculated): true pieces kept 0.43, 0.62, 0.49, 0.58, 0.51 with 9, 18, 27, 36, 54 places. The 0.61 above is therefore the upper end of 0.5 to 0.6.

## What holds the walls back, and the first gain (2026-12-22 13:28, simulated, plain outer wall, 2.0/2.3 m row, west, east and back)

**Dropped, no gain:**
- Joining looks (`wall_join.py`, G501, at 0.3 % false per depth): 4 m of walk 0.04, mean of the bands 0.04, height pairs 0.02, against 0.16 today. West and east summed 0.10 against 0.07 for the better of the two.
- Lower frequencies (`wall_ceiling_band.py`, G501, G502, G504): 1.6 to 2.4 GHz alone shows 0.45 of the walls at 3 % false, the whole band 0.50, 4.0 to 4.8 GHz 0.32. At 0.3 % every part shows 0.07 to 0.11, the whole band 0.11.
- Taking off the usual level of each spot (`wall_streaks.py`): at 1 % false G502 goes from 0.21 to 0.32, G501 stays at 0.31. I had predicted a gain on both.
- Sender and receiver far apart along one side (calculated, not scanned): the wall 5.85 m deep and the neighbour copy at 5.85 m differ by 0.1 cm at 2 m spacing, 2.1 cm at 8 m and 4.1 cm at 12 m. The resolution is 4.7 cm.

**Found:** inner walls are as strong as the slab formulas say (`wall_missing.py`). First walls: -0.2 dB on G501 and +1.0 dB on G502 against the formula, weighted by metres. One wall in front: -2.8 and +4.0 dB. Many of the strongest false places are 7 to 12 dB too strong for a wall at their depth.

**First gain:** accept only echoes within 6 dB of the expected strength (`wall_strength.py`, 6 dB chosen on G501, noise floor -70 dB). All walls, first walls in brackets:

| | 0.3 % false, before | after | 1 % false, before | after |
|---|---|---|---|---|
| G501 | 0.20 (0.47) | 0.35 (0.83) | 0.31 (0.75) | 0.35 (0.83) |
| G502 | 0.18 (0.21) | 0.20 (0.23) | 0.21 (0.24) | 0.31 (0.35) |

At 0.3 %: G501 13.0 of 37.6 m true and at most 2.5 m false, G502 4.8 of 23.5 m true and 3.0 m false. My prediction was 0.30 and 0.25 at 0.3 %, so G502 missed it. Walls behind walls stay at 0.00 at this noise level.

Weak points: the plan supplies the outer wall's loss and the walls in front. An error of 3 dB in the loss costs little (0.26 to 0.35 on G501), 6 dB breaks it.

**What covers the rest on G502:** the neighbour's copy at 5.85 m lies on the wall at 5.9 m (5.8 m of wall, seen from the back), and the wall 1.6 m deep (4.1 m, seen from the east) lies in the tail of the outer wall. The front side is not in these counts. (Corrected 13:43: front scans of G502, G503 and G504 were home, saved as `boom` and `pole`; I had searched for `front`.)

### The outer wall's loss without the plan (2026-12-22 13:36)

The strength test needs the loss within 3 dB. Simulated:
- **From the echoes of the scan** (`wall_loss.py`, upper-floor agent): 4 to 16 dB wrong with every way tried. One fixed value for all villas: 7.0 dB wrong on G501, 1.0 dB on G502; over 40 other generated villas the true value runs from -47.0 to -25.9 dB. Stopped.
- **Round the house corner** (`corner_loss.py`, full field of G502, 1 to 2 GHz): the sender stands on one side, the receiver on the next side, and the line crosses the outer wall twice. With 0.5 to 1 m between this wave and the one that bends round the outside corner, the loss is 3.8 dB too high (46 lines, spread 3.7 dB). That misses my limit of 3 dB. The reading rule and one fixed correction were written down at 13:35, before I saw any run of G501. G501 decides.

More signal with the true loss (6 dB test, 1 % false): from noise -70 to -90 dB all walls go from 0.35 to 0.51 on G501 and stay at 0.31 on G502. At 0.3 % false: 0.35 to 0.27 and 0.20 to 0.29. So clutter is the limit on G502.

### Front side and whole walls (2026-12-22 13:44, simulated, loss known)

- **Front of G502** (`wall_front.txt`): the wall that the neighbour's copy hides from the back shows on 0.97 of its 3.0 m behind plain outer wall. Its level is 0.2 dB from the formula and the usual level is 23 dB under it. No house stands on that side. Another 6.1 of the 10.8 m of outer wall there are windows and give no answer.
- **Whole walls** (`wall_pieces.py`, upper-floor agent, settings from G501, floor -70 dB, west, east and back): G501 0.23 shown and 0.00 wrong, G502 0.22 shown and 0.67 wrong. Limits were 0.30 and 0.35: stopped. False echoes on G502 also form straight pieces of 2 to 3.6 m.
- **With the front added** (`wall_pieces_front.py`): G502 0.31 shown and 0.67 wrong. I had predicted 0.45 and 0.40. The wall at 5.55 m is still missing, because windows cut the front into pieces shorter than 2 m. G504 was not run.
- **Middle value over 1.5 m in place of the sum over 2 m**: no gain (G501 0.32, G502 0.21 at 0.3 %).
- **Joint of an inner wall with the outer wall, seen end on** (`joint_image.py`, full field of G502): the pictures with and without inner walls are the same. Dropped.

What the false pieces are, on G502 at -70 dB: known copies of the garden wall and the neighbour (y 2.20, y 2.55, x 7.85, x 3.45), one bright spot at 5.5 m on the west side (y 2.55 and y 4.15), and three without an explanation (y 13.50, y 9.80, x 2.70). Whether the bright spot is real or a fault of the ray tracer is being checked in the full field.

Reading: from a side without a neighbour's house a first wall is easy. The copies of the garden wall and the neighbour are the main problem, so the next step is to remove them better, not another rule on top.

**How well the copies are removed today** (G502, middle over plain outer wall, 13:44): raw -34 to -37 dB, after removal -44 to -47 dB, a first inner wall at the same depth -43 to -48 dB. At the worst tenth of the places -32 to -36 dB is left. The walls agent now looks for 10 dB more.

### What the rest of the copies is, and three ways to remove it (13:52)

- **Cause** (simulated; walls agent and upper-floor agent found it separately, `copy_rest_G502.txt`, `neighbour_windows.py`): coated windows in the neighbour's wall and the ends of the neighbour's house. The plain wall is removed to about -51 dB. In front of a window -29 to -32 dB is left. Next to the end of the neighbour's house the removal adds a copy that was not there. About 6.2 of the 15.0 false metres on G502 stand in front of such windows.
- **A copy that was missing from the list**: neighbour, garden wall, neighbour, at 2d - g - 2a (d neighbour, g garden wall, a own distance). On the west of G502 it fits the bright spot at 4.32 m. Likely, not proven.
- **Today's removal also eats walls**: 17 to 19 dB off a wall that runs along the whole side at a copy's depth.
- **Way 1c** (walls agent): describe the neighbour's face as wall, window or nothing, and fit both copies together.
- **Way 2** (upper-floor agent): the person turns round and scans the neighbour's wall; the copies are then calculated from that scan and the own outer wall's echo. First on 4 m of G502 west.
- **Way 3, in reserve** (`screen_behind.py`, calculated, one place, flat walls): a panel of 1.2 x 1.2 m right behind the antennas lowers the copy at N by 5 / 9 / 14 / 19 dB (G502 back, 1.6 to 2.4 / 3.2 / 4.0 / 4.8 GHz), more on the west and east. 0.8 x 0.8 m gives 4 to 12 dB. A panel makes a new copy at the standing distance: -12 to -14 dB if it is metal, -32 to -34 dB if it is foam that sends back 1 %. So only absorbing foam helps, and it is a large thing to carry at 2 to 3 m height. My earlier note said 3 dB for 1 x 1 m behind the walker.

**Outer wall loss read round the corner, all 18 sender places** (13:52, full field, G502, doors shut): -5.7 dB, and between the four corners from -3.4 to -20.5 dB. With 9 places in the house without inner walls it had been -3.6 dB. Inner walls that nobody knows about are part of it (49 of 129 lines cross one). G501 decides as planned, but I do not expect it to pass.

**The radar's own echo is missing in all scans** (13:52, calculated): the antenna plate throws the outer wall's echo back at the wall. That makes a copy at a depth equal to the standing distance. For a flat metal plate of 15 cm it is -30 to -37 dB, for 30 cm -18 to -25 dB, against -43 to -51 dB for a first inner wall. A matched patch antenna sends back less. The reality agent checks the number and looks for a measured one.

**The radar's own echo, checked** (reality agent, `own_body.py`, calculated on the simulated profiles of G501 and G502): a second method agrees within 1 dB. For the assumed 45 x 40 cm panel as a full metal plate the copy is 10 to 17 dB under the outer wall. The scans now have 26 to 37 dB there. Taking off the mean along the walk removes only 2.5 to 3.7 dB. True walls within 0.2 m of that depth: 22.7 m over three sides, both floors. No measured value for a matched patch antenna was found; one simulated value at 4.3 GHz is 18 dB below the metal plate. Next: tilt the panel, then calculate and subtract the copy.

**Way 1c failed on G502** (walls agent, 13:57, simulated, settings from the upper rows of G501, middle of both copies and three sides): the middle went from -46.2 to -48.1 dB and the 90 % level from -34.2 to -35.2 dB. Under 5 dB better, so stopped. With the neighbour's windows and house ends known by eye or camera: -48.6 and -41.5 dB, edges may be 10 cm off. That meets the 90 % limit (-40) but not the middle (-56) or the loss of a true wall (3.6 dB for a 3 m wall, 6.9 dB for one along the whole side, limit 2 dB). Way 2, the turned scan, is now the main way.

**Two fixes for the radar's own echo** (reality agent, 14:00, calculated on simulated profiles, best case because the copy is built and fitted from the same echo): tilting the panel up by 10 degrees lowers the copy by 12 to 15 dB and costs 0.6 dB of signal both ways (limit was 15 dB: missed on six of seven sides). Fitting it with one number per height pair and band part over the whole walk takes 16 to 24 dB more than the walk mean (passed). Both together leave it 2 to 11 dB under what the scans have at that depth now. Three of seven sides miss the 5 dB limit, so the gap is not closed. Every score gets a second row with this echo in it. A last test uses one filter for all four sides.

**One filter for all four sides: passed** (reality agent, `own_body_four.py`, calculated on simulated profiles, best case): with 10 degrees tilt, 5 mm sway and receiver noise at -70 dB, the radar's own echo ends 7 to 19 dB under what the scans have at that depth now, on all seven sides (limit 5 dB). A wall along the whole side loses 0.1 dB. Form chosen on G501, G502 run once. Still left out: tilt sway, plate edges, open frame. The echo stays in every score as a second row, and untreated as a third.

### First wall score (2026-12-22 14:09, simulated, frozen rule, run once)

G502 to G505, ground floor, each villa left out in turn, version fixed beforehand (cleaned, no band inputs, pass 2, aim 0.05): **0.138 of 208.3 m shown, 0.072 of 31.2 drawn metres wrong.** Goal 0.99 and 0.01. Predicted 0.20 and 0.35. Two of the four villas got nothing drawn. Counted again with separate code (`recount_v8.py`): 0.137 and 0.071 with doorways as wall, 0.142 and 0.112 with doorways left out. Picture: `results/figures/progress/walls_first_score_2026-12-22.png`.
Other versions ran beside it and showed 0.23 to 0.28 with 0.005 to 0.050 wrong. They were not the main version, so they do not count until new villas confirm them.
Left out: the radar's own echo, damp walls, clutter, errors in the distances. The edge error of the simulator is in the scans.

**Sending on one side and receiving on another (method 6): closed.** As a judge with 18 sender places it kept 0.15 of the true wall pieces on G502 (limit 0.50).

### The same score with the radar's own echo (2026-12-22, about 14:15, simulated scans, own echo calculated)

Shown / wrong share of the drawn metres, G502 to G505, pass 2, aim 0.05, doorways count as wall. Recounted with `recount_v8.py`, same numbers within 0.001.

| Profiles | cleaned (main) | as scanned |
|---|---|---|
| plain scan | 0.138 / 0.072 | 0.232 / 0.050 |
| 10 degrees tilt and one filter | 0.138 / 0.268 | 0.280 / 0.087 |
| nothing done about the echo | 0.145 / 0.276 | 0.305 / 0.035 |

Almost all extra wrong metres of the cleaned version are one wall in G505, 8.5 to 9.5 m long, 7.65 m from the front. The own echo does not touch the profile at that depth (`own_echo_false.py`), so the wall comes from the rule having learned something else on slightly changed data. As scanned, the echo even seems to help. Both show that a rule learned on three villas jumps by more than the effects we compare. These runs do not show that the own echo is harmless.
Next: the most this kind of rule can reach when it learns on the answer, the learning curve over 1, 2 and 3 villas, and the scatter over redrawn walls.

### Second walk turned to the neighbour: failed (2026-12-22 14:18, simulated, G502 west)

Script frozen before the scan came home. Without a fitted number the rest at N-a is 3.7 dB lower than after today's removal, at N 2.1 dB higher. Limit 10 dB, stop under 5 dB: stopped. Six fitted numbers give 13.8 and 5.5 dB, but take 8 to 16 dB off a made-up wall (limit 2). A position error of 2 mm already uses up the gain without a fit. Likely cause of the misfit: the garden wall's top at 1.96 m, 4 cm under the lower antennas, is not in the model. Not proven.

### Do false echoes hide the true walls? (2026-12-22 14:19, calculated, `second_distance.py`, G501 to G505, 263 m)

| | now | with a second walk 0.6 m nearer |
|---|---|---|
| free of every known false-echo depth (0.2 m) from at least one side | 1.00 | 1.00 |
| and first in line from that side | 0.70 | 0.75 |

So removing copies can lower the number of wrong walls, but it cannot be what brings the missing walls. A second walking distance gains 5 points at best and is not tested further for now.
Next: count what the false echoes are made of, with the simulator's own path list (45 spots chosen by a fixed rule in G501, G502, G504).

### Does the rule hear the walls or guess them? (opened 2026-12-22 14:26)

- Learned on the answer itself, the rule reaches 1.00 shown. With all walls moved 1.5 to 4 m to wrong depths it also reaches 1.00 (walls agent, control). It can learn four villas by heart, so that ceiling says nothing.
- Own depth is one of its inputs. G503 and G505 both have walls at 4.99 m and about 6.5 m, and those are the ones it drew. In G502, whose walls stand elsewhere, it drew nothing (`plan_habit.py`). This fits a habit of the house generator. Not proven: some agree by chance.
- Until the test without radar, with moved echoes and without depth is done, the 0.138 is NOT to be quoted as a radar result.
- Edge table against first walls, peak against peak (reality agent, 14:27, simulated, five places each): G501 back is over my limit of 10 dB (7.2 dB under a first wall, same depth over 1 m). It sits on the garden wall's known copy and changes it by 0.2 to 0.3 dB. I decided after the result not to repeat that side; G501 is in no score. The edge error stays a named limit.
- Every number gets a second one beside it from now on: what a guess without radar reaches, learned on 100 plans that are never scanned (G600 to G699) and scored on 100 others.

**Answer (walls agent, about 14:31, simulated, G502 to G505 left out in turn, pass 2, aim 0.05): the rule hears the walls.** My suspicion of a plan habit was wrong. Shown / wrong:

| | cleaned | as scanned |
|---|---|---|
| full rule | 0.138 / 0.072 | 0.232 / 0.050 |
| no radar, only depth and copy distances | 0 / nothing drawn | 0 / nothing drawn |
| echoes moved 1.5 to 4 m, against the true walls | 0.000 / 1.000 | 0.000 / 0.997 |
| echoes moved, against the walls moved the same way | 0.080 / 0.000 | 0.154 / 0.179 |
| depth and copy distances left out | 0.185 / 0.089 | 0.357 / 0.181 |

Without radar and with every looser limit the best is 0.038 shown with 0.79 wrong. Moved echoes give fewer walls than true ones, so the rule also leans on depth, but cannot draw a wall from it. The line above that 0.138 is not to be quoted is lifted. Still open: habits of the simulator itself (walls all built alike), and the guess baseline over 200 plans.

### How stable is the rule, and its fairer ceiling (walls agent, 2026-12-22 14:34 to 14:40, simulated, cleaned, G502 to G505)

- **Redrawn walls** (the rule learns again on the same three villas with their walls drawn anew, with repeats): 0.142 shown / 0.00 wrong, 0.020 / 0.84, 0.050 / 0.69. The score 0.138 / 0.072 therefore has a very wide error bar. Redrawing leaves out about a third of the walls each time, so this is somewhat harsher than three new villas.
- **Fairer ceiling** (learns on the other three and on the rest of the same villa, never on the 1 m strip being scored, no depth inputs): 0.216 / 0.027 at aim 5 %. Over all limits: 0.64 / 0.42, 0.40 / 0.25, 0.29 / 0.05. With all walls moved: 0.
- **The same ceiling as scanned**, nothing taken out: 0.222 / 0.005 at aim 5 % and at aim 1 %, moved walls 0. Both ceilings are under the 0.5 fixed beforehand, so more villas alone do not save this rule with these scans. New data has to come in.
- **Scatter, all five draws, aim 5 % (recomputed from the raw tables 14:55).** Cleaned: shown 0.100 on average (0.018 to 0.271), wrong 0.479 (0.00 to 0.84). As scanned: shown 0.119 (0.00 to 0.211), wrong 0.458 (0.00 to 1.00). In 8 of 10 draws more than 0.20 of the drawn metres are wrong. **The 0.072 wrong of the first score was luck. Quote 0.138 / 0.072 only together with this range.** The differences between cleaned, as scanned, own echo and depth inputs cannot be told apart from scatter.
- **Small rule without the foot row: failed.** Nothing drawn in either version; five draws show 0.029 cleaned and 0.010 as scanned on average. At its lowest limit 0.32 / 0.49 and 0.35 / 0.44.
- Two learned rules have now failed (old one unstable, small one draws nothing), so the method changes: one measured quantity, one limit, no learning. The echo count of the foot row section sets its zero level with the known walls left out, so it is a ceiling. The new rule has to find that level blind.
- Second look (seed 43) at G503 back: no verdict, 12 missed places, at least 20 were needed.

### Foot row, under the window sills (lead, 14:43 to 14:46, simulated, G502, details in `sim/lab/wall_foot.txt`)

Share of wall metres with an echo of their own, each side counted, noise -70 dB:

| false per depth | 2.0/2.3 m row | with the row at 0.35/0.65 m |
|---|---|---|
| 3 % | 0.42 | 0.62 |
| 1 % | 0.31 | 0.50 |
| 0.3 % | 0.31 | 0.40 |

Only when the foot row is left out within 0.3 m of the outdoor AC units and 1.2 m of the house corners. Both were chosen after looking at G502, so this is no test yet. Frozen for G503. The row at 2.9/3.2 m adds nothing.

The rule for it is written and frozen without any run (`sim/lab/lines4_small_foot.py`, checksum in `results/oneside/around/v8/small_foot_FROZEN.sha256`). It starts only if the frozen echo count passes on G503. The old rule measures every echo against the outer wall's echo at the same place, which is 7 to 11 dB louder in front of a coated window, so a wall behind a window looks weaker than it is. The new rule gets that loudness as an input.

### 14:55 to 15:03 on 2026-12-22: three ways closed, one new one (simulated)

- **Foot row: failed on G503.** Frozen echo count, 1 % false: 0.24 without, 0.23 with the foot row (needed +0.08). The gain on G502 (0.31 to 0.50) came from choosing on G502. Dropped for walls.
- **My echo count flattered itself.** Its zero level at each depth came from places without a wall, so a false echo along the whole side counted as nothing. With a level found blind the walls agent gets 0.32 instead of 0.74 at 3 % false and 0.13 instead of 0.65 at 1 % (G502). Do not quote the 0.74 and 0.52 ceilings without this.
- **Heard below AND above the garden wall** (`sim/lab/both_rows.py`, picture `results/figures/progress/level_edges_G502.png`): closed. Garden wall copies do weaken over its top and neighbour copies under it, but over 0.80 of the drawn metres stay wrong at every limit.
- **What the false spots are** (`upper_fake_trace1.log`, 17 spots, G501 only, ground floor, top five path groups each): all listed groups hold only parts visible from outside. Strongest: window > garden wall > window; window > ground > garden wall > window; ground > outer wall.
- **New method, started 15:03:** trace the visible shell without anything inside and use it as the zero level. Judge fixed beforehand on G502: 0.30 shown at 0.50 wrong, 0.15 at 0.20 wrong, two thirds of it kept with an officer's measuring errors.
- **All wall scores so far use `profile`, where inner walls are even 10 cm slabs.** The hollow-block version of the same scans was never scored. (Correction 15:12: first written here as "harsher", that was wrong, see below.) Real inner walls are probably mostly 20 cm block: first wall +0.3 dB, second wall about 5.5 dB weaker (calculated, `sim/lab/wall_thick.py`).
- **False spots, 20 places of G501 traced (upper-floor agent, report 15:0x):** first list, the strongest, 10 of 10 garden wall copies (2.23 m east, 3.04 m back), 9 of 10 at a coated window. Second list, known copy depths left out: 4 garden wall by the ground, 4 ground with own wall, window edge or AC unit, 2 garden wall at the side or street gate. All 20 from outside. Two depths were missing from `second_distance.py`: sqrt((a+g)^2 + h^2) - a and sqrt(a^2 + h^2) - a, so the 0.70 there is too high. Both lists hold only strong echoes. What covers a weak wall after the outside is accounted for is still open; a third list follows from the shell scan.

**Correction, 15:12: today's wall scores are not clearly too kind.** Compared on the real scan files of G502 (simulated, 2.0/2.3 and 2.9/3.2 m rows, middle along each wall, dB under the outer wall): with hollow blocks 6 of 8 inner walls come back 4 to 10 dB LOUDER than with even slabs, 2 about the same (west 10, 9, 9; east 4; back 1; front 7, 8, 0). Four more lie on known copy depths and are left out (east 2.13 and 4.14 m, back 3.6 and 5.9 m); the first one in the west is 0.12 m from a copy. One villa. Reason: the even outer slab with its drawn damp loses 35.9 dB in and out, dry hollow block 26.1 dB (calculated, `sim/lab/wall_outer.py`). Against that stand real walls: 20 cm inner block makes the second wall about 5.5 dB weaker, a 250 mm thermal outer block everything behind it 2 to 6.5 dB weaker (calculated). In sum about level, with a wide range. Hollow walls appear 0 to 9 cm deeper than slab walls, inside the 0.20 m tolerance of the shell score.
- **Large real plans (15:1x, plans only):** three large villas of one developer have 0.21 m of inner wall per m2, the H generator 0.35. First in line 0.68 with the outline straightened, 0.51 when stepped outer walls count as standing in front; the generator's 0.57 lies between. Not tuned (`sim/lab/big_plans.py`).
- **All six large real plans (15:3x, plans only):** first in line 0.68 if the officer walks into every notch, 0.47 along the straight outer line; at most one wall in front 0.93 and 0.85. Generator: 0.57 with rooms of fixed size, 0.73 with rooms that grow with the house. No setting chosen. Stepped houses wait until walls work in rectangles.

### Reading and ideas for the case that the shell test fails (reality agent, 15:23)

**Window edges, the lead's question: killed as a filter** (`sim/lab/edge_count.py`, simulated scans at home, 2.0/2.3 m row, places over 1 m from the corners, true level of the outer wall used, runs of at least 0.5 m; prediction logged before: at most 0.3 beyond chance). Share of false metres on a run that ends within 0.4 m of a ground-floor opening, against the same openings moved at random: G502 0.45 / 0.22, 0.34 / 0.21, 0.33 / 0.21 at -45, -50, -55 dB; G503 0.17 / 0.12, 0.18 / 0.11, 0.18 / 0.11. About half of the false metres of G502 (0.44 to 0.50) and 0.81 to 0.88 of G503 lie on runs over 0.6 of the side. Three sides of G503 have no opening on the ground floor and still have 57 to 94 m of false lines.
What is left of it: in front of an opening the loud false depths are 9 to 21 dB louder than 0.4 to 1.4 m beside it (middle per side). True walls gain too, very unevenly: -11 to +20 dB, middle +3 dB, nine walls, G502.
Length does not help either: 0.40 of the true wall metres of G501 to G510 (plans) stand in walls over 0.6 of the side.

**Read in full**
1. Setlur and others, IEEE JSTSP 8(1), 2014, https://devroye.lab.uic.edu/wp-content/uploads/sites/570/2019/10/Setlur_Negishi_2014.pdf . Simulated, 1.8 GHz. Folds echoes over known walls back to the target. Walls wrong by 0.5 m (3 wavelengths): the folded echoes no longer meet and there is no significant gain. No dB value given.
2. Blacquiere and Sertlek, Geophysics 84(2), 2019, https://doi.org/10.1190/geo2018-0294.1 (author copy at TU Delft). Simulated, below 100 Hz. Takes the sea surface as flat although it is rough: what is left of the error is 23.5 dB down at 3.5 m waves and 10.0 dB at 10 m waves. A better reflection strength helps by 0.2 and 0.7 dB only. It is the surface echo next to source and receiver, not the later multiples.
3. Kim and Tsogka, arXiv 2303.13393, 2023, https://arxiv.org/abs/2303.13393 . Simulated, 3.1 to 5.1 GHz, surface unknown, 2 mm rms rough. Takes the 5 strongest patterns of the scan away; a target about 100 times weaker in amplitude is found at 3 dB over the noise and lost at 7 dB under it. No dB value for the removal. Works because a point target changes along the walk; a wall parallel to the walk does not.
Not read: the thesis of Leigsnering (TU Darmstadt, tuprints 5245), closest to our case; the site refuses automatic readers.

**Own calculation:** subtracting an echo with its phase, depth wrong by 1 mm, leaves -23.5 / -18.6 / -15.5 dB at 1.6 / 2.8 / 4.0 GHz; 5 mm leaves -9.5 / -4.8 / -1.8 dB; 10 mm leaves nothing gained at 2.8 GHz. With 3 cm errors only levels can be compared, not waves.

**Ten ideas, none run**
1. Epidemiology, dose and response: how much does a line gain per dB that the outer wall itself gets louder along the walk? A copy bounces off the outer wall twice, the wall's own echo once: about +2 dB per dB. A true wall is behind it: 0 or falling.
2. Epidemiology, matched pairs: compare neighbouring places on both sides of a window edge, everything else equal.
3. Radio astronomy, switched receiver: walk twice, with and without an absorbing foam panel behind the antennas; only copies over the garden wall change.
4. Radio astronomy, reddening by dust: what passed the outer wall twice has lost its high tones.
5. Law, two witnesses: a true wall is heard from the opposite side at the matching depth; the two garden walls stand at different distances.
6. Law, alibi: a line that goes on past the house corner cannot be inside.
7. Protein search, decoys: run the detector at depths where no wall can stand and read the false rate from there.
8. Protein search, two parts to one molecule: a wall must show in both halves of the frequency band with the same shape along the walk.
9. Crosswords: an inner wall ends on a crossing wall that is heard from another side.
10. Medicine, contrast agent: change one outside thing on purpose (open the gate, hang foil on a window) and keep what stays.

**Picked: 1, 3, 5.** 1 needs no positions, so measuring errors do not hurt it. 3 weakens the copy before it is recorded. 5 uses geometry that a copy can only match by chance. Left out: 4 was tested today and fails with a damp outer wall and real block ripple; 9 has too many false ends at 7 to 1; 6 needs a walk past the corner; 7 is the blind level again; 2 is a weaker form of 1.

**Tests, fixed before any run. G502 first, G503 only if it passes; nothing chosen on G503.**
- **1, loudness slope.** Every line piece of 1.5 m where the outer wall's own echo changes by at least 6 dB: slope of the line's level against it. Keep slopes under 1. Prediction: 0.60 of true pieces kept, 0.30 of false; only about 0.3 of the metres on G502 have enough change, on G503 less. Stop: under 0.60 true kept, over 0.20 false kept, or under 0.25 of the metres judged.
- **3, foam panel, best case.** Lower the scans at the garden wall copy depths (all formulas of second_distance.py plus the two of 15:0x) by the calculated 5 / 9 / 14 dB per band part, except within 0.3 m of a true wall, and count again with the blind level. Prediction: wrong share from over 0.80 to about 0.65 at 0.30 shown. Stop: over 0.50 wrong at 0.30 shown, because this is already the best case. A pass still needs a new trace with the panel in the scene.
- **5, two witnesses.** For each line from one side: is there a peak within 0.20 m of the matching depth from the opposite side, against the same test with the opposite side moved by 0.5 to 2 m? Prediction: true 0.45, false 0.25, moved 0.20. Stop: true under 0.50 or true minus false under 0.30.
Order: 1, 5, 3.

**Shielded antenna held close to the house wall (corrected 15:31; calculated, one crossing of a 1.2 m panel right behind the antennas, garden wall at 2.2 m).** My first figures (12 / 14 / 15 dB at 0.2 m, 11 / 13 / 14 dB at 1.95 m) were wrong: I let the path end at the panel instead of at the antenna, and used the small-angle formula where it does not hold. With full spherical waves and an antenna that sends equally in all directions I get 10 / 12 / 13 dB at 0.2 m and 4 / 7 / 8 dB at 1.95 m. The reality agent first got 23 / 19 / 18 and 6 / 9 / 12 dB because the panel in that sum sat 3 and 5 cm off centre; centred and without its slant factor it gives the same numbers as mine. A few cm change the result by up to 14 dB. Both agree that close to the house wall is clearly better, so "gains about 1 dB" is withdrawn. It changes no decision: with ALL listed copies over garden walls and neighbours removed, 0.78 of the drawn metres are still wrong at 0.30 shown (G502, best case).

### The three tests, run once (15:29, reality agent, simulated, even slabs, 2.0/2.3 m rows, `sim/lab/three_tests.py`)

| Test, G502 | Predicted | Got | Mark | |
|---|---|---|---|---|
| Foam panel, wrong share at 0.30 shown (best case: lines within 0.30 m of a true wall left alone) | 0.65 | 0.84 (0.88 as scanned) | 0.50 | missed |
| a) all listed garden wall and neighbour copies gone (same exception) | 0.60 | 0.78 | 0.50 | closed |
| b) listed ground copies gone too (same exception) | 0.50 | 0.73 | | |
| Loudness slope, true / false kept, share of metres judged | 0.60 / 0.30 / 0.3 | 0.50 / 0.37 / 0.32 | 0.60 / 0.20 / 0.25 | missed, only 6 m of true wall judged |
| Two witnesses, true / false confirmed | 0.45 / 0.25 | 0.57 / 0.07 | true 0.50, gap 0.30 | passed |
| Two witnesses, G503, frozen, once | 0.45 / 0.10 | 0.17 / 0.03 | the same | **failed** |

Two witnesses in metres: G502 8.5 of 27.6 m of wall confirmed (0.31), wrong share of the kept places 0.43; G503 2.4 of 48.8 m (0.05), wrong share 0.47. On G503 no wall between west and east was confirmed.
Rows a) and b) remove only copies whose depth is on the list; paths of higher order are not on it. After b) the wrong metres at the best limit are 49 m unnamed, 22 m furniture (true things, not walls) and 3 m copies of inner walls.

**How far everything else must fall** (`need_db.py`, G502, uses the truth on purpose, a target and no result): 30 dB for 0.48 wrong at 0.30 shown; 40 dB for 0.00 wrong at 0.30 and 0.16 at 0.60 shown. 0.90 shown is not reached at any level with these rows one side at a time.

**Panel of 1.2 x 1.2 m, one crossing** (calculated, scalar, black panel, without the small-angle shortcut of screen_behind.py, 1.6 to 2.4 / 3.2 / 4.0 GHz): garden wall at 2.2 m: 23 / 19 / 18 dB at 0.2 m from the house wall, 10 / 13 / 20 at 1.0 m, 6 / 9 / 12 at 1.95 m. Neighbour, G502 back: 1 / 3 / 4 at 3.29 m, 23 / 21 / 18 at 0.2 m; east: 4 / 7 / 10 at 1.83 m, 23 / 20 / 18 at 0.2 m.

**What would have to be recorded differently.** On these scans there are 5 to 6 false metres for each true one. For 1 % wrong, a second, independent measurement may let through at most 0.002 false for each true metre it keeps (0.01 / 0.99 / 5 to 6). Two witnesses reach 0.12 on G502 and 0.18 on G503. The lines through the house as judge reached 0.016 in calculation (0.01 / 0.61, G502). Both together would give about 0.002 at about 0.35 shown, if their errors were independent, and G503 shows the first factor does not hold. Options and the number each must reach: (1) shielding, antenna near the house wall: 30 to 40 dB on everything outside, the ground included; a panel gives about 20 dB per crossing at 0.2 m and nothing on the ground or on furniture. (2) Difference of two walks with one outside thing changed: the antenna must come back to the same place within about 0.3 mm for 29 dB and 0.1 mm for 39 dB at 2.8 GHz, or stand still while the thing is switched. (3) A measurement that does not use echoes from the outer side, such as lines through the house: at most 0.002 false per true metre, 8 times better than its own calculated case. Not one of the three reaches its number today.

**Correction, 2026-12-22 15:32 (reality agent), to "What would have to be recorded differently" above.** Option 3 and the product with two witnesses are wrong. I took 0.016 from the calculated case and missed that lines through the house as judge had already been run in full field at 14:10 (walls agent, `results/oneside/around/v10/judge.txt`): G502 true kept 0.15, false kept 0.01, limit 0.50, missed; a true piece beats a false one 0.57 of the time, chance is 0.5. That is about 0.07 false per true metre kept, about 35 times too many. Lines through the house are closed as carrier and as judge. No option on that list is open with a number near its target.
Panel numbers: my sum has no antenna beam. The gap to the lead's figures (10 / 12 / 13 dB at 0.2 m, 4 / 7 / 8 at 1.95 m) comes from the panel's place: mine was 3 and 5 cm off centre. Centred and without the slant factor my sum gives 10 / 12 / 13 and 4 / 7 / 8 as well. A few cm change the figure by up to 14 dB; the lower figures are the safe ones.

## Two more ideas for telling inside from outside, 15:36 (lead)

- **Radio below 1.6 GHz: closed on numbers, no scan.** Dry block, one way: 14.9 / 11.5 / 8.2 dB at 3.2 / 1.0 / 0.5 GHz (from the measured curve in 2_weak_signal.md). The first inner wall gains 7 dB there and back at 1.0 GHz and 13 dB at 0.5 GHz against echoes that stay outside. Needed: 30 to 40 dB. Depth gets 4.5 to 6 times coarser. In our scans the lowest band part alone (1.6 to 2.4 GHz) is no better than the whole band (0.45 against 0.50 of the walls at 3 % false).
- **The block's fingerprint in frequency** (`sim/lab/block_print.py`, simulated, hollow blocks, G501 to G505, each left out in turn, prediction written first: 0.65). By the shape of the spectrum a true piece beats a false one 0.31 of the time (0.19 to 0.47; chance 0.5), control with moved walls 0.61. **Failed**, limit was 0.80. The middle shape of true and false pieces differs by under 1 dB, the spread inside each group is about 5 dB.
  - **Correction, 15:37: that test could not decide anything, its labels are chance hits.** Pieces within 0.20 m of a true wall: 1725 in the five villas. Within 0.20 m of the same walls moved by 2.5 m: 1704. At a limit of -70 dB nearly every depth has some peak close by.
  - Checked again on depths with known origin (`sim/lab/block_print_known.py`, G502 west, hollow blocks, dB under the outer wall in the same band part). From the lowest to the highest band part three inner walls change by -7, -2 and -3 dB, three garden wall copies by 0, -5 and -13 dB. The groups overlap, so the idea stays closed, on six depths of one side.
  - **What this means for the learned rules:** they were taught with the same kind of label (a wall stands near this depth), so part of their "true" examples were chance hits. Clean labels need the shell: near a true wall AND clearly louder than the house without inner walls. To be tried on G502 once all four shell sides are home; not a reopening of the old rules before that count is known.

## Change of question, 16:07: which known plan fits the scan (`sim/lab/plan_library.py`, lead)

About ten filters on the same outside echoes failed today, so the question changes: the true plan against 200 plans of the generator stretched to the same outline, plus its mirror image. Simulated, hollow blocks, ground floor, nothing fitted. (A first run at 16:06 had 200 empty plans by a bug and does not count.)

- Raw scans, place of the true plan among 202: G501 21, G502 **1**, G503 128, G504 20, G505 98. As predicted, one of five.
- G502 with the visible shell (frame and blocks known), west, east and back: place **1**, but only 0.2 dB before the best wrong plan (12.5 against 12.3). By sides: west 1, back 4, east 152. My rule asked for "clearly behind", so this is a lead, no pass.
- G502 west with an officer's measuring errors: place **1**, 21.0 against 18.0 dB.
- G502 is also the only villa that works raw, so it is an easy one. Next: the shell of G503 and G504, and a short list of similar plans in place of 200.
- Only useful if a plan is known: published villa types, or approved drawings from the authority. Whether that may be used is the user's decision. Such walls must be marked "from the plan, confirmed by radar".
