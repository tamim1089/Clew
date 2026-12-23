# Raven checks Lynx, every solved or ruled out row (41)
P3.5.3 | ok | redid c/(2 x 3.2 GHz)=4.68 cm and c/(2 x 8 MHz)=18.74 m
P3.5.8 | ok | redid c/(2 x 4 MHz)=37.5 m
P3.5.13 | ok | redid 0.25 s / (401 tones x 32 pairs)=19.5 us; 10 log 8=9 dB; paper.md line 11
P3.6.6 | ok | DECISIONS.md line 42 says hex ruled contact out
P3.6.7 | ok | done.txt line 22
P3.6.10 | ok | DECISIONS.md line 46
P3.6.13 | ok | DECISIONS.md line 46
P3.6.17 | ok | DECISIONS.md line 49
P3.7.2 | ok | results.txt lynx_pairs block
P3.7.3 | ok | results.txt lynx_pairs block; missed bodies 5+3=8
P3.7.7 | ok | TEAM.md line 43 (touching the house is ruled out); the evidence file should be TEAM.md
P3.7.8 | ok | TEAM.md line 43; same remark on the evidence file
P3.7.16 | wrong | walls.md line 214: delays are 29, 42, 56 cm for one, two, three walls. 29 cm is the delay with one wall, not the step. The step is 13 to 14 cm with 17 to 26 cm spread (0.6 and 0.5 spreads)
P3.7.17 | ok | walls.md line 214; spreads are 4.3 to 6.5 dB
P3.8.1 | ok | results.txt overload block
P3.8.2 | ok | redid 14-6=8 dBm, minus 15 and 55 dB = -7 and -47 dBm
P3.8.10 | ok | redid 25.1-6.0=19 dB and 8.1-6.0=2 dB from results.txt
P3.9.2 | ok | opened TDRA V5.0 PDF, 25 mW radiodetermination row is on page 12
P3.9.3 | ok | same PDF: 100 mW WAS 2400 MHz, 100 mW at 24.05-24.25 GHz, 500 mW at 10.5-10.6 GHz; that high bands do not pass block is not from this PDF
P3.9.5 | ok | redid 10 log(25 mW/1 uW)=44 dB, minus 19 dB
P3.9.7 | ok | people.md line 127 (made-up house, older edges); say for still people
P3.9.8 | wrong | people.md lines 56 and 160: 69 of 144 used -8 dBsm bodies and the old movement, to be quoted only so. Current numbers in TEAM.md: standing 73/109, sitting 12/107, lying 3/108
P3.9.13 | ok | results.txt places table
P3.9.14 | ok | results.txt places table
P3.9.16 | ok | redid 25 mW x 120 s=3 J; ratio 25000
P3.10.7 | weaker | results.txt: the borrowed list beat the even route on G501 at 16 (0.50 v 0.44) and G502 at 8 (0.56 v 0.44). Holds: no steady gain
P3.10.10 | ok | results.txt, 120 s plus walking is the assumption
P3.10.19 | ok | results.txt places table
P4.1.1 | ok | DECISIONS.md lines 35-36
P4.1.18 | ok | DECISIONS.md line 24; claude_p1_score4.py counts inner walls only
P4.2.1 | ok | redid 0.2 x (sqrt 3.5 - 1)=17.4 cm
P4.2.2 | wrong | numbers 17, 26, 35 cm are right, but there is no 35 cm match window: claude_p1_score4.py takes a hit within 20 cm and a wrong beyond 30 cm, so the problem is worse
P4.2.3 | ok | redid 15 deg case, 2.5 cm
P4.2.4 | weaker | 1.7 cm is right; the window is 20 cm, not 35 cm
P4.2.5 | weaker | -6 and +5 cm are right; the window is 20 cm, not 35 cm
P4.2.6 | ok | redid 0.2 x (sqrt 5.24 - sqrt 3.5)=8.4 cm
P4.2.7 | weaker | Gaussian phase formula; a sum of N places cannot lose more than about 10 log N dB, so 31 dB needs over 1000 places. 5 mm advice holds
P4.2.9 | ok | redid 5 m x tan 0.5, 1, 2 deg = 4, 9, 17 cm
P4.2.15 | ok | geometry; corners with the ground set aside
P4.2.16 | ok | half the grid step
P4.2.18 | ok | 8.7 cm per wall and 5 m x tan 1 deg / 5 = 1.7 cm per metre

## Bee's 20 m rows, checked by Raven (reran sim/lab/bee_farplan.py on the G502 west pole file 23:06, all plan numbers match; recomputed bee_far_rows.py by hand)
| P7.3.16 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.3.17 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.3.18 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.3.19 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.1 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.2 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.3 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.6 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.13 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.16 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.19 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.5.20 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.1 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.8 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.10 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.13 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.15 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.16 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.18 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.6.19 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.7.17 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house
| P7.8.9 | ok | recheck: 20 m, reran bee_farplan.py, numbers match; 'clean yard' means neighbours and car removed, the garden wall is in; one side of one practice house

## Otter block 3 (20 m), checked by Raven: reran sim/lab/otter_far_rows.py; Lynx had checked none of it
P2.4.10 | ok | recheck: 20 m, redid -20 -2 -4.8 = -27 dB
P2.4.11 | ok | recheck: 20 m, redid -21 dB (shape rule good to about 6 dB)
P2.4.13 | ok | recheck: 20 m, face-to-face reflection of eps 4 is -10 dB twice, so 20 dB a round
P2.4.14 | ok | recheck: 20 m, redid -1.2 against -5.1 dB
P2.4.15 | ok | recheck: 20 m, reran script, mirrored ray meets the garden wall below its top; 21.8 dB is the script's block figure
P2.4.17 | ok | recheck: 20 m, first Fresnel zone diameter at 22 m is 2.0 m
P2.5.1 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.5.2 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.5.3 | ok | recheck: 20 m, reran, edge loss 15 and 22 dB; this is better than my own "no copy from a pole"
P2.5.4 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.5.7 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.5.8 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.5.14 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.5.17 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.6.1 | ok | recheck: 20 m, reran script, range -21 to -40 dB matches
P2.6.2 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.6.3 | weaker | recheck: 20 m, foam at the antennas still cuts the rear lobe, which makes the -21 to -40 dB copies of things behind (P2.6.1); say not needed because two distances do it, or keep as test
P2.6.4 | weaker | recheck: 20 m, same: a curtain would cut the rear lobe; the reason for ruling it out is that two distances are cheaper, not that the yard moved
P2.6.5 | ok | recheck: 20 m, reran script, car at 3 m -21 dB
P2.6.9 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.6.10 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.6.11 | ok | recheck: 20 m, redid 0.8 dB
P2.6.12 | weaker | recheck: 20 m, from 6 m the angle down to a 1 m target 5 m inside is atan(5/27) = 10.5 deg and to the floor 13 deg, not under 10; conclusion may hold, wording wrong
P2.6.15 | ok | recheck: 20 m, 35 cm at 3.2 GHz resolves about 15 deg, paths are 5 deg apart
P2.6.16 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.6.17 | ok | recheck: 20 m, geometry re-argued, script figures match the row
P2.6.20 | ok | recheck: 20 m, redid 2 h / R: 23 and 54 cm

## Wolf's 7 rows (04:01)
P6.5.8 | weaker | recheck: 20 m, 40 log10(27/6) = 26.1 dB holds (calculated). "Only radio power or listening time pays it back" leaves out antenna gain and a second unit; Owl's numbers move a lot with the antenna.
P6.5.10 | ok | recheck: 20 m, same geometry written again (sim/lab/raven_wolf_check.py): best 2 of 6 places hold 85 %. The number is not printed by the cited wolf_far.py or far.out, so cite a file that shows it.
P6.5.11 | weaker | recheck: 20 m, 4.7 dB reproduces, but it is best of 6 and 12.5 dB was best of 32: best over average cannot pass 7.8 dB with 6 places, so the two do not compare and "because all look the same way" is not shown.
P6.11.11 | ok | recheck: 20 m, Wolf's 23:15 ray test in the channel: 2.19 dB against a limit of 1 dB; no later pass found (channel, NIGHT.md).
P6.12.1 | weaker | recheck: 20 m, 83.5 MHz gives 1.80 m (calculated). That is the width of one echo, not the position error: peak fitting and two sides crossing can do better. Say "not shown", not "needs a much wider band".
P6.12.2 | ok | recheck: 20 m, own random marks within 1.5 m on the five plans: inner wall in between in 18 of 100 (row says 19). Cite a file that prints it.
P6.12.12 | ok | recheck: 20 m, no far people trace has passed the ray test in the channel or NIGHT.md up to 04:01.

## Otter's 18 rows (04:14)
Own numbers used below: G502 east face 22.08 m from the radar; a ray to the face foot or to ground in the garden passes the garden wall (20 m, top 1.96) at 0.22 m from the 2.3 m row and 0.26 m from the 2.8 m row.
P1.9.19 | ok | recheck: 20 m, c / (2 x 3.2 GHz) = 4.7 cm; rows 2.3 and 2.8 m match the scan files; the sorting itself is judgement.
P1.10.3 | ok | recheck: 20 m, repaired row: 16, 44, 8, 49 and 0 % lost on the five other walls and the closet lost whole, matches far_lost_out.txt.
P1.10.11 | ok | recheck: 20 m, repaired row: 11.2 m of walls face the west side and 14.5 m the front (summed from far_lost_out.txt); test is the honest state.
P2.1.3 | ok | recheck: 20 m, repaired row: foot corner 20.1 to 20.2 m against 21.8 to 22.5 m, reads 1.7 to 2.4 m in front (back side, not scanned, would read 3.4 m).
P2.2.3 | ok | recheck: 20 m, wet against dry ground about 8 to 9 dB (flat ground, eps 25 against 3); garden ground is lit at 0.26 m on the wall, under its top, for 2.8 m too.
P2.2.4 | ok | recheck: 20 m, water eps 80 reflects 1.9 dB down; a pool in the garden is behind the wall for both rows, and so is the straight ray to a ground floor target (1.47 m from 2.8 m).
P2.2.14 | ok | recheck: 20 m, an upright pipe answers from antenna height, so at the face; its foot seen from 2.8 m would read 0.18 m behind (0.14 m from 2.5 m).
P2.3.1 | ok | recheck: 20 m, face delay computed again: 0.000 m (west) and 0.005 m (front) on the pole files.
P2.3.8 | ok | recheck: 20 m, edge 0.5 m out and 3.5 m up reads -0.47 to -0.49 m from 2.3 to 2.8 m (geometry, 22 m).
P2.3.11 | ok | recheck: 20 m, spout 0.3 m out at 6 m reads +0.01 to -0.07 m from 2.3 to 2.8 m (geometry, 22 m).
P2.3.19 | ok | recheck: 20 m, extra depth is about height difference squared over 44 m: under 0.15 m up to 2.5 m above or below the antenna.
P2.4.2 | ok | recheck: 20 m, repaired row: longest path, by ground to the wall top from 2.8 m, is 20.56 m, so at least 1.2 m in front of the nearest face (21.82 m).
P2.4.4 | ok | recheck: 20 m, repaired row: no flat face, ground, face return and the drone sum not done; test is right.
P2.4.5 | ok | recheck: 20 m, repaired row: garden against street ground said apart; the 4 MHz west file exists (801 tones, pole_fine), so the test can be run.
P2.4.6 | ok | recheck: 20 m, the two bounce return comes from the face foot, so both legs pass the wall at 0.26 m from 2.8 m: 21.8 dB two ways holds.
P2.5.9 | ok | recheck: 20 m, matches my made-up wall run: a whole side wall lost 23 to 39 dB under average removal (simulated wall added to G502 west).
P2.5.10 | ok | recheck: 20 m, repaired row: the map runs from 0.5 m inside each corner (crane_far_score.py), 1.4 of 2.1 m matches; test is right.
P2.5.11 | ok | recheck: 20 m, read the code: the map runs 0.6 m behind the face to 0.6 m short of the far side (G502 11.4 m, from the plan).

## Lynx's 9 after repair (04:29)
P3.5.7 | ok | recheck: 20 m, none (1 m rows): results_tests.txt 0.586 and 0.664 filled at 10 %, 0.762 at 20 %, against 0.759; test is right.
P3.7.16 | ok | recheck: 20 m, none (1 m row): walls.md line 214 has 29, 42, 56 cm and spreads 21, 17, 26.
P3.8.2 | ok | recheck: 20 m, none: results.txt leak -7 to -47 dBm and noise figure 6.0 to 35 dB match; test is right.
P3.9.8 | ok | recheck: 20 m, not redone at 20 m: 73/109, 12/107, 3/108 match TEAM.md; from 20 m the echo is weaker still, so "not enough for sitting or lying" holds more strongly.
P3.10.7 | ok | recheck: 20 m, none (1 m row): the three shares match the table in results.txt.
P4.2.2 | weaker | recheck: 20 m, 17, 26, 35 cm match, and claude_p1_score4.py applies no depth shift, but the rules in use now (claude_wall_rule, Crane B and C) draw 15 cm nearer, leaving about 2, 11 and 20 cm: behind one inner wall a line still hits.
P4.2.4 | ok | recheck: 20 m, none: 1.7 cm matches results.txt; 20 cm window matches the scorer.
P4.2.5 | ok | recheck: 20 m, none: -5.8 and +5.0 cm match results.txt.
P4.2.7 | weaker | recheck: 20 m, Raven's jit:10 is 10 mm, not 10 cm (raven_tests.py, jit:<mm>): 71 % there agrees with your 0.67 at 1 cm, so the two runs do not disagree; say 1 cm keeps about 0.7 and 3 cm about 0.1.
P4.2.2 | ok | recheck: 20 m, none (1 m row), fixed text: 17-15, 26-15, 35-15 = 2, 11, 20 cm against a 20 cm hit window.
P4.2.7 | weaker | recheck: 20 m, none (1 m row), fixed text: 1 cm 0.67 and 3 cm 0.11 are for error independent from stop to stop; in the same file a slowly wandering error keeps 0.71 at 3 cm. Say "independent from stop to stop".
P4.2.7 | ok | recheck: 20 m, none (1 m row), text as it now stands: says the 3 cm figure is for stop to stop error and a slowly wandering 3 cm keeps 0.71, matching results_hand.txt.

## Run-now tests, written before running (04:55:29)
P2.9.19 | run: on aimed G502 west and front, the two best removals together (frozen rank3, then the plain average over places), copy level at the garden depth on wall-free lanes; control: 3 random patterns instead | kill: "the two take the copy out" dies if the middle lane stays above -32 dB on either side.
P3.3.18 | run: aimed G502 west and front, every antenna place off by rms 5 and 10 mm on each axis, seeds 1 2 3, scored by crane_far_v4.py functions; controls: rms 100 mm must break it, walls moved 1.0 and 2.5 m | kill: an error size is not tolerated if on either side the middle seed loses more than 20 % of the true metres or doubles the false metres.
Results (04:58:58): P2.9.19 middle lane -46 (west), -34 (front), below the -32 kill number; control -29, -23. P3.3.18 5 and 10 mm inside the kill number, but the 100 mm control did not break the front (nor did 300 and 1000 mm, added after), so the row stays test.
Fewer places, written before running (07:17:47): front and west, subsets of the stored aimed scans. Kill for "a few good places do as well": a subset shows under 8 in 10 of the true metres of all places, or 1.5 times the false metres.
Before running (07:24:19): P2.7.10 low rank plus sparse split (standard weight 1/sqrt of the larger side) on aimed G502; kill: copy at garden depth left higher than after the 3 patterns on either side, or fewer true metres. P2.9.11: rank3 with 3 and 10 mm position error; kill "cm is enough": copy left rises over 6 dB.
