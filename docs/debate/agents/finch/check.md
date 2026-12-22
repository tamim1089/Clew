# Finch checks Mole's 20 m rows (27 rows, bottom up; all calculated or simulated)

| item | verdict | what I opened or redid |
|---|---|---|
| P5.4.20 | ok | recheck: 20 m, by hand 4.7 cm = c / (2 x 3.2 GHz), width 10.5 cm; 0.5 m apart is about 10 depth cells. Still a test. |
| P5.4.18 | ok | recheck: 20 m, by hand 27 x tan 5 = 2.36 m. |
| P5.4.13 | ok | recheck: 20 m, by hand 0.0937 x 27 / 24 = 10.5 cm, / 12 = 21 cm. |
| P5.4.12 | weaker | 2.49 and 4.98 m hold. That low and drone rows sort out upstairs walls rests on lines at 8.75 to 13.4 m: waits for the aimed scans. |
| P5.4.3 | wrong | sim/lab/mole_far_rows.py db() is 20 log, the script feeds it power ratios, so its dB are doubled. Correct: 1.2 m mirror 5 and 6 dB over wall, 0.6 m 4 and 5 dB over; rows 2.3 and 2.8 m 1.6 to 9 dB under. |
| P5.3.19 | ok | recheck: 20 m, stairs_doors.txt 9.8 dB under the wall echo; 19 - 10 = 9 dB. |
| P5.3.16 | weaker | 2 to 4 dB is not in mole_far_rows.py. There and back through 3.5 cm: 1.9 dB with ITU wood, 6 to 7 dB with the villa door material (my run). Say 2 to 7 dB; steel takes all. |
| P5.3.15 | wrong | the 1.5 m dip is 21 dB even in the script, not 26 to 30; and sim/lab/mole_far_rows.py db() is 20 log, the script feeds it power ratios, so its dB are doubled. Correct: 13 to 15 dB at 1.2 m, 11 dB at 1.5 m. |
| P5.3.14 | ok | recheck: 20 m, in words: a wall 0.5 m or more behind is far beyond the 4.7 cm depth cell and outside the -0.10 to +0.45 m gate. No number claimed. |
| P5.3.13 | ok | recheck: 20 m, door_calc.txt -16.8 dB; 19 - 17 = 2 dB over noise. |
| P5.3.11 | ok | recheck: 20 m, by hand 27 x tan 10 = 4.8 m, 27 x tan 30 = 15.6 m. |
| P5.3.9 | wrong | sim/lab/mole_far_rows.py db() is 20 log, the script feeds it power ratios, so its dB are doubled. Correct: table edge about 37 to 38 dB under block wall, not 75. It still will not pass for a door edge. |
| P5.3.7 | wrong | sim/lab/mole_far_rows.py db() is 20 log, the script feeds it power ratios, so its dB are doubled (4 dB at 2.3 m, not 7). The 2.8 m row stays within 1 dB of wall, so it is a clean reference, and mole_far.py rule R-low is this very subtraction. Not ruled out: test. |
| P5.3.6 | wrong | sim/lab/mole_far_rows.py db() is 20 log, the script feeds it power ratios, so its dB are doubled. Correct: row 2.3 m loses 3.7 dB (mole_far_calc.py: 3.9), 2.8 m none. 1.1 m Fresnel radius holds. |
| P5.3.3 | wrong | sim/lab/mole_far_rows.py db() is 20 log, the script feeds it power ratios, so its dB are doubled. Correct: steel strip 6 dB under block wall, not 13 (my rerun: -6.4). Width 11 cm and the 10 dB at 1 m (door_calc.txt) hold. |
| P5.3.2 | ok | recheck: 20 m, reran mole_far_calc.py (uses its own correct dB): 28 and 30 cm. |
| P5.3.1 | wrong | sim/lab/mole_far_rows.py db() is 20 log, the script feeds it power ratios, so its dB are doubled. Correct at 1.5 m: open 11 dB weaker, wood 6 dB weaker, steel 8 dB louder; 2.3 and 2.8 m show 4 and -1. "cannot find doors" also clashes with mole_far.py, which calls a door at 3 dB on the pole rows. |
| P5.2.15 | wrong | sim/lab/mole_far_rows.py db() is 20 log, the script feeds it power ratios, so its dB are doubled. Correct: the open dips are 15 and 11 dB; chair or washer changes them by at most 2.2 dB (washer at 0.5 m, 1.2 m row). |
| P5.2.12 | wrong | sim/lab/mole_far_rows.py db() is 20 log, the script feeds it power ratios, so its dB are doubled. Correct: air half 15 and 11 dB weaker, glass half 5 and 5 dB louder. Still a test. |
| P5.2.11 | wrong | sim/lab/mole_far_rows.py db() is 20 log, the script feeds it power ratios, so its dB are doubled. Correct: open half 15 and 11 dB, shut wood half 3 and 6 dB weaker. At 1.5 m only 5 dB apart, so "which leaf now shows" is not shown; calculated flat model only. |
| P5.1.15 | wrong | sim/lab/mole_far_rows.py db() is 20 log, the script feeds it power ratios, so its dB are doubled. Correct: hatch 2.5 and 3.8 dB at 1.2 and 1.5 m (not 5 and 8), open door 15 and 11 dB (not 30 and 21). mole_far_calc.py height share 14.7 and 12.2 agrees. |
| P4.11.13 | weaker | weaker: waits for the aimed scans. 0.41 matches rule B west; deep walls, unaimed files. |
| P4.11.12 | weaker | weaker: waits for the aimed scans. rule B 0.41 and 0.33 at 0.30 wrong match far_c_practice.txt; deep walls, unaimed files. |
| P4.11.11 | weaker | weaker: waits for the aimed scans. 0.37/0.38 and 0.12/0.18 match far_c_practice.txt; deep walls, unaimed files. |
| P4.11.3 | ok | recheck: 20 m, far_ghosts.md table has 2.49 and 4.98 m at -32 to -39 dB; crane_far_score.py drops marks within 0.25 m of g and 2g. Both under 6 m. |
| P4.11.2 | weaker | weaker: waits for the aimed scans. 0.37 and 0.38 match far_c_practice.txt, but they count walls deeper than 6 m on unaimed files. |
| P4.11.1 | ok | recheck: 20 m, reran claude_far_sums.py (same output); by hand 44 - 25 garden wall = 19 dB. 5 m deep. |

# Finch checks Bat's 20 m rows (all of them, 34)

| item | verdict | what I opened or redid |
|---|---|---|
| P5.9.11 | ok | recheck: 20 m, by hand 2 pi a L^2/lambda = 10.0 dBsm, 4 pi A^2/lambda^2 = 21.1 dBsm. |
| P5.9.15 | weaker | 15 to 24 dB at 2.3 to 4.5 m is the washer only; the wardrobe gets 2.8, 7.8 and 17 dB (far_rows.out). "Adds" is against a face-alone echo near zero, no floor or wall between. |
| P5.11.3 | ok | recheck: 20 m, signal_doors_log.md line 55: zero cannot tell, 32 solved. |
| P6.1.19 | ok | recheck: 20 m, by hand 0.094 x 27 / 40 = 6 cm and / 1.7 = 1.5 m; a standing unit cannot part a rifle from its holder. |
| P6.2.1 | wrong | 0.92 and 0.96 are Owl's older rescaled sum. His 23:33 traced run (not converged) gives 0.71 from a 2.8 m pole at 25 mW. Waits for the new trace. |
| P6.2.5 | ok | recheck: 20 m, 4 v / lambda = 43 at 3.2 GHz and 32 at 2.4 GHz for 1 m/s. |
| P6.2.6 | wrong | 0.63 and 0.85 are superseded: Owl's traced run gives 0.22 (pole) and 0.53 (6 m drone), not converged. Waits for the new trace. |
| P6.2.11 | weaker | Opened the paper: 2.4 GHz side/supine radius median 0.35 (-9 dB) and depth 0.85 hold. But it is a person lying on the SIDE seen from above, not on the back seen from the side. |
| P6.2.14 | wrong | 0.49 and 0.58 are superseded: Owl's traced run gives 0.09 (pole) and 0.24 (drone), not converged. Waits for the new trace. |
| P6.2.15 | wrong | Lying 0.49 to 0.58 is the same superseded sum (now 0.09 to 0.24, not converged). Floor bounce is a near number, as the row says. |
| P6.2.19 | ok | recheck: 20 m, 0.3 m against a 1.5 m cell. |
| P6.2.20 | ok | recheck: 20 m, 40 log(27.35/26.85) = 0.32 dB, 40 log(6.25/5.75) = 1.45 dB. The 64 and 79 % are near-run numbers and are labelled so. |
| P6.3.11 | ok | recheck: 20 m, reran bat_batch1.py: -25.0 dB at 0.42 Hz, 10 log(6.15/5.71) = 0.3 dB. A filter sum on an ideal sine. |
| P6.3.12 | ok | recheck: 20 m, reran bat_batch1.py: -11.3 and -7.9 dB at 0.15 and 0.18 Hz. Ideal sine. |
| P6.3.17 | ok | recheck: 20 m, reran bat_far_rows.py (same output): 23 of 32, 10 log(32/23) = 1.4 dB. Holds only with all four sides open, as the row says. |
| P6.4.1 | ok | recheck: 20 m, 40 log(27.1/22.6) = 3.2 dB, 40 log(6/1.5) = 24 dB. |
| P6.4.2 | wrong | the script only counts spots needing 2+ walls. My count of zero-wall places: G503 has 6 ground spots with NO wall-free place among all 32. G501, G502, G504, G505 have none. Four sides from 22 m is also made-up: neighbours stand there. |
| P6.4.3 | weaker | 63 - 15 - 12 = 36 and 16 dB hold as an ideal link sum. "Noise is not the first limit" does not: Owl's traced sitters go 0.22 to 0.85 with more power (not converged). |
| P6.4.4 | weaker | recheck: 20 m, reran bat_far_rows.py (same output): 0 % need 2+ walls, 31 to 38 % front only. But four sides at 22 m do not exist on these plots (Badger: neighbours, other side of the street); say "if all four sides were open". |
| P6.4.5 | weaker | follows from 0 % needing 2 walls, but only with four sides open at 22 m, which these plots do not have (Badger). |
| P6.4.6 | ok | recheck: 20 m, reran bat_far_block1.py (same output): 36 - 16 = 20 dB. Best case link sum, still a test. |
| P6.4.7 | ok | recheck: 20 m, reran bat_far_rows.py (same output): 13 to 16 places; these count inner walls only, not kitchen fronts. |
| P6.4.8 | ok | recheck: 20 m, reran bat_far_rows.py (same output): 23 of 32 (25 when the fridge faces a short side), 1.4 dB. Four sides open assumed. |
| P6.4.9 | ok | recheck: 20 m, reran bat_far_block1.py (same output): 36 - 3 = 33 dB. Best case link sum. |
| P6.4.10 | ok | recheck: 20 m, reran bat_far_block1.py (same output): 36 dB, and the row says stairs are not budgeted. |
| P6.4.12 | ok | recheck: 20 m, reran bat_far_rows.py (same output): 21 middle, 13 least, 10 log(32/21) = 1.8 dB. Four sides open assumed. |
| P6.4.13 | ok | recheck: 20 m, atan(1.3/25) = 3 degrees up, atan(1.9/27) = 4 down. |
| P6.4.14 | ok | recheck: 20 m, 22.1 x 0.2/4.2 = 1.1 m, x 0.2/1 = 4.4 m, 22.1 x 1.7/4.2 = 8.9 m. |
| P6.4.15 | ok | recheck: 20 m, the 25 dB is the outer wall loss assumed in claude_far_sums.py. Assumed, not traced. |
| P6.4.16 | ok | recheck: 20 m, 22.1 - 20 = 2.1 m of garden, 1.5 m cell. A low antenna sees a garden person through the garden wall. |
| P6.4.17 | weaker | recheck: 20 m, 45.7 - 18.74 = 27.0 (5 m inside), 40 log(45.7/27) = 9 dB hold; the walls in the way are not summed, so no level for this ghost. |
| P6.4.18 | weaker | 3.4 to 18.3 m and 45 dB hold. "Nothing folds onto the house" is for things in FRONT: at 4 MHz walkers 0.4 to 15 m behind the antennas still land inside, up to 20 dB over our person (the script prints this). |
| P6.4.19 | ok | recheck: 20 m, in words: at 5 to 11 degrees the ray drops under a table edge within a few cm of run, so the top shades little; 36 dB is the best-case link sum. |
| P6.4.20 | weaker | no script line or sum for the two wall images; they sit twice the wall distance away, so it holds only within about 0.75 m of each wall. |

# Finch, second round on Bat: 65 rows (new ones and the 13 fixes)

| item | verdict | what I opened or redid |
|---|---|---|
| P5.8.3 | weaker | 6 cm is right (0.094 x 27 / 40) but comes from bat_far_rows.py, not far_two. No box run or pass line named. |
| P5.8.4 | weaker | no mirror echo from a side face holds. Back edges and corners were not calculated, so "not measured" is shown only for the mirror: test. |
| P5.8.5 | ok | recheck: 20 m, 0.094 x 27 / 1.0 = 2.5 m, / 7.4 = 0.34 m. |
| P5.9.2 | ok | recheck: 20 m, 5 to 11 degrees; a level sheet mirrors down. Edge strength open. |
| P5.9.5 | weaker | 8 dB holds (10 log 25.1/4). "29 to 40 dB under a block wall" has no script or source in the row, and no run is named. |
| P5.9.6 | ok | recheck: 20 m, edge 8 dB, 10 log 25.1/4. No far run, as said. |
| P5.9.12 | ok | recheck: 20 m, 8 and 16 dB from 10 and 20 log 25.1/4. |
| P5.9.13 | ok | recheck: 20 m, c / 2B = 1.87, 0.47, 0.047 m. A 2 to 10 cm gap is settled by the cells. |
| P5.9.14 | weaker | angles hold. 25 dB for the garden wall is assumed, and 0.35 m rows were never a planned run; far low files are 1.2 and 1.5 m. No fail line. |
| P5.9.15 | ok | recheck: 20 m, far_rows.out: washer 15 to 24 dB, wardrobe 2.8, 7.8, 17.4 dB. |
| P5.9.16 | weaker | no number and no run named, so nothing can fail. Test: the corner against the wall echo with things_physics at 27 m. |
| P5.9.17 | weaker | 2 of 7 is in doors_and_furniture.md line 80. No far run or pass line named. |
| P5.10.3 | ok | recheck: 20 m, 12 boxes from two sides is line 125. "4 to 6 m" is G502; G503 has three open sides (Badger), so front only is the mission stance, not every plot. |
| P5.10.4 | ok | recheck: 20 m, in words: no receiver behind the house, so no through line, given the front stance. |
| P5.10.5 | ok | recheck: 20 m, 2.5 m and 0.34 m as P5.8.5. |
| P5.10.7 | weaker | 16 dB holds (20 log 25.1/4). The chair spectrum run has no fail line. |
| P5.11.1 | weaker | cells 0.47 and 1.87 m hold, but a mark centre can be finer than a cell, and adding a 1 m score is no test without a pass rate set first. |
| P6.1.3 | weaker | standing sway is in the trace (SWAY), so it can run. No pass line. |
| P6.1.4 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.1.5 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.1.6 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.1.8 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.1.9 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.1.10 | ok | recheck: 20 m, 1.87 m cell; 0.3 mm from batch1.out (-28 dB still echo left). |
| P6.1.11 | ok | recheck: 20 m, in words: a shadow needs a receiver behind the house; none on the front. |
| P6.1.13 | ok | recheck: 20 m, hardware is right; no number claimed. Each still needs a pass line before recording. |
| P6.1.14 | ok | recheck: 20 m, hardware is right; no number claimed. Each still needs a pass line before recording. |
| P6.1.15 | ok | recheck: 20 m, hardware is right; no number claimed. Each still needs a pass line before recording. |
| P6.1.16 | ok | recheck: 20 m, a question for hex, stated in one line. |
| P6.1.17 | ok | recheck: 20 m, a question for hex, stated in one line. |
| P6.1.20 | ok | recheck: 20 m, 10 log(pi R^2 x 0.16) + 11 = 24 dB at 6 m, 37 dB at 27 m. |
| P6.2.1 | weaker | 0.71 pole, 1.00 drone match Owl 23:33. Owl's rates use all four sides (STOPS in his script) and 14 dBi panels, not two units on the front; not converged. |
| P6.2.2 | weaker | 1.87 m holds. The trace puts bodies 2 m from the outer walls, none against an inner wall. Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.2.3 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.2.6 | weaker | 0.22 pole, 0.53 drone match Owl 23:33. Owl's rates use all four sides (STOPS in his script) and 14 dBi panels, not two units on the front; not converged. |
| P6.2.7 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.2.8 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.2.9 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.2.10 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.2.11 | weaker | -9 dB and 0.85 now stated for the right posture. Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.2.12 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.2.13 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.2.14 | weaker | 0.09 pole, 0.24 drone match Owl 23:33. Owl's rates use all four sides (STOPS in his script) and 14 dBi panels, not two units on the front; not converged. |
| P6.2.15 | weaker | 0.09 to 0.24 match Owl 23:33. Owl's rates use all four sides (STOPS in his script) and 14 dBi panels, not two units on the front; not converged. |
| P6.2.16 | weaker | hardware is right. Owl's rates use all four sides (STOPS in his script) and 14 dBi panels, not two units on the front; not converged. |
| P6.2.17 | weaker | "under flat lying" has no number or source. Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.2.18 | weaker | 0.22 matches Owl. Owl's rates use all four sides (STOPS in his script) and 14 dBi panels, not two units on the front; not converged. Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.3.2 | weaker | "a few dB" has no source and is mixed with a found rate. Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.3.3 | weaker | 25 against 70 kg is -3 dB by area (mass^2/3) or -4.5 by mass, not a sourced 5. Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.3.4 | weaker | baby 3.5 kg is -9 dB by area, -13 by mass; say 9 to 13. Owl's rates use all four sides (STOPS in his script) and 14 dBi panels, not two units on the front; not converged. |
| P6.3.5 | weaker | Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.3.6 | weaker | 2 to 3 dB holds. Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.3.7 | weaker | 45 against 70 kg is -1.3 to -1.9 dB, not 3. Test cannot fail as named: people_owl_farcheck2.py traces only standing, sitting, lying and cat, at 8 spots 2 m from front or back walls. Add this case and a pass line. |
| P6.3.8 | weaker | 0.09 and 0.77 match Owl 23:33. Owl's rates use all four sides (STOPS in his script) and 14 dBi panels, not two units on the front; not converged. |
| P6.3.9 | weaker | 6 dB for half the chest motion holds. Owl's rates use all four sides (STOPS in his script) and 14 dBi panels, not two units on the front; not converged. |
| P6.3.13 | ok | recheck: 20 m, batch1.out: face on -1 to +9 dBsm, at 10 degrees -4 to -17. |
| P6.3.18 | ok | recheck: 20 m, 1.5 m sideways and 1.87 m in depth at the same depth for a standing unit; no role from radio. A wide band parts only people at different depths. |
| P6.3.19 | weaker | Owl 23:33 false marks hold. The trace has one body at a time, so it cannot test ten people. |
| P6.4.2 | ok | recheck: 20 m, reran bat_far_two.py (same) and my own crossing code: at least one 51 to 65 %, centred stance 49 to 66 %; both 25 to 51 %. Ground floor, open doors. The geometry stands; the people trace adds nothing to it. |
| P6.4.3 | weaker | 36 and 16 dB and 0.22 to 0.85 hold. Owl's rates use all four sides (STOPS in his script) and 14 dBi panels, not two units on the front; not converged. |
| P6.4.4 | ok | recheck: 20 m, far_two.out: 2 walls 1 to 19 %, 3+ 0 to 4 % (reran, same). |
| P6.4.5 | ok | recheck: 20 m, far_two.out: 3+ walls 0 to 4 % (reran, same). |
| P6.4.17 | ok | recheck: 20 m, 45.7 - 18.74 = 27.0 m, 9 dB, fold at 64 m with 37.47 m repeat. No level claimed. |
| P6.4.18 | ok | recheck: 20 m, far_block1.out: 3.4 to 18.3 m, 45 to 46 dB, behind 0.4 to 15.4 m up to 20 dB. |
| P6.4.20 | ok | recheck: 20 m, images sit 2d away, 2 x 0.75 = 1.5 m cell. |

## Finch checks Seal's radio sheet

| id | verdict | note |
|---|---|---|
| P1.9.7 | weaker | walls by hand: trace loses 36 dB more than this kind of sum for people |
| P3.5.10 | ok | recheck: 20 m, equal energy argument; no number to rerun |
| P3.5.17 | ok | recheck: 20 m, reran script: 1.0 dB; sitter short as traced |
| P3.6.12 | ok | recheck: 20 m, design statement; no number to rerun |
| P3.7.9 | ok | recheck: 20 m, reran: 52 and 32 dB; hand wall losses, air time assumed |
| P3.7.10 | ok | recheck: 20 m, reran: needs over 1 packet a second |
| P3.7.11 | weaker | 79 dB is a still echo through hand walls; trace loses far more, breathing takes 25 |
| P3.7.13 | not checked | number not in Seal's script; I did not recompute it |
| P3.7.14 | not checked | number not in Seal's script; I did not recompute it |
| P3.8.11 | ok | recheck: 20 m, reran: 159 dB against 112 |
| P3.8.14 | ok | recheck: 20 m, reran: -1.0 and -3.0 dB |
| P3.8.15 | ok | recheck: 20 m, reran: 4 % and -0.2 dB |
| P6.5.16 | ok | recheck: 20 m, my traced rerun also short: median 2 dB, 15 needed |
| P6.9.12 | ok | recheck: 20 m, reran: -0.2 dB |
| P6.11.4 | not checked | number not in Seal's script; I did not recompute it |
| P8.7.5 | not checked | number not in Seal's script; I did not recompute it |
| P8.7.9 | ok | recheck: 20 m, reran: -1 dBm, 14 dB over |
| P9.1.20 | not checked | number not in Seal's script; I did not recompute it |
| P10.6.17 | not checked | number not in Seal's script; I did not recompute it |
| P11.8.15 | ok | recheck: 20 m, reran: 64, 44, 11 dB under |
| P11.9.4 | not checked | number not in Seal's script; I did not recompute it |
| P11.9.16 | ok | recheck: 20 m, reran: -73 dBm, 20 dB under, 114 over |
