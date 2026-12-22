P7.9.3 | ok | plan_tests_output.txt; my own bee_plan.py gives the same ranks: truth picked only in G502, other picks 0 to 7.8 m right, 22 to 44 m wrong.
P7.9.4 | ok | plan_tests_output.txt: 43 true walls, AUC 0.65, 5 % pass. Holds for this score on raw scans only.
P7.9.5 | ok | plan_tests_output.txt: 26 % of true walls under the middle wrong wall. This score, raw scans only.
P7.9.9 | wrong | DECISIONS.md P1 gives 0.00 and 0.18 for the old antenna distances on four sides, not for 1 m. Drop "at 1 m".
P7.9.11 | ok | plan_tests_output.txt: 0.0 to 7.8 m right of 47.0 to 51.0 m in the four other villas.
P7.9.12 | ok | plan_tests_output.txt typical-plan lines: 0.0 to 5.4 m right.
P7.9.13 | ok | Summed the output again: radar 26.8 right, 168.4 wrong; no radar 14.7 and 124.6 m; 14 % and 11 %.
P7.9.14 | ok | plan_tests_output.txt, true plan absent: 22.4 to 44.1 m wrong.
P7.10.1 | ok | plan_tests_output.txt typical-plan lines: 0.0 to 5.4 right, 22 to 29 m wrong.
P7.10.2 | ok | plan_tests_output.txt front side: ranks 45, 6, 109, 60, 107. bee_plan.py per-side ranks agree.
P7.10.3 | ok | plan_tests_output.txt; bee_plan.py independently gives 21, 1, 128, 19, 98 (one place differs in G504).
P7.10.4 | ok | plan_tests_output.txt: leads 0.28, 0.26, 0.53, 1.30, 0.81 dB against 0.16 dB.
P7.10.5 | ok | plan_tests_output.txt moved-wall counts; bee_plan.py shows the same effect.
P7.10.6 | ok | plan_tests_output.txt door lines: at most 0.25 dB.
P7.10.7 | ok | plan_tests_output.txt 100-rival ranks 12, 1, 65, 10, 50.
P7.10.8 | ok | plan_tests_output.txt second-generator ranks 10, 1, 134, 12, 54.
P7.10.9 | ok | plan_tests_output.txt: copied plans 2.64 to 5.26 dB; in G503 3.42 beats true 3.27.
P7.10.10 | ok | Read the 5 by 5 table: ranks 6 to 198; another plan beats the own one in G501, G503, G505.
P7.10.11 | ok | plan_tests_output.txt noise lines: 1 of 40, median 118, 2.3 dB against 6.6 to 8.9 dB.
P7.10.12 | weaker | First place once is in the output. "Nothing was tuned on them" is not shown there; say "practice villas".
P7.10.14 | ok | grep of sim/lab/ant_*.py finds no G40 to G44 villa.
P7.10.15 | weaker | A judgement about how to report, not a result. The ranks it uses are right.
P7.10.16 | ok | plan_tests_output.txt: wrong winners 2.0 to 3.7 dB over true, right one 0.16 dB.
P7.10.17 | ok | plan_tests_output.txt metres right: 3.4, 28.1, 0.0, 6.9, 7.8.
P7.10.18 | ok | plan_tests_output.txt metres wrong: 22.4, 0.0, 44.1, 27.6, 36.8.
P7.10.19 | weaker | The stored output shows 0.13 to 0.38 s, not up to 0.60 s.
P7.10.20 | ok | plan_tests_output.txt: right winner 8.3 dB lies inside the wrong winners' 6.6 to 8.9 dB. One right case only.
P8.1.3 | ok | TEAM.md: touching the house is ruled out.
P8.1.4 | ok | simulation_realism, solver table and list: wall end 1.0 and -1.3 dB, wood corners 6 to 16 dB.
P8.1.7 | ok | Reran ant_small.py through slot.sh: output identical; roughness values match.
P8.1.8 | ok | hard_villa_sources question 9: 2.8 and 0.9 dB alone, about 2 dB added in concrete (NIST grid).
P8.1.12 | ok | simulation_realism line 227: 22 dB or more under, 0.5 to 10 m, G501 back, two places.
P8.1.17 | weaker | Reasoning only, TEAM.md tests nothing. Say "should not appear in a tone receiver (not tested)".
P8.1.18 | ok | Reran ant_small.py: identical; 1 m/s for 0.1 s is 10 cm.
P8.1.20 | ok | Reran ant_small.py: 1.2 mm, 2.7 mm, at most 10 degrees.
P8.2.1 | ok | simulation_realism edge table and "Still open": 0.45 m within about 3 dB, 0.2 m square 8 dB, under 0.2 m 4 to 35 dB.
P8.2.2 | ok | Table: across 0.126 to 0.004; along the edge 0.039 stays. sim/edge_fix.py exists.
P8.2.3 | ok | "False edges at seams" paragraph matches all four numbers; sim/seam_rays.py exists.
P8.2.4 | ok | "Sixth fault" scan settings (8.4 million room) and paths_wanted test in scan_check.py.
P8.2.5 | wrong | -92 dB compares 268 with 536 million table slots, not two seeds. Seeds differ by ray error 10 to 21 dB under the echo, 2 to 7 m deep.
P8.2.6 | ok | "Seventh fault": 2.77 against 2.78 dB; sim/s_fix.py exists.
P8.2.7 | ok | Lines 210 and 238: 0.92 to 0.01; solver list: 0.5 to 7.5 dB too strong for 2 cm wood.
P8.2.8 | ok | "Twelfth fault" table, G503 west, 2.0/2.0 m: -62.4 to -24.9 dB.
P8.2.9 | ok | Repair line: senders 2 mm lower, receivers 2 mm higher.
P8.2.11 | ok | "Ninth fault": 0 to 7 dB off the moment method (thin sheets, one polarisation).
P8.2.12 | weaker | 0.013 holds at block walls; within about 1 m of pane, concrete and block meeting, jumps of 0.16 to 0.40 stay.
P8.2.13 | ok | Reflection table: door leaf -20.0 used, -10.2 true (9.8 dB); hollow.py header says each tone.
P8.2.14 | ok | "Tenth fault": 0.96 to 0.013 at block walls.
P8.2.15 | weaker | Rule holds, wrong file: up_subtract.py removes neighbour copies. The one-batch code is sim/lab/people_around.py line 51.
P8.2.16 | ok | marks_output.txt: 60 scan lines, all short_bounces=1; the side scans are among them.
P8.2.18 | ok | ls: edge_all.py, joint_check.py, fdtd2.c exist. Not rerun.
P8.2.19 | wrong | scan_check.py does test the marks, short_bounces included (made(), lines 20 to 35). One script covers both.
P8.3.1 | ok | Reflection table: door 9.8 dB too weak at 1.6 to 2.4, chipboard 5.5 dB at 4 to 4.8 GHz.
P8.3.2 | ok | Shut door table: 10.5 and 11.2 dB too strong; full wave shut minus open +0.8 and -1.6 dB.
P8.3.3 | ok | Line 347: smallest distance 13 to 17 dB, 12 places, 200,000 rays.
P8.3.4 | ok | Solver list: 0.5 to 7.5 dB, lone leaf 14.6 to 15.6 dB.
P8.3.7 | ok | Reran ant_small.py: identical; 5 mm at cos 0.3 takes 0.4 dB at most.
P8.3.10 | weaker | 0.9 to 2.8 dB is the bare grid alone. In concrete the added loss is about 2 dB once through, 4 dB there and back.
P8.3.19 | ok | "Own body" section: 10 to 19 dB under, filter 7.4 to 19.0 dB. Assumes a full 45 by 40 cm metal panel.
P8.4.1 | ok | NIST table in hard_villa_sources; opened Zhekov: 13.16 and 12.37 dB, 0.4 to 2.7 GHz.
P8.4.3 | ok | Reran ant_materials.py: identical; plain foam 0.2 dB.
P8.4.4 | ok | Outer wall table: 12.9 to 16.2 dB; "lose more" is 2.0 to 6.5 dB.
P8.4.6 | ok | Opened Zhekov: brick 5.24 and 5.54 dB; reran ITU 100 mm: 3.2 to 3.5 dB.
P8.4.9 | ok | Reran: 0.9 to 1.4 dB; Zhekov calls plasterboard negligible.
P8.4.10 | ok | "Plaster" paragraph: 12.9 to 13.4 to 14.8 dB; block_plaster.py exists.
P8.4.13 | ok | Reran: marble 1.0 to 3.4 dB, echo -3.0 to -8.3 dB.
P8.4.15 | ok | Reran: 0.2 dB, -29 dB.
P8.4.16 | ok | Reran: foil 115.6 to 136.1 dB.
P8.4.17 | weaker | Reran: 1.5 to 3.2 dB. Shakya's table says 1 cm clear glass, the text says 0.5 cm; give both.
P8.4.18 | ok | Reran: 0.6 dB in 1.6 to 2.4 GHz, 8.6 dB in 4.0 to 4.8 GHz.
P8.4.19 | ok | Opened Zhekov: 23.6 and 26.3 dB means, about 50 dB peak, low-e windows.
P8.4.20 | ok | Opened Shakya table II: 4.5 cm door 5.8 dB; reran wood 0.7 to 1.4 dB.
P8.4.21 | ok | Opened Shakya table II: steel door 43.2 dB co-pol.
P8.4.22 | ok | Reran ant_materials.py: metal sheet opaque, echo 0 dB.
P8.4.25 | ok | Reran: muscle 51.8, 2.30 S/m, 1.7 cm, fat 8.7 cm, body echo matches. Gabriel page not reopened.
P8.4.26 | ok | Reran: dry sand -11.4, paving -4.7 to -4.9 dB.
P8.4.27 | ok | Reran: wet ground -3.7 to -4.2 dB.
P8.4.29 | ok | Reran ant_small.py: pool -2.0 dB.
P8.6.1 | ok | simulation_realism spread paragraph: width 15.00 m in all 200.
P8.6.3 | ok | Recounted real_villa_plans.csv: 11.8 to 33.7 by 15.1 to 34.0 m.
P8.6.5 | ok | Spread paragraph: 4 to 13 closed areas, middle 9.
P8.6.7 | ok | Reran ant_houses.py; wall table: second wall -5.5 (-9.4 to -1.9) dB. Against the even slab scans it is -11.1 dB.
P8.6.8 | ok | Reran ant_houses.py: 1.89 to 2.95, middle 2.44 m. The Al Raha rules I read give no wall height.
P8.6.9 | ok | Reran ant_houses.py: 3.5 to 7.4 m, 2.25 sides.
P8.6.10 | ok | Reran ant_houses.py: 7 to 19 windows, 18.3 to 46.5 dB.
P8.6.11 | ok | Reran ant_houses.py furniture counts.
P8.6.12 | ok | Reran ant_houses.py: floor things 0.
P8.6.14 | ok | Spread paragraph: same outline on both floors.
P8.6.17 | weaker | 0.0003 is at 1 % wrong. Drawing 15 % of the metres shows 5.7 % of walls, and a typical plan gets up to 5.4 m (P7.9.12).
P8.6.18 | ok | Clutter table, G42 10 %: 45.1 and 11.1 m, old scans.
P8.6.19 | ok | Reran ant_houses.py: share 0.13, identical 0.
P8.6.20 | ok | Recounted the csv: 11 of 13 inside 11 to 28 by 10 to 24 m; 0.41 against 0.28 and 0.26 m per m2.

## Raven, 20 m rows (23:08)
P2.7.1 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.7.2 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.7.3 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.7.4 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.7.5 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.7.6 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.7.11 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.7.12 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.7.13 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.7.14 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.7.18 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.7.19 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.8.1 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.8.6 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.8.9 | weaker | recheck: 20 m, script rerun gives the same text, but the row has no 20 m number of its own
P2.9.1 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.9.2 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.9.3 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.4 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.5 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.6 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.7 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.9.8 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.9.9 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.10 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.9.11 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.9.12 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.17 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.18 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.9.19 | weaker | recheck: 20 m, script rerun gives the same text, but the row has no 20 m number of its own
P2.9.20 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.10.4 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P2.10.9 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.10.13 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P2.10.14 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P3.1.1 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.2 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.3 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.5 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.6 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.7 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.8 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.9 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.10 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.11 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.12 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.13 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.14 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.15 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.16 | weaker | recheck: 20 m, -32/-42/-52 dB reproduced; that two men 0.25 to 0.5 m apart remove the copy behind is not scored
P3.1.17 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.18 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.19 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.1.20 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.1 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.2 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.3 | weaker | recheck: 20 m, mole_far_calc.py's sums give an open door a 4 dB drop at 2.3 m, so 'stay hidden' is too strong
P3.2.4 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.5 | wrong | recheck: 20 m, Raven's level-ray sum does not hold in the G502 west pole scan (rows 2.3/2.8 m over a 1.96 m wall): at depth 2.49 m, the garden depth, lanes with no wall show median -39 dB against the face, -55 at 1.8 and -49 at 3.0 m, above -34 dB in 47 % (simulated, one side, crane_far_score.py maps). The pole does not remove the copy. At R01/R02 the wall is 2.49/2.57 m, above the 2.3 m row
P3.2.7 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.8 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.9 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.10 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.11 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.12 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.13 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.14 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.15 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.16 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.17 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.18 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.2.19 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.4 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.5 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.6 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.7 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.8 | weaker | recheck: 20 m, script rerun gives the same text, but the row has no 20 m number of its own
P3.3.10 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.11 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.14 | weaker | recheck: 20 m, script rerun gives the same text, but the row has no 20 m number of its own
P3.3.15 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.16 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.18 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.19 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.3.20 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.1 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.2 | weaker | recheck: 20 m, script rerun gives the same text, but the row has no 20 m number of its own
P3.4.3 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.4 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.6 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.7 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.8 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.9 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.10 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.13 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
P3.4.17 | ok | recheck: 20 m, reran raven_far_p2/p3.py without writing (text identical), heights, gaps and neighbour distances checked against villa G502
